"""
NewsAPI Integration
Free tier: 100 requests/day, 1 month history
Docs: https://newsapi.org/docs
"""
import httpx
from typing import Dict, Optional, List
from config.settings import settings


class NewsAPIClient:
    BASE_URL = "https://newsapi.org/v2"

    def __init__(self):
        self.api_key = settings.NEWSAPI_KEY

    async def get_everything(
        self,
        query: str = None,
        sources: str = None,
        language: str = "en",
        sort_by: str = "publishedAt",
        page_size: int = 20
    ) -> Optional[Dict]:
        """
        Search all articles
        sort_by: relevancy, popularity, publishedAt
        language: ar, en, fr, etc.
        """
        url = f"{self.BASE_URL}/everything"
        headers = {"X-Api-Key": self.api_key}
        params = {
            "q": query,
            "sources": sources,
            "language": language,
            "sortBy": sort_by,
            "pageSize": page_size
        }

        # Remove None values
        params = {k: v for k, v in params.items() if v is not None}

        async with httpx.AsyncClient() as client:
            response = await client.get(url, headers=headers, params=params)
            data = response.json()

            if data.get("status") == "ok":
                return {
                    "total_results": data.get("totalResults", 0),
                    "articles": [
                        {
                            "source": article["source"]["name"],
                            "author": article.get("author"),
                            "title": article.get("title"),
                            "description": article.get("description"),
                            "url": article.get("url"),
                            "image": article.get("urlToImage"),
                            "published_at": article.get("publishedAt"),
                            "content": article.get("content")
                        }
                        for article in data.get("articles", [])
                    ]
                }
        return None

    async def get_top_headlines(
        self,
        country: str = None,
        category: str = None,
        query: str = None,
        page_size: int = 20
    ) -> Optional[Dict]:
        """
        Get top headlines
        country: ae, ar, at, au, be, bg, br, ca, ch, cn, co, cu, cz, de, eg, fr, gb, gr, hk, hu, id, ie, il, in, it, jp, kr, lt, lv, ma, mx, my, ng, nl, no, nz, ph, pl, pt, ro, rs, ru, sa, se, sg, si, sk, th, tr, tw, ua, us, ve, za
        category: business, entertainment, general, health, science, sports, technology
        """
        url = f"{self.BASE_URL}/top-headlines"
        headers = {"X-Api-Key": self.api_key}
        params = {
            "country": country,
            "category": category,
            "q": query,
            "pageSize": page_size
        }

        # Remove None values
        params = {k: v for k, v in params.items() if v is not None}

        async with httpx.AsyncClient() as client:
            response = await client.get(url, headers=headers, params=params)
            data = response.json()

            if data.get("status") == "ok":
                return {
                    "total_results": data.get("totalResults", 0),
                    "articles": [
                        {
                            "source": article["source"]["name"],
                            "author": article.get("author"),
                            "title": article.get("title"),
                            "description": article.get("description"),
                            "url": article.get("url"),
                            "image": article.get("urlToImage"),
                            "published_at": article.get("publishedAt"),
                            "content": article.get("content")
                        }
                        for article in data.get("articles", [])
                    ]
                }
        return None

    async def get_financial_news(
        self,
        query: str = "stock market finance",
        language: str = "en"
    ) -> Optional[Dict]:
        """Get financial news"""
        return await self.get_everything(
            query=query,
            language=language,
            sort_by="publishedAt"
        )

    async def get_tunisia_business_news(self) -> Optional[Dict]:
        """Get Tunisia-specific business news"""
        # Try both English and French
        en_news = await self.get_everything(
            query="Tunisia business economy",
            language="en",
            page_size=10
        )

        fr_news = await self.get_everything(
            query="Tunisie économie bourse",
            language="fr",
            page_size=10
        )

        if en_news and fr_news:
            combined_articles = en_news["articles"] + fr_news["articles"]
            return {
                "total_results": len(combined_articles),
                "articles": combined_articles
            }

        return en_news or fr_news


# Create singleton instance
newsapi = NewsAPIClient()
