"""
Stock data endpoints - DYNAMIC data from free APIs
"""
from fastapi import APIRouter, HTTPException, Query
from typing import List, Optional
from data.cache import cache
from config.settings import settings
from api.services.stock_aggregator import stock_aggregator
import time

router = APIRouter()


@router.get("/")
async def get_all_stocks(limit: int = Query(20, ge=1, le=50)):
    """Get list of all available stocks with real-time data from APIs"""
    cache_key = f"stocks:all:{limit}"
    cached = cache.get(cache_key)

    if cached:
        return cached

    try:
        stocks = await stock_aggregator.fetch_all_stocks(limit=limit)

        result = {
            "total": len(stocks),
            "stocks": stocks,
            "source": "Finnhub API (real-time)",
            "timestamp": int(time.time())
        }

        cache.set(cache_key, result, settings.CACHE_TTL_STOCKS)
        return result

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/{ticker}")
async def get_stock_details(ticker: str):
    """Get details for a specific stock from API"""
    cache_key = f"stock:{ticker.upper()}"
    cached = cache.get(cache_key)

    if cached:
        return cached

    try:
        ticker_upper = ticker.upper()
        data = await stock_aggregator.get_stock_details(ticker_upper)

        if not data:
            raise HTTPException(
                status_code=404,
                detail=f"Stock {ticker} not found or API limit reached"
            )

        result = {
            **data,
            "source": "Finnhub API",
            "timestamp": int(time.time())
        }

        cache.set(cache_key, result, settings.CACHE_TTL_STOCKS)
        return result

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/{ticker}/history")
async def get_stock_history(
    ticker: str,
    days: int = Query(30, ge=1, le=365)
):
    """Get historical candlestick data for a stock"""
    cache_key = f"stock:{ticker.upper()}:history:{days}"
    cached = cache.get(cache_key)

    if cached:
        return cached

    try:
        ticker_upper = ticker.upper()

        # Calculate timestamps
        to_timestamp = int(time.time())
        from_timestamp = to_timestamp - (days * 24 * 60 * 60)

        data = await stock_aggregator.get_candlestick_data(
            ticker_upper,
            from_timestamp,
            to_timestamp
        )

        if not data:
            raise HTTPException(
                status_code=404,
                detail=f"No history found for {ticker} or API limit reached"
            )

        result = {
            "ticker": ticker_upper,
            "days": days,
            "data": data,
            "source": "Finnhub API",
            "timestamp": int(time.time())
        }

        cache.set(cache_key, result, settings.CACHE_TTL_STOCKS)
        return result

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/available/symbols")
async def get_available_symbols():
    """Get list of available stock symbols"""
    symbols = [
        {
            "symbol": stock["symbol"],
            "name": stock["name"],
            "sector": stock["sector"]
        }
        for stock in stock_aggregator.GLOBAL_STOCKS
    ]

    return {
        "total": len(symbols),
        "symbols": symbols,
        "note": "These stocks have real-time data from Finnhub API"
    }
