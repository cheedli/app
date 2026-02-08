"""
Forecast API (Module 1): XGBoost predictions from xgboost_models.pkl.
Data source: Option B — SQLite DB (data/bvmt_market.db) populated from histo_cotation_*.csv.
"""

from fastapi import APIRouter, HTTPException
from typing import List, Any

from services import forecast_service
from data import bvmt_db

router = APIRouter()


@router.get("/forecast/{ticker}", response_model=List[dict])
async def get_forecast(ticker: str):
    """
    Returns J+1 to J+5: price, direction, confidence, liquidity, signal, IC 95%.
    Uses BVMT data from the SQLite DB.
    """
    ticker = ticker.strip()
    try:
        models = forecast_service.get_models()
    except Exception as e:
        raise HTTPException(status_code=503, detail=f"Models not loaded: {e}")

    if ticker not in models:
        raise HTTPException(
            status_code=404,
            detail=f"Ticker '{ticker}' not in forecast universe. Supported: {list(models.keys())}",
        )

    raw_df = bvmt_db.get_raw_dataframe_for_ticker(ticker, limit=500)
    try:
        result = forecast_service.predict_stock(ticker, raw_df, horizon_days=5)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    return result


@router.get("/universe", response_model=List[dict])
async def get_universe():
    """List of 8 supported tickers with metadata (last_price, last_date)."""
    try:
        return forecast_service.get_universe()
    except Exception as e:
        raise HTTPException(status_code=503, detail=str(e))


@router.get("/performance/{ticker}", response_model=dict)
async def get_performance(ticker: str):
    """Model metrics (MAPE, R², directional accuracy) from tournament_leaderboard.csv if present."""
    data = forecast_service.get_performance(ticker.strip())
    if data is None:
        raise HTTPException(
            status_code=404,
            detail="Performance data not found. Add data/tournament_leaderboard.csv for this ticker.",
        )
    return data


@router.get("/backtest/{ticker}", response_model=dict)
async def get_backtest(ticker: str):
    """Trading simulation results from backtest_results.csv if present."""
    data = forecast_service.get_backtest_results(ticker.strip())
    if data is None:
        raise HTTPException(
            status_code=404,
            detail="Backtest data not found. Add data/backtest_results.csv for this ticker.",
        )
    return data
