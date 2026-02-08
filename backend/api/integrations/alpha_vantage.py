"""
Alpha Vantage API Integration
Free tier: 25 requests/day
Docs: https://www.alphavantage.co/documentation/
"""
import httpx
from typing import Dict, Optional, List
from config.settings import settings


class AlphaVantageClient:
    BASE_URL = "https://www.alphavantage.co/query"

    def __init__(self):
        self.api_key = settings.ALPHA_VANTAGE_API_KEY

    async def get_quote(self, symbol: str) -> Optional[Dict]:
        """Get real-time quote for a symbol"""
        params = {
            "function": "GLOBAL_QUOTE",
            "symbol": symbol,
            "apikey": self.api_key
        }

        async with httpx.AsyncClient() as client:
            response = await client.get(self.BASE_URL, params=params)
            data = response.json()

            if "Global Quote" in data:
                quote = data["Global Quote"]
                return {
                    "symbol": quote.get("01. symbol"),
                    "price": float(quote.get("05. price", 0)),
                    "change": float(quote.get("09. change", 0)),
                    "change_percent": quote.get("10. change percent", "0%").rstrip("%"),
                    "volume": int(quote.get("06. volume", 0)),
                    "latest_trading_day": quote.get("07. latest trading day")
                }
        return None

    async def get_intraday(self, symbol: str, interval: str = "5min") -> Optional[List[Dict]]:
        """Get intraday time series data"""
        params = {
            "function": "TIME_SERIES_INTRADAY",
            "symbol": symbol,
            "interval": interval,
            "apikey": self.api_key
        }

        async with httpx.AsyncClient() as client:
            response = await client.get(self.BASE_URL, params=params)
            data = response.json()

            time_series_key = f"Time Series ({interval})"
            if time_series_key in data:
                return [
                    {
                        "timestamp": timestamp,
                        "open": float(values["1. open"]),
                        "high": float(values["2. high"]),
                        "low": float(values["3. low"]),
                        "close": float(values["4. close"]),
                        "volume": int(values["5. volume"])
                    }
                    for timestamp, values in list(data[time_series_key].items())[:50]
                ]
        return None

    async def get_daily(self, symbol: str, outputsize: str = "compact") -> Optional[List[Dict]]:
        """Get daily time series data"""
        params = {
            "function": "TIME_SERIES_DAILY",
            "symbol": symbol,
            "outputsize": outputsize,  # compact=100 days, full=20+ years
            "apikey": self.api_key
        }

        async with httpx.AsyncClient() as client:
            response = await client.get(self.BASE_URL, params=params)
            data = response.json()

            if "Time Series (Daily)" in data:
                return [
                    {
                        "date": date,
                        "open": float(values["1. open"]),
                        "high": float(values["2. high"]),
                        "low": float(values["3. low"]),
                        "close": float(values["4. close"]),
                        "volume": int(values["5. volume"])
                    }
                    for date, values in list(data["Time Series (Daily)"].items())[:100]
                ]
        return None

    async def get_forex_rate(self, from_currency: str, to_currency: str) -> Optional[Dict]:
        """Get currency exchange rate"""
        params = {
            "function": "CURRENCY_EXCHANGE_RATE",
            "from_currency": from_currency,
            "to_currency": to_currency,
            "apikey": self.api_key
        }

        async with httpx.AsyncClient() as client:
            response = await client.get(self.BASE_URL, params=params)
            data = response.json()

            if "Realtime Currency Exchange Rate" in data:
                rate_data = data["Realtime Currency Exchange Rate"]
                return {
                    "from_currency": rate_data.get("1. From_Currency Code"),
                    "to_currency": rate_data.get("3. To_Currency Code"),
                    "rate": float(rate_data.get("5. Exchange Rate", 0)),
                    "last_refreshed": rate_data.get("6. Last Refreshed")
                }
        return None


# Create singleton instance
alpha_vantage = AlphaVantageClient()
