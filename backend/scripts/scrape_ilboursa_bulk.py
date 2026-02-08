#!/usr/bin/env python3
"""
Bulk scraper for IlBoursa - scrapes multiple dates and merges into single file
Usage (from repo root): python backend/scripts/scrape_ilboursa_bulk.py --start 2013-01-02 --end 2026-02-07
Output: data/ilboursa_bulk_data.csv (or --output filename under data/)
"""

import argparse
import os
import sys
from pathlib import Path

# Ensure scripts dir is on path when run as script (e.g. python backend/scripts/scrape_ilboursa_bulk.py)
_SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
if _SCRIPT_DIR not in sys.path:
    sys.path.insert(0, _SCRIPT_DIR)

import pandas as pd
from datetime import datetime, timedelta
from scrape_ilboursa_actualites import main as scrape_single_date, get_data_dir

def daterange(start_date, end_date):
    """Generate dates between start and end"""
    for n in range(int((end_date - start_date).days) + 1):
        yield start_date + timedelta(n)

def bulk_scrape(start_str, end_str, output_file="ilboursa_bulk_data.csv"):
    """
    Scrape IlBoursa for date range and merge into single file.
    All files are read/written under the project data/ directory.
    """
    data_dir = get_data_dir()
    output_path = (Path(output_file) if os.path.isabs(output_file) else data_dir / os.path.basename(output_file)).resolve()

    start_date = datetime.strptime(start_str, "%Y-%m-%d")
    end_date = datetime.strptime(end_str, "%Y-%m-%d")

    total_days = (end_date - start_date).days + 1
    print(f"{'='*80}")
    print(f"IlBoursa Bulk Scraper")
    print(f"Date range: {start_str} to {end_str} ({total_days} days)")
    print(f"Output file: {output_path}")
    print(f"{'='*80}\n")

    # Remove existing bulk output file
    if output_path.exists():
        output_path.unlink()
        print(f"Removed existing {output_path}\n")

    total_rows = 0
    successful_dates = 0
    failed_dates = []

    for idx, current_date in enumerate(daterange(start_date, end_date), 1):
        date_str = current_date.strftime("%Y-%m-%d")
        temp_path = data_dir / f"ilboursa_actualites_{date_str}.csv"

        print(f"[{idx}/{total_days}] Scraping {date_str}...", flush=True)

        try:
            # Scrape this date (writes to data_dir)
            scrape_single_date(date_str)

            # Check if file was created and has data
            if temp_path.exists():
                df_temp = pd.read_csv(temp_path)

                if len(df_temp) > 0:
                    # Append to bulk file
                    df_temp.to_csv(
                        output_path,
                        mode='a',
                        header=not output_path.exists(),
                        index=False,
                        encoding="utf-8"
                    )
                    total_rows += len(df_temp)
                    successful_dates += 1
                    print(f"  → Added {len(df_temp)} rows to bulk file")
                else:
                    print(f"  → No data for this date")

                # Clean up temp file
                temp_path.unlink()
            else:
                print(f"  → No data file created")

        except Exception as e:
            print(f"  ✗ Error scraping {date_str}: {e}")
            failed_dates.append(date_str)

        print()  # Empty line for readability

    # Final summary
    print(f"\n{'='*80}")
    print(f"SCRAPING COMPLETE!")
    print(f"{'='*80}")
    print(f"Total dates processed: {total_days}")
    print(f"Successful dates: {successful_dates}")
    print(f"Failed dates: {len(failed_dates)}")
    print(f"Total rows saved: {total_rows}")
    print(f"Output file: {output_path}")

    if failed_dates:
        print(f"\nFailed dates ({len(failed_dates)}):")
        for date in failed_dates[:10]:  # Show first 10
            print(f"  - {date}")
        if len(failed_dates) > 10:
            print(f"  ... and {len(failed_dates) - 10} more")

    print(f"\n{'='*80}\n")

    # Show preview of final data
    if output_path.exists():
        df_final = pd.read_csv(output_path)
        print("Preview of final data:")
        print(df_final.head(10).to_string(index=False))
        print(f"\nTotal rows in {output_path}: {len(df_final)}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Bulk scrape IlBoursa data across date range"
    )
    parser.add_argument("--start", required=True, help="Start date (YYYY-MM-DD)")
    parser.add_argument("--end", required=True, help="End date (YYYY-MM-DD)")
    parser.add_argument("--output", default="ilboursa_bulk_data.csv", help="Output CSV filename (saved under data/)")

    args = parser.parse_args()

    bulk_scrape(args.start, args.end, args.output)
