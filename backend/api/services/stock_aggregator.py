"""
Stock Data Aggregator Service
Fetches real-time stock data from free APIs and formats it for frontend
"""
from typing import List, Dict, Optional
import asyncio
from api.integrations.alpha_vantage import alpha_vantage
from api.integrations.finnhub import finnhub


class StockAggregator:
    """Aggregates stock data from multiple free APIs"""

    # Popular stocks available on free APIs
    GLOBAL_STOCKS = [
        # US Tech Giants
        {"symbol": "AAPL", "name": "Apple Inc.", "sector": "Technology"},
        {"symbol": "MSFT", "name": "Microsoft Corporation", "sector": "Technology"},
        {"symbol": "GOOGL", "name": "Alphabet Inc.", "sector": "Technology"},
        {"symbol": "AMZN", "name": "Amazon.com Inc.", "sector": "E-commerce"},
        {"symbol": "META", "name": "Meta Platforms Inc.", "sector": "Technology"},
        {"symbol": "TSLA", "name": "Tesla Inc.", "sector": "Automotive"},
        {"symbol": "NVDA", "name": "NVIDIA Corporation", "sector": "Technology"},

        # Banks
        {"symbol": "JPM", "name": "JPMorgan Chase & Co.", "sector": "Banking"},
        {"symbol": "BAC", "name": "Bank of America Corp", "sector": "Banking"},
        {"symbol": "WFC", "name": "Wells Fargo & Company", "sector": "Banking"},
        {"symbol": "C", "name": "Citigroup Inc.", "sector": "Banking"},

        # Telecom
        {"symbol": "T", "name": "AT&T Inc.", "sector": "Telecommunications"},
        {"symbol": "VZ", "name": "Verizon Communications", "sector": "Telecommunications"},

        # Consumer
        {"symbol": "KO", "name": "The Coca-Cola Company", "sector": "Consumer Goods"},
        {"symbol": "PEP", "name": "PepsiCo Inc.", "sector": "Consumer Goods"},
        {"symbol": "WMT", "name": "Walmart Inc.", "sector": "Retail"},
        {"symbol": "NKE", "name": "Nike Inc.", "sector": "Consumer Goods"},

        # Energy
        {"symbol": "XOM", "name": "Exxon Mobil Corporation", "sector": "Energy"},
        {"symbol": "CVX", "name": "Chevron Corporation", "sector": "Energy"},

        # Healthcare
        {"symbol": "JNJ", "name": "Johnson & Johnson", "sector": "Healthcare"},
        {"symbol": "PFE", "name": "Pfizer Inc.", "sector": "Healthcare"},

        # Finance
        {"symbol": "V", "name": "Visa Inc.", "sector": "Financial Services"},
        {"symbol": "MA", "name": "Mastercard Inc.", "sector": "Financial Services"},
    ]

    async def fetch_stock_quote(self, symbol: str) -> Optional[Dict]:
        """Fetch quote from Finnhub (faster, more quota)"""
        try:
            quote = await finnhub.get_quote(symbol)
            if quote:
                return {
                    "ticker": quote["symbol"],
                    "lastPrice": quote["current_price"],
                    "change": quote["change"],
                    "changePercent": quote["percent_change"],
                    "high": quote["high"],
                    "low": quote["low"],
                    "open": quote["open"],
                    "previousClose": quote["previous_close"],
                }
            return None
        except Exception as e:
            print(f"Error fetching {symbol} from Finnhub: {e}")
            return None

    async def fetch_all_stocks(self, limit: int = 20) -> List[Dict]:
        """Fetch multiple stock quotes in parallel"""
        stocks_to_fetch = self.GLOBAL_STOCKS[:limit]

        # Create tasks for parallel fetching
        tasks = [
            self.fetch_stock_quote(stock["symbol"])
            for stock in stocks_to_fetch
        ]

        # Fetch all in parallel
        results = await asyncio.gather(*tasks, return_exceptions=True)

        # Combine with metadata and filter out failures
        stocks = []
        for i, result in enumerate(results):
            if result and not isinstance(result, Exception):
                stock_info = stocks_to_fetch[i]
                stock_data = {
                    **result,
                    "name": stock_info["name"],
                    "sector": stock_info["sector"],
                    "volume": 0,  # Finnhub doesn't provide volume in quote
                    "bid": result["lastPrice"] * 0.999,  # Estimate
                    "ask": result["lastPrice"] * 1.001,  # Estimate
                    "spread": result["lastPrice"] * 0.002,
                    "liquidity": "high",
                    "sparkline": self._generate_sparkline(
                        result["lastPrice"],
                        result["change"]
                    )
                }
                stocks.append(stock_data)

        return stocks

    def _generate_sparkline(self, current_price: float, change: float) -> List[float]:
        """Generate a simple sparkline based on current price and change"""
        # Create 7 data points showing trend
        start_price = current_price - change
        step = change / 6

        sparkline = []
        for i in range(7):
            price = start_price + (step * i)
            # Add some randomness
            price += (price * 0.001 * (i % 3 - 1))
            sparkline.append(round(price, 2))

        return sparkline

    async def get_stock_details(self, symbol: str) -> Optional[Dict]:
        """Get detailed stock information"""
        quote = await self.fetch_stock_quote(symbol)

        if quote:
            # Find stock metadata
            stock_meta = next(
                (s for s in self.GLOBAL_STOCKS if s["symbol"] == symbol),
                {"name": symbol, "sector": "Unknown"}
            )

            return {
                **quote,
                "name": stock_meta["name"],
                "sector": stock_meta["sector"],
                "bid": quote["lastPrice"] * 0.999,
                "ask": quote["lastPrice"] * 1.001,
                "spread": quote["lastPrice"] * 0.002,
                "liquidity": "high",
                "sparkline": self._generate_sparkline(
                    quote["lastPrice"],
                    quote["change"]
                )
            }

        return None

    async def get_candlestick_data(
        self,
        symbol: str,
        from_timestamp: int,
        to_timestamp: int
    ) -> Optional[List[Dict]]:
        """Get candlestick/OHLC data"""
        try:
            candles = await finnhub.get_candles(
                symbol,
                resolution="D",
                from_timestamp=from_timestamp,
                to_timestamp=to_timestamp
            )

            if candles:
                return [
                    {
                        "date": candle["timestamp"],
                        "open": candle["open"],
                        "high": candle["high"],
                        "low": candle["low"],
                        "close": candle["close"],
                        "volume": candle["volume"]
                    }
                    for candle in candles
                ]

            return None
        except Exception as e:
            print(f"Error fetching candlestick data for {symbol}: {e}")
            return None


# Create singleton instance
stock_aggregator = StockAggregator()
