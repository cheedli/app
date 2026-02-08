# scrape_tustex.py (with dynamic pagination detection)
# Usage (from repo root):
#   pip install playwright pandas
#   playwright install chromium
#   python backend/scripts/scrape_tustex.py
#
# Output: data/tustex_bourse_tunis.csv

import os
import re
from pathlib import Path

import pandas as pd
from urllib.parse import urljoin
from playwright.sync_api import sync_playwright

BASE = "https://www.tustex.com"
LIST_PATH = "/bourse-tunis"


def get_data_dir() -> Path:
    """Project data directory (repo root / data). Created if missing."""
    d = Path(__file__).resolve().parent.parent.parent / "data"
    d.mkdir(parents=True, exist_ok=True)
    return d


def get_output_file() -> Path:
    return get_data_dir() / "tustex_bourse_tunis.csv"

def norm(s: str) -> str:
    """Normalize whitespace and remove common trailing phrases"""
    s = re.sub(r"\s+", " ", (s or "")).strip()
    # Remove "Lire la suite" at the end
    s = re.sub(r'\s*Lire la suite\s*$', '', s, flags=re.IGNORECASE)
    return s

def extract_article_content(page, url: str):
    """Visit article URL and extract full content"""
    try:
        page.goto(url, wait_until="domcontentloaded", timeout=30000)

        selectors = [
            "div.inarticle.txtbig article",
            "article.node-article",
            "div.field-name-body",
            "div.article-content",
            "div.node-article .content",
        ]
        for sel in selectors:
            root = page.locator(sel).first
            if root.count() == 0:
                continue
            ps = root.locator("p").all()
            parts = []
            for p in ps:
                txt = norm(p.inner_text())
                if txt and not txt.lower().startswith("publié le"):
                    parts.append(txt)
            if parts:
                return " ".join(parts)

        # fallback: sometimes content is in divs not p
        fallback = page.locator("article.node-article").first
        if fallback.count():
            txt = norm(fallback.inner_text())
            return txt if txt else None

        return None
    except Exception as e:
        print(f"    ⚠ Could not extract content: {e}")
        return None

def get_current_page_number(page):
    """Detect current page number from pagination"""
    try:
        # Look for active page in pagination
        active = page.locator("li.pager-current").first
        if active.count():
            text = norm(active.inner_text())
            # Extract number from text like "Page 3"
            match = re.search(r'\d+', text)
            if match:
                return int(match.group())
        return 1
    except:
        return 1

def get_max_page_number(page):
    """Get the maximum page number from pagination (visible page numbers only)"""
    try:
        # Look for visible page numbers in pagination (usually shows 1-5, then ...)
        pager_items = page.locator("ul.pager li.pager-item a").all()
        max_visible_page = 1
        for item in pager_items:
            text = item.inner_text().strip()
            if text.isdigit():
                max_visible_page = max(max_visible_page, int(text))

        # Since we only see a few pages, we'll discover more as we go
        # Return a reasonable default based on visible pages
        return max_visible_page
    except:
        return 5  # Default to 5 pages if detection fails

def goto_page_number(page, page_number):
    """Navigate to a specific page using URL parameter (0-indexed)"""
    try:
        # Tustex uses 0-indexed pages: page 1 = ?page=0, page 2 = ?page=1, etc.
        page_index = page_number - 1
        url = f"{BASE}{LIST_PATH}?page={page_index}"

        page.goto(url, timeout=90000)
        # Wait for network to be idle which means page is fully loaded
        page.wait_for_load_state("networkidle", timeout=90000)
        # Additional wait for any dynamic content
        page.wait_for_timeout(3000)

        return True

    except Exception as e:
        print(f"    ⚠ Error navigating to page {page_number}: {e}")
        return False

def scrape_current_page(page):
    """Scrape articles from current page (top 6 only)"""
    cards = page.locator("div.views-row.styled-bloc-content").all()
    rows = []

    # Only take the first 6 cards
    for idx, c in enumerate(cards[:6]):
        try:
            href = c.locator("a[href]").first.get_attribute("href")
            title = norm(c.locator(".span-title").first.inner_text()) if c.locator(".span-title").count() else None
            date = norm(c.locator(".views-field-created .field-content").first.inner_text()) if c.locator(".views-field-created .field-content").count() else None
            snippet = norm(c.locator(".views-field-body .field-content").first.inner_text()) if c.locator(".views-field-body .field-content").count() else None

            full_url = urljoin(BASE, href) if href else None
            if title and full_url:
                rows.append({
                    "title": title,
                    "published_at": date,
                    "snippet": snippet,
                    "url": full_url
                })
        except Exception as e:
            print(f"    ⚠ Error extracting card {idx+1}: {e}")
            continue

    return rows

def main(max_pages=10):
    output_path = get_output_file()
    if output_path.exists():
        output_path.unlink()

    seen = set()
    all_rows = []

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()

        print(f"Will scrape pages 1 to {max_pages}")

        for page_num in range(1, max_pages + 1):
            # Navigate to specific page using ?page= parameter
            print(f"\nMoving to page {page_num}...")
            if not goto_page_number(page, page_num):
                print(f"Could not navigate to page {page_num}. Stopping.")
                break
            # Wait a bit more after navigation to ensure content is loaded
            page.wait_for_timeout(2000)

            print(f"\n{'='*80}")
            print(f"Scraping page {page_num}/{max_pages}")
            print(f"{'='*80}")

            # Scrape current page listing
            try:
                rows = scrape_current_page(page)
                print(f"Found {len(rows)} articles on this page")
            except Exception as e:
                print(f"⚠ Error scraping page: {e}")
                break

            # Fetch full content for each article
            for idx, row in enumerate(rows, start=1):
                if row["url"] in seen:
                    print(f"  [{idx}] Skipping duplicate: {row['title'][:60]}...")
                    continue
                seen.add(row["url"])

                print(f"  [{idx}] Fetching: {row['title'][:60]}...")
                description = extract_article_content(page, row["url"])

                # Navigate back to the correct page using URL
                if page_num > 1:
                    goto_page_number(page, page_num)
                else:
                    page.goto(f"{BASE}{LIST_PATH}", wait_until="networkidle", timeout=30000)
                page.wait_for_timeout(1000)

                # Save row with full data
                full_row = {
                    "source": "tustex",
                    "title": row["title"],
                    "published_at": row["published_at"],
                    "datetime": None,
                    "description": description,
                    "snippet": row["snippet"],
                    "quote_raw": None,
                    "url": row["url"],
                    "page": page_num
                }

                all_rows.append(full_row)
                pd.DataFrame([full_row]).to_csv(
                    output_path,
                    mode="a",
                    header=not output_path.exists(),
                    index=False,
                    encoding="utf-8"
                )
                print(f"  ✓ Saved to CSV")

            # Wait 30 seconds before moving to the next page
            if page_num < max_pages:
                print(f"\n⏳ Waiting 30 seconds before moving to page {page_num + 1}...")
                page.wait_for_timeout(30000)

        browser.close()

    df = pd.DataFrame(all_rows).drop_duplicates("url")
    print(f"\n{'='*80}")
    print(f"SCRAPING COMPLETE!")
    print(f"{'='*80}")
    print(f"Total articles scraped: {len(df)}")
    print(f"Total pages scraped: {page_num}")
    print(f"Output file: {output_path}")
    print(f"\nPreview:")
    print(df.head(10).to_string(index=False))

if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--pages", type=int, default=10, help="Number of pages to scrape (default: 10)")
    args = ap.parse_args()
    main(max_pages=args.pages)
