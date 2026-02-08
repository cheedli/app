"""
XGBoost forecast service: load models from xgboost_models.pkl, query BVMT data from DB, predict.
Option B: historical data comes from SQLite DB (data/bvmt_market.db).
"""

from pathlib import Path
from typing import Dict, List, Optional, Any
import pandas as pd
import numpy as np

# Lazy-loaded
_models = None
_BACKEND_DIR = Path(__file__).resolve().parent.parent


def _models_path() -> Path:
    from config.settings import settings
    if getattr(settings, "XGBOOST_MODELS_PATH", "") and settings.XGBOOST_MODELS_PATH:
        return Path(settings.XGBOOST_MODELS_PATH)
    return _BACKEND_DIR / "models" / "xgboost_models.pkl"

# 8 supported tickers (from UPDOWN.pdf)
FORECAST_UNIVERSE = [
    "AMEN BANK",
    "ATTIJARI BANK",
    "DELICE HOLDING",
    "ICF",
    "BIAT",
    "SMART TUNISIE",
    "CITY CARS",
    "UIB",
]


def _parse_date(seance: str) -> Optional[pd.Timestamp]:
    """Parse SEANCE (e.g. DD/MM/YYYY) to datetime."""
    if pd.isna(seance) or not str(seance).strip():
        return None
    s = str(seance).strip()
    for fmt in ("%d/%m/%Y", "%Y-%m-%d", "%d-%m-%Y"):
        try:
            return pd.to_datetime(s, format=fmt)
        except (ValueError, TypeError):
            continue
    try:
        return pd.to_datetime(s)
    except Exception:
        return None


def _to_float(x) -> float:
    if pd.isna(x):
        return 0.0
    try:
        s = str(x).strip().replace(",", ".")
        return float(s)
    except (ValueError, TypeError):
        return 0.0


def engineer_features(raw_df: pd.DataFrame) -> pd.DataFrame:
    """
    Build feature matrix from raw BVMT DataFrame (columns: SEANCE, VALEUR, CLOTURE, QUANTITE_NEGOCIEE, ...).
    Returns a DataFrame with one row per date and technical/volume features.
    """
    if raw_df is None or raw_df.empty:
        return pd.DataFrame()

    df = raw_df.copy()
    df["_date"] = df["SEANCE"].map(_parse_date)
    df = df.dropna(subset=["_date"])
    df = df.sort_values("_date").reset_index(drop=True)

    close = df["CLOTURE"].astype(float)
    vol = df["QUANTITE_NEGOCIEE"].astype(float).replace(0, np.nan)

    # Returns
    df["return_1d"] = close.pct_change(1)
    df["return_5d"] = close.pct_change(5)
    df["return_20d"] = close.pct_change(20)

    # Moving averages (price)
    df["ma_5"] = close.rolling(5).mean()
    df["ma_20"] = close.rolling(20).mean()
    df["ma_60"] = close.rolling(60).mean()
    df["ema_12"] = close.ewm(span=12, adjust=False).mean()
    df["ema_26"] = close.ewm(span=26, adjust=False).mean()

    # RSI
    delta = close.diff()
    gain = delta.where(delta > 0, 0.0)
    loss = (-delta).where(delta < 0, 0.0)
    avg_gain = gain.rolling(14).mean()
    avg_loss = loss.rolling(14).mean()
    rs = np.where(avg_loss == 0, 100.0, avg_gain / avg_loss)
    df["rsi_14"] = 100.0 - (100.0 / (1.0 + rs))

    # Volume
    df["volume_ma5"] = vol.rolling(5).mean()
    df["volume_ma20"] = vol.rolling(20).mean()
    vol_median = vol.rolling(60).median()
    df["volume_ratio_60"] = vol / vol_median.replace(0, np.nan)

    # High/Low if present
    if "PLUS_HAUT" in df.columns and "PLUS_BAS" in df.columns:
        high = df["PLUS_HAUT"].astype(float)
        low = df["PLUS_BAS"].astype(float)
        df["range_hl"] = (high - low).replace(0, np.nan)
    else:
        df["range_hl"] = np.nan

    # Drop rows with too many NaNs (e.g. first 60 rows)
    feature_cols = [
        "return_1d", "return_5d", "return_20d",
        "ma_5", "ma_20", "ma_60", "ema_12", "ema_26",
        "rsi_14", "volume_ma5", "volume_ma20", "volume_ratio_60", "range_hl",
    ]
    available = [c for c in feature_cols if c in df.columns]
    out = df[["_date", "CLOTURE", "QUANTITE_NEGOCIEE"] + available].copy()
    out = out.dropna(how="all", subset=available)
    return out


def get_models() -> Dict:
    """Load xgboost_models.pkl once (lazy). Raises if file missing or pickle load fails (e.g. xgboost not installed)."""
    global _models
    if _models is None:
        path = _models_path()
        try:
            import pickle
            with open(path, "rb") as f:
                _models = pickle.load(f)
        except FileNotFoundError as e:
            raise RuntimeError(f"xgboost_models.pkl not found at {path}. Place it at project root or set XGBOOST_MODELS_PATH.")
        except Exception as e:
            raise RuntimeError(f"Failed to load xgboost_models.pkl from {path}: {e}")
    return _models


def models_available() -> bool:
    """Return True if the pickle can be loaded (for /universe to work without requiring models)."""
    global _models
    if _models is not None:
        return True
    path = _models_path()
    if not path.exists():
        return False
    try:
        import pickle
        with open(path, "rb") as f:
            _models = pickle.load(f)
        return True
    except Exception:
        return False


def predict_stock(ticker: str, raw_df: pd.DataFrame, horizon_days: int = 5) -> List[Dict[str, Any]]:
    """
    Predict J+1 to J+horizon_days for the given ticker using raw market DataFrame.
    Returns list of dicts with Prix_Prevu, Direction, Confiance, Prob_Liquidite_Elevee, Signal, IC_95_*.
    """
    models = get_models()
    ticker = ticker.strip()
    if ticker not in models:
        raise ValueError(f"Ticker '{ticker}' not in forecast universe. Supported: {list(models.keys())}")

    bundle = models[ticker]
    feature_columns = bundle.get("feature_columns")
    price_model = bundle.get("price_model")
    direction_model = bundle.get("direction_model")
    liquidity_model = bundle.get("liquidity_model")
    vol_median = bundle.get("vol_median") or np.nan
    last_price = bundle.get("last_price") or np.nan

    if raw_df is None or raw_df.empty:
        # No data: return placeholder from model metadata
        return _placeholder_forecast(horizon_days, last_price)

    feats = engineer_features(raw_df)
    if feats.empty or len(feats) < 2:
        return _placeholder_forecast(horizon_days, last_price)

    # Last row for prediction
    last = feats.iloc[-1:]
    if feature_columns is not None and hasattr(feature_columns, "__iter__"):
        cols = [c for c in feature_columns if c in last.columns]
        if cols:
            X = last[cols].fillna(0)
        else:
            X = last[[c for c in last.columns if c not in ("_date", "CLOTURE", "QUANTITE_NEGOCIEE")]].fillna(0)
    else:
        X = last[[c for c in last.columns if c not in ("_date", "CLOTURE", "QUANTITE_NEGOCIEE")]].fillna(0)

    result = []
    try:
        pred_price = float(price_model.predict(X)[0])
        pred_dir_proba = direction_model.predict_proba(X)
        pred_liq_proba = liquidity_model.predict_proba(X)
        # Direction: assume class 1 = UP, 0 = DOWN
        classes = getattr(direction_model, "classes_", np.array([0, 1]))
        up_idx = 1 if len(classes) > 1 and classes[1] == 1 else -1
        confiance_pct = float(pred_dir_proba[0][up_idx] * 100) if up_idx >= 0 else 50.0
        direction = "UP" if (up_idx >= 0 and pred_dir_proba[0][up_idx] >= 0.5) else "DOWN"
        # Liquidity: assume high volume = class 1
        liq_classes = getattr(liquidity_model, "classes_", np.array([0, 1]))
        liq_high_idx = 1 if len(liq_classes) > 1 else 0
        prob_liq = float(pred_liq_proba[0][liq_high_idx] * 100) if pred_liq_proba.size else 50.0
        signal = "ACHAT" if (direction == "UP" and confiance_pct > 55) else "CONSERVER"
        # Simple 95% interval (could use model uncertainty if available)
        ic_range = max(0.01 * last_price if last_price else 0.01, abs(pred_price - float(last["CLOTURE"].iloc[0])) * 0.5)
        ic_bas = pred_price - ic_range
        ic_haut = pred_price + ic_range
    except Exception as e:
        pred_price = float(last["CLOTURE"].iloc[0]) if "CLOTURE" in last.columns else last_price
        confiance_pct = 50.0
        direction = "UP"
        prob_liq = 50.0
        signal = "CONSERVER"
        ic_bas = pred_price * 0.98
        ic_haut = pred_price * 1.02

    for j in range(1, horizon_days + 1):
        result.append({
            "jour": f"J+{j}",
            "Prix_Prevu": round(pred_price, 4),
            "Direction": direction,
            "Confiance": f"{confiance_pct:.1f}%",
            "Prob_Liquidite_Elevee": f"{prob_liq:.1f}%",
            "Signal": signal,
            "IC_95_Bas": round(ic_bas, 4),
            "IC_95_Haut": round(ic_haut, 4),
        })
    return result


def _placeholder_forecast(horizon_days: int, last_price: float) -> List[Dict[str, Any]]:
    """When no data or model fails, return neutral forecast."""
    return [
        {
            "jour": f"J+{j}",
            "Prix_Prevu": round(last_price or 0, 4),
            "Direction": "UP",
            "Confiance": "50.0%",
            "Prob_Liquidite_Elevee": "50.0%",
            "Signal": "CONSERVER",
            "IC_95_Bas": round((last_price or 0) * 0.98, 4),
            "IC_95_Haut": round((last_price or 0) * 1.02, 4),
        }
        for j in range(1, horizon_days + 1)
    ]


def get_universe() -> List[Dict[str, Any]]:
    """Return list of 8 supported tickers. Includes last_price/last_date only if pickle loads successfully."""
    out = []
    if models_available():
        models = get_models()
        for name in FORECAST_UNIVERSE:
            if name not in models:
                out.append({"ticker": name, "last_price": None, "last_date": None, "has_models": False})
                continue
            b = models[name]
            out.append({
                "ticker": name,
                "last_price": b.get("last_price"),
                "last_date": str(b.get("last_date", "")),
                "has_models": True,
            })
    else:
        for name in FORECAST_UNIVERSE:
            out.append({"ticker": name, "last_price": None, "last_date": None, "has_models": False})
    return out


def get_performance(ticker: str) -> Optional[Dict[str, Any]]:
    """Load model metrics (MAPE, R², directional accuracy) from data/tournament_leaderboard.csv."""
    path = Path(__file__).resolve().parent.parent.parent / "data" / "tournament_leaderboard.csv"
    if not path.exists():
        return None
    try:
        df = pd.read_csv(path)
        df.columns = df.columns.str.strip()
        ticker_col = "ticker" if "ticker" in df.columns else "VALEUR" if "VALEUR" in df.columns else df.columns[0]
        row = df[df[ticker_col].astype(str).str.strip().str.upper() == ticker.strip().upper()]
        if row.empty:
            return None
        return row.iloc[0].to_dict()
    except Exception:
        return None


def get_backtest_results(ticker: str) -> Optional[Dict[str, Any]]:
    """Load trading simulation from data/backtest_results.csv."""
    path = Path(__file__).resolve().parent.parent.parent / "data" / "backtest_results.csv"
    if not path.exists():
        return None
    try:
        df = pd.read_csv(path)
        df.columns = df.columns.str.strip()
        ticker_col = "ticker" if "ticker" in df.columns else "VALEUR" if "VALEUR" in df.columns else df.columns[0]
        row = df[df[ticker_col].astype(str).str.strip().str.upper() == ticker.strip().upper()]
        if row.empty:
            return None
        return row.iloc[0].to_dict()
    except Exception:
        return None
