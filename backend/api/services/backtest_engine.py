"""
Backtesting engine for simple long-only strategies.
Supports CSV and Finnhub data sources.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Dict, List, Optional, Tuple

import numpy as np
import pandas as pd

from config.settings import settings
from api.services.stock_aggregator import stock_aggregator


STRATEGY_DEFINITIONS: Dict[str, Dict] = {
    "rsi-momentum": {
        "id": "rsi-momentum",
        "name": "RSI Momentum",
        "description": "RSI mean-reversion avec seuils de surachat/survente",
        "parameters": {"rsi_period": 14, "overbought": 70, "oversold": 30},
    },
    "macd-crossover": {
        "id": "macd-crossover",
        "name": "MACD Crossover",
        "description": "Croisement MACD (12/26/9) long-only",
        "parameters": {"fast": 12, "slow": 26, "signal": 9},
    },
    "sma-crossover": {
        "id": "sma-crossover",
        "name": "SMA Crossover",
        "description": "Croisement moyennes mobiles simple",
        "parameters": {"short_window": 20, "long_window": 50},
    },
}


@dataclass
class BacktestConfig:
    ticker: str
    strategy_id: str
    start_date: str
    end_date: str
    initial_capital: float
    fee_bps: float
    slippage_bps: float
    position_size_percent: float
    allow_fractional: bool
    benchmark: bool
    parameters: Optional[Dict]
    data_source: Optional[str]


class PriceDataProvider:
    def __init__(self, csv_path: str):
        self.csv_path = Path(csv_path)
        self._csv_df: Optional[pd.DataFrame] = None

    def _load_csv(self) -> Optional[pd.DataFrame]:
        if self._csv_df is None and self.csv_path.exists():
            self._csv_df = pd.read_csv(self.csv_path)
        return self._csv_df

    def _detect_column(self, df: pd.DataFrame, candidates: List[str]) -> Optional[str]:
        for col in candidates:
            if col in df.columns:
                return col
        return None

    def _normalize_csv(self, df: pd.DataFrame, ticker: str) -> pd.DataFrame:
        ticker_col = self._detect_column(df, ["ticker", "symbol", "Ticker", "Symbol"])
        if ticker_col:
            df = df[df[ticker_col].astype(str).str.upper() == ticker.upper()].copy()

        date_col = self._detect_column(df, ["date", "Date", "datetime", "timestamp", "time"])
        if not date_col:
            raise ValueError("CSV missing date column")

        close_col = self._detect_column(df, ["close", "Close", "price", "last", "Dernier"])
        if not close_col:
            raise ValueError("CSV missing close/price column")

        open_col = self._detect_column(df, ["open", "Open", "Ouverture"])
        high_col = self._detect_column(df, ["high", "High", "+ Haut"])
        low_col = self._detect_column(df, ["low", "Low", "+ Bas"])
        volume_col = self._detect_column(df, ["volume", "Volume", "vol"])

        normalized = pd.DataFrame()
        normalized["date"] = df[date_col]
        normalized["close"] = pd.to_numeric(df[close_col], errors="coerce")
        normalized["open"] = pd.to_numeric(df[open_col], errors="coerce") if open_col else normalized["close"]
        normalized["high"] = pd.to_numeric(df[high_col], errors="coerce") if high_col else normalized["close"]
        normalized["low"] = pd.to_numeric(df[low_col], errors="coerce") if low_col else normalized["close"]
        normalized["volume"] = pd.to_numeric(df[volume_col], errors="coerce") if volume_col else 0

        # Parse dates
        if np.issubdtype(normalized["date"].dtype, np.number):
            normalized["date"] = pd.to_datetime(normalized["date"], unit="s", utc=True).dt.date
        else:
            normalized["date"] = pd.to_datetime(normalized["date"], errors="coerce").dt.date

        normalized = normalized.dropna(subset=["date", "close"])
        normalized = normalized.sort_values("date")
        return normalized

    async def get_price_history(
        self,
        ticker: str,
        start_date: str,
        end_date: str,
        source: Optional[str] = None,
    ) -> Tuple[pd.DataFrame, str]:
        # CSV path takes priority when explicitly requested
        if source == "csv" or (source is None and self.csv_path.exists()):
            df = self._load_csv()
            if df is None or df.empty:
                raise ValueError("CSV data source is empty or missing")
            normalized = self._normalize_csv(df, ticker)
            start_dt = datetime.strptime(start_date, "%Y-%m-%d").date()
            end_dt = datetime.strptime(end_date, "%Y-%m-%d").date()
            normalized = normalized[(normalized["date"] >= start_dt) & (normalized["date"] <= end_dt)]
            if normalized.empty:
                raise ValueError("No CSV rows found for ticker/date range")
            return normalized.reset_index(drop=True), "csv"

        # Finnhub fallback
        if source in (None, "finnhub"):
            if not settings.FINNHUB_API_KEY:
                raise ValueError("Finnhub API key not configured")

            from_ts = int(datetime.strptime(start_date, "%Y-%m-%d").replace(tzinfo=timezone.utc).timestamp())
            to_ts = int(datetime.strptime(end_date, "%Y-%m-%d").replace(tzinfo=timezone.utc).timestamp())

            candles = await stock_aggregator.get_candlestick_data(ticker, from_ts, to_ts)
            if not candles:
                raise ValueError("No candlestick data returned from Finnhub")

            df = pd.DataFrame(candles)
            df["date"] = pd.to_datetime(df["date"], unit="s", utc=True).dt.date
            df = df.rename(columns={"close": "close", "open": "open", "high": "high", "low": "low"})
            df = df.sort_values("date").reset_index(drop=True)
            return df, "finnhub"

        raise ValueError("Invalid data source")


class BacktestEngine:
    def __init__(self, data_provider: PriceDataProvider):
        self.data_provider = data_provider

    def list_strategies(self) -> List[Dict]:
        return list(STRATEGY_DEFINITIONS.values())

    def _compute_rsi(self, series: pd.Series, period: int) -> pd.Series:
        delta = series.diff()
        gain = delta.clip(lower=0)
        loss = -delta.clip(upper=0)
        avg_gain = gain.rolling(window=period, min_periods=period).mean()
        avg_loss = loss.rolling(window=period, min_periods=period).mean()
        rs = avg_gain / avg_loss
        rsi = 100 - (100 / (1 + rs))
        return rsi

    def _compute_macd(self, series: pd.Series, fast: int, slow: int, signal: int) -> Tuple[pd.Series, pd.Series]:
        ema_fast = series.ewm(span=fast, adjust=False).mean()
        ema_slow = series.ewm(span=slow, adjust=False).mean()
        macd = ema_fast - ema_slow
        signal_line = macd.ewm(span=signal, adjust=False).mean()
        return macd, signal_line

    def _generate_signals(self, df: pd.DataFrame, strategy_id: str, params: Dict) -> pd.Series:
        close = df["close"]
        if strategy_id == "rsi-momentum":
            rsi = self._compute_rsi(close, int(params["rsi_period"]))
            buy = rsi < float(params["oversold"])
            sell = rsi > float(params["overbought"])
        elif strategy_id == "macd-crossover":
            macd, signal = self._compute_macd(
                close, int(params["fast"]), int(params["slow"]), int(params["signal"])
            )
            diff = macd - signal
            buy = (diff > 0) & (diff.shift(1) <= 0)
            sell = (diff < 0) & (diff.shift(1) >= 0)
        elif strategy_id == "sma-crossover":
            short_window = int(params["short_window"])
            long_window = int(params["long_window"])
            sma_short = close.rolling(window=short_window, min_periods=short_window).mean()
            sma_long = close.rolling(window=long_window, min_periods=long_window).mean()
            diff = sma_short - sma_long
            buy = (diff > 0) & (diff.shift(1) <= 0)
            sell = (diff < 0) & (diff.shift(1) >= 0)
        else:
            raise ValueError(f"Unknown strategy_id: {strategy_id}")

        signal = pd.Series(0, index=df.index)
        signal[buy.fillna(False)] = 1
        signal[sell.fillna(False)] = -1
        return signal

    def _simulate_long_only(
        self,
        df: pd.DataFrame,
        signals: pd.Series,
        initial_capital: float,
        fee_bps: float,
        slippage_bps: float,
        position_size_percent: float,
        allow_fractional: bool,
        signal_lag: bool = True,
    ) -> Tuple[List[Dict], List[Dict], float]:
        fee_rate = fee_bps / 10000.0
        slippage_rate = slippage_bps / 10000.0
        position_limit = max(min(position_size_percent, 100), 0) / 100.0

        cash = float(initial_capital)
        shares = 0.0
        trades: List[Dict] = []
        equity_curve: List[Dict] = []
        current_trade: Optional[Dict] = None

        # Execute trades at next day's open to avoid lookahead
        trade_signal = signals.shift(1).fillna(0) if signal_lag else signals.fillna(0)

        for idx, row in df.iterrows():
            date_str = row["date"].isoformat()
            open_price = float(row["open"]) if not np.isnan(row["open"]) else float(row["close"])
            close_price = float(row["close"])
            signal = int(trade_signal.iloc[idx])

            if signal == 1 and shares == 0:
                exec_price = open_price * (1 + slippage_rate)
                alloc_cash = cash * position_limit
                quantity = alloc_cash / exec_price if exec_price > 0 else 0
                if not allow_fractional:
                    quantity = float(int(quantity))
                if quantity > 0:
                    trade_value = quantity * exec_price
                    entry_fee = trade_value * fee_rate
                    total_cost = trade_value + entry_fee
                    if total_cost <= cash:
                        cash -= total_cost
                        shares = quantity
                        current_trade = {
                            "entry_date": date_str,
                            "entry_price": round(exec_price, 4),
                            "quantity": quantity,
                            "entry_fee": round(entry_fee, 4),
                        }

            if signal == -1 and shares > 0:
                exec_price = open_price * (1 - slippage_rate)
                trade_value = shares * exec_price
                exit_fee = trade_value * fee_rate
                cash += trade_value - exit_fee

                if current_trade:
                    entry_cost = (current_trade["entry_price"] * shares) + current_trade["entry_fee"]
                    pnl = (trade_value - exit_fee) - entry_cost
                    pnl_percent = (pnl / entry_cost) * 100 if entry_cost else 0
                    trades.append(
                        {
                            **current_trade,
                            "exit_date": date_str,
                            "exit_price": round(exec_price, 4),
                            "exit_fee": round(exit_fee, 4),
                            "pnl": round(pnl, 2),
                            "pnl_percent": round(pnl_percent, 2),
                            "forced_exit": False,
                        }
                    )
                shares = 0
                current_trade = None

            equity = cash + (shares * close_price)
            equity_curve.append({"date": date_str, "value": round(equity, 2)})

        # Force close at end if position still open
        if shares > 0:
            last_row = df.iloc[-1]
            exec_price = float(last_row["close"]) * (1 - slippage_rate)
            trade_value = shares * exec_price
            exit_fee = trade_value * fee_rate
            cash += trade_value - exit_fee

            if current_trade:
                entry_cost = (current_trade["entry_price"] * shares) + current_trade["entry_fee"]
                pnl = (trade_value - exit_fee) - entry_cost
                pnl_percent = (pnl / entry_cost) * 100 if entry_cost else 0
                trades.append(
                    {
                        **current_trade,
                        "exit_date": last_row["date"].isoformat(),
                        "exit_price": round(exec_price, 4),
                        "exit_fee": round(exit_fee, 4),
                        "pnl": round(pnl, 2),
                        "pnl_percent": round(pnl_percent, 2),
                        "forced_exit": True,
                    }
                )

        final_capital = cash
        return equity_curve, trades, round(final_capital, 2)

    def _calculate_metrics(self, equity_curve: List[Dict], trades: List[Dict], initial_capital: float) -> Dict:
        if not equity_curve:
            return {
                "total_return": 0,
                "annualized_return": 0,
                "volatility": 0,
                "sharpe_ratio": 0,
                "max_drawdown": 0,
                "win_rate": 0,
                "trades": 0,
            }

        values = np.array([p["value"] for p in equity_curve])
        returns = np.diff(values) / values[:-1] if len(values) > 1 else np.array([0.0])

        total_return = (values[-1] / initial_capital - 1) * 100 if initial_capital else 0

        days = max(len(values) - 1, 1)
        annualized_return = ((values[-1] / initial_capital) ** (365 / days) - 1) * 100 if initial_capital else 0

        volatility = np.std(returns) * np.sqrt(252) * 100 if len(returns) > 1 else 0
        sharpe_ratio = (np.mean(returns) * np.sqrt(252) / np.std(returns)) if np.std(returns) > 0 else 0

        peaks = np.maximum.accumulate(values)
        drawdowns = (values / peaks) - 1
        max_drawdown = drawdowns.min() * 100

        wins = [t for t in trades if t.get("pnl", 0) > 0]
        win_rate = (len(wins) / len(trades) * 100) if trades else 0

        return {
            "total_return": round(total_return, 2),
            "annualized_return": round(annualized_return, 2),
            "volatility": round(volatility, 2),
            "sharpe_ratio": round(sharpe_ratio, 2),
            "max_drawdown": round(max_drawdown, 2),
            "win_rate": round(win_rate, 2),
            "trades": len(trades),
        }

    async def run_backtest(self, config: BacktestConfig) -> Dict:
        strategy_def = STRATEGY_DEFINITIONS.get(config.strategy_id)
        if not strategy_def:
            raise ValueError("Strategy not found")

        params = strategy_def["parameters"].copy()
        if config.parameters:
            params.update(config.parameters)

        df, source = await self.data_provider.get_price_history(
            config.ticker,
            config.start_date,
            config.end_date,
            config.data_source,
        )

        if len(df) < 30:
            raise ValueError("Not enough data to run backtest (need >= 30 rows)")

        signals = self._generate_signals(df, config.strategy_id, params)
        equity_curve, trades, final_capital = self._simulate_long_only(
            df,
            signals,
            config.initial_capital,
            config.fee_bps,
            config.slippage_bps,
            config.position_size_percent,
            config.allow_fractional,
        )
        metrics = self._calculate_metrics(equity_curve, trades, config.initial_capital)

        benchmark = None
        if config.benchmark:
            benchmark_equity, _, benchmark_final = self._simulate_long_only(
                df,
                pd.Series([1] + [0] * (len(df) - 1), index=df.index),  # buy on first day
                config.initial_capital,
                config.fee_bps,
                config.slippage_bps,
                100,
                config.allow_fractional,
                signal_lag=False,
            )
            benchmark_metrics = self._calculate_metrics(
                benchmark_equity,
                [],
                config.initial_capital
            )
            benchmark = {
                "name": "Buy & Hold",
                "final_capital": benchmark_final,
                "metrics": benchmark_metrics,
                "equity_curve": benchmark_equity,
            }

        return {
            "ticker": config.ticker.upper(),
            "strategy": {
                "id": strategy_def["id"],
                "name": strategy_def["name"],
                "description": strategy_def["description"],
                "parameters": params,
            },
            "start_date": config.start_date,
            "end_date": config.end_date,
            "initial_capital": config.initial_capital,
            "final_capital": final_capital,
            "metrics": metrics,
            "equity_curve": equity_curve,
            "trades": trades,
            "benchmark": benchmark,
            "data_source": source,
        }


backtest_engine = BacktestEngine(
    data_provider=PriceDataProvider(settings.CSV_PATH_PRICES)
)
