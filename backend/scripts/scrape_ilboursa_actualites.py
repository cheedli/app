# scrape_ilboursa_actualites.py
# Usage (from repo root):
#   pip install playwright pandas
#   playwright install chromium
#   python backend/scripts/scrape_ilboursa_actualites.py --date 2026-02-07
#
# Output: data/ilboursa_actualites_YYYY-MM-DD.csv (project data dir)

import argparse
import os
import re
from datetime import datetime
from pathlib import Path

import pandas as pd
from playwright.sync_api import sync_playwright, TimeoutError as PwTimeout

BASE = "https://www.ilboursa.com"
URL = "https://www.ilboursa.com/marches/actualites_bourse_tunis"


def get_data_dir() -> Path:
    """Project data directory (repo root / data). Created if missing."""
    d = Path(__file__).resolve().parent.parent.parent / "data"
    d.mkdir(parents=True, exist_ok=True)
    return d

def norm(s: str) -> str:
    """Normalize whitespace and remove common trailing phrases"""
    s = re.sub(r"\s+", " ", (s or "")).strip()
    # Remove "Lire la suite" at the end
    s = re.sub(r'\s*Lire la suite\s*$', '', s, flags=re.IGNORECASE)
    return s

def parse_dt(raw: str):
    # expects "DD/MM/YYYY HH:MM"
    raw = norm(raw)
    try:
        return datetime.strptime(raw, "%d/%m/%Y %H:%M")
    except Exception:
        return None

def extract_article_content(page, url):
    """Visit article URL and extract full content from inarticle div"""
    try:
        page.goto(url, wait_until="domcontentloaded", timeout=30000)

        # Try to find the article content
        article_div = page.locator("div.inarticle.txtbig article")
        if article_div.count() > 0:
            # Get all paragraph text
            paragraphs = article_div.locator("p").all()
            content_parts = []
            for p in paragraphs:
                # Skip the date/signature paragraph
                if not p.get_attribute("class") or "dt_sign" not in p.get_attribute("class"):
                    text = norm(p.inner_text())
                    if text:
                        content_parts.append(text)

            return " ".join(content_parts) if content_parts else None
        return None
    except Exception as e:
        print(f"    ⚠ Could not extract article content: {e}")
        return None

def main(target_date: str):
    data_dir = get_data_dir()
    csv_path = data_dir / f"ilboursa_actualites_{target_date}.csv"

    # Remove existing file to start fresh
    if csv_path.exists():
        csv_path.unlink()

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()

        page.goto(URL, wait_until="domcontentloaded", timeout=60000)

        # Fill date picker and submit
        try:
            page.locator("#dateActu").fill(target_date)
            page.locator("#myform button[type='submit'], #btn").click()
            page.wait_for_load_state("networkidle", timeout=60000)
        except PwTimeout:
            # fallback: sometimes it updates via XHR and doesn't reach networkidle
            page.wait_for_timeout(3000)

        # Rows in the table
        rows = page.locator("tbody tr").all()
        out = []
        for idx, r in enumerate(rows):
            dt_txt = norm(r.locator("td:nth-child(1) .sp1").inner_text()) if r.locator("td:nth-child(1) .sp1").count() else None
            a = r.locator("td:nth-child(2) a").first
            title = norm(a.inner_text()) if a.count() else None
            href = a.get_attribute("href") if a.count() else None

            quote_td = r.locator("td.alri").first
            quote_raw = norm(quote_td.inner_text()) if quote_td.count() else ""

            full_url = (BASE + href) if (href and href.startswith("/")) else href

            # Extract full article content by visiting the URL
            description = None
            if full_url:
                print(f"  [{idx+1}] Fetching article content from {full_url[:80]}...")
                description = extract_article_content(page, full_url)

            row_data = {
                "source": "ilboursa",
                "title": title,
                "published_at": dt_txt,  # Keep raw format
                "datetime": parse_dt(dt_txt).isoformat() if parse_dt(dt_txt) else None,
                "description": description,  # Full article content
                "snippet": None,  # Not available in listing
                "quote_raw": quote_raw,
                "url": full_url,
                "page": None  # Not applicable for ilboursa (date-based)
            }

            # Save immediately to CSV
            if title and full_url:
                df_row = pd.DataFrame([row_data])
                df_row.to_csv(csv_path, mode='a', header=not csv_path.exists(), index=False, encoding="utf-8")
                out.append(row_data)
                print(f"✓ Saved row {idx+1}: {title[:60]}...")

        browser.close()

    df = pd.DataFrame(out).dropna(subset=["title", "url"])
    print(f"\n{'='*80}")
    print(f"Scraping complete! Total rows saved: {len(df)}")
    print(f"{'='*80}\n")
    print(df.head(20).to_string(index=False))

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--date", required=True, help="YYYY-MM-DD")
    args = ap.parse_args()
    main(args.date)
