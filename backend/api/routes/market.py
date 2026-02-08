"""
Market overview endpoints
"""
from fastapi import APIRouter, HTTPException
from data.csv_loader import csv_loader
from data.cache import cache
from config.settings import settings

router = APIRouter()


@router.get("/overview")
async def get_market_overview():
    """Get market overview and statistics"""
    cache_key = "market:overview"
    cached = cache.get(cache_key)

    if cached:
        return cached

    try:
        overview = csv_loader.get_market_overview()
        cache.set(cache_key, overview, settings.CACHE_TTL_STOCKS)
        return overview

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/tunindex")
async def get_tunindex():
    """Get TUNINDEX data (mock for now, as it's not in CSV)"""
    cache_key = "market:tunindex"
    cached = cache.get(cache_key)

    if cached:
        return cached

    # Mock TUNINDEX data - replace with real data if available
    result = {
        "name": "TUNINDEX",
        "value": 8247.36,
        "change": 101.23,
        "change_percent": 1.24,
        "volume": 2456789,
        "message": "Mock data - integrate with real TUNINDEX API if available"
    }

    cache.set(cache_key, result, settings.CACHE_TTL_STOCKS)
    return result
