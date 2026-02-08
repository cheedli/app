"""
Backtesting Engine
Execute trading strategies on historical data and calculate performance
"""

import pandas as pd
import numpy as np
from typing import List, Dict, Optional, Callable
from datetime import datetime
from dataclasses import dataclass

from services.technical_indicators import TechnicalIndicators


@dataclass
class Trade:
    """Represents a single trade"""
    entry_date: str
    exit_date: Optional[str]
    entry_price: float
    exit_price: Optional[float]
    shares: int
    type: str  # 'long' or 'short'
    pnl: float = 0.0
    pnl_pct: float = 0.0
    status: str = 'open'  # 'open' or 'closed'


@dataclass
class BacktestResult:
    """Results from a backtest"""
    initial_capital: float
    final_capital: float
    total_return: float
    total_return_pct: float
    total_trades: int
    winning_trades: int
    losing_trades: int
    win_rate: float
    avg_win: float
    avg_loss: float
    profit_factor: float
    max_drawdown: float
    max_drawdown_pct: float
    sharpe_ratio: float
    trades: List[Dict]
    equity_curve: List[Dict]
    strategy_name: str


class BacktestingEngine:
    """
    Backtesting engine for trading strategies
    """

    def __init__(
        self,
        initial_capital: float = 10000.0,
        commission: float = 0.001,  # 0.1%
        slippage: float = 0.0005  # 0.05%
    ):
        """
        Initialize backtesting engine

        Args:
            initial_capital: Starting capital in TND
            commission: Commission per trade (as decimal)
            slippage: Slippage per trade (as decimal)
        """
        self.initial_capital = initial_capital
        self.commission = commission
        self.slippage = slippage

    def run_strategy(
        self,
        data: pd.DataFrame,
        strategy_func: Callable,
        strategy_params: Dict = None
    ) -> BacktestResult:
        """
        Run a trading strategy on historical data

        Args:
            data: DataFrame with OHLCV data
            strategy_func: Function that generates signals
            strategy_params: Parameters for the strategy

        Returns:
            BacktestResult object
        """
        if strategy_params is None:
            strategy_params = {}

        # Generate signals
        signals = strategy_func(data, **strategy_params)

        # Execute trades
        trades, equity_curve = self._execute_trades(data, signals)

        # Calculate performance metrics
        result = self._calculate_metrics(trades, equity_curve, strategy_params.get('name', 'Custom Strategy'))

        return result

    def _execute_trades(self, data: pd.DataFrame, signals: pd.Series) -> tuple:
        """
        Execute trades based on signals

        Args:
            data: Price data
            signals: Buy/sell signals (1 = buy, -1 = sell, 0 = hold)

        Returns:
            Tuple of (trades list, equity curve)
        """
        cash = self.initial_capital
        position = 0  # Number of shares held
        trades = []
        equity_curve = []
        current_trade = None

        for i in range(len(data)):
            row = data.iloc[i]
            signal = signals.iloc[i] if i < len(signals) else 0
            price = row['close']

            # Calculate portfolio value
            portfolio_value = cash + (position * price)

            equity_curve.append({
                'date': row['date'],
                'equity': portfolio_value,
                'cash': cash,
                'position_value': position * price
            })

            # Buy signal
            if signal == 1 and position == 0 and cash > 0:
                # Calculate shares to buy (use all available cash)
                shares = int(cash / (price * (1 + self.commission + self.slippage)))

                if shares > 0:
                    entry_price = price * (1 + self.slippage)
                    cost = shares * entry_price
                    commission_cost = cost * self.commission

                    cash -= (cost + commission_cost)
                    position = shares

                    current_trade = Trade(
                        entry_date=row['date'],
                        exit_date=None,
                        entry_price=entry_price,
                        exit_price=None,
                        shares=shares,
                        type='long'
                    )

            # Sell signal
            elif signal == -1 and position > 0:
                exit_price = price * (1 - self.slippage)
                proceeds = position * exit_price
                commission_cost = proceeds * self.commission

                cash += (proceeds - commission_cost)

                if current_trade:
                    current_trade.exit_date = row['date']
                    current_trade.exit_price = exit_price
                    current_trade.pnl = proceeds - (current_trade.shares * current_trade.entry_price)
                    current_trade.pnl_pct = (current_trade.pnl / (current_trade.shares * current_trade.entry_price)) * 100
                    current_trade.status = 'closed'

                    trades.append(current_trade)
                    current_trade = None

                position = 0

        # Close any open position at the end
        if current_trade and position > 0:
            final_price = data.iloc[-1]['close']
            exit_price = final_price * (1 - self.slippage)
            proceeds = position * exit_price
            commission_cost = proceeds * self.commission

            cash += (proceeds - commission_cost)

            current_trade.exit_date = data.iloc[-1]['date']
            current_trade.exit_price = exit_price
            current_trade.pnl = proceeds - (current_trade.shares * current_trade.entry_price)
            current_trade.pnl_pct = (current_trade.pnl / (current_trade.shares * current_trade.entry_price)) * 100
            current_trade.status = 'closed'

            trades.append(current_trade)

        return trades, equity_curve

    def _calculate_metrics(self, trades: List[Trade], equity_curve: List[Dict], strategy_name: str) -> BacktestResult:
        """Calculate performance metrics"""

        # Convert equity curve to DataFrame
        equity_df = pd.DataFrame(equity_curve)

        # Final capital
        final_capital = equity_df.iloc[-1]['equity'] if not equity_df.empty else self.initial_capital

        # Total return
        total_return = final_capital - self.initial_capital
        total_return_pct = (total_return / self.initial_capital) * 100

        # Trade statistics
        total_trades = len(trades)
        winning_trades = len([t for t in trades if t.pnl > 0])
        losing_trades = len([t for t in trades if t.pnl < 0])

        win_rate = (winning_trades / total_trades * 100) if total_trades > 0 else 0

        wins = [t.pnl for t in trades if t.pnl > 0]
        losses = [abs(t.pnl) for t in trades if t.pnl < 0]

        avg_win = np.mean(wins) if wins else 0
        avg_loss = np.mean(losses) if losses else 0

        # Profit factor
        total_wins = sum(wins) if wins else 0
        total_losses = sum(losses) if losses else 1
        profit_factor = total_wins / total_losses if total_losses > 0 else 0

        # Maximum drawdown
        equity_df['peak'] = equity_df['equity'].cummax()
        equity_df['drawdown'] = equity_df['equity'] - equity_df['peak']
        equity_df['drawdown_pct'] = (equity_df['drawdown'] / equity_df['peak']) * 100

        max_drawdown = equity_df['drawdown'].min()
        max_drawdown_pct = equity_df['drawdown_pct'].min()

        # Sharpe ratio (annualized)
        if len(equity_df) > 1:
            equity_df['returns'] = equity_df['equity'].pct_change()
            avg_return = equity_df['returns'].mean()
            std_return = equity_df['returns'].std()

            sharpe_ratio = (avg_return / std_return * np.sqrt(252)) if std_return > 0 else 0
        else:
            sharpe_ratio = 0

        # Convert trades to dict
        trades_dict = [
            {
                'entry_date': t.entry_date,
                'exit_date': t.exit_date,
                'entry_price': round(t.entry_price, 3),
                'exit_price': round(t.exit_price, 3) if t.exit_price else None,
                'shares': t.shares,
                'type': t.type,
                'pnl': round(t.pnl, 2),
                'pnl_pct': round(t.pnl_pct, 2),
                'status': t.status
            }
            for t in trades
        ]

        return BacktestResult(
            initial_capital=self.initial_capital,
            final_capital=round(final_capital, 2),
            total_return=round(total_return, 2),
            total_return_pct=round(total_return_pct, 2),
            total_trades=total_trades,
            winning_trades=winning_trades,
            losing_trades=losing_trades,
            win_rate=round(win_rate, 2),
            avg_win=round(avg_win, 2),
            avg_loss=round(avg_loss, 2),
            profit_factor=round(profit_factor, 2),
            max_drawdown=round(max_drawdown, 2),
            max_drawdown_pct=round(max_drawdown_pct, 2),
            sharpe_ratio=round(sharpe_ratio, 2),
            trades=trades_dict,
            equity_curve=equity_curve,
            strategy_name=strategy_name
        )


# Pre-built strategies
class TradingStrategies:
    """Collection of pre-built trading strategies"""

    @staticmethod
    def sma_crossover(data: pd.DataFrame, fast_period: int = 20, slow_period: int = 50, **kwargs) -> pd.Series:
        """
        Simple Moving Average Crossover Strategy

        Buy when fast SMA crosses above slow SMA
        Sell when fast SMA crosses below slow SMA
        """
        ti = TechnicalIndicators()

        prices = data['close'].tolist()
        fast_sma = ti.sma(prices, fast_period)
        slow_sma = ti.sma(prices, slow_period)

        signals = pd.Series(0, index=data.index)

        for i in range(1, len(data)):
            if not np.isnan(fast_sma[i]) and not np.isnan(slow_sma[i]):
                # Buy signal: fast crosses above slow
                if fast_sma[i] > slow_sma[i] and fast_sma[i-1] <= slow_sma[i-1]:
                    signals.iloc[i] = 1

                # Sell signal: fast crosses below slow
                elif fast_sma[i] < slow_sma[i] and fast_sma[i-1] >= slow_sma[i-1]:
                    signals.iloc[i] = -1

        return signals

    @staticmethod
    def rsi_strategy(data: pd.DataFrame, period: int = 14, oversold: int = 30, overbought: int = 70, **kwargs) -> pd.Series:
        """
        RSI Strategy

        Buy when RSI crosses above oversold level
        Sell when RSI crosses below overbought level
        """
        ti = TechnicalIndicators()

        prices = data['close'].tolist()
        rsi = ti.rsi(prices, period)

        signals = pd.Series(0, index=data.index)

        for i in range(1, len(data)):
            if not np.isnan(rsi[i]):
                # Buy signal: RSI crosses above oversold
                if rsi[i] > oversold and rsi[i-1] <= oversold:
                    signals.iloc[i] = 1

                # Sell signal: RSI crosses below overbought
                elif rsi[i] < overbought and rsi[i-1] >= overbought:
                    signals.iloc[i] = -1

        return signals

    @staticmethod
    def macd_strategy(data: pd.DataFrame, fast: int = 12, slow: int = 26, signal: int = 9, **kwargs) -> pd.Series:
        """
        MACD Strategy

        Buy when MACD crosses above signal line
        Sell when MACD crosses below signal line
        """
        ti = TechnicalIndicators()

        prices = data['close'].tolist()
        macd_data = ti.macd(prices, fast, slow, signal)

        macd_line = macd_data['macd']
        signal_line = macd_data['signal']

        signals = pd.Series(0, index=data.index)

        for i in range(1, len(data)):
            if not np.isnan(macd_line[i]) and not np.isnan(signal_line[i]):
                # Buy signal: MACD crosses above signal
                if macd_line[i] > signal_line[i] and macd_line[i-1] <= signal_line[i-1]:
                    signals.iloc[i] = 1

                # Sell signal: MACD crosses below signal
                elif macd_line[i] < signal_line[i] and macd_line[i-1] >= signal_line[i-1]:
                    signals.iloc[i] = -1

        return signals

    @staticmethod
    def bollinger_bands_strategy(data: pd.DataFrame, period: int = 20, std_dev: float = 2.0, **kwargs) -> pd.Series:
        """
        Bollinger Bands Mean Reversion Strategy

        Buy when price touches lower band
        Sell when price touches upper band
        """
        ti = TechnicalIndicators()

        prices = data['close'].tolist()
        bb = ti.bollinger_bands(prices, period, std_dev)

        signals = pd.Series(0, index=data.index)

        for i in range(len(data)):
            if not np.isnan(bb['lower'][i]) and not np.isnan(bb['upper'][i]):
                # Buy signal: price at or below lower band
                if data.iloc[i]['close'] <= bb['lower'][i]:
                    signals.iloc[i] = 1

                # Sell signal: price at or above upper band
                elif data.iloc[i]['close'] >= bb['upper'][i]:
                    signals.iloc[i] = -1

        return signals
