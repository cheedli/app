"""
CSV Data Loader for Tunisian Stock Market Data
"""
import pandas as pd
from pathlib import Path
from typing import Dict, List, Optional
from config.settings import settings


class CSVDataLoader:
    def __init__(self):
        self.ilboursa_df = None
        self.bvmt_df = None
        self.tustex_df = None
        self._load_data()

    def _load_data(self):
        """Load all CSV files from project data/ directory"""
        try:
            # Resolve paths relative to backend directory (so they work regardless of cwd)
            backend_dir = Path(__file__).resolve().parent.parent
            # Load ilboursa data
            ilboursa_path = (backend_dir / settings.CSV_PATH_ILBOURSA).resolve()
            if ilboursa_path.exists():
                self.ilboursa_df = pd.read_csv(ilboursa_path)
                print(f"✓ Loaded ilboursa data: {len(self.ilboursa_df)} rows")

            # Load BVMT news
            bvmt_path = (backend_dir / settings.CSV_PATH_BVMT).resolve()
            if bvmt_path.exists():
                self.bvmt_df = pd.read_csv(bvmt_path)
                print(f"✓ Loaded BVMT news: {len(self.bvmt_df)} rows")

            # Load Tustex data
            tustex_path = (backend_dir / settings.CSV_PATH_TUSTEX).resolve()
            if tustex_path.exists():
                self.tustex_df = pd.read_csv(tustex_path)
                print(f"✓ Loaded Tustex data: {len(self.tustex_df)} rows")

        except Exception as e:
            print(f"Error loading CSV files: {e}")

    def get_all_tickers(self) -> List[str]:
        """Get list of all available tickers"""
        tickers = set()

        if self.ilboursa_df is not None and 'ticker' in self.ilboursa_df.columns:
            tickers.update(self.ilboursa_df['ticker'].unique())

        if self.tustex_df is not None and 'Valeur' in self.tustex_df.columns:
            tickers.update(self.tustex_df['Valeur'].unique())

        return sorted(list(tickers))

    def get_stock_latest(self, ticker: str) -> Optional[Dict]:
        """Get latest data for a specific ticker"""
        # Try ilboursa first
        if self.ilboursa_df is not None and 'ticker' in self.ilboursa_df.columns:
            ticker_data = self.ilboursa_df[self.ilboursa_df['ticker'] == ticker]
            if not ticker_data.empty:
                latest = ticker_data.iloc[-1]
                return {
                    "ticker": ticker,
                    "date": latest.get('date'),
                    "price": latest.get('price'),
                    "volume": latest.get('volume'),
                    "change": latest.get('change'),
                    "change_percent": latest.get('change_percent')
                }

        # Try tustex
        if self.tustex_df is not None and 'Valeur' in self.tustex_df.columns:
            ticker_data = self.tustex_df[self.tustex_df['Valeur'] == ticker]
            if not ticker_data.empty:
                latest = ticker_data.iloc[-1]
                return {
                    "ticker": ticker,
                    "name": latest.get('Valeur'),
                    "price": latest.get('Dernier'),
                    "open": latest.get('Ouverture'),
                    "high": latest.get('+ Haut'),
                    "low": latest.get('+ Bas'),
                    "volume": latest.get('Volume'),
                    "variation": latest.get('Variation %')
                }

        return None

    def get_stock_history(self, ticker: str, days: int = 30) -> Optional[List[Dict]]:
        """Get historical data for a ticker"""
        if self.ilboursa_df is not None and 'ticker' in self.ilboursa_df.columns:
            ticker_data = self.ilboursa_df[self.ilboursa_df['ticker'] == ticker]

            if not ticker_data.empty:
                # Get last N days
                history = ticker_data.tail(days)
                return [
                    {
                        "date": row.get('date'),
                        "price": row.get('price'),
                        "volume": row.get('volume'),
                        "change": row.get('change'),
                        "change_percent": row.get('change_percent')
                    }
                    for _, row in history.iterrows()
                ]

        return None

    def get_market_overview(self) -> Dict:
        """Get market overview statistics"""
        stats = {
            "total_tickers": len(self.get_all_tickers()),
            "data_sources": []
        }

        if self.ilboursa_df is not None:
            stats["data_sources"].append({
                "name": "ilboursa",
                "records": len(self.ilboursa_df),
                "columns": list(self.ilboursa_df.columns)
            })

        if self.bvmt_df is not None:
            stats["data_sources"].append({
                "name": "bvmt_news",
                "records": len(self.bvmt_df),
                "columns": list(self.bvmt_df.columns)
            })

        if self.tustex_df is not None:
            stats["data_sources"].append({
                "name": "tustex",
                "records": len(self.tustex_df),
                "columns": list(self.tustex_df.columns)
            })

        return stats

    def get_news_articles(self, limit: int = 50, ticker: str = None) -> List[Dict]:
        """Get news articles from BVMT CSV"""
        if self.bvmt_df is None:
            return []

        df = self.bvmt_df

        # Filter by ticker if provided
        if ticker and 'ticker' in df.columns:
            df = df[df['ticker'].str.contains(ticker, case=False, na=False)]

        # Sort by date (most recent first)
        if 'date' in df.columns:
            df = df.sort_values('date', ascending=False)

        # Get latest articles
        articles = []
        for _, row in df.head(limit).iterrows():
            articles.append({
                "title": row.get('title'),
                "date": row.get('date'),
                "source": row.get('source', 'BVMT'),
                "content": row.get('content'),
                "ticker": row.get('ticker')
            })

        return articles


# Create singleton instance
csv_loader = CSVDataLoader()
