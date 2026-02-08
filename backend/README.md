# Backend - InvestIQ

## Overview
Backend API service for the InvestIQ that integrates:
- Local CSV data (Tunisian stock market)
- Free external APIs for global market data
- Custom AI models for predictions

## Data Sources

### Local Data (CSV Files)
- `ilboursa_full_2013_2026.csv` - Historical Tunisian stock data
- `bvmt_actualites_2019-01-01_2026-02-07.csv` - BVMT news
- `tustex_bourse_tunis.csv` - Tunis stock exchange data

### Free APIs Integrated

#### 1. **Alpha Vantage** (Stock & Forex)
- **Endpoint**: https://www.alphavantage.co/
- **Free Tier**: 25 requests/day
- **Use for**: Global stock prices, forex rates, technical indicators
- **Get API Key**: https://www.alphavantage.co/support/#api-key

#### 2. **ExchangeRate-API** (Currency Conversion)
- **Endpoint**: https://www.exchangerate-api.com/
- **Free Tier**: 1,500 requests/month
- **Use for**: TND/EUR/USD exchange rates
- **Get API Key**: https://www.exchangerate-api.com/

#### 3. **NewsAPI** (Financial News)
- **Endpoint**: https://newsapi.org/
- **Free Tier**: 100 requests/day
- **Use for**: Market news, sentiment analysis
- **Get API Key**: https://newsapi.org/register

#### 4. **Finnhub** (Stock Market Data)
- **Endpoint**: https://finnhub.io/
- **Free Tier**: 60 calls/minute
- **Use for**: Real-time quotes, company news
- **Get API Key**: https://finnhub.io/register

#### 5. **CoinGecko** (Crypto - Optional)
- **Endpoint**: https://www.coingecko.com/api
- **Free Tier**: No key required, rate limited
- **Use for**: Crypto prices if expanding scope

## Architecture

```
backend/
├── api/
│   ├── routes/          # API endpoints
│   ├── services/        # Business logic
│   └── integrations/    # External API clients
├── data/
│   ├── csv_loader.py    # Load local CSV files
│   └── cache.py         # Data caching
├── models/
│   ├── sentiment.py     # Sentiment analysis
│   ├── forecast.py      # Price prediction
│   └── anomaly.py       # Anomaly detection
├── config/
│   └── settings.py      # Configuration
├── tests/
└── main.py              # FastAPI entry point
```

## API Endpoints

### Market Data
- `GET /api/stocks` - List all stocks
- `GET /api/stocks/{ticker}` - Get stock details
- `GET /api/market/tunindex` - TUNINDEX data
- `GET /api/market/overview` - Market overview

### External Data
- `GET /api/forex/rates` - Current exchange rates
- `GET /api/news` - Latest financial news
- `GET /api/news/{ticker}` - News for specific ticker

### AI Features
- `POST /api/predict/price` - Price forecast
- `POST /api/analyze/sentiment` - Sentiment analysis
- `GET /api/detect/anomalies` - Anomaly detection

### Portfolio
- `GET /api/portfolio` - User portfolio
- `POST /api/portfolio/analyze` - Portfolio analysis

## Setup

1. Install dependencies:
```bash
cd backend
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
```

2. Configure API keys in `.env`:
```env
ALPHA_VANTAGE_API_KEY=your_key_here
EXCHANGERATE_API_KEY=your_key_here
NEWSAPI_KEY=your_key_here
FINNHUB_API_KEY=your_key_here
```

3. Run the server:
```bash
python main.py
```

## Rate Limiting Strategy

Since free APIs have limits, we implement:
- **Caching**: Store responses for 15-60 minutes
- **Prioritization**: Use local CSV data first, external APIs as supplement
- **Fallback**: Mock data when API limits reached
- **Batch requests**: Combine multiple requests where possible

## Data Mapping

| Frontend Field | Source | Update Frequency |
|---------------|--------|------------------|
| Stock prices (Tunisian) | CSV files | On file upload |
| TUNINDEX | CSV files | On file upload |
| Global stocks | Alpha Vantage / Finnhub | 15 min cache |
| Exchange rates | ExchangeRate-API | 1 hour cache |
| News articles | NewsAPI + CSV | 30 min cache |
| Sentiment scores | Custom NLP model | On demand |
| Forecasts | Custom LSTM model | Daily |
| Anomalies | Custom model | Real-time |
