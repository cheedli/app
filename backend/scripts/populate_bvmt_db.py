#!/usr/bin/env python3
"""
Populate the BVMT SQLite DB from histo_cotation_*.csv files in the project data/ directory.
Run from project root: python backend/scripts/populate_bvmt_db.py
"""

import sys
from pathlib import Path

# Add backend to path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from data.bvmt_db import _default_db_path, load_csv_into_db, init_schema, get_connection


def main():
    data_dir = Path(__file__).resolve().parent.parent.parent / "data"
    db_path = _default_db_path()

    print(f"Data directory: {data_dir}")
    print(f"Database: {db_path}")

    if not data_dir.exists():
        print("Data directory does not exist. Create it and add histo_cotation_*.csv files.")
        return 1

    count = load_csv_into_db(data_dir, db_path=db_path, replace=True)
    print(f"Loaded {count} rows into the database.")
    return 0 if count >= 0 else 1


if __name__ == "__main__":
    sys.exit(main())
