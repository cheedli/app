"""
Forex/Currency exchange endpoints
"""
from fastapi import APIRouter, HTTPException
from api.integrations.exchangerate import exchangerate
from data.cache import cache
from config.settings import settings

router = APIRouter()


@router.get("/rates")
async def get_exchange_rates(base: str = "TND"):
    """Get current exchange rates"""
    cache_key = f"forex:rates:{base}"
    cached = cache.get(cache_key)

    if cached:
        return cached

    try:
        rates = await exchangerate.get_latest_rates(base)

        if not rates:
            raise HTTPException(
                status_code=503,
                detail="Unable to fetch exchange rates"
            )

        cache.set(cache_key, rates, settings.CACHE_TTL_FOREX)
        return rates

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/rates/tnd")
async def get_tnd_rates():
    """Get TND to major currencies"""
    cache_key = "forex:tnd:major"
    cached = cache.get(cache_key)

    if cached:
        return cached

    try:
        rates = await exchangerate.get_tnd_to_major_currencies()

        if not rates:
            raise HTTPException(
                status_code=503,
                detail="Unable to fetch TND rates"
            )

        cache.set(cache_key, rates, settings.CACHE_TTL_FOREX)
        return rates

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/convert")
async def convert_currency(
    from_currency: str,
    to_currency: str,
    amount: float = 1.0
):
    """Convert between currencies"""
    cache_key = f"forex:convert:{from_currency}:{to_currency}:{amount}"
    cached = cache.get(cache_key)

    if cached:
        return cached

    try:
        result = await exchangerate.convert_currency(
            from_currency,
            to_currency,
            amount
        )

        if not result:
            raise HTTPException(
                status_code=503,
                detail="Unable to convert currency"
            )

        cache.set(cache_key, result, settings.CACHE_TTL_FOREX)
        return result

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
