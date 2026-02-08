from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import uvicorn

from config.settings import settings
from api.routes import stocks, market, news, forex, portfolio, status, decision, sentiment, backtest, market_data, backtest_real, compliance, forecast_enhanced, anomaly, anomaly_viz, visualizations

# Create FastAPI app
app = FastAPI(
    title="InvestIQ API",
    description="Backend API for Tunisian stock market trading assistant",
    version="1.0.0",
    debug=settings.DEBUG
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(stocks.router, prefix="/api/stocks", tags=["Stocks"])
app.include_router(market.router, prefix="/api/market", tags=["Market"])
app.include_router(market_data.router, prefix="/api/market-data", tags=["Market Data (Real)"])
app.include_router(news.router, prefix="/api/news", tags=["News"])
app.include_router(sentiment.router, prefix="/api/sentiment", tags=["Sentiment Analysis"])
app.include_router(forex.router, prefix="/api/forex", tags=["Forex"])
app.include_router(portfolio.router, prefix="/api/portfolio", tags=["Portfolio (Mock)"])
app.include_router(decision.router, prefix="/api/decision", tags=["Decision & Portfolio"])
app.include_router(status.router, prefix="/api", tags=["Status"])
app.include_router(backtest.router, prefix="/api/backtest", tags=["Backtesting (Mock)"])
app.include_router(backtest_real.router, prefix="/api/backtest-real", tags=["Backtesting (Real Data)"])
app.include_router(compliance.router, prefix="/api/compliance", tags=["Compliance"])
app.include_router(forecast_enhanced.router, prefix="/api", tags=["Price Forecasting"])
app.include_router(anomaly.router, prefix="/api/anomaly", tags=["Anomaly Detection"])
app.include_router(anomaly_viz.router, prefix="/api/anomaly/viz", tags=["Anomaly Visualizations"])
app.include_router(visualizations.router, prefix="/api/viz", tags=["Market Analytics"])


@app.get("/")
async def root():
    """Health check endpoint"""
    return {
        "status": "online",
        "message": "InvestIQ API",
        "version": "1.0.0"
    }


@app.get("/health")
async def health():
    """Detailed health check"""
    return {
        "status": "healthy",
        "services": {
            "api": "operational",
            "csv_data": "available",
            "external_apis": "configured"
        }
    }


if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host=settings.HOST,
        port=settings.PORT,
        reload=settings.DEBUG
    )
