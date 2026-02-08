"""
Market Data API Routes
Real stock prices, TUNINDEX, gainers/losers
"""

from fastapi import APIRouter, Query
from typing import Optional
from pathlib import Path

from services.stock_data_loader import get_stock_loader

router = APIRouter()

# Initialize service
BASE_DIR = Path(__file__).parent.parent.parent.parent
stock_loader = None


def init_stock_loader():
    """Lazy initialization"""
    global stock_loader
    if stock_loader is None:
        stock_loader = get_stock_loader(BASE_DIR / "data")


@router.get("/tunindex")
async def get_tunindex():
    """Get TUNINDEX value and change"""
    init_stock_loader()

    index_data = stock_loader.calculate_tunindex()

    return {
        "success": True,
        "data": index_data
    }


@router.get("/summary")
async def get_market_summary():
    """Get overall market summary"""
    init_stock_loader()

    summary = stock_loader.get_market_summary()

    return {
        "success": True,
        "data": summary
    }


@router.get("/latest-prices")
async def get_latest_prices(limit: int = Query(50, description="Number of stocks")):
    """Get latest prices for all stocks"""
    init_stock_loader()

    prices = stock_loader.get_latest_prices(limit=limit)

    return {
        "success": True,
        "total": len(prices),
        "data": prices
    }


@router.get("/top-gainers")
async def get_top_gainers(limit: int = Query(10, description="Number of stocks")):
    """Get top gaining stocks"""
    init_stock_loader()

    gainers = stock_loader.get_top_gainers(limit=limit)

    return {
        "success": True,
        "total": len(gainers),
        "data": gainers
    }


@router.get("/top-losers")
async def get_top_losers(limit: int = Query(10, description="Number of stocks")):
    """Get top losing stocks"""
    init_stock_loader()

    losers = stock_loader.get_top_losers(limit=limit)

    return {
        "success": True,
        "total": len(losers),
        "data": losers
    }


@router.get("/most-traded")
async def get_most_traded(
    limit: int = Query(10, description="Number of stocks"),
    by: str = Query("capital", description="Sort by 'capital' or 'volume'")
):
    """Get most traded stocks"""
    init_stock_loader()

    traded = stock_loader.get_most_traded(limit=limit, by=by)

    return {
        "success": True,
        "total": len(traded),
        "data": traded
    }


@router.get("/stock/{code}/history")
async def get_stock_history(
    code: str,
    start_date: Optional[str] = Query(None, description="Start date (YYYY-MM-DD)"),
    end_date: Optional[str] = Query(None, description="End date (YYYY-MM-DD)"),
    limit: int = Query(365, description="Maximum records")
):
    """Get historical data for a specific stock"""
    init_stock_loader()

    history = stock_loader.get_stock_history(
        code=code,
        start_date=start_date,
        end_date=end_date,
        limit=limit
    )

    return {
        "success": True,
        "code": code,
        "total": len(history),
        "data": history
    }


@router.get("/stocks/search")
async def search_stocks(q: str = Query(..., description="Search query")):
    """Search stocks by name or code"""
    init_stock_loader()

    all_stocks = stock_loader.get_latest_prices(limit=1000)

    q_lower = q.lower()
    results = [
        s for s in all_stocks
        if q_lower in s['name'].lower() or q_lower in s['code'].lower()
    ]

    return {
        "success": True,
        "query": q,
        "total": len(results),
        "data": results[:20]  # Limit to 20 results
    }
