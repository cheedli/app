"""
ExchangeRate-API Integration
Free tier: 1,500 requests/month
Docs: https://www.exchangerate-api.com/docs/
"""
import httpx
from typing import Dict, Optional
from config.settings import settings


class ExchangeRateClient:
    BASE_URL = "https://v6.exchangerate-api.com/v6"

    def __init__(self):
        self.api_key = settings.EXCHANGERATE_API_KEY

    async def get_latest_rates(self, base_currency: str = "USD") -> Optional[Dict]:
        """Get latest exchange rates"""
        url = f"{self.BASE_URL}/{self.api_key}/latest/{base_currency}"

        async with httpx.AsyncClient() as client:
            response = await client.get(url)
            data = response.json()

            if data.get("result") == "success":
                return {
                    "base": data.get("base_code"),
                    "last_updated": data.get("time_last_update_utc"),
                    "rates": data.get("conversion_rates", {})
                }
        return None

    async def convert_currency(
        self,
        from_currency: str,
        to_currency: str,
        amount: float = 1.0
    ) -> Optional[Dict]:
        """Convert currency"""
        url = f"{self.BASE_URL}/{self.api_key}/pair/{from_currency}/{to_currency}/{amount}"

        async with httpx.AsyncClient() as client:
            response = await client.get(url)
            data = response.json()

            if data.get("result") == "success":
                return {
                    "from": from_currency,
                    "to": to_currency,
                    "rate": data.get("conversion_rate"),
                    "amount": amount,
                    "converted_amount": data.get("conversion_result"),
                    "last_updated": data.get("time_last_update_utc")
                }
        return None

    async def get_tnd_rates(self) -> Optional[Dict]:
        """Get TND exchange rates (Tunisian Dinar)"""
        return await self.get_latest_rates("TND")

    async def get_tnd_to_major_currencies(self) -> Optional[Dict]:
        """Get TND conversion to major currencies"""
        rates = await self.get_latest_rates("TND")

        if rates:
            major_currencies = ["USD", "EUR", "GBP", "JPY", "CHF"]
            return {
                "base": "TND",
                "last_updated": rates["last_updated"],
                "rates": {
                    currency: rates["rates"].get(currency)
                    for currency in major_currencies
                    if currency in rates["rates"]
                }
            }
        return None


# Create singleton instance
exchangerate = ExchangeRateClient()
