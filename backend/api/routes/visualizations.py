"""
Visualization endpoints for predictions, forecasts, and analytics.
Provides data optimized for charts and dashboards.
"""

from fastapi import APIRouter, HTTPException
from typing import List, Optional, Dict, Any
from pathlib import Path
import pandas as pd
import numpy as np
from datetime import datetime, timedelta

from services import forecast_service
from data import bvmt_db

router = APIRouter()


@router.get("/forecast/chart/{ticker}")
async def get_forecast_chart_data(ticker: str, days: int = 30):
    """
    Get historical and forecast data optimized for charting.

    Args:
        ticker: Ticker symbol (e.g., "AMEN BANK")
        days: Number of historical days to include (default: 30)

    Returns:
        Chart-ready data with historical prices and forecast
    """
    ticker = ticker.strip()

    try:
        # Get historical data
        raw_df = bvmt_db.get_raw_dataframe_for_ticker(ticker, limit=days + 100)

        if raw_df.empty:
            raise HTTPException(
                status_code=404,
                detail=f"No historical data found for ticker: {ticker}"
            )

        # Get forecast
        forecast = forecast_service.predict_stock(ticker, raw_df, horizon_days=5)

        # Prepare historical data
        historical = raw_df.tail(days).copy()
        historical['date'] = pd.to_datetime(historical['SEANCE'], format='%d/%m/%Y', errors='coerce')
        historical = historical.sort_values('date')

        # Calculate technical indicators for visualization
        close_prices = historical['CLOTURE'].astype(float)
        historical['ma_5'] = close_prices.rolling(5).mean()
        historical['ma_20'] = close_prices.rolling(20).mean()
        historical['volume'] = historical['QUANTITE_NEGOCIEE'].astype(float)

        # Build response
        return {
            'ticker': ticker,
            'historical': {
                'dates': historical['date'].dt.strftime('%Y-%m-%d').tolist(),
                'prices': historical['CLOTURE'].astype(float).tolist(),
                'volumes': historical['volume'].tolist(),
                'ma_5': historical['ma_5'].fillna(method='bfill').tolist(),
                'ma_20': historical['ma_20'].fillna(method='bfill').tolist(),
                'highs': historical['PLUS_HAUT'].astype(float).tolist(),
                'lows': historical['PLUS_BAS'].astype(float).tolist()
            },
            'forecast': forecast,
            'current_price': float(historical['CLOTURE'].iloc[-1]),
            'last_update': historical['date'].iloc[-1].strftime('%Y-%m-%d')
        }

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error generating chart data: {str(e)}")


@router.get("/forecast/comparison")
async def get_forecast_comparison(tickers: Optional[str] = None):
    """
    Compare forecasts across multiple tickers.

    Args:
        tickers: Comma-separated list of tickers (e.g., "AMEN BANK,BIAT,UIB")
                 If not provided, uses all available tickers

    Returns:
        Comparison data for all requested tickers
    """
    try:
        # Get universe
        universe = forecast_service.get_universe()

        # Filter tickers if provided
        if tickers:
            requested_tickers = [t.strip() for t in tickers.split(',')]
            available = [t['ticker'] for t in universe if t['ticker'] in requested_tickers]
        else:
            available = [t['ticker'] for t in universe]

        if not available:
            raise HTTPException(status_code=404, detail="No valid tickers found")

        # Get forecasts for all tickers
        comparisons = []
        for ticker in available:
            try:
                raw_df = bvmt_db.get_raw_dataframe_for_ticker(ticker, limit=100)
                if not raw_df.empty:
                    forecast = forecast_service.predict_stock(ticker, raw_df, horizon_days=1)
                    if forecast:
                        j1 = forecast[0]  # J+1 only for comparison
                        comparisons.append({
                            'ticker': ticker,
                            'current_price': float(raw_df['CLOTURE'].astype(float).iloc[-1]),
                            'predicted_price': j1['Prix_Prevu'],
                            'direction': j1['Direction'],
                            'confidence': j1['Confiance'],
                            'signal': j1['Signal'],
                            'change_percent': round(
                                (j1['Prix_Prevu'] - float(raw_df['CLOTURE'].astype(float).iloc[-1])) /
                                float(raw_df['CLOTURE'].astype(float).iloc[-1]) * 100,
                                2
                            )
                        })
            except Exception as e:
                print(f"Error processing {ticker}: {e}")
                continue

        return {
            'total_tickers': len(comparisons),
            'comparison': sorted(comparisons, key=lambda x: abs(x['change_percent']), reverse=True)
        }

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error generating comparison: {str(e)}")


@router.get("/performance/dashboard")
async def get_performance_dashboard():
    """
    Get comprehensive performance dashboard data.

    Returns:
        Dashboard-ready metrics and statistics
    """
    try:
        universe = forecast_service.get_universe()

        # Overall statistics
        total_tickers = len(universe)
        models_loaded = sum(1 for t in universe if t.get('has_models', False))

        # Get market overview from database
        conn = bvmt_db.get_connection()

        # Most active stocks
        active_query = """
            SELECT VALEUR, SUM(QUANTITE_NEGOCIEE) as total_volume,
                   COUNT(*) as trading_days,
                   AVG(CLOTURE) as avg_price
            FROM market_data
            WHERE SEANCE >= date('now', '-30 days')
            GROUP BY VALEUR
            ORDER BY total_volume DESC
            LIMIT 10
        """
        most_active = pd.read_sql_query(active_query, conn)

        # Recent market activity
        recent_query = """
            SELECT SEANCE, COUNT(DISTINCT VALEUR) as tickers_traded,
                   SUM(QUANTITE_NEGOCIEE) as total_volume,
                   SUM(CAPITAUX) as total_capitaux
            FROM market_data
            WHERE SEANCE >= date('now', '-30 days')
            GROUP BY SEANCE
            ORDER BY SEANCE DESC
            LIMIT 30
        """
        recent_activity = pd.read_sql_query(recent_query, conn)
        conn.close()

        return {
            'summary': {
                'total_tickers': total_tickers,
                'models_loaded': models_loaded,
                'coverage_percent': round(models_loaded / total_tickers * 100, 1) if total_tickers > 0 else 0
            },
            'most_active': most_active.to_dict('records'),
            'recent_activity': {
                'dates': recent_activity['SEANCE'].tolist(),
                'tickers_traded': recent_activity['tickers_traded'].tolist(),
                'volumes': recent_activity['total_volume'].tolist()
            },
            'universe': universe
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error generating dashboard: {str(e)}")


@router.get("/market/heatmap")
async def get_market_heatmap():
    """
    Get market heatmap data showing price changes across all tickers.

    Returns:
        Heatmap data for visualization
    """
    try:
        conn = bvmt_db.get_connection()

        # Get latest price and calculate change for each ticker
        query = """
            WITH latest AS (
                SELECT VALEUR, CLOTURE as current_price, SEANCE as current_date,
                       ROW_NUMBER() OVER (PARTITION BY VALEUR ORDER BY SEANCE DESC) as rn
                FROM market_data
            ),
            previous AS (
                SELECT VALEUR, CLOTURE as prev_price,
                       ROW_NUMBER() OVER (PARTITION BY VALEUR ORDER BY SEANCE DESC) as rn
                FROM market_data
            )
            SELECT l.VALEUR as ticker,
                   l.current_price,
                   p.prev_price,
                   ((l.current_price - p.prev_price) / p.prev_price * 100) as change_percent,
                   l.current_date
            FROM latest l
            LEFT JOIN previous p ON l.VALEUR = p.VALEUR AND p.rn = 2
            WHERE l.rn = 1
            ORDER BY ABS((l.current_price - p.prev_price) / p.prev_price * 100) DESC
        """

        heatmap_data = pd.read_sql_query(query, conn)
        conn.close()

        # Classify by change
        def classify_change(pct):
            if pd.isna(pct):
                return 'neutral'
            elif pct > 2:
                return 'strong_up'
            elif pct > 0:
                return 'up'
            elif pct < -2:
                return 'strong_down'
            elif pct < 0:
                return 'down'
            else:
                return 'neutral'

        heatmap_data['category'] = heatmap_data['change_percent'].apply(classify_change)

        return {
            'data': heatmap_data.to_dict('records'),
            'summary': {
                'gainers': int((heatmap_data['change_percent'] > 0).sum()),
                'losers': int((heatmap_data['change_percent'] < 0).sum()),
                'unchanged': int((heatmap_data['change_percent'] == 0).sum()),
                'avg_change': float(heatmap_data['change_percent'].mean())
            }
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error generating heatmap: {str(e)}")


@router.get("/ticker/{ticker}/analytics")
async def get_ticker_analytics(ticker: str, days: int = 90):
    """
    Get comprehensive analytics for a specific ticker.

    Args:
        ticker: Ticker symbol
        days: Number of days of history to analyze

    Returns:
        Detailed analytics and statistics
    """
    ticker = ticker.strip()

    try:
        raw_df = bvmt_db.get_raw_dataframe_for_ticker(ticker, limit=days + 50)

        if raw_df.empty:
            raise HTTPException(status_code=404, detail=f"No data found for ticker: {ticker}")

        # Calculate analytics
        df = raw_df.copy()
        df['date'] = pd.to_datetime(df['SEANCE'], format='%d/%m/%Y', errors='coerce')
        df = df.sort_values('date')
        df['price'] = df['CLOTURE'].astype(float)
        df['volume'] = df['QUANTITE_NEGOCIEE'].astype(float)
        df['high'] = df['PLUS_HAUT'].astype(float)
        df['low'] = df['PLUS_BAS'].astype(float)

        # Price statistics
        current_price = float(df['price'].iloc[-1])
        price_change_1d = float(df['price'].iloc[-1] - df['price'].iloc[-2]) if len(df) > 1 else 0
        price_change_pct_1d = (price_change_1d / df['price'].iloc[-2] * 100) if len(df) > 1 else 0

        # Volume statistics
        avg_volume = float(df['volume'].mean())
        current_volume = float(df['volume'].iloc[-1])

        # Volatility
        returns = df['price'].pct_change().dropna()
        volatility = float(returns.std() * np.sqrt(252) * 100)  # Annualized volatility

        # Support/Resistance levels (simple approximation)
        recent = df.tail(30)
        support = float(recent['low'].min())
        resistance = float(recent['high'].max())

        return {
            'ticker': ticker,
            'price_metrics': {
                'current': current_price,
                'change_1d': round(price_change_1d, 3),
                'change_1d_pct': round(price_change_pct_1d, 2),
                'high_52w': float(df['high'].max()),
                'low_52w': float(df['low'].min()),
                'avg_price': float(df['price'].mean())
            },
            'volume_metrics': {
                'current': current_volume,
                'average': avg_volume,
                'ratio': round(current_volume / avg_volume, 2) if avg_volume > 0 else 0,
                'total': float(df['volume'].sum())
            },
            'risk_metrics': {
                'volatility_annual': round(volatility, 2),
                'support_level': support,
                'resistance_level': resistance
            },
            'trading_days': int(len(df)),
            'date_range': {
                'start': df['date'].iloc[0].strftime('%Y-%m-%d'),
                'end': df['date'].iloc[-1].strftime('%Y-%m-%d')
            }
        }

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error generating analytics: {str(e)}")


@router.get("/signals/summary")
async def get_signals_summary():
    """
    Get trading signals summary across all tickers.

    Returns:
        Summary of buy/hold signals
    """
    try:
        universe = forecast_service.get_universe()
        available_tickers = [t['ticker'] for t in universe if t.get('has_models', False)]

        signals = {
            'buy': [],
            'hold': [],
            'total': 0
        }

        for ticker in available_tickers:
            try:
                raw_df = bvmt_db.get_raw_dataframe_for_ticker(ticker, limit=100)
                if not raw_df.empty:
                    forecast = forecast_service.predict_stock(ticker, raw_df, horizon_days=1)
                    if forecast:
                        j1 = forecast[0]
                        signal_data = {
                            'ticker': ticker,
                            'signal': j1['Signal'],
                            'direction': j1['Direction'],
                            'confidence': j1['Confiance'],
                            'predicted_price': j1['Prix_Prevu']
                        }

                        if j1['Signal'] == 'ACHAT':
                            signals['buy'].append(signal_data)
                        else:
                            signals['hold'].append(signal_data)

                        signals['total'] += 1
            except Exception as e:
                print(f"Error processing {ticker}: {e}")
                continue

        return {
            'summary': {
                'total_analyzed': signals['total'],
                'buy_signals': len(signals['buy']),
                'hold_signals': len(signals['hold']),
                'buy_percentage': round(len(signals['buy']) / signals['total'] * 100, 1) if signals['total'] > 0 else 0
            },
            'buy_opportunities': sorted(signals['buy'], key=lambda x: float(x['confidence'].rstrip('%')), reverse=True),
            'hold_positions': signals['hold']
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error generating signals summary: {str(e)}")
