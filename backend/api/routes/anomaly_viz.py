"""
Enhanced Anomaly Detection Visualization API.
Provides chart-ready anomaly data with rich visualizations.
"""

from fastapi import APIRouter, HTTPException
from typing import List, Optional, Dict, Any
from pathlib import Path
import pandas as pd
import numpy as np
from datetime import datetime, timedelta

router = APIRouter()

# Load models
MODEL_PATH = Path(__file__).parent.parent.parent / "models"

try:
    import joblib
    model_info = joblib.load(MODEL_PATH / "random_forest_model.pkl")
    scaler_info = joblib.load(MODEL_PATH / "scaler.pkl")

    rf_model = model_info['model']
    scaler = scaler_info['scaler']
    feature_cols = model_info['feature_names']

    print(f"✓ Anomaly detection model loaded - F1 Score: {model_info['f1_score']:.4f}")
except Exception as e:
    print(f"⚠ Warning: Could not load anomaly detection model: {e}")
    rf_model = None
    scaler = None
    feature_cols = None


def load_market_data_from_db(ticker: Optional[str] = None, limit: int = 1000) -> pd.DataFrame:
    """Load market data from SQLite database."""
    from data import bvmt_db

    if ticker:
        return bvmt_db.get_raw_dataframe_for_ticker(ticker, limit=limit)
    else:
        conn = bvmt_db.get_connection()
        query = """
            SELECT SEANCE, VALEUR, CODE, OUVERTURE, CLOTURE, PLUS_BAS, PLUS_HAUT,
                   QUANTITE_NEGOCIEE, NB_TRANSACTION, CAPITAUX, GROUPE
            FROM market_data
            ORDER BY SEANCE DESC
            LIMIT ?
        """
        df = pd.read_sql_query(query, conn, params=(limit,))
        conn.close()
        return df


def engineer_features(df: pd.DataFrame) -> pd.DataFrame:
    """Transform raw data into ML features."""
    df = df.copy()
    df['TICKER'] = df['VALEUR'].str.strip()

    # Basic features
    df['PRICE_CHANGE_PCT'] = ((df['CLOTURE'] - df['OUVERTURE']) / df['OUVERTURE'] * 100).fillna(0)
    df['INTRADAY_RANGE'] = df['PLUS_HAUT'] - df['PLUS_BAS']
    df['VOLATILITY_PCT'] = (df['INTRADAY_RANGE'] / df['CLOTURE'] * 100).fillna(0)

    # Rolling statistics
    df['VOLUME_MA_20'] = df.groupby('TICKER')['QUANTITE_NEGOCIEE'].transform(
        lambda x: x.rolling(20, min_periods=5).mean()
    )
    df['VOLUME_STD_20'] = df.groupby('TICKER')['QUANTITE_NEGOCIEE'].transform(
        lambda x: x.rolling(20, min_periods=5).std()
    )
    df['VOLUME_Z_SCORE'] = (df['QUANTITE_NEGOCIEE'] - df['VOLUME_MA_20']) / (df['VOLUME_STD_20'] + 1e-6)

    df['PRICE_MA_20'] = df.groupby('TICKER')['CLOTURE'].transform(
        lambda x: x.rolling(20, min_periods=5).mean()
    )
    df['PRICE_STD_20'] = df.groupby('TICKER')['CLOTURE'].transform(
        lambda x: x.rolling(20, min_periods=5).std()
    )
    df['PRICE_Z_SCORE'] = (df['CLOTURE'] - df['PRICE_MA_20']) / (df['PRICE_STD_20'] + 1e-6)

    df['VOLATILITY_MA_20'] = df.groupby('TICKER')['VOLATILITY_PCT'].transform(
        lambda x: x.rolling(20, min_periods=5).mean()
    )

    # Transaction features
    df['AVG_TRADE_SIZE'] = df['QUANTITE_NEGOCIEE'] / (df['NB_TRANSACTION'] + 1)
    df['CAPITAUX_PER_TRANSACTION'] = df['CAPITAUX'] / (df['NB_TRANSACTION'] + 1)

    # Momentum features
    df['PRICE_MOMENTUM_5'] = df.groupby('TICKER')['CLOTURE'].transform(
        lambda x: x.pct_change(5) * 100
    )
    df['VOLUME_MOMENTUM_5'] = df.groupby('TICKER')['QUANTITE_NEGOCIEE'].transform(
        lambda x: x.pct_change(5) * 100
    )

    return df


def predict_anomalies(df: pd.DataFrame, rf_model, scaler, feature_cols) -> pd.DataFrame:
    """Detect anomalies using Random Forest model."""
    df = engineer_features(df)
    X = df[feature_cols].fillna(0).replace([np.inf, -np.inf], 0)
    X_scaled = scaler.transform(X)
    df['IS_ANOMALY'] = rf_model.predict(X_scaled)
    df['ANOMALY_PROBABILITY'] = rf_model.predict_proba(X_scaled)[:, 1]
    return df


@router.get("/chart/{ticker}")
async def get_anomaly_chart(ticker: str, days: int = 90):
    """
    Get anomaly detection chart data for a specific ticker.

    Returns:
        - Price timeline with anomaly markers
        - Volume timeline with anomaly markers
        - Anomaly probability over time
        - Chart-ready format
    """
    if rf_model is None or scaler is None:
        raise HTTPException(status_code=503, detail="Model not loaded")

    ticker = ticker.strip()

    try:
        # Load data
        df = load_market_data_from_db(ticker=ticker, limit=days + 50)

        if df.empty:
            raise HTTPException(status_code=404, detail=f"No data found for {ticker}")

        # Detect anomalies
        result = predict_anomalies(df, rf_model, scaler, feature_cols)

        # Parse dates
        result['date'] = pd.to_datetime(result['SEANCE'], format='%d/%m/%Y', errors='coerce')
        result = result.dropna(subset=['date']).sort_values('date')

        # Take recent data
        recent = result.tail(days).copy()

        # Separate anomalies
        anomalies = recent[recent['IS_ANOMALY'] == 1].copy()
        normal = recent[recent['IS_ANOMALY'] == 0].copy()

        # Build chart data
        chart_data = {
            'ticker': ticker,
            'date_range': {
                'start': recent['date'].min().strftime('%Y-%m-%d'),
                'end': recent['date'].max().strftime('%Y-%m-%d')
            },

            # Price timeline
            'price_timeline': {
                'dates': recent['date'].dt.strftime('%Y-%m-%d').tolist(),
                'prices': recent['CLOTURE'].astype(float).tolist(),
                'price_ma': recent['PRICE_MA_20'].fillna(recent['CLOTURE']).tolist(),
                'upper_bound': (recent['PRICE_MA_20'] + 2 * recent['PRICE_STD_20']).fillna(recent['CLOTURE'] * 1.02).tolist(),
                'lower_bound': (recent['PRICE_MA_20'] - 2 * recent['PRICE_STD_20']).fillna(recent['CLOTURE'] * 0.98).tolist(),

                # Anomaly markers
                'anomaly_dates': anomalies['date'].dt.strftime('%Y-%m-%d').tolist(),
                'anomaly_prices': anomalies['CLOTURE'].astype(float).tolist(),
                'anomaly_probabilities': anomalies['ANOMALY_PROBABILITY'].tolist()
            },

            # Volume timeline
            'volume_timeline': {
                'dates': recent['date'].dt.strftime('%Y-%m-%d').tolist(),
                'volumes': recent['QUANTITE_NEGOCIEE'].astype(float).tolist(),
                'volume_ma': recent['VOLUME_MA_20'].fillna(recent['QUANTITE_NEGOCIEE']).tolist(),

                # Anomaly markers
                'anomaly_dates': anomalies['date'].dt.strftime('%Y-%m-%d').tolist(),
                'anomaly_volumes': anomalies['QUANTITE_NEGOCIEE'].astype(float).tolist()
            },

            # Anomaly probability timeline
            'probability_timeline': {
                'dates': recent['date'].dt.strftime('%Y-%m-%d').tolist(),
                'probabilities': recent['ANOMALY_PROBABILITY'].tolist(),
                'threshold': 0.5
            },

            # Z-score charts
            'z_scores': {
                'dates': recent['date'].dt.strftime('%Y-%m-%d').tolist(),
                'price_z': recent['PRICE_Z_SCORE'].fillna(0).tolist(),
                'volume_z': recent['VOLUME_Z_SCORE'].fillna(0).tolist()
            },

            # Statistics
            'stats': {
                'total_days': len(recent),
                'anomaly_count': len(anomalies),
                'anomaly_rate': round(len(anomalies) / len(recent) * 100, 2),
                'avg_anomaly_probability': round(float(anomalies['ANOMALY_PROBABILITY'].mean()), 4) if len(anomalies) > 0 else 0,
                'max_price_zscore': round(float(recent['PRICE_Z_SCORE'].abs().max()), 2),
                'max_volume_zscore': round(float(recent['VOLUME_Z_SCORE'].abs().max()), 2)
            },

            # Anomaly details
            'anomalies': anomalies[[
                'SEANCE', 'CLOTURE', 'QUANTITE_NEGOCIEE',
                'PRICE_CHANGE_PCT', 'VOLUME_Z_SCORE', 'PRICE_Z_SCORE',
                'ANOMALY_PROBABILITY'
            ]].to_dict('records')
        }

        return chart_data

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Chart generation error: {str(e)}")


@router.get("/heatmap")
async def get_anomaly_heatmap(limit: int = 1000):
    """
    Get market-wide anomaly heatmap.

    Returns:
        - Anomaly rates by ticker
        - Recent anomalies visualization
        - Severity distribution
    """
    if rf_model is None or scaler is None:
        raise HTTPException(status_code=503, detail="Model not loaded")

    try:
        # Load recent data for all tickers
        df = load_market_data_from_db(limit=limit)

        if df.empty:
            raise HTTPException(status_code=404, detail="No data found")

        # Detect anomalies
        result = predict_anomalies(df, rf_model, scaler, feature_cols)
        anomalies = result[result['IS_ANOMALY'] == 1]

        # Group by ticker
        ticker_stats = result.groupby('VALEUR').agg({
            'IS_ANOMALY': ['sum', 'count'],
            'ANOMALY_PROBABILITY': 'mean',
            'CLOTURE': 'last',
            'PRICE_Z_SCORE': lambda x: x.abs().max(),
            'VOLUME_Z_SCORE': lambda x: x.abs().max()
        }).reset_index()

        ticker_stats.columns = ['ticker', 'anomaly_count', 'total_count',
                                'avg_probability', 'last_price',
                                'max_price_zscore', 'max_volume_zscore']

        ticker_stats['anomaly_rate'] = (ticker_stats['anomaly_count'] / ticker_stats['total_count'] * 100).round(2)

        # Classify severity
        def classify_severity(rate):
            if rate >= 10:
                return 'critical'
            elif rate >= 5:
                return 'high'
            elif rate >= 2:
                return 'medium'
            else:
                return 'low'

        ticker_stats['severity'] = ticker_stats['anomaly_rate'].apply(classify_severity)

        # Sort by anomaly rate
        ticker_stats = ticker_stats.sort_values('anomaly_rate', ascending=False)

        return {
            'total_tickers': len(ticker_stats),
            'total_anomalies': int(anomalies.shape[0]),
            'avg_anomaly_rate': round(float(ticker_stats['anomaly_rate'].mean()), 2),

            # Heatmap data
            'heatmap': ticker_stats[[
                'ticker', 'anomaly_rate', 'anomaly_count',
                'total_count', 'severity', 'avg_probability',
                'max_price_zscore', 'max_volume_zscore'
            ]].head(50).to_dict('records'),

            # Severity distribution
            'severity_distribution': {
                'critical': int((ticker_stats['severity'] == 'critical').sum()),
                'high': int((ticker_stats['severity'] == 'high').sum()),
                'medium': int((ticker_stats['severity'] == 'medium').sum()),
                'low': int((ticker_stats['severity'] == 'low').sum())
            },

            # Recent anomalies
            'recent_anomalies': anomalies.sort_values('SEANCE', ascending=False)[[
                'SEANCE', 'VALEUR', 'CLOTURE', 'QUANTITE_NEGOCIEE',
                'ANOMALY_PROBABILITY', 'PRICE_Z_SCORE', 'VOLUME_Z_SCORE'
            ]].head(20).to_dict('records')
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Heatmap generation error: {str(e)}")


@router.get("/timeline")
async def get_anomaly_timeline(days: int = 30):
    """
    Get timeline of anomaly detection across the market.

    Returns:
        - Daily anomaly counts
        - Anomaly rate trends
        - Most affected tickers per day
    """
    if rf_model is None or scaler is None:
        raise HTTPException(status_code=503, detail="Model not loaded")

    try:
        # Load recent data
        df = load_market_data_from_db(limit=days * 50)

        if df.empty:
            raise HTTPException(status_code=404, detail="No data found")

        # Detect anomalies
        result = predict_anomalies(df, rf_model, scaler, feature_cols)

        # Parse dates
        result['date'] = pd.to_datetime(result['SEANCE'], format='%d/%m/%Y', errors='coerce')
        result = result.dropna(subset=['date'])

        # Filter recent days
        cutoff_date = result['date'].max() - timedelta(days=days)
        recent = result[result['date'] >= cutoff_date].copy()

        # Group by date
        daily_stats = recent.groupby('date').agg({
            'IS_ANOMALY': ['sum', 'count'],
            'ANOMALY_PROBABILITY': 'mean',
            'VALEUR': lambda x: x[recent.loc[x.index, 'IS_ANOMALY'] == 1].unique().tolist()
        }).reset_index()

        daily_stats.columns = ['date', 'anomaly_count', 'total_count', 'avg_probability', 'affected_tickers']
        daily_stats['anomaly_rate'] = (daily_stats['anomaly_count'] / daily_stats['total_count'] * 100).round(2)
        daily_stats = daily_stats.sort_values('date')

        return {
            'date_range': {
                'start': daily_stats['date'].min().strftime('%Y-%m-%d'),
                'end': daily_stats['date'].max().strftime('%Y-%m-%d')
            },

            # Timeline data
            'timeline': {
                'dates': daily_stats['date'].dt.strftime('%Y-%m-%d').tolist(),
                'anomaly_counts': daily_stats['anomaly_count'].tolist(),
                'total_counts': daily_stats['total_count'].tolist(),
                'anomaly_rates': daily_stats['anomaly_rate'].tolist(),
                'avg_probabilities': daily_stats['avg_probability'].tolist()
            },

            # Statistics
            'stats': {
                'total_days': len(daily_stats),
                'total_anomalies': int(daily_stats['anomaly_count'].sum()),
                'avg_daily_anomalies': round(float(daily_stats['anomaly_count'].mean()), 2),
                'max_daily_anomalies': int(daily_stats['anomaly_count'].max()),
                'avg_anomaly_rate': round(float(daily_stats['anomaly_rate'].mean()), 2)
            },

            # Daily details (top 10 days with most anomalies)
            'top_days': daily_stats.nlargest(10, 'anomaly_count')[[
                'date', 'anomaly_count', 'total_count', 'anomaly_rate', 'affected_tickers'
            ]].to_dict('records')
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Timeline generation error: {str(e)}")
