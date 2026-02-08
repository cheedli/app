"""
News endpoints - combining CSV data + external APIs
"""
from fastapi import APIRouter, HTTPException, Query
from typing import Optional
from data.csv_loader import csv_loader
from api.integrations.newsapi import newsapi
from api.integrations.finnhub import finnhub
from data.cache import cache
from config.settings import settings

router = APIRouter()


@router.get("/")
async def get_news(
    source: str = Query("all", description="Source: all, csv, api"),
    limit: int = Query(20, ge=1, le=100),
    ticker: Optional[str] = None
):
    """
    Get news articles
    source: 'all' (CSV + API), 'csv' (local only), 'api' (external only)
    """
    cache_key = f"news:{source}:{limit}:{ticker or 'all'}"
    cached = cache.get(cache_key)

    if cached:
        return cached

    try:
        articles = []

        # Get CSV news
        if source in ["all", "csv"]:
            csv_news = csv_loader.get_news_articles(limit=limit, ticker=ticker)
            articles.extend(csv_news)

        # Get API news
        if source in ["all", "api"]:
            if ticker:
                # Get news for specific ticker
                api_news = await newsapi.get_everything(
                    query=ticker,
                    language="en",
                    page_size=limit
                )
            else:
                # Get general Tunisia business news
                api_news = await newsapi.get_tunisia_business_news()

            if api_news and "articles" in api_news:
                articles.extend(api_news["articles"])

        # Remove duplicates based on title
        seen_titles = set()
        unique_articles = []
        for article in articles:
            title = article.get("title", "")
            if title and title not in seen_titles:
                seen_titles.add(title)
                unique_articles.append(article)

        result = {
            "total": len(unique_articles),
            "source": source,
            "articles": unique_articles[:limit]
        }

        cache.set(cache_key, result, settings.CACHE_TTL_NEWS)
        return result

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/market")
async def get_market_news(category: str = "general"):
    """Get general market news from Finnhub"""
    cache_key = f"news:market:{category}"
    cached = cache.get(cache_key)

    if cached:
        return cached

    try:
        news = await finnhub.get_market_news(category)

        if not news:
            raise HTTPException(
                status_code=503,
                detail="Unable to fetch market news"
            )

        result = {
            "category": category,
            "total": len(news),
            "articles": news
        }

        cache.set(cache_key, result, settings.CACHE_TTL_NEWS)
        return result

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/financial")
async def get_financial_news(query: str = "stock market", language: str = "en"):
    """Get financial news from NewsAPI"""
    cache_key = f"news:financial:{query}:{language}"
    cached = cache.get(cache_key)

    if cached:
        return cached

    try:
        news = await newsapi.get_financial_news(query, language)

        if not news:
            raise HTTPException(
                status_code=503,
                detail="Unable to fetch financial news"
            )

        cache.set(cache_key, news, settings.CACHE_TTL_NEWS)
        return news

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
