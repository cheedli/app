# Backend Setup Guide

## 📁 Project Structure

```
backend/
├── api/
│   ├── integrations/          # External API clients
│   │   ├── alpha_vantage.py   # Stock data (free: 25 req/day)
│   │   ├── finnhub.py         # Stock & news (free: 60 req/min)
│   │   ├── exchangerate.py    # Forex (free: 1,500 req/month)
│   │   └── newsapi.py         # News (free: 100 req/day)
│   └── routes/                # API endpoints
│       ├── stocks.py          # Tunisian stocks from CSV
│       ├── market.py          # Market overview
│       ├── forex.py           # Currency exchange
│       ├── news.py            # News aggregation
│       └── portfolio.py       # Portfolio management
├── config/
│   └── settings.py            # Configuration
├── data/
│   ├── csv_loader.py          # Load Tunisian stock CSVs
│   └── cache.py               # In-memory caching
├── main.py                    # FastAPI app entry
├── requirements.txt           # Python dependencies
├── .env.example              # Environment template
├── README.md                 # General info
├── API_GUIDE.md              # Complete API guide
└── SETUP.md                  # This file
```

---

## 🚀 Quick Start (5 minutes)

### 1. Get Free API Keys (No credit card needed!)

**4 Free APIs to sign up for:**

| API | URL | Free Tier |
|-----|-----|-----------|
| Alpha Vantage | https://www.alphavantage.co/support/#api-key | 25 req/day |
| Finnhub | https://finnhub.io/register | 60 req/min |
| ExchangeRate-API | https://www.exchangerate-api.com/ | 1,500 req/month |
| NewsAPI | https://newsapi.org/register | 100 req/day |

**Time: ~2 minutes each = 8 minutes total**

### 2. Setup Backend

```bash
# Navigate to backend
cd backend

# Create .env file from example
cp .env.example .env

# Edit .env and add your API keys
nano .env  # or use your favorite editor
```

**Your .env should look like**:
```env
ALPHA_VANTAGE_API_KEY=ABC123XYZ
FINNHUB_API_KEY=DEF456UVW
EXCHANGERATE_API_KEY=GHI789RST
NEWSAPI_KEY=JKL012MNO
```

### 3. Install Dependencies

```bash
# Create virtual environment
python -m venv venv

# Activate it
source venv/bin/activate  # Mac/Linux
# OR
venv\Scripts\activate     # Windows

# Install packages
pip install -r requirements.txt
```

### 4. Run Backend

```bash
python main.py
```

**Output should show**:
```
INFO:     Uvicorn running on http://0.0.0.0:8000
✓ Loaded ilboursa data: XXXX rows
✓ Loaded BVMT news: XXXX rows
✓ Loaded Tustex data: XXXX rows
```

### 5. Test It!

Open browser: **http://localhost:8000/docs**

You'll see interactive API documentation!

---

## 📊 What Data You Can Get (FREE!)

### ✅ From Free APIs:

| Data Type | Source | Frontend Use |
|-----------|--------|--------------|
| **Exchange Rates** | ExchangeRate-API | Currency conversion (TND/USD/EUR) |
| **Global Stock Prices** | Alpha Vantage, Finnhub | Reference prices, charts |
| **Financial News** | NewsAPI | News feed, sentiment analysis |
| **Market Headlines** | Finnhub | Breaking news alerts |
| **Forex Rates** | Alpha Vantage | Real-time currency data |

### 📁 From Your CSV Files:

| Data Type | CSV File | Frontend Use |
|-----------|----------|--------------|
| **Tunisian Stocks** | ilboursa_full_*.csv | BIAT, ATTIJARI, etc. |
| **BVMT News** | bvmt_actualites_*.csv | Local market news |
| **Tustex Data** | tustex_bourse_tunis.csv | Stock exchange data |

---

## 🔌 API Endpoints

### **Health Check**
```bash
GET /                  # Basic health check
GET /health            # Detailed health status
```

### **Stocks** (from CSV)
```bash
GET /api/stocks                    # List all Tunisian stocks
GET /api/stocks/{ticker}           # Get stock details
GET /api/stocks/{ticker}/history   # Historical data (30 days)
```

### **Market**
```bash
GET /api/market/overview           # Market statistics
GET /api/market/tunindex           # TUNINDEX data
```

### **Forex** (ExchangeRate-API)
```bash
GET /api/forex/rates               # All exchange rates
GET /api/forex/rates/tnd           # TND to major currencies
GET /api/forex/convert?from_currency=TND&to_currency=USD&amount=100
```

### **News** (CSV + APIs)
```bash
GET /api/news?source=all&limit=20          # All news
GET /api/news?source=csv&ticker=BIAT       # CSV news for ticker
GET /api/news/market?category=general      # Market news
GET /api/news/financial?query=stocks       # Financial news
```

### **Portfolio**
```bash
GET /api/portfolio                 # Get portfolio (mock)
POST /api/portfolio/analyze        # Analyze portfolio
```

---

## 🎯 Example Usage

### Test with curl:

```bash
# Get all Tunisian stocks
curl http://localhost:8000/api/stocks

# Get BIAT stock details
curl http://localhost:8000/api/stocks/BIAT

# Get TND exchange rates
curl http://localhost:8000/api/forex/rates/tnd

# Get news
curl http://localhost:8000/api/news?source=all&limit=10

# Convert currency
curl "http://localhost:8000/api/forex/convert?from_currency=TND&to_currency=USD&amount=100"
```

### Test with browser:

- Interactive API docs: http://localhost:8000/docs
- Alternative docs: http://localhost:8000/redoc

---

## 🔧 Connect to Frontend

In your React frontend ([front/src/App.tsx](../front/src/App.tsx)):

```typescript
// Update API base URL
const API_URL = 'http://localhost:8000/api';

// Example: Fetch stocks
async function fetchStocks() {
  const response = await fetch(`${API_URL}/stocks`);
  const data = await response.json();
  console.log(data);
}

// Example: Get exchange rates
async function getExchangeRates() {
  const response = await fetch(`${API_URL}/forex/rates/tnd`);
  const rates = await response.json();
  console.log('TND to USD:', rates.rates.USD);
}

// Example: Get news
async function getNews() {
  const response = await fetch(`${API_URL}/news?source=all&limit=20`);
  const news = await response.json();
  console.log(news.articles);
}
```

---

## 📈 Performance & Caching

The backend implements smart caching to maximize free API limits:

| Endpoint | Cache Duration | Reason |
|----------|---------------|---------|
| Stocks | 15 minutes | Tunisian market not high-frequency |
| Forex | 1 hour | Exchange rates stable intraday |
| News | 30 minutes | News doesn't change every minute |

**Benefits**:
- Reduces API calls by 80-90%
- Faster response times
- Stay within free tier limits

---

## 🐛 Troubleshooting

### "Module not found" errors
```bash
# Make sure you're in virtual environment
source venv/bin/activate

# Reinstall dependencies
pip install -r requirements.txt
```

### "Unable to load CSV files"
```bash
# Check CSV paths in .env
CSV_PATH_ILBOURSA=../ilboursa_full_2013_2026.csv
CSV_PATH_BVMT=../bvmt_actualites_2019-01-01_2026-02-07.csv
CSV_PATH_TUSTEX=../tustex_bourse_tunis.csv

# Make sure paths are correct relative to backend/
```

### API returns empty data
```bash
# Check if API keys are set correctly
cat .env

# Make sure no quotes around keys in .env
# GOOD: ALPHA_VANTAGE_API_KEY=ABC123
# BAD:  ALPHA_VANTAGE_API_KEY="ABC123"
```

### CORS errors in frontend
```bash
# Update CORS_ORIGINS in .env
CORS_ORIGINS=http://localhost:5173,http://localhost:3000

# Restart backend after changing .env
```

---

## 📚 Additional Resources

- [API_GUIDE.md](./API_GUIDE.md) - Complete API documentation
- [README.md](./README.md) - Architecture overview
- FastAPI docs: http://localhost:8000/docs
- Alpha Vantage: https://www.alphavantage.co/documentation/
- Finnhub: https://finnhub.io/docs/api
- ExchangeRate-API: https://www.exchangerate-api.com/docs/
- NewsAPI: https://newsapi.org/docs

---

## ✅ Checklist

- [ ] Got all 4 API keys
- [ ] Created .env file with keys
- [ ] Installed dependencies
- [ ] Backend running on http://localhost:8000
- [ ] Can access http://localhost:8000/docs
- [ ] CSV files loading successfully
- [ ] Tested at least one endpoint
- [ ] Ready to connect frontend!

---

## 🎉 You're Done!

Your backend is now ready with **4 free APIs** integrated:
- ✅ Stock data (Alpha Vantage, Finnhub)
- ✅ Exchange rates (ExchangeRate-API)
- ✅ News (NewsAPI, Finnhub)
- ✅ Your local Tunisian market data (CSV)

**Total cost: $0** 💰

Next: Connect your React frontend to these endpoints!
