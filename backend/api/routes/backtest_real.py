"""
Real Data Backtesting API Routes
Uses historical BVMT data for backtesting
"""

from fastapi import APIRouter, HTTPException, Query
from pydantic import BaseModel, Field
from typing import Dict, Optional, List
from pathlib import Path
import pandas as pd

from services.stock_data_loader import get_stock_loader
from services.backtesting_engine import BacktestingEngine, TradingStrategies, BacktestResult

router = APIRouter()

# Initialize services
BASE_DIR = Path(__file__).parent.parent.parent.parent
stock_loader = None


def init_services():
    """Lazy initialization"""
    global stock_loader
    if stock_loader is None:
        stock_loader = get_stock_loader(BASE_DIR / "data")


class BacktestRequest(BaseModel):
    """Backtest request parameters"""
    stock_code: str = Field(..., description="Stock code (e.g., TN0001800457)")
    strategy: str = Field(..., description="Strategy name: sma_crossover, rsi, macd, bollinger")
    start_date: Optional[str] = Field(None, description="Start date (YYYY-MM-DD)")
    end_date: Optional[str] = Field(None, description="End date (YYYY-MM-DD)")
    initial_capital: float = Field(10000, ge=1000, description="Initial capital in TND")
    commission: float = Field(0.001, ge=0, le=0.1, description="Commission rate (0.001 = 0.1%)")
    slippage: float = Field(0.0005, ge=0, le=0.1, description="Slippage rate")

    # Strategy parameters
    fast_period: Optional[int] = Field(20, description="Fast SMA period")
    slow_period: Optional[int] = Field(50, description="Slow SMA period")
    rsi_period: Optional[int] = Field(14, description="RSI period")
    rsi_oversold: Optional[int] = Field(30, description="RSI oversold level")
    rsi_overbought: Optional[int] = Field(70, description="RSI overbought level")
    macd_fast: Optional[int] = Field(12, description="MACD fast period")
    macd_slow: Optional[int] = Field(26, description="MACD slow period")
    macd_signal: Optional[int] = Field(9, description="MACD signal period")
    bb_period: Optional[int] = Field(20, description="Bollinger Bands period")
    bb_std: Optional[float] = Field(2.0, description="Bollinger Bands std dev")


@router.get("/strategies")
async def get_available_strategies():
    """Get list of available backtesting strategies"""
    strategies = [
        {
            "id": "sma_crossover",
            "name": "SMA Crossover",
            "description": "Buy when fast SMA crosses above slow SMA, sell when it crosses below",
            "parameters": {
                "fast_period": {"default": 20, "min": 5, "max": 100},
                "slow_period": {"default": 50, "min": 20, "max": 200}
            }
        },
        {
            "id": "rsi",
            "name": "RSI Strategy",
            "description": "Buy when RSI is oversold, sell when overbought",
            "parameters": {
                "rsi_period": {"default": 14, "min": 7, "max": 30},
                "rsi_oversold": {"default": 30, "min": 10, "max": 40},
                "rsi_overbought": {"default": 70, "min": 60, "max": 90}
            }
        },
        {
            "id": "macd",
            "name": "MACD Strategy",
            "description": "Buy when MACD crosses above signal, sell when it crosses below",
            "parameters": {
                "macd_fast": {"default": 12, "min": 5, "max": 30},
                "macd_slow": {"default": 26, "min": 15, "max": 50},
                "macd_signal": {"default": 9, "min": 5, "max": 20}
            }
        },
        {
            "id": "bollinger",
            "name": "Bollinger Bands",
            "description": "Mean reversion: buy at lower band, sell at upper band",
            "parameters": {
                "bb_period": {"default": 20, "min": 10, "max": 50},
                "bb_std": {"default": 2.0, "min": 1.0, "max": 3.0}
            }
        }
    ]

    return {
        "success": True,
        "strategies": strategies
    }


@router.post("/run")
async def run_backtest(request: BacktestRequest):
    """Run a backtest on historical BVMT data"""
    init_services()

    try:
        # Get historical data for the stock
        history = stock_loader.get_stock_history(
            code=request.stock_code,
            start_date=request.start_date,
            end_date=request.end_date,
            limit=10000
        )

        if not history:
            raise HTTPException(status_code=404, detail="No historical data found for this stock")

        # Convert to DataFrame
        df = pd.DataFrame(history)
        df = df.sort_values('date')  # Ensure chronological order

        if len(df) < 50:
            raise HTTPException(status_code=400, detail="Not enough historical data (minimum 50 days required)")

        # Initialize backtest engine
        engine = BacktestingEngine(
            initial_capital=request.initial_capital,
            commission=request.commission,
            slippage=request.slippage
        )

        # Select strategy
        strategy_map = {
            'sma_crossover': TradingStrategies.sma_crossover,
            'rsi': TradingStrategies.rsi_strategy,
            'macd': TradingStrategies.macd_strategy,
            'bollinger': TradingStrategies.bollinger_bands_strategy
        }

        if request.strategy not in strategy_map:
            raise HTTPException(status_code=400, detail=f"Unknown strategy: {request.strategy}")

        strategy_func = strategy_map[request.strategy]

        # Prepare strategy parameters
        strategy_params = {'name': request.strategy.upper()}

        if request.strategy == 'sma_crossover':
            strategy_params.update({
                'fast_period': request.fast_period,
                'slow_period': request.slow_period
            })
        elif request.strategy == 'rsi':
            strategy_params.update({
                'period': request.rsi_period,
                'oversold': request.rsi_oversold,
                'overbought': request.rsi_overbought
            })
        elif request.strategy == 'macd':
            strategy_params.update({
                'fast': request.macd_fast,
                'slow': request.macd_slow,
                'signal': request.macd_signal
            })
        elif request.strategy == 'bollinger':
            strategy_params.update({
                'period': request.bb_period,
                'std_dev': request.bb_std
            })

        # Run backtest
        result = engine.run_strategy(df, strategy_func, strategy_params)

        # Convert result to dict
        result_dict = {
            'success': True,
            'stock_code': request.stock_code,
            'strategy': request.strategy,
            'parameters': strategy_params,
            'period': {
                'start': df.iloc[0]['date'],
                'end': df.iloc[-1]['date'],
                'days': len(df)
            },
            'performance': {
                'initial_capital': result.initial_capital,
                'final_capital': result.final_capital,
                'total_return': result.total_return,
                'total_return_pct': result.total_return_pct,
                'sharpe_ratio': result.sharpe_ratio,
                'max_drawdown': result.max_drawdown,
                'max_drawdown_pct': result.max_drawdown_pct
            },
            'trades': {
                'total': result.total_trades,
                'winning': result.winning_trades,
                'losing': result.losing_trades,
                'win_rate': result.win_rate,
                'avg_win': result.avg_win,
                'avg_loss': result.avg_loss,
                'profit_factor': result.profit_factor
            },
            'trade_list': result.trades,
            'equity_curve': result.equity_curve
        }

        return result_dict

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Backtest failed: {str(e)}")


@router.get("/stocks")
async def get_available_stocks():
    """Get list of stocks available for backtesting"""
    init_services()

    # Get latest prices to find active stocks
    stocks = stock_loader.get_latest_prices(limit=100)

    stock_list = [
        {
            'code': s['code'],
            'name': s['name'],
            'last_price': s['close'],
            'volume': s['volume']
        }
        for s in stocks
    ]

    return {
        'success': True,
        'total': len(stock_list),
        'stocks': stock_list
    }
