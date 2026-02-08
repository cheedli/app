# BVMT Trading Assistant API Documentation

## Server Information
- **Base URL**: `http://localhost:8000`
- **API Version**: 1.0.0

## Overview
This API provides comprehensive stock market analysis for the Tunisian BVMT (Bourse de Tunis), including:
- Price forecasting using XGBoost models
- Anomaly detection using Random Forest
- Market analytics and visualizations
- Trading signals and recommendations

---

## 🚀 Quick Start

### 1. Initialize Database (First Time Only)
```bash
cd /Users/octa/Desktop/app/backend
python setup_db.py
```

### 2. Start Server
```bash
source venv/bin/activate
python main.py
```

The server will start on `http://localhost:8000`

---

## 📊 Anomaly Detection Endpoints

### Health Check
**GET** `/api/anomaly/health`

Check if anomaly detection model is loaded and healthy.

**Response:**
```json
{
    "status": "healthy",
    "model_precision": 0.998,
    "model_recall": 0.999,
    "model_f1": 0.998,
    "features_count": 9
}
```

---

### Detect Recent Anomalies
**GET** `/api/anomaly/detect/recent`

Detect anomalies in recent market data from the database.

**Query Parameters:**
- `ticker` (optional): Filter by ticker symbol (e.g., "AMEN BANK")
- `days` (optional): Number of recent days to analyze (default: 30)
- `limit` (optional): Maximum records to analyze (default: 1000)

**Example:**
```bash
curl "http://localhost:8000/api/anomaly/detect/recent?limit=1000"
```

**Response:**
```json
{
    "total_records": 1000,
    "anomalies_detected": 21,
    "anomaly_rate": "2.10%",
    "date_range": {
        "start": "2024-07-31",
        "end": "2025-12-31"
    },
    "anomalies": [
        {
            "SEANCE": "01/12/2025",
            "VALEUR": "AMEN BANK",
            "CLOTURE": 47.45,
            "QUANTITE_NEGOCIEE": 54477.0,
            "PRICE_CHANGE_PCT": -0.105,
            "VOLUME_Z_SCORE": 4.011,
            "PRICE_Z_SCORE": 1.400,
            "ANOMALY_PROBABILITY": 0.978
        }
    ],
    "summary_by_ticker": [...],
    "time_series": {...}
}
```

---

### Detect Ticker Anomalies
**GET** `/api/anomaly/detect/ticker/{ticker}`

Detect anomalies for a specific ticker with detailed analytics.

**Path Parameters:**
- `ticker`: Ticker symbol (e.g., "AMEN BANK", "BIAT")

**Query Parameters:**
- `limit` (optional): Number of recent records (default: 500)

**Example:**
```bash
curl "http://localhost:8000/api/anomaly/detect/ticker/AMEN%20BANK?limit=100"
```

**Response:**
```json
{
    "ticker": "AMEN BANK",
    "total_records": 100,
    "anomalies_detected": 2,
    "anomaly_rate": "2.00%",
    "price_stats": {
        "current": 47.45,
        "avg": 34.22,
        "min": 23.0,
        "max": 47.45
    },
    "anomalies": [...],
    "anomaly_distribution": {...},
    "feature_analysis": {...}
}
```

---

### Anomaly Overview
**GET** `/api/anomaly/stats/overview`

Get overall anomaly detection statistics across all tickers.

**Example:**
```bash
curl "http://localhost:8000/api/anomaly/stats/overview"
```

**Response:**
```json
{
    "total_records_analyzed": 5000,
    "total_anomalies": 109,
    "overall_anomaly_rate": "2.18%",
    "unique_tickers": 702,
    "by_ticker": [...],
    "recent_anomalies": [...],
    "severity_distribution": {
        "low": 15,
        "medium": 30,
        "high": 45,
        "critical": 19
    }
}
```

---

## 📈 Forecast Endpoints (XGBoost)

### Get Forecast
**GET** `/api/forecast/{ticker}`

Get J+1 to J+5 price predictions for a ticker.

**Path Parameters:**
- `ticker`: Ticker symbol (e.g., "AMEN BANK")

**Example:**
```bash
curl "http://localhost:8000/api/forecast/AMEN%20BANK"
```

**Response:**
```json
[
    {
        "jour": "J+1",
        "Prix_Prevu": 47.5,
        "Direction": "UP",
        "Confiance": "73.2%",
        "Prob_Liquidite_Elevee": "95.0%",
        "Signal": "ACHAT",
        "IC_95_Bas": 46.55,
        "IC_95_Haut": 48.45
    },
    ...
]
```

---

### Get Universe
**GET** `/api/universe`

List all supported tickers with metadata.

**Example:**
```bash
curl "http://localhost:8000/api/universe"
```

**Response:**
```json
[
    {
        "ticker": "AMEN BANK",
        "last_price": 47.45,
        "last_date": "2025-12-04",
        "has_models": true
    },
    ...
]
```

---

### Get Performance Metrics
**GET** `/api/performance/{ticker}`

Get model performance metrics (MAPE, R², directional accuracy).

**Path Parameters:**
- `ticker`: Ticker symbol

**Example:**
```bash
curl "http://localhost:8000/api/performance/AMEN%20BANK"
```

---

## 📊 Visualization & Analytics Endpoints

### Forecast Chart Data
**GET** `/api/viz/forecast/chart/{ticker}`

Get historical and forecast data optimized for charting.

**Path Parameters:**
- `ticker`: Ticker symbol

**Query Parameters:**
- `days` (optional): Historical days to include (default: 30)

**Example:**
```bash
curl "http://localhost:8000/api/viz/forecast/chart/AMEN%20BANK?days=30"
```

**Response:**
```json
{
    "ticker": "AMEN BANK",
    "historical": {
        "dates": ["2025-11-04", "2025-11-05", ...],
        "prices": [46.35, 47.40, ...],
        "volumes": [24378, 25000, ...],
        "ma_5": [46.2, 46.5, ...],
        "ma_20": [45.1, 45.3, ...],
        "highs": [47.8, 47.9, ...],
        "lows": [46.0, 46.2, ...]
    },
    "forecast": [...],
    "current_price": 47.40,
    "last_update": "2025-12-04"
}
```

---

### Forecast Comparison
**GET** `/api/viz/forecast/comparison`

Compare forecasts across multiple tickers.

**Query Parameters:**
- `tickers` (optional): Comma-separated ticker list (e.g., "AMEN BANK,BIAT,UIB")

**Example:**
```bash
curl "http://localhost:8000/api/viz/forecast/comparison?tickers=AMEN%20BANK,BIAT"
```

**Response:**
```json
{
    "total_tickers": 2,
    "comparison": [
        {
            "ticker": "AMEN BANK",
            "current_price": 47.40,
            "predicted_price": 47.50,
            "direction": "UP",
            "confidence": "73.2%",
            "signal": "ACHAT",
            "change_percent": 0.21
        },
        ...
    ]
}
```

---

### Performance Dashboard
**GET** `/api/viz/performance/dashboard`

Get comprehensive performance dashboard data.

**Example:**
```bash
curl "http://localhost:8000/api/viz/performance/dashboard"
```

**Response:**
```json
{
    "summary": {
        "total_tickers": 8,
        "models_loaded": 8,
        "coverage_percent": 100.0
    },
    "most_active": [...],
    "recent_activity": {...},
    "universe": [...]
}
```

---

### Market Heatmap
**GET** `/api/viz/market/heatmap`

Get market heatmap showing price changes across all tickers.

**Example:**
```bash
curl "http://localhost:8000/api/viz/market/heatmap"
```

**Response:**
```json
{
    "data": [
        {
            "ticker": "AMEN BANK",
            "current_price": 47.40,
            "prev_price": 46.35,
            "change_percent": 2.27,
            "category": "strong_up"
        },
        ...
    ],
    "summary": {
        "gainers": 45,
        "losers": 30,
        "unchanged": 5,
        "avg_change": 1.2
    }
}
```

---

### Ticker Analytics
**GET** `/api/viz/ticker/{ticker}/analytics`

Get comprehensive analytics for a specific ticker.

**Path Parameters:**
- `ticker`: Ticker symbol

**Query Parameters:**
- `days` (optional): Days of history to analyze (default: 90)

**Example:**
```bash
curl "http://localhost:8000/api/viz/ticker/AMEN%20BANK/analytics?days=90"
```

**Response:**
```json
{
    "ticker": "AMEN BANK",
    "price_metrics": {
        "current": 47.40,
        "change_1d": 0.00,
        "change_1d_pct": 0.00,
        "high_52w": 47.80,
        "low_52w": 23.00,
        "avg_price": 34.38
    },
    "volume_metrics": {
        "current": 24378.0,
        "average": 6154.31,
        "ratio": 3.96,
        "total": 861603.0
    },
    "risk_metrics": {
        "volatility_annual": 53.23,
        "support_level": 36.50,
        "resistance_level": 47.80
    },
    "trading_days": 140,
    "date_range": {
        "start": "2022-01-03",
        "end": "2025-12-04"
    }
}
```

---

### Trading Signals Summary
**GET** `/api/viz/signals/summary`

Get trading signals summary across all tickers.

**Example:**
```bash
curl "http://localhost:8000/api/viz/signals/summary"
```

**Response:**
```json
{
    "summary": {
        "total_analyzed": 8,
        "buy_signals": 3,
        "hold_signals": 5,
        "buy_percentage": 37.5
    },
    "buy_opportunities": [
        {
            "ticker": "ICF",
            "signal": "ACHAT",
            "direction": "UP",
            "confidence": "78.5%",
            "predicted_price": 85.20
        }
    ],
    "hold_positions": [...]
}
```

---

## 🎯 Use Cases

### 1. Dashboard Display
```javascript
// Fetch overview data
const overview = await fetch('http://localhost:8000/api/anomaly/stats/overview');
const dashboard = await fetch('http://localhost:8000/api/viz/performance/dashboard');
const heatmap = await fetch('http://localhost:8000/api/viz/market/heatmap');
```

### 2. Ticker Analysis Page
```javascript
const ticker = "AMEN BANK";
const forecast = await fetch(`http://localhost:8000/api/forecast/${encodeURIComponent(ticker)}`);
const analytics = await fetch(`http://localhost:8000/api/viz/ticker/${encodeURIComponent(ticker)}/analytics`);
const anomalies = await fetch(`http://localhost:8000/api/anomaly/detect/ticker/${encodeURIComponent(ticker)}`);
const chartData = await fetch(`http://localhost:8000/api/viz/forecast/chart/${encodeURIComponent(ticker)}?days=30`);
```

### 3. Trading Signals
```javascript
const signals = await fetch('http://localhost:8000/api/viz/signals/summary');
const buyOpportunities = signals.buy_opportunities;
```

---

## 🔧 Error Handling

All endpoints return standard HTTP status codes:

- **200**: Success
- **404**: Resource not found (ticker, data)
- **500**: Internal server error
- **503**: Service unavailable (model not loaded)

**Error Response Format:**
```json
{
    "detail": "Error message describing what went wrong"
}
```

---

## 📝 Notes

1. **Database**: All endpoints use the SQLite database (`/data/bvmt_market.db`) loaded from CSV files
2. **Models**:
   - Anomaly detection: Random Forest (loaded at startup)
   - Forecasting: XGBoost (loaded on first request)
3. **Performance**: First request may be slower due to model loading
4. **Data Range**: Database contains data from 2022-2025
5. **Supported Tickers**: 8 main BVMT stocks (AMEN BANK, ATTIJARI BANK, DELICE HOLDING, ICF, BIAT, SMART TUNISIE, CITY CARS, UIB)

---

## 🎨 Visualization Data Structure

All visualization endpoints return data optimized for common charting libraries:

- **Time series**: Arrays of dates, values
- **Comparisons**: Arrays of objects with ticker, value, metadata
- **Analytics**: Nested objects with categorized metrics
- **Heatmaps**: Arrays with classification categories

This format works well with Chart.js, Recharts, ApexCharts, etc.

---

## 🚦 Status

**Anomaly Detection**: ✅ Fully Operational
- Health check passing
- All detection endpoints working
- Visualization data available

**Forecasting**: ⚠️ Models Placeholder
- Endpoints working
- XGBoost installed
- Awaiting model files in `/backend/models/xgboost_models.pkl`

**Visualizations**: ✅ Fully Operational
- All analytics endpoints working
- Chart data optimized for frontend
- Real-time market data available
