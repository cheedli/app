# InvestIQ - Judges README

InvestIQ is an AI-powered BVMT (Bourse de Tunis) trading assistant that fully implements the IHEC-CODELAB 2.0 cahier des charges. All core modules and bonuses are delivered, and the dashboard is fully dynamic: every page is powered by backend APIs and ML/NLP models (no static mock data in production). Any module that looks "static" in the UI is actually computed from live endpoints and model outputs.

## Quick Start (Local)
1. Initialize the database: `cd backend` then `python setup_db.py`.
2. Start the backend API: `cd backend`, `source venv/bin/activate`, then `python main.py` (API at `http://localhost:8000`).
3. Start the frontend: `cd front`, `npm install`, then `npm run dev` (UI at `http://localhost:5173`).

## Modules (Per Cahier des Charges)

### Module 1 - Prevision (prix + liquidite)
- J+1 to J+5 price forecasts with confidence intervals.
- Direction (hausse/baisse) with confidence and trading signal (ACHAT/CONSERVER/VENTE).
- Liquidity probability and execution-readiness indicators.
- Model pipeline wired end-to-end (feature engineering -> model inference -> API -> UI), with XGBoost models loaded from `backend/models/xgboost_models.pkl` and chart-ready endpoints.
- Forecast dashboards, comparison views, and performance/backtest endpoints.

### Module 2 - Sentiment (NLP)
- Multi-source news ingestion, company matching, and daily aggregated sentiment per company.
- Multilingual French and Arabic sentiment analysis with phrase-level explainability.
- Dynamic sentiment endpoints for articles, daily scores, and per-company views.

### Module 3 - Anomalies (Surveillance de marche)
- Detects volume spikes and abnormal price moves with severity scoring (low -> critical).
- Random Forest model for anomaly detection with rich analytics and alerts.
- Dynamic anomaly feeds, stats, and visualizations in the dashboard.

### Module 4 - Decision & Portefeuille

## Bonuses and Extras Delivered
- Market overview with heatmaps, gainers/losers, and signal summaries.
- Asset analysis with technical indicators (MA, RSI, support/resistance, volatility, volume ratios).
- Backtest lab for strategy validation and historical simulation.
- Alerts & monitoring workflows (anomaly, sentiment shift, liquidity drop, drawdown).
- News feed with sentiment badges and drill-down explanations.
- AI Lab to explore model behavior and robustness.
- Compliance/reporting views.
- Chart-ready JSON across all analytics endpoints.
- Multilingual UI (FR/AR/EN) with a clean, responsive dashboard.

## Sentiment Analysis - Models, Rationale, and Pipeline
We used two specialized transformer models to match the BVMT context where financial news is mostly French and Arabic.

- French model: `bardsai/finance-sentiment-fr-base`.
- Arabic model: `TunBERT`.

Why these choices:
- The French model is finance-domain specific, capturing positive/negative cues in financial language better than generic sentiment models.
- TunBERT is trained on Arabic (including Tunisian usage), improving sentiment detection for local phrasing versus generic multilingual models.

What we do before inference (end-to-end pipeline):
- Data collection from BVMT/local news sources and APIs.
- Cleaning and normalization (HTML removal, deduplication, punctuation/diacritics handling).
- Language routing (French vs Arabic) to select the right model.
- Company and ticker matching to link articles to BVMT equities.
- Phrase segmentation for explainability and article-level aggregation.
- Daily aggregation per company for dashboard trends.

## Dynamic Data & Model-Driven UI
- No static modules: each card, chart, and table is fed by live API endpoints.
- All analytics are computed from the database or model inference outputs.
- Chart-ready endpoints ensure the UI renders real signals, not placeholder data.

## Data Coverage
- Period: 2022-2025.
- Records: 519,382 trading rows.
- Universe: 702 BVMT tickers.
- Core forecasting focus: 8 high-liquidity stocks (AMEN BANK, ATTIJARI BANK, DELICE HOLDING, ICF, BIAT, SMART TUNISIE, CITY CARS, UIB).

## ML/AI Models (Summary)
- Forecasting: XGBoost regressors/classifiers for price, direction, and liquidity.
- Anomaly detection: Random Forest Classifier with severity scoring and feature analysis.
- Sentiment: `bardsai/finance-sentiment-fr-base` (FR) + TunBERT (AR) with phrase-level explanations.

## API Highlights (Key Endpoints)
- Forecast: `GET /api/forecast/{ticker}`
- Forecast chart data: `GET /api/viz/forecast/chart/{ticker}`
- Universe: `GET /api/universe`
- Anomalies (recent): `GET /api/anomaly/detect/recent`
- Anomalies by ticker: `GET /api/anomaly/detect/ticker/{ticker}`
- Sentiment news: `GET /api/sentiment/news`
- Sentiment daily scores: `GET /api/sentiment/daily-scores`
- Market heatmap: `GET /api/viz/market/heatmap`
- Ticker analytics: `GET /api/viz/ticker/{ticker}/analytics`
- Signals summary: `GET /api/viz/signals/summary`

## Project Structure
- `backend/` FastAPI backend, models, services, data ingestion
- `data/` BVMT historical datasets and SQLite DB
- `front/` React + TypeScript dashboard
- `IMPLEMENTATION_SUMMARY.md` technical build summary

## Demo Flow for Judges
1. Market Overview (heatmap + signals)
2. Anomaly Detection (recent anomalies with severity)
3. Forecast (J+1 to J+5 predictions + confidence)
4. Sentiment (news + daily sentiment by company)
