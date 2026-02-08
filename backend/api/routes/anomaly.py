from fastapi import APIRouter, HTTPException, UploadFile, File
from fastapi.responses import JSONResponse
from typing import List, Optional, Dict, Any
from pathlib import Path
import pandas as pd
import numpy as np
import joblib
from io import StringIO
from datetime import datetime, timedelta

router = APIRouter()

# Load models on module import
MODEL_PATH = Path(__file__).parent.parent.parent / "models"
DATA_PATH = Path(__file__).parent.parent.parent.parent / "data"

try:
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
    """
    Load market data from SQLite database.
    If ticker is provided, load only that ticker's data.
    Otherwise, load data for all tickers.
    """
    from data import bvmt_db

    if ticker:
        return bvmt_db.get_raw_dataframe_for_ticker(ticker, limit=limit)
    else:
        # Load data for all tickers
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
    """
    Transform raw data into ML features
    MUST be applied before prediction
    """
    df = df.copy()
    df['TICKER'] = df['VALEUR'].str.strip()

    # Basic features
    df['PRICE_CHANGE_PCT'] = ((df['CLOTURE'] - df['OUVERTURE']) / df['OUVERTURE'] * 100).fillna(0)
    df['INTRADAY_RANGE'] = df['PLUS_HAUT'] - df['PLUS_BAS']
    df['VOLATILITY_PCT'] = (df['INTRADAY_RANGE'] / df['CLOTURE'] * 100).fillna(0)

    # Rolling statistics (20-day window)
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
    """
    Detect anomalies using Random Forest model

    Returns: DataFrame with 'IS_ANOMALY' column (0 or 1)
    """
    # Engineer features
    df = engineer_features(df)

    # Extract ML features
    X = df[feature_cols].fillna(0).replace([np.inf, -np.inf], 0)

    # Scale and predict
    X_scaled = scaler.transform(X)
    df['IS_ANOMALY'] = rf_model.predict(X_scaled)
    df['ANOMALY_PROBABILITY'] = rf_model.predict_proba(X_scaled)[:, 1]

    return df


@router.get("/health")
async def health_check():
    """Check if anomaly detection model is loaded and healthy"""
    if rf_model is None or scaler is None:
        raise HTTPException(status_code=503, detail="Model not loaded")

    return {
        "status": "healthy",
        "model_precision": float(model_info.get('precision', 0)),
        "model_recall": float(model_info.get('recall', 0)),
        "model_f1": float(model_info.get('f1_score', 0)),
        "features_count": len(feature_cols) if feature_cols else 0
    }


@router.get("/detect/recent")
async def detect_recent_anomalies(
    ticker: Optional[str] = None,
    days: int = 30,
    limit: int = 1000
):
    """
    Detect anomalies in recent market data from the database.

    Args:
        ticker: Optional ticker symbol to filter (e.g., "AMEN BANK")
        days: Number of recent days to analyze (default: 30)
        limit: Maximum number of records to analyze (default: 1000)

    Returns:
        JSON with anomaly predictions and visualizations
    """
    if rf_model is None or scaler is None:
        raise HTTPException(status_code=503, detail="Model not loaded")

    try:
        # Load data from database
        df = load_market_data_from_db(ticker=ticker, limit=limit)

        if df.empty:
            raise HTTPException(status_code=404, detail="No data found")

        # Predict anomalies
        result = predict_anomalies(df, rf_model, scaler, feature_cols)

        # Filter anomalies
        anomalies = result[result['IS_ANOMALY'] == 1].copy()

        # Sort by date descending (most recent first)
        anomalies = anomalies.sort_values('SEANCE', ascending=False)

        # Prepare response with visualizations
        return {
            'total_records': int(len(result)),
            'anomalies_detected': int(len(anomalies)),
            'anomaly_rate': f"{len(anomalies)/len(result)*100:.2f}%",
            'date_range': {
                'start': str(result['SEANCE'].min()) if not result.empty else None,
                'end': str(result['SEANCE'].max()) if not result.empty else None
            },
            'anomalies': anomalies[[
                'SEANCE', 'VALEUR', 'CLOTURE', 'QUANTITE_NEGOCIEE',
                'PRICE_CHANGE_PCT', 'VOLUME_Z_SCORE', 'PRICE_Z_SCORE',
                'ANOMALY_PROBABILITY'
            ]].head(100).to_dict('records'),
            'summary_by_ticker': _get_anomaly_summary_by_ticker(anomalies),
            'time_series': _get_anomaly_time_series(result)
        }

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error processing data: {str(e)}")


@router.get("/detect/ticker/{ticker}")
async def detect_ticker_anomalies(
    ticker: str,
    limit: int = 500
):
    """
    Detect anomalies for a specific ticker with detailed analytics.

    Args:
        ticker: Ticker symbol (e.g., "AMEN BANK", "BIAT")
        limit: Number of recent records to analyze

    Returns:
        Detailed anomaly analysis with visualizations
    """
    if rf_model is None or scaler is None:
        raise HTTPException(status_code=503, detail="Model not loaded")

    try:
        # Load ticker data
        df = load_market_data_from_db(ticker=ticker, limit=limit)

        if df.empty:
            raise HTTPException(
                status_code=404,
                detail=f"No data found for ticker: {ticker}"
            )

        # Predict anomalies
        result = predict_anomalies(df, rf_model, scaler, feature_cols)

        # Filter anomalies
        anomalies = result[result['IS_ANOMALY'] == 1].copy()

        return {
            'ticker': ticker,
            'total_records': int(len(result)),
            'anomalies_detected': int(len(anomalies)),
            'anomaly_rate': f"{len(anomalies)/len(result)*100:.2f}%",
            'date_range': {
                'start': str(result['SEANCE'].min()),
                'end': str(result['SEANCE'].max())
            },
            'price_stats': {
                'current': float(result['CLOTURE'].iloc[0]) if not result.empty else None,
                'avg': float(result['CLOTURE'].mean()),
                'min': float(result['CLOTURE'].min()),
                'max': float(result['CLOTURE'].max())
            },
            'anomalies': anomalies[[
                'SEANCE', 'CLOTURE', 'QUANTITE_NEGOCIEE',
                'PRICE_CHANGE_PCT', 'VOLUME_Z_SCORE', 'PRICE_Z_SCORE',
                'VOLATILITY_PCT', 'ANOMALY_PROBABILITY'
            ]].to_dict('records'),
            'anomaly_distribution': _get_anomaly_distribution(anomalies),
            'feature_analysis': _get_feature_analysis(anomalies, feature_cols)
        }

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error processing data: {str(e)}")


@router.get("/stats/overview")
async def get_anomaly_overview():
    """
    Get overall anomaly detection statistics across all tickers.

    Returns:
        Overview statistics and visualizations
    """
    if rf_model is None or scaler is None:
        raise HTTPException(status_code=503, detail="Model not loaded")

    try:
        # Load recent data for all tickers
        df = load_market_data_from_db(limit=5000)

        if df.empty:
            raise HTTPException(status_code=404, detail="No data found")

        # Predict anomalies
        result = predict_anomalies(df, rf_model, scaler, feature_cols)
        anomalies = result[result['IS_ANOMALY'] == 1]

        return {
            'total_records_analyzed': int(len(result)),
            'total_anomalies': int(len(anomalies)),
            'overall_anomaly_rate': f"{len(anomalies)/len(result)*100:.2f}%",
            'unique_tickers': int(result['VALEUR'].nunique()),
            'date_range': {
                'start': str(result['SEANCE'].min()),
                'end': str(result['SEANCE'].max())
            },
            'by_ticker': _get_anomaly_summary_by_ticker(anomalies),
            'recent_anomalies': anomalies.sort_values('SEANCE', ascending=False)[[
                'SEANCE', 'VALEUR', 'CLOTURE', 'QUANTITE_NEGOCIEE',
                'ANOMALY_PROBABILITY'
            ]].head(50).to_dict('records'),
            'severity_distribution': _get_severity_distribution(anomalies)
        }

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error processing data: {str(e)}")


@router.post("/detect")
async def detect_anomalies_upload(file: UploadFile = File(...)):
    """
    Detect anomalies in uploaded trading data CSV file.

    Input: CSV file with columns:
    SEANCE, GROUPE, CODE, VALEUR, OUVERTURE, CLOTURE,
    PLUS_BAS, PLUS_HAUT, QUANTITE_NEGOCIEE, NB_TRANSACTION, CAPITAUX

    Output: JSON with anomaly predictions
    """
    if rf_model is None or scaler is None:
        raise HTTPException(status_code=503, detail="Model not loaded")

    try:
        # Read CSV file
        contents = await file.read()
        csv_str = contents.decode('utf-8')
        df = pd.read_csv(StringIO(csv_str), sep=';')

        # Clean column names
        df.columns = df.columns.str.strip()

        # Validate required columns
        required_cols = [
            'SEANCE', 'GROUPE', 'CODE', 'VALEUR', 'OUVERTURE', 'CLOTURE',
            'PLUS_BAS', 'PLUS_HAUT', 'QUANTITE_NEGOCIEE', 'NB_TRANSACTION', 'CAPITAUX'
        ]
        missing_cols = [col for col in required_cols if col not in df.columns]
        if missing_cols:
            raise HTTPException(
                status_code=400,
                detail=f"Missing required columns: {', '.join(missing_cols)}"
            )

        # Predict
        result = predict_anomalies(df, rf_model, scaler, feature_cols)

        # Filter anomalies
        anomalies = result[result['IS_ANOMALY'] == 1]

        # Prepare response
        return {
            'total_records': int(len(result)),
            'anomalies_detected': int(len(anomalies)),
            'anomaly_rate': f"{len(anomalies)/len(result)*100:.2f}%",
            'anomalies': anomalies[[
                'SEANCE', 'VALEUR', 'CLOTURE', 'QUANTITE_NEGOCIEE',
                'ANOMALY_PROBABILITY'
            ]].to_dict('records')
        }

    except pd.errors.ParserError:
        raise HTTPException(status_code=400, detail="Invalid CSV format")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error processing data: {str(e)}")


# Helper functions for visualizations

def _get_anomaly_summary_by_ticker(anomalies: pd.DataFrame) -> List[Dict[str, Any]]:
    """Summarize anomalies by ticker."""
    if anomalies.empty:
        return []

    summary = anomalies.groupby('VALEUR').agg({
        'SEANCE': 'count',
        'ANOMALY_PROBABILITY': 'mean',
        'CLOTURE': 'mean'
    }).reset_index()

    summary.columns = ['ticker', 'anomaly_count', 'avg_probability', 'avg_price']
    summary = summary.sort_values('anomaly_count', ascending=False)

    return summary.to_dict('records')


def _get_anomaly_time_series(df: pd.DataFrame) -> Dict[str, Any]:
    """Get time series of anomaly detection for visualization."""
    if df.empty:
        return {}

    # Group by date and count anomalies
    time_series = df.groupby('SEANCE').agg({
        'IS_ANOMALY': 'sum'
    })
    time_series['total_count'] = df.groupby('SEANCE').size()
    time_series = time_series.reset_index()

    time_series.columns = ['date', 'anomaly_count', 'total_count']
    time_series['anomaly_rate'] = time_series['anomaly_count'] / time_series['total_count'] * 100

    return {
        'dates': time_series['date'].tolist(),
        'anomaly_counts': time_series['anomaly_count'].tolist(),
        'anomaly_rates': time_series['anomaly_rate'].tolist()
    }


def _get_anomaly_distribution(anomalies: pd.DataFrame) -> Dict[str, Any]:
    """Get distribution of anomaly types."""
    if anomalies.empty:
        return {}

    return {
        'price_change': {
            'mean': float(anomalies['PRICE_CHANGE_PCT'].mean()) if 'PRICE_CHANGE_PCT' in anomalies else 0,
            'std': float(anomalies['PRICE_CHANGE_PCT'].std()) if 'PRICE_CHANGE_PCT' in anomalies else 0,
            'min': float(anomalies['PRICE_CHANGE_PCT'].min()) if 'PRICE_CHANGE_PCT' in anomalies else 0,
            'max': float(anomalies['PRICE_CHANGE_PCT'].max()) if 'PRICE_CHANGE_PCT' in anomalies else 0
        },
        'volume_zscore': {
            'mean': float(anomalies['VOLUME_Z_SCORE'].mean()) if 'VOLUME_Z_SCORE' in anomalies else 0,
            'std': float(anomalies['VOLUME_Z_SCORE'].std()) if 'VOLUME_Z_SCORE' in anomalies else 0
        },
        'probability': {
            'mean': float(anomalies['ANOMALY_PROBABILITY'].mean()),
            'std': float(anomalies['ANOMALY_PROBABILITY'].std()),
            'min': float(anomalies['ANOMALY_PROBABILITY'].min()),
            'max': float(anomalies['ANOMALY_PROBABILITY'].max())
        }
    }


def _get_feature_analysis(anomalies: pd.DataFrame, feature_cols: List[str]) -> Dict[str, Any]:
    """Analyze which features contribute most to anomalies."""
    if anomalies.empty or not feature_cols:
        return {}

    available_features = [col for col in feature_cols if col in anomalies.columns]

    feature_stats = {}
    for col in available_features[:10]:  # Top 10 features
        if col in anomalies.columns:
            feature_stats[col] = {
                'mean': float(anomalies[col].mean()),
                'std': float(anomalies[col].std()),
                'min': float(anomalies[col].min()),
                'max': float(anomalies[col].max())
            }

    return feature_stats


def _get_severity_distribution(anomalies: pd.DataFrame) -> Dict[str, int]:
    """Classify anomalies by severity based on probability."""
    if anomalies.empty:
        return {'low': 0, 'medium': 0, 'high': 0, 'critical': 0}

    def classify_severity(prob):
        if prob >= 0.9:
            return 'critical'
        elif prob >= 0.75:
            return 'high'
        elif prob >= 0.6:
            return 'medium'
        else:
            return 'low'

    severity = anomalies['ANOMALY_PROBABILITY'].apply(classify_severity)
    counts = severity.value_counts().to_dict()

    return {
        'low': int(counts.get('low', 0)),
        'medium': int(counts.get('medium', 0)),
        'high': int(counts.get('high', 0)),
        'critical': int(counts.get('critical', 0))
    }
