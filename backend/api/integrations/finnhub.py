"""
Finnhub API Integration
Free tier: 60 calls/minute
Docs: https://finnhub.io/docs/api
"""
import httpx
from typing import Dict, Optional, List
from config.settings import settings


class FinnhubClient:
    BASE_URL = "https://finnhub.io/api/v1"

    def __init__(self):
        self.api_key = settings.FINNHUB_API_KEY

    async def get_quote(self, symbol: str) -> Optional[Dict]:
        """Get real-time quote"""
        url = f"{self.BASE_URL}/quote"
        params = {
            "symbol": symbol,
            "token": self.api_key
        }

        async with httpx.AsyncClient() as client:
            response = await client.get(url, params=params)
            data = response.json()

            if data and "c" in data:  # c = current price
                return {
                    "symbol": symbol,
                    "current_price": data.get("c", 0),
                    "change": data.get("d", 0),
                    "percent_change": data.get("dp", 0),
                    "high": data.get("h", 0),
                    "low": data.get("l", 0),
                    "open": data.get("o", 0),
                    "previous_close": data.get("pc", 0),
                    "timestamp": data.get("t", 0)
                }
        return None

    async def get_candles(
        self,
        symbol: str,
        resolution: str = "D",
        from_timestamp: int = None,
        to_timestamp: int = None
    ) -> Optional[List[Dict]]:
        """
        Get candlestick data
        resolution: 1, 5, 15, 30, 60, D, W, M
        """
        url = f"{self.BASE_URL}/stock/candle"
        params = {
            "symbol": symbol,
            "resolution": resolution,
            "from": from_timestamp,
            "to": to_timestamp,
            "token": self.api_key
        }

        async with httpx.AsyncClient() as client:
            response = await client.get(url, params=params)
            data = response.json()

            if data.get("s") == "ok":
                candles = []
                for i in range(len(data["t"])):
                    candles.append({
                        "timestamp": data["t"][i],
                        "open": data["o"][i],
                        "high": data["h"][i],
                        "low": data["l"][i],
                        "close": data["c"][i],
                        "volume": data["v"][i]
                    })
                return candles
        return None

    async def get_company_news(
        self,
        symbol: str,
        from_date: str,
        to_date: str
    ) -> Optional[List[Dict]]:
        """
        Get company news
        from_date/to_date format: YYYY-MM-DD
        """
        url = f"{self.BASE_URL}/company-news"
        params = {
            "symbol": symbol,
            "from": from_date,
            "to": to_date,
            "token": self.api_key
        }

        async with httpx.AsyncClient() as client:
            response = await client.get(url, params=params)
            data = response.json()

            if isinstance(data, list):
                return [
                    {
                        "category": item.get("category"),
                        "datetime": item.get("datetime"),
                        "headline": item.get("headline"),
                        "id": item.get("id"),
                        "image": item.get("image"),
                        "source": item.get("source"),
                        "summary": item.get("summary"),
                        "url": item.get("url")
                    }
                    for item in data[:20]
                ]
        return None

    async def get_market_news(self, category: str = "general") -> Optional[List[Dict]]:
        """
        Get general market news
        category: general, forex, crypto, merger
        """
        url = f"{self.BASE_URL}/news"
        params = {
            "category": category,
            "token": self.api_key
        }

        async with httpx.AsyncClient() as client:
            response = await client.get(url, params=params)
            data = response.json()

            if isinstance(data, list):
                return [
                    {
                        "category": item.get("category"),
                        "datetime": item.get("datetime"),
                        "headline": item.get("headline"),
                        "id": item.get("id"),
                        "image": item.get("image"),
                        "source": item.get("source"),
                        "summary": item.get("summary"),
                        "url": item.get("url")
                    }
                    for item in data[:50]
                ]
        return None


# Create singleton instance
finnhub = FinnhubClient()
