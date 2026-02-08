"""
Backtesting endpoints
"""
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field
from typing import Dict, Optional, List

from api.services.backtest_engine import backtest_engine, BacktestConfig, STRATEGY_DEFINITIONS
from api.services.stock_aggregator import stock_aggregator

router = APIRouter()


class BacktestRequest(BaseModel):
    ticker: str = Field(..., description="Stock symbol to backtest")
    strategy_id: str = Field(..., description="Strategy identifier")
    start_date: str = Field(..., description="YYYY-MM-DD")
    end_date: str = Field(..., description="YYYY-MM-DD")
    initial_capital: float = Field(100000, ge=1000)
    fee_bps: float = Field(10, ge=0, le=200)
    slippage_bps: float = Field(5, ge=0, le=200)
    position_size_percent: float = Field(100, ge=1, le=100)
    allow_fractional: bool = False
    benchmark: bool = True
    parameters: Optional[Dict] = None
    data_source: Optional[str] = Field(None, description="csv or finnhub")


@router.get("/strategies")
async def get_strategies() -> Dict[str, List[Dict]]:
    """List supported strategies with default parameters"""
    return {"strategies": list(STRATEGY_DEFINITIONS.values())}


@router.get("/symbols")
async def get_symbols() -> Dict[str, List[Dict]]:
    """List available symbols (Finnhub universe)"""
    return {"symbols": stock_aggregator.GLOBAL_STOCKS}


@router.post("/run")
async def run_backtest(request: BacktestRequest) -> Dict:
    """Run a backtest and return metrics, trades, and equity curve"""
    try:
        config = BacktestConfig(
            ticker=request.ticker,
            strategy_id=request.strategy_id,
            start_date=request.start_date,
            end_date=request.end_date,
            initial_capital=request.initial_capital,
            fee_bps=request.fee_bps,
            slippage_bps=request.slippage_bps,
            position_size_percent=request.position_size_percent,
            allow_fractional=request.allow_fractional,
            benchmark=request.benchmark,
            parameters=request.parameters,
            data_source=request.data_source,
        )
        result = await backtest_engine.run_backtest(config)
        return result
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
