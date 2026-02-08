"""
Sentiment Analysis API Routes
"""

from fastapi import APIRouter, HTTPException, Query
from typing import List, Optional, Dict
from datetime import datetime, timedelta
import os
import pandas as pd
from pathlib import Path

from services.sentiment_analyzer import get_sentiment_analyzer
from services.company_matcher import get_company_matcher
from services.news_loader import get_news_loader

router = APIRouter()

# Initialize services on module load
BASE_DIR = Path(__file__).parent.parent.parent.parent
sentiment_analyzer = None
company_matcher = None
news_loader = None
SENTIMENT_ENABLED = os.getenv("SENTIMENT_ENABLED", "true").lower() in ("1", "true", "yes")


def init_services(load_sentiment=True):
    """Lazy initialization of services"""
    global sentiment_analyzer, company_matcher, news_loader

    # Sentiment model disabled: do not load
    if load_sentiment and SENTIMENT_ENABLED and sentiment_analyzer is None:
        sentiment_analyzer = get_sentiment_analyzer()

    if company_matcher is None:
        companies_csv = BASE_DIR / "data" / "companies.csv"
        company_matcher = get_company_matcher(str(companies_csv))

    if news_loader is None:
        news_loader = get_news_loader(BASE_DIR / "data")


@router.get("/companies")
async def get_companies():
    """Get list of all companies"""
    init_services(load_sentiment=False)

    companies = company_matcher.get_all_companies()

    return {
        "total": len(companies),
        "companies": companies
    }


@router.get("/news")
async def get_news(
    company_id: Optional[int] = Query(None, description="Filter by company ID"),
    start_date: Optional[str] = Query(None, description="Start date (YYYY-MM-DD)"),
    end_date: Optional[str] = Query(None, description="End date (YYYY-MM-DD)"),
    limit: Optional[int] = Query(100, description="Maximum number of articles"),
    with_sentiment: bool = Query(True, description="Include sentiment analysis")
):
    """
    Get news articles with optional filtering and sentiment analysis

    - Filter by company (only articles mentioning that company)
    - Filter by date range
    - Optionally include sentiment analysis (phrase-by-phrase and overall)
    """
    init_services(load_sentiment=with_sentiment)

    # Load all news
    all_articles = news_loader.load_all_news(start_date, end_date)

    # Match articles to companies
    company_articles_map = company_matcher.match_articles_to_companies(all_articles)

    # Filter by company if specified
    if company_id is not None:
        if company_id not in company_articles_map:
            return {
                "total": 0,
                "articles": [],
                "company": company_matcher.get_company_info(company_id)
            }

        articles = company_articles_map[company_id]
    else:
        # Flatten all articles (only those matched to at least one company)
        articles = []
        for company_id, company_arts in company_articles_map.items():
            articles.extend(company_arts)

        # Remove duplicates (articles can match multiple companies)
        seen = set()
        unique_articles = []
        for article in articles:
            article_id = article['id']
            if article_id not in seen:
                seen.add(article_id)
                unique_articles.append(article)

        articles = unique_articles

    # Apply limit
    articles = articles[:limit]

    # Add sentiment analysis if requested
    if with_sentiment and SENTIMENT_ENABLED:
        for article in articles:
            sentiment_result = sentiment_analyzer.analyze_article(article)
            article['sentiment'] = sentiment_result

    return {
        "total": len(articles),
        "articles": articles,
        "filters": {
            "company_id": company_id,
            "start_date": start_date,
            "end_date": end_date
        },
        "sentiment_enabled": SENTIMENT_ENABLED
    }


@router.get("/news/{article_id}/sentiment")
async def analyze_article_sentiment(article_id: str):
    """
    Get detailed sentiment analysis for a specific article

    Returns phrase-by-phrase analysis and overall sentiment
    """
    if not SENTIMENT_ENABLED:
        raise HTTPException(status_code=503, detail="Sentiment model disabled")
    init_services(load_sentiment=True)

    # Load all news and find the article
    all_articles = news_loader.load_all_news()

    article = None
    for art in all_articles:
        if art['id'] == article_id:
            article = art
            break

    if article is None:
        raise HTTPException(status_code=404, detail="Article not found")

    # Perform sentiment analysis
    sentiment_result = sentiment_analyzer.analyze_article(article)

    return {
        "article_id": article_id,
        "article": article,
        "sentiment": sentiment_result
    }


@router.get("/daily-scores")
@router.get("/sentiment/daily-scores")  # backward compatibility
async def get_daily_sentiment_scores(
    company_id: Optional[int] = Query(None, description="Filter by company ID"),
    start_date: Optional[str] = Query(None, description="Start date (YYYY-MM-DD)"),
    end_date: Optional[str] = Query(None, description="End date (YYYY-MM-DD)")
):
    """
    Get aggregated daily sentiment scores by company

    Returns sentiment scores aggregated by day for each company
    """
    # Default to last 30 days if no dates specified
    if end_date is None:
        end_date = datetime.now().strftime('%Y-%m-%d')

    if start_date is None:
        start = datetime.now() - timedelta(days=30)
        start_date = start.strftime('%Y-%m-%d')

    if not SENTIMENT_ENABLED:
        return {
            "date_range": {
                "start": start_date,
                "end": end_date
            },
            "daily_scores": [],
            "companies": [],
            "message": "Sentiment model disabled"
        }
    init_services(load_sentiment=True)

    # Load news
    all_articles = news_loader.load_all_news(start_date, end_date)

    # Match to companies
    company_articles_map = company_matcher.match_articles_to_companies(all_articles)

    # Filter by company if specified
    if company_id is not None:
        if company_id not in company_articles_map:
            return {
                "company": company_matcher.get_company_info(company_id),
                "daily_scores": []
            }

        company_articles_map = {company_id: company_articles_map[company_id]}

    # Compute daily sentiment scores
    all_daily_scores = []

    for comp_id, articles in company_articles_map.items():
        # Group articles by date
        articles_by_date = {}

        for article in articles:
            article_date = article.get('date')
            if not article_date:
                continue

            if article_date not in articles_by_date:
                articles_by_date[article_date] = []

            # Analyze sentiment
            sentiment_result = sentiment_analyzer.analyze_article(article)
            article_with_sentiment = {
                **article,
                "sentiment_result": sentiment_result
            }

            articles_by_date[article_date].append(article_with_sentiment)

        # Compute daily aggregates
        company_name = company_matcher.get_company_name(comp_id)

        for date, date_articles in articles_by_date.items():
            # Prepare articles for aggregation
            articles_for_agg = [
                {"overall_sentiment": art["sentiment_result"]["overall_sentiment"]}
                for art in date_articles
            ]

            daily_score = sentiment_analyzer.compute_daily_sentiment_score(
                articles_for_agg,
                company_name,
                date
            )

            daily_score['company_id'] = comp_id
            all_daily_scores.append(daily_score)

    # Sort by date
    all_daily_scores.sort(key=lambda x: x['date'])

    if company_id is not None:
        return {
            "company": company_matcher.get_company_info(company_id),
            "date_range": {
                "start": start_date,
                "end": end_date
            },
            "daily_scores": all_daily_scores
        }
    else:
        # Group by company
        scores_by_company = {}
        for score in all_daily_scores:
            comp_id = score['company_id']
            if comp_id not in scores_by_company:
                scores_by_company[comp_id] = {
                    "company": company_matcher.get_company_info(comp_id),
                    "scores": []
                }

            scores_by_company[comp_id]["scores"].append(score)

        return {
            "date_range": {
                "start": start_date,
                "end": end_date
            },
            "companies": list(scores_by_company.values())
        }


@router.post("/sentiment/analyze")
async def analyze_text(text: str):
    """
    Analyze sentiment of arbitrary text

    Useful for testing the sentiment model
    """
    if not SENTIMENT_ENABLED:
        raise HTTPException(status_code=503, detail="Sentiment model disabled")
    init_services(load_sentiment=True)

    article_data = {
        "title": "",
        "description": text,
        "snippet": ""
    }

    result = sentiment_analyzer.analyze_article(article_data)

    return result
