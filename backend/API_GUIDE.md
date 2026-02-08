# API Integration Guide - Free APIs

## 🎯 Overview

This backend integrates **FREE APIs** to supplement your Tunisian stock market data. All APIs listed below have free tiers that are sufficient for development and moderate usage.

---

## 📊 Data Mapping: Frontend Terms ↔ Free APIs

### ✅ **Can Get from Free APIs**

| Frontend Field | Free API Source | Update Frequency |
|---------------|-----------------|------------------|
| **Stock Prices** (global) | Alpha Vantage, Finnhub | 15 min cache |
| **Exchange Rates** (TND/USD/EUR) | ExchangeRate-API | 1 hour cache |
| **News Articles** | NewsAPI, Finnhub | 30 min cache |
| **Market Headlines** | NewsAPI | 30 min cache |
| **Forex Rates** | ExchangeRate-API | 1 hour cache |
| **Company News** | Finnhub | 30 min cache |

### ⚠️ **Cannot Get from Free APIs**

| Frontend Field | Alternative Source |
|---------------|-------------------|
| **Tunisian Stocks** (BIAT, ATTIJARI, etc.) | Your CSV files (ilboursa, tustex) |
| **TUNINDEX** | Your CSV files or scraping |
| **AI Predictions** | Build custom models |
| **Sentiment Scores** | Build custom NLP models |
| **Anomaly Detection** | Build custom ML models |

---

## 🔑 API Keys Setup

### 1. **Alpha Vantage** (Stock Data)
- **Website**: https://www.alphavantage.co/
- **Free Tier**: 25 requests/day, 5 requests/minute
- **Sign Up**: https://www.alphavantage.co/support/#api-key
- **Use Cases**:
  - Global stock quotes
  - Intraday/daily time series
  - Technical indicators
  - Forex rates

**Example**:
```bash
# Get stock quote
GET https://www.alphavantage.co/query?function=GLOBAL_QUOTE&symbol=IBM&apikey=YOUR_KEY

# Get forex rate
GET https://www.alphavantage.co/query?function=CURRENCY_EXCHANGE_RATE&from_currency=TND&to_currency=USD&apikey=YOUR_KEY
```

---

### 2. **Finnhub** (Stock & News Data)
- **Website**: https://finnhub.io/
- **Free Tier**: 60 calls/minute, unlimited daily
- **Sign Up**: https://finnhub.io/register
- **Use Cases**:
  - Real-time stock quotes
  - Candlestick data
  - Company news
  - Market news

**Example**:
```bash
# Get quote
GET https://finnhub.io/api/v1/quote?symbol=AAPL&token=YOUR_KEY

# Get news
GET https://finnhub.io/api/v1/news?category=general&token=YOUR_KEY
```

---

### 3. **ExchangeRate-API** (Currency Exchange)
- **Website**: https://www.exchangerate-api.com/
- **Free Tier**: 1,500 requests/month
- **Sign Up**: https://www.exchangerate-api.com/
- **Use Cases**:
  - TND to USD/EUR conversion
  - Real-time exchange rates
  - Currency conversion

**Example**:
```bash
# Get TND rates
GET https://v6.exchangerate-api.com/v6/YOUR_KEY/latest/TND

# Convert currency
GET https://v6.exchangerate-api.com/v6/YOUR_KEY/pair/TND/USD/100
```

---

### 4. **NewsAPI** (News Headlines)
- **Website**: https://newsapi.org/
- **Free Tier**: 100 requests/day, 1 month history
- **Sign Up**: https://newsapi.org/register
- **Use Cases**:
  - Financial news
  - Tunisia business news
  - Market headlines
  - Sentiment analysis data source

**Example**:
```bash
# Get financial news
GET https://newsapi.org/v2/everything?q=stock market&apiKey=YOUR_KEY

# Get Tunisia news
GET https://newsapi.org/v2/everything?q=Tunisia economy&apiKey=YOUR_KEY
```

---

## 🚀 Quick Start

### Step 1: Get API Keys
1. Visit each API website above
2. Sign up (free, no credit card required)
3. Copy your API keys

### Step 2: Configure Backend
```bash
cd backend

# Copy example env file
cp .env.example .env

# Edit .env and add your API keys
nano .env
```

**.env file**:
```env
ALPHA_VANTAGE_API_KEY=your_alpha_vantage_key
FINNHUB_API_KEY=your_finnhub_key
EXCHANGERATE_API_KEY=your_exchangerate_key
NEWSAPI_KEY=your_newsapi_key
```

### Step 3: Install Dependencies
```bash
# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install packages
pip install -r requirements.txt
```

### Step 4: Run Backend
```bash
python main.py
```

Backend will be available at: **http://localhost:8000**

API Documentation: **http://localhost:8000/docs**

---

## 📡 Available Endpoints

### **Stocks** (CSV Data)
```bash
GET /api/stocks                    # List all Tunisian stocks
GET /api/stocks/{ticker}           # Get stock details
GET /api/stocks/{ticker}/history   # Get historical data
```

### **Market** (CSV + Mock)
```bash
GET /api/market/overview           # Market statistics
GET /api/market/tunindex           # TUNINDEX data
```

### **Forex** (ExchangeRate-API)
```bash
GET /api/forex/rates               # Get exchange rates
GET /api/forex/rates/tnd           # TND to major currencies
GET /api/forex/convert             # Convert currencies
  ?from_currency=TND&to_currency=USD&amount=100
```

### **News** (CSV + NewsAPI + Finnhub)
```bash
GET /api/news                      # All news (CSV + API)
  ?source=all                      # all, csv, api
  ?limit=20
  ?ticker=BIAT
GET /api/news/market               # Market news (Finnhub)
GET /api/news/financial            # Financial news (NewsAPI)
```

### **Portfolio** (Mock)
```bash
GET /api/portfolio                 # Get portfolio
POST /api/portfolio/analyze        # Analyze portfolio
```

---

## 💡 Usage Examples

### Example 1: Get TND Exchange Rates
```bash
curl http://localhost:8000/api/forex/rates/tnd
```

**Response**:
```json
{
  "base": "TND",
  "last_updated": "2024-01-15",
  "rates": {
    "USD": 0.32,
    "EUR": 0.30,
    "GBP": 0.26
  }
}
```

### Example 2: Get News
```bash
curl http://localhost:8000/api/news?source=all&limit=10
```

**Response**:
```json
{
  "total": 10,
  "source": "all",
  "articles": [
    {
      "title": "Tunisia Economy Update",
      "source": "NewsAPI",
      "date": "2024-01-15",
      "url": "..."
    }
  ]
}
```

### Example 3: Get Stock from CSV
```bash
curl http://localhost:8000/api/stocks/BIAT
```

**Response**:
```json
{
  "ticker": "BIAT",
  "price": 22.45,
  "volume": 456780,
  "change": 0.19,
  "change_percent": 0.85
}
```

---

## 🎯 Rate Limiting Strategy

Since free APIs have limits, the backend implements:

1. **Caching**: Responses are cached for 15-60 minutes
2. **Priority**: Use CSV data first, APIs as supplement
3. **Fallback**: Mock data when limits reached
4. **Smart Requests**: Only fetch when cache expires

### Cache TTLs
- Stocks: 15 minutes
- Forex: 1 hour
- News: 30 minutes

---

## 🔧 Frontend Integration

Update your frontend to call the backend:

```typescript
// In your frontend
const API_URL = 'http://localhost:8000/api';

// Get stocks
const stocks = await fetch(`${API_URL}/stocks`);

// Get TND rates
const rates = await fetch(`${API_URL}/forex/rates/tnd`);

// Get news
const news = await fetch(`${API_URL}/news?source=all&limit=20`);
```

---

## 📈 What You Get For Free

| API | Free Tier | Best For |
|-----|-----------|----------|
| **Alpha Vantage** | 25 req/day | Global stocks, forex |
| **Finnhub** | 60 req/min | Real-time quotes, news |
| **ExchangeRate-API** | 1,500 req/month | Currency conversion |
| **NewsAPI** | 100 req/day | News headlines |

**Total**: Enough for development and ~100-200 users/day with caching!

---

## ✅ Next Steps

1. ✅ Get API keys from all 4 services (5 min each)
2. ✅ Configure `.env` file
3. ✅ Install dependencies: `pip install -r requirements.txt`
4. ✅ Run backend: `python main.py`
5. ✅ Test endpoints at `http://localhost:8000/docs`
6. ✅ Update frontend to use backend APIs

---

## 🆘 Support

- Alpha Vantage Docs: https://www.alphavantage.co/documentation/
- Finnhub Docs: https://finnhub.io/docs/api
- ExchangeRate Docs: https://www.exchangerate-api.com/docs/
- NewsAPI Docs: https://newsapi.org/docs

**All are FREE and don't require credit cards!** 🎉
