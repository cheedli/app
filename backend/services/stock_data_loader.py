"""
Stock Historical Data Loader
Loads BVMT historical price data from CSV files
"""

import pandas as pd
from typing import List, Dict, Optional
from datetime import datetime, timedelta
from pathlib import Path
import glob


class StockDataLoader:
    """
    Loads and processes BVMT historical stock data
    """

    def __init__(self, data_dir: Path):
        """
        Initialize with data directory

        Args:
            data_dir: Path to directory containing histo_cotation_*.csv files
        """
        self.data_dir = Path(data_dir)
        self.data_cache = None
        self.last_load_time = None

    def _parse_date(self, date_str: str) -> Optional[str]:
        """Parse date from DD/MM/YYYY to YYYY-MM-DD"""
        try:
            if pd.isna(date_str):
                return None
            date_str = str(date_str).strip()
            dt = datetime.strptime(date_str, '%d/%m/%Y')
            return dt.strftime('%Y-%m-%d')
        except:
            return None

    def _parse_float(self, value: str) -> float:
        """Parse float value, handling different formats"""
        if pd.isna(value):
            return 0.0
        try:
            # Handle both comma and dot as decimal separator
            value_str = str(value).strip().replace(',', '.')
            return float(value_str)
        except:
            return 0.0

    def load_all_data(self, force_reload: bool = False) -> pd.DataFrame:
        """
        Load all historical data from CSV files

        Args:
            force_reload: Force reload even if cached

        Returns:
            DataFrame with all historical data
        """
        # Use cache if available and recent (< 1 hour)
        if (not force_reload and
            self.data_cache is not None and
            self.last_load_time is not None and
            datetime.now() - self.last_load_time < timedelta(hours=1)):
            return self.data_cache

        # Find all CSV files
        csv_files = sorted(glob.glob(str(self.data_dir / "histo_cotation_*.csv")))

        if not csv_files:
            print("Warning: No histo_cotation CSV files found")
            return pd.DataFrame()

        all_data = []

        for file_path in csv_files:
            try:
                # Read CSV with semicolon separator
                df = pd.read_csv(file_path, sep=';', encoding='latin-1')

                # Clean column names
                df.columns = df.columns.str.strip()

                # Normalize data
                for idx, row in df.iterrows():
                    name = str(row.get('VALEUR', '')).strip() if not pd.isna(row.get('VALEUR')) else ''
                    code = str(row.get('CODE', '')).strip() if not pd.isna(row.get('CODE')) else ''

                    # Skip if name is empty or looks like a technical code (e.g., TN6KZZZEJ5N2)
                    if not name or len(name) < 3:
                        continue

                    # Skip if name is just the code repeated or contains too many random characters
                    if name == code or (len(name) > 8 and name.replace(' ', '').isalnum() and name.isupper()):
                        continue

                    record = {
                        'date': self._parse_date(row.get('SEANCE', '')),
                        'code': code,
                        'name': name,
                        'open': self._parse_float(row.get('OUVERTURE', 0)),
                        'close': self._parse_float(row.get('CLOTURE', 0)),
                        'low': self._parse_float(row.get('PLUS_BAS', 0)),
                        'high': self._parse_float(row.get('PLUS_HAUT', 0)),
                        'volume': int(self._parse_float(row.get('QUANTITE_NEGOCIEE', 0))),
                        'transactions': int(self._parse_float(row.get('NB_TRANSACTION', 0))),
                        'capital': self._parse_float(row.get('CAPITAUX', 0)),
                        'group': str(row.get('GROUPE', '')).strip() if not pd.isna(row.get('GROUPE')) else ''
                    }

                    # Skip rows with missing essential data
                    if record['date'] and record['code'] and record['close'] > 0:
                        all_data.append(record)

            except Exception as e:
                print(f"Error loading {file_path}: {e}")
                continue

        # Create DataFrame
        df = pd.DataFrame(all_data)

        if not df.empty:
            # Sort by date
            df = df.sort_values('date', ascending=False)

        # Cache the data
        self.data_cache = df
        self.last_load_time = datetime.now()

        print(f"Loaded {len(df)} stock records from {len(csv_files)} files")
        return df

    def get_latest_prices(self, limit: int = 50) -> List[Dict]:
        """Get latest prices for all stocks"""
        df = self.load_all_data()

        if df.empty:
            return []

        # Get most recent date
        latest_date = df['date'].max()

        # Filter for latest date
        latest = df[df['date'] == latest_date].copy()

        # Calculate daily change
        prev_date = df[df['date'] < latest_date]['date'].max() if len(df[df['date'] < latest_date]) > 0 else None

        if prev_date:
            prev_prices = df[df['date'] == prev_date].set_index('code')['close']

            latest['prev_close'] = latest['code'].map(prev_prices)
            latest['change'] = latest['close'] - latest['prev_close']
            latest['change_pct'] = (latest['change'] / latest['prev_close'] * 100).round(2)
        else:
            latest['prev_close'] = latest['close']
            latest['change'] = 0
            latest['change_pct'] = 0

        # Sort by capital (most traded)
        latest = latest.sort_values('capital', ascending=False)

        return latest.head(limit).to_dict('records')

    def get_top_gainers(self, limit: int = 10) -> List[Dict]:
        """Get top gaining stocks today"""
        latest = self.get_latest_prices(limit=1000)

        # Filter valid changes and sort
        gainers = [s for s in latest if s['change_pct'] > 0]
        gainers = sorted(gainers, key=lambda x: x['change_pct'], reverse=True)

        return gainers[:limit]

    def get_top_losers(self, limit: int = 10) -> List[Dict]:
        """Get top losing stocks today"""
        latest = self.get_latest_prices(limit=1000)

        # Filter valid changes and sort
        losers = [s for s in latest if s['change_pct'] < 0]
        losers = sorted(losers, key=lambda x: x['change_pct'])

        return losers[:limit]

    def get_most_traded(self, limit: int = 10, by: str = 'capital') -> List[Dict]:
        """
        Get most traded stocks

        Args:
            limit: Number of stocks to return
            by: 'capital' or 'volume'
        """
        latest = self.get_latest_prices(limit=1000)

        # Sort by specified metric
        sorted_stocks = sorted(latest, key=lambda x: x[by], reverse=True)

        return sorted_stocks[:limit]

    def get_stock_history(
        self,
        code: str,
        start_date: Optional[str] = None,
        end_date: Optional[str] = None,
        limit: int = 365
    ) -> List[Dict]:
        """
        Get historical data for a specific stock

        Args:
            code: Stock code (e.g., 'TN0001800457')
            start_date: Start date (YYYY-MM-DD)
            end_date: End date (YYYY-MM-DD)
            limit: Maximum number of records
        """
        df = self.load_all_data()

        if df.empty:
            return []

        # Filter by code
        stock_df = df[df['code'] == code].copy()

        # Filter by date range
        if start_date:
            stock_df = stock_df[stock_df['date'] >= start_date]

        if end_date:
            stock_df = stock_df[stock_df['date'] <= end_date]

        # Sort by date descending and limit
        stock_df = stock_df.sort_values('date', ascending=False).head(limit)

        return stock_df.to_dict('records')

    def calculate_tunindex(self) -> Dict:
        """
        Calculate TUNINDEX (simplified calculation)
        In reality, TUNINDEX is a market-cap weighted index
        """
        df = self.load_all_data()

        if df.empty:
            return {"value": 0, "change": 0, "change_pct": 0}

        # Get latest and previous dates
        latest_date = df['date'].max()
        prev_date = df[df['date'] < latest_date]['date'].max() if len(df[df['date'] < latest_date]) > 0 else None

        # Calculate weighted average (simplified)
        latest_data = df[df['date'] == latest_date]
        latest_index = (latest_data['close'] * latest_data['volume']).sum() / latest_data['volume'].sum()

        if prev_date:
            prev_data = df[df['date'] == prev_date]
            prev_index = (prev_data['close'] * prev_data['volume']).sum() / prev_data['volume'].sum()

            change = latest_index - prev_index
            change_pct = (change / prev_index * 100) if prev_index > 0 else 0
        else:
            change = 0
            change_pct = 0

        return {
            "value": round(latest_index, 2),
            "change": round(change, 2),
            "change_pct": round(change_pct, 2),
            "date": latest_date
        }

    def get_market_summary(self) -> Dict:
        """Get overall market summary"""
        latest = self.get_latest_prices(limit=1000)

        if not latest:
            return {
                "total_stocks": 0,
                "advancing": 0,
                "declining": 0,
                "unchanged": 0,
                "total_volume": 0,
                "total_capital": 0,
                "total_transactions": 0
            }

        advancing = sum(1 for s in latest if s['change_pct'] > 0)
        declining = sum(1 for s in latest if s['change_pct'] < 0)
        unchanged = sum(1 for s in latest if s['change_pct'] == 0)

        return {
            "total_stocks": len(latest),
            "advancing": advancing,
            "declining": declining,
            "unchanged": unchanged,
            "total_volume": sum(s['volume'] for s in latest),
            "total_capital": round(sum(s['capital'] for s in latest), 2),
            "total_transactions": sum(s['transactions'] for s in latest)
        }


# Global instance
_stock_loader = None


def get_stock_loader(data_dir: Path = None) -> StockDataLoader:
    """Get or create the global stock loader instance"""
    global _stock_loader

    if _stock_loader is None:
        if data_dir is None:
            # Default to project data/ directory
            data_dir = Path(__file__).parent.parent.parent / "data"

        _stock_loader = StockDataLoader(data_dir)

    return _stock_loader
