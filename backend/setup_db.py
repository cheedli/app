"""
Setup script to initialize the BVMT market database.
Run this once to load all historical data from CSV files into SQLite.
"""

from pathlib import Path
import sys

# Add backend to path
backend_dir = Path(__file__).parent
sys.path.insert(0, str(backend_dir))

from data import bvmt_db

def main():
    """Load all CSV data into SQLite database."""
    data_dir = backend_dir.parent / "data"
    db_path = data_dir / "bvmt_market.db"

    print(f"Loading CSV files from: {data_dir}")
    print(f"Target database: {db_path}")

    if not data_dir.exists():
        print(f"Error: Data directory not found: {data_dir}")
        return 1

    csv_files = list(data_dir.glob("histo_cotation_*.csv"))
    if not csv_files:
        print(f"Error: No histo_cotation_*.csv files found in {data_dir}")
        return 1

    print(f"Found {len(csv_files)} CSV files to load:")
    for f in csv_files:
        print(f"  - {f.name}")

    print("\nLoading data into database...")
    total_rows = bvmt_db.load_csv_into_db(data_dir, db_path, replace=True)

    print(f"\n✓ Successfully loaded {total_rows:,} rows into database")
    print(f"✓ Database ready at: {db_path}")

    return 0

if __name__ == "__main__":
    exit(main())
