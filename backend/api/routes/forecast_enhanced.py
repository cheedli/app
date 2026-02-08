"""
Enhanced Forecast API with visualization support.
Provides XGBoost predictions with chart-ready data.
"""

from fastapi import APIRouter, HTTPException
from typing import List, Dict, Any
import pandas as pd
import numpy as np
from datetime import datetime, timedelta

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

    # Debug: Check data
    if raw_df.empty:
        raise HTTPException(status_code=404, detail=f"No historical data found for {ticker}")

    try:
        result = forecast_service.predict_stock(ticker, raw_df, horizon_days=5)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Prediction error: {str(e)}")

    return result


@router.get("/forecast/{ticker}/detailed")
async def get_forecast_detailed(ticker: str):
    """
    Get detailed forecast with historical context and visualizations.

    Returns:
        - Historical prices (last 30 days)
        - Forecast predictions (J+1 to J+5)
        - Technical indicators
        - Chart-ready format
    """
    ticker = ticker.strip()

    try:
        # Get historical data
        raw_df = bvmt_db.get_raw_dataframe_for_ticker(ticker, limit=100)

        if raw_df.empty:
            raise HTTPException(status_code=404, detail=f"No data found for {ticker}")

        # Get forecast
        models = forecast_service.get_models()
        if ticker not in models:
            raise HTTPException(status_code=404, detail=f"Ticker not in forecast universe")

        forecast = forecast_service.predict_stock(ticker, raw_df, horizon_days=5)

        # Prepare historical data for visualization
        historical = raw_df.tail(30).copy()
        historical['date'] = pd.to_datetime(historical['SEANCE'], format='%d/%m/%Y', errors='coerce')
        historical = historical.dropna(subset=['date']).sort_values('date')

        close_prices = historical['CLOTURE'].astype(float)
        volumes = historical['QUANTITE_NEGOCIEE'].astype(float)

        # Calculate indicators
        historical['ma_5'] = close_prices.rolling(5, min_periods=1).mean()
        historical['ma_20'] = close_prices.rolling(20, min_periods=1).mean()
        historical['price'] = close_prices
        historical['volume'] = volumes

        # Prepare forecast dates (approximate - business days)
        last_date = historical['date'].iloc[-1]
        forecast_dates = []
        for i in range(1, 6):
            forecast_dates.append((last_date + timedelta(days=i)).strftime('%Y-%m-%d'))

        # Build response
        return {
            'ticker': ticker,
            'current_price': float(close_prices.iloc[-1]),
            'last_update': last_date.strftime('%Y-%m-%d'),

            # Historical data (chart format)
            'historical': {
                'dates': historical['date'].dt.strftime('%Y-%m-%d').tolist(),
                'prices': historical['price'].tolist(),
                'ma_5': historical['ma_5'].tolist(),
                'ma_20': historical['ma_20'].tolist(),
                'volumes': historical['volume'].tolist(),
                'highs': historical['PLUS_HAUT'].astype(float).tolist(),
                'lows': historical['PLUS_BAS'].astype(float).tolist()
            },

            # Forecast predictions
            'forecast': {
                'dates': forecast_dates,
                'predictions': [f['Prix_Prevu'] for f in forecast],
                'upper_bound': [f['IC_95_Haut'] for f in forecast],
                'lower_bound': [f['IC_95_Bas'] for f in forecast],
                'directions': [f['Direction'] for f in forecast],
                'confidences': [float(f['Confiance'].rstrip('%')) for f in forecast],
                'signals': [f['Signal'] for f in forecast]
            },

            # Summary statistics
            'stats': {
                'price_change_1d': float(close_prices.iloc[-1] - close_prices.iloc[-2]) if len(close_prices) > 1 else 0,
                'price_change_pct': float((close_prices.iloc[-1] - close_prices.iloc[-2]) / close_prices.iloc[-2] * 100) if len(close_prices) > 1 else 0,
                'avg_volume': float(volumes.mean()),
                'volatility': float(close_prices.pct_change().std() * 100),
                'trend': 'BULLISH' if forecast[0]['Direction'] == 'UP' else 'BEARISH',
                'recommendation': forecast[0]['Signal']
            },

            # Full forecast details
            'forecast_details': forecast
        }

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error generating detailed forecast: {str(e)}")


@router.get("/forecast/{ticker}/chart")
async def get_forecast_chart(ticker: str, days: int = 30):
    """
    Get chart-optimized forecast data combining historical and predictions.
    Perfect for visualization libraries.
    """
    ticker = ticker.strip()

    try:
        # Get historical data
        raw_df = bvmt_db.get_raw_dataframe_for_ticker(ticker, limit=days + 50)

        if raw_df.empty:
            raise HTTPException(status_code=404, detail=f"No data for {ticker}")

        # Get forecast
        models = forecast_service.get_models()
        if ticker not in models:
            raise HTTPException(status_code=404, detail=f"Ticker not supported")

        forecast = forecast_service.predict_stock(ticker, raw_df, horizon_days=5)

        # Prepare data
        df = raw_df.tail(days).copy()
        df['date'] = pd.to_datetime(df['SEANCE'], format='%d/%m/%Y', errors='coerce')
        df = df.dropna(subset=['date']).sort_values('date')

        prices = df['CLOTURE'].astype(float)
        volumes = df['QUANTITE_NEGOCIEE'].astype(float)

        # Calculate technical indicators
        df['ma_5'] = prices.rolling(5, min_periods=1).mean().fillna(prices)
        df['ma_10'] = prices.rolling(10, min_periods=1).mean().fillna(prices)
        df['ma_20'] = prices.rolling(20, min_periods=1).mean().fillna(prices)
        df['upper_band'] = (df['ma_20'] + (prices.rolling(20, min_periods=1).std().fillna(0) * 2)).fillna(prices * 1.02)
        df['lower_band'] = (df['ma_20'] - (prices.rolling(20, min_periods=1).std().fillna(0) * 2)).fillna(prices * 0.98)
        df['rsi'] = _calculate_rsi(prices)

        # Combine historical and forecast
        last_date = df['date'].iloc[-1]
        last_price = float(prices.iloc[-1])

        # Create unified chart data
        chart_data = {
            'historical': {
                'dates': df['date'].dt.strftime('%Y-%m-%d').tolist(),
                'open': df['OUVERTURE'].astype(float).tolist(),
                'close': prices.tolist(),
                'high': df['PLUS_HAUT'].astype(float).tolist(),
                'low': df['PLUS_BAS'].astype(float).tolist(),
                'volume': volumes.tolist(),
                'ma_5': df['ma_5'].tolist(),
                'ma_10': df['ma_10'].tolist(),
                'ma_20': df['ma_20'].tolist(),
                'upper_band': df['upper_band'].tolist(),
                'lower_band': df['lower_band'].tolist(),
                'rsi': df['rsi'].tolist()
            },
            'forecast': {
                'dates': [(last_date + timedelta(days=i+1)).strftime('%Y-%m-%d') for i in range(5)],
                'predicted_prices': [f['Prix_Prevu'] for f in forecast],
                'upper_confidence': [f['IC_95_Haut'] for f in forecast],
                'lower_confidence': [f['IC_95_Bas'] for f in forecast],
                'directions': [f['Direction'] for f in forecast],
                'signals': [f['Signal'] for f in forecast]
            },
            'metadata': {
                'ticker': ticker,
                'current_price': last_price,
                'last_date': last_date.strftime('%Y-%m-%d'),
                'forecast_change': round((forecast[0]['Prix_Prevu'] - last_price) / last_price * 100, 2),
                'recommendation': forecast[0]['Signal'],
                'confidence': forecast[0]['Confiance']
            }
        }

        return chart_data

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Chart generation error: {str(e)}")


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


def _calculate_rsi(prices: pd.Series, period: int = 14) -> List[float]:
    """Calculate RSI indicator."""
    delta = prices.diff()
    gain = delta.where(delta > 0, 0.0)
    loss = (-delta).where(delta < 0, 0.0)

    avg_gain = gain.rolling(period, min_periods=1).mean()
    avg_loss = loss.rolling(period, min_periods=1).mean()

    rs = avg_gain / (avg_loss + 1e-10)
    rsi = 100 - (100 / (1 + rs))

    return rsi.fillna(50).tolist()
