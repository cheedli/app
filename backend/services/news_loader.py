"""
News Data Loader Service
Loads and normalizes news data from multiple CSV sources
"""

import pandas as pd
from typing import List, Dict, Optional
from datetime import datetime
from pathlib import Path


class NewsDataLoader:
    """
    Loads news from multiple CSV files and normalizes the data structure
    """

    def __init__(self, data_dir: Path):
        """
        Initialize with data directory path

        Args:
            data_dir: Path to directory containing CSV files
        """
        self.data_dir = Path(data_dir)
        self.news_sources = {
            'ilboursa_full_2025_2026': self.data_dir / 'ilboursa_full_2025_2026.csv',
            'ilboursa_full_2013_2026': self.data_dir / 'ilboursa_full_2013_2026.csv',
            'tustex': self.data_dir / 'tustex_bourse_tunis.csv'
        }

    def normalize_ilboursa_article(self, row: pd.Series, source_name: str) -> Dict:
        """Normalize ilboursa article to common format"""
        return {
            'id': f"{source_name}_{row.name}",
            'source': str(row.get('source', 'ilboursa')) if not pd.isna(row.get('source')) else 'ilboursa',
            'source_file': source_name,
            'title': str(row.get('title', '')) if not pd.isna(row.get('title')) else '',
            'description': str(row.get('description', '')) if not pd.isna(row.get('description')) else '',
            'snippet': str(row.get('snippet', '')) if not pd.isna(row.get('snippet')) else '',
            'published_at': str(row.get('published_at', '')) if not pd.isna(row.get('published_at')) else '',
            'datetime': str(row.get('datetime', '')) if not pd.isna(row.get('datetime')) else '',
            'quote_raw': str(row.get('quote_raw', '')) if not pd.isna(row.get('quote_raw')) else '',
            'url': str(row.get('url', '')) if not pd.isna(row.get('url')) else '',
            'page': str(row.get('page', '')) if not pd.isna(row.get('page')) else '',
            # Normalized fields
            'content': self._get_combined_content(row),
            'date': self._parse_date(row.get('datetime', '') or row.get('published_at', ''))
        }

    def normalize_tustex_article(self, row: pd.Series) -> Dict:
        """Normalize tustex article to common format"""
        return {
            'id': f"tustex_{row.name}",
            'source': str(row.get('source', 'tustex')) if not pd.isna(row.get('source')) else 'tustex',
            'source_file': 'tustex',
            'title': str(row.get('title', '')) if not pd.isna(row.get('title')) else '',
            'description': str(row.get('description', '')) if not pd.isna(row.get('description')) else '',
            'snippet': str(row.get('snippet', '')) if not pd.isna(row.get('snippet')) else '',
            'published_at': str(row.get('published_at', '')) if not pd.isna(row.get('published_at')) else '',
            'datetime': str(row.get('datetime', '')) if not pd.isna(row.get('datetime')) else '',
            'quote_raw': str(row.get('quote_raw', '')) if not pd.isna(row.get('quote_raw')) else '',
            'url': str(row.get('url', '')) if not pd.isna(row.get('url')) else '',
            'page': str(row.get('page', '')) if not pd.isna(row.get('page')) else '',
            # Normalized fields
            'content': self._get_combined_content(row),
            'date': self._parse_date(row.get('published_at', '') or row.get('datetime', ''))
        }

    def _get_combined_content(self, row: pd.Series) -> str:
        """Combine all text fields into single content string"""
        parts = []
        for field in ['title', 'description', 'snippet']:
            value = row.get(field, '')
            if value and not pd.isna(value):
                parts.append(str(value))
        return " ".join(parts)

    def _parse_date(self, date_string: str) -> Optional[str]:
        """
        Parse date string to YYYY-MM-DD format

        Handles formats:
        - 02/01/2025 20:21
        - 2025-01-02T20:21:00
        - 06/02/2026 - 17:53
        """
        if not date_string or pd.isna(date_string):
            return None

        date_string = str(date_string).strip()

        # Try ISO format first (2025-01-02T20:21:00)
        try:
            dt = datetime.fromisoformat(date_string.replace('Z', '+00:00'))
            return dt.strftime('%Y-%m-%d')
        except:
            pass

        # Try DD/MM/YYYY format (02/01/2025 20:21 or 06/02/2026 - 17:53)
        try:
            # Remove time part
            date_part = date_string.split(' ')[0]
            if '/' in date_part:
                parts = date_part.split('/')
                if len(parts) == 3:
                    day, month, year = parts
                    return f"{year}-{month.zfill(2)}-{day.zfill(2)}"
        except:
            pass

        return None

    def load_all_news(
        self,
        start_date: Optional[str] = None,
        end_date: Optional[str] = None
    ) -> List[Dict]:
        """
        Load all news from all sources

        Args:
            start_date: Optional start date filter (YYYY-MM-DD)
            end_date: Optional end date filter (YYYY-MM-DD)

        Returns:
            List of normalized article dictionaries
        """
        all_articles = []

        # Load ilboursa_full_2025_2026
        if self.news_sources['ilboursa_full_2025_2026'].exists():
            df = pd.read_csv(self.news_sources['ilboursa_full_2025_2026'])
            for idx, row in df.iterrows():
                article = self.normalize_ilboursa_article(row, 'ilboursa_full_2025_2026')
                if self._date_in_range(article['date'], start_date, end_date):
                    all_articles.append(article)

        # Load ilboursa_full_2013_2026
        if self.news_sources['ilboursa_full_2013_2026'].exists():
            df = pd.read_csv(self.news_sources['ilboursa_full_2013_2026'])
            for idx, row in df.iterrows():
                article = self.normalize_ilboursa_article(row, 'ilboursa_full_2013_2026')
                if self._date_in_range(article['date'], start_date, end_date):
                    all_articles.append(article)

        # Load tustex
        if self.news_sources['tustex'].exists():
            df = pd.read_csv(self.news_sources['tustex'])
            for idx, row in df.iterrows():
                article = self.normalize_tustex_article(row)
                if self._date_in_range(article['date'], start_date, end_date):
                    all_articles.append(article)

        # Sort by date (newest first)
        all_articles.sort(key=lambda x: x['date'] or '', reverse=True)

        return all_articles

    def _date_in_range(
        self,
        date: Optional[str],
        start_date: Optional[str],
        end_date: Optional[str]
    ) -> bool:
        """Check if date is within range"""
        if date is None:
            return False

        if start_date and date < start_date:
            return False

        if end_date and date > end_date:
            return False

        return True

    def load_news_by_source(self, source_name: str) -> List[Dict]:
        """Load news from a specific source"""
        if source_name not in self.news_sources:
            return []

        filepath = self.news_sources[source_name]
        if not filepath.exists():
            return []

        df = pd.read_csv(filepath)
        articles = []

        if source_name.startswith('ilboursa'):
            for idx, row in df.iterrows():
                articles.append(self.normalize_ilboursa_article(row, source_name))
        elif source_name == 'tustex':
            for idx, row in df.iterrows():
                articles.append(self.normalize_tustex_article(row))

        return articles


# Global instance
_news_loader = None


def get_news_loader(data_dir: Path = None) -> NewsDataLoader:
    """Get or create the global news loader instance"""
    global _news_loader

    if _news_loader is None:
        if data_dir is None:
            # Default to project data/ directory
            data_dir = Path(__file__).parent.parent.parent / "data"

        _news_loader = NewsDataLoader(data_dir)

    return _news_loader
