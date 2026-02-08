"""
Status and data source information endpoint
"""
from fastapi import APIRouter

router = APIRouter()


@router.get("/sources")
async def get_data_sources():
    """Get information about where each data type comes from"""
    return {
        "dynamic_data": {
            "stocks": {
                "source": "Finnhub API (real-time)",
                "description": "Real-time stock quotes for 20+ major US stocks",
                "update_frequency": "Every 15 minutes (cached)",
                "endpoint": "/api/stocks/",
                "examples": [
                    "/api/stocks/?limit=10",
                    "/api/stocks/AAPL",
                    "/api/stocks/MSFT/history"
                ]
            },
            "forex": {
                "source": "ExchangeRate-API",
                "description": "Real-time currency exchange rates",
                "update_frequency": "Every hour (cached)",
                "endpoint": "/api/forex/rates",
                "examples": [
                    "/api/forex/rates/tnd",
                    "/api/forex/convert?from_currency=TND&to_currency=USD&amount=100"
                ]
            },
            "news": {
                "source": "NewsAPI + Finnhub",
                "description": "Financial news and headlines",
                "update_frequency": "Every 30 minutes (cached)",
                "endpoint": "/api/news",
                "examples": [
                    "/api/news?source=api&limit=20",
                    "/api/news/market",
                    "/api/news/financial?query=tech stocks"
                ]
            }
        },
        "static_data": {
            "portfolio": {
                "source": "Mock data (static)",
                "description": "Portfolio data - needs database integration",
                "endpoint": "/api/portfolio"
            },
            "predictions": {
                "source": "Not implemented",
                "description": "Requires custom ML models (LSTM, etc.)",
                "status": "TODO"
            },
            "sentiment_analysis": {
                "source": "Not implemented",
                "description": "Requires custom NLP model",
                "status": "TODO"
            }
        },
        "local_data": {
            "tunisian_news": {
                "source": "CSV files (ilboursa, BVMT, tustex)",
                "description": "Historical Tunisian market news",
                "records": "~420 articles",
                "endpoint": "/api/news?source=csv"
            }
        },
        "free_api_limits": {
            "Alpha Vantage": "25 requests/day",
            "Finnhub": "60 requests/minute (unlimited daily)",
            "ExchangeRate-API": "1,500 requests/month",
            "NewsAPI": "100 requests/day"
        },
        "note": "All dynamic endpoints are cached to maximize free API quotas"
    }
