# scrape_bvmt_actualites.py (updated: now extracts snippet text from each item)
# Usage (from repo root): python backend/scripts/scrape_bvmt_actualites.py --start 2024-02-01 --end 2026-02-06 --pages 3
# Output: data/bvmt_actualites_START_END.csv
import argparse
import os
import re
from pathlib import Path
from urllib.parse import urlencode, urlparse, parse_qs

import pandas as pd
from playwright.sync_api import sync_playwright

BASE = "https://bvmt.com.tn"
LIST_PATH = "/fr/actualites"


def get_data_dir() -> Path:
    """Project data directory (repo root / data). Created if missing."""
    d = Path(__file__).resolve().parent.parent.parent / "data"
    d.mkdir(parents=True, exist_ok=True)
    return d

def norm(s):
    """Normalize whitespace and remove common trailing phrases"""
    s = re.sub(r"\s+", " ", (s or "")).strip()
    # Remove "Lire la suite" at the end
    s = re.sub(r'\s*Lire la suite\s*$', '', s, flags=re.IGNORECASE)
    return s

def build_url(uid, start, end, page):
    qs = urlencode({"uid": uid, "datedebut": start, "datefin": end, "page": page})
    return f"{BASE}{LIST_PATH}?{qs}"

def detect_max_page(page):
    last = page.locator("#paging-actus li.pager-last a")
    if last.count():
        href = last.get_attribute("href")
        return int(parse_qs(urlparse(href).query).get("page", [0])[0])
    return 0

def extract_direct_text(locator):
    """
    Extract only the direct TEXT_NODE children of the element (ignores text inside <p>, <a>, etc.)
    This is where BVMT puts the short paragraph snippet.
    """
    txt = locator.evaluate("""
        (el) => Array.from(el.childNodes)
          .filter(n => n.nodeType === Node.TEXT_NODE)
          .map(n => n.textContent)
          .join(' ')
    """)
    return norm(txt)

def scrape(uid, start, end, max_pages=None, output_file=None):
    rows, seen = [], set()

    # Remove existing file to start fresh
    if output_file and os.path.exists(output_file):
        os.remove(output_file)

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()

        page.goto(build_url(uid, start, end, 0), wait_until="networkidle")
        final_page = (max_pages - 1) if max_pages else detect_max_page(page)

        for pg in range(0, final_page + 1):
            print(f"Scraping page {pg+1}/{final_page+1}...")
            page.goto(build_url(uid, start, end, pg), wait_until="networkidle")

            items = page.locator("div#actus-list div#list-actu01").all()
            for it in items:
                date = norm(it.locator("span.orange").inner_text())
                title = norm(it.locator("span.orange2").inner_text())

                href = it.locator("a[href]").last.get_attribute("href")
                if not href:
                    continue
                url = BASE + href

                if url in seen:
                    continue
                seen.add(url)

                snippet = extract_direct_text(it) or None

                row_data = {
                    "source": "bvmt",
                    "title": title,
                    "published_at": date,   # stays as dd/mm/yyyy (you can convert later if you want)
                    "datetime": None,
                    "snippet": snippet,     # ✅ now captured
                    "quote_raw": None,
                    "url": url,
                    "page": pg
                }

                rows.append(row_data)

                # Save immediately to CSV if output file is specified
                if output_file:
                    df_row = pd.DataFrame([row_data])
                    # header only if file doesn't exist yet (we removed it at start anyway)
                    df_row.to_csv(output_file, mode="a", header=not os.path.exists(output_file), index=False, encoding="utf-8")
                    print(f"  ✓ Saved: {title[:60]}...")

        browser.close()

    return pd.DataFrame(rows)

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--start", required=True)
    ap.add_argument("--end", required=True)
    ap.add_argument("--uid", type=int, default=0)
    ap.add_argument("--pages", type=int, help="number of pages to scrape")
    args = ap.parse_args()

    out = get_data_dir() / f"bvmt_actualites_{args.start}_{args.end}.csv"
    df = scrape(args.uid, args.start, args.end, args.pages, output_file=str(out))

    print(f"\n{'='*80}")
    print(f"Scraping complete! Total rows saved: {len(df)}")
    print(f"CSV saved to: {out}")
    print(f"{'='*80}")
