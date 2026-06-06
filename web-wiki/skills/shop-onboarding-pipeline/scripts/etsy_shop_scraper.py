"""
etsy_scraper.py
---------------
Scrapes all product listings from an Etsy shop page, then visits each listing
to extract product data (title, description, price, photos, materials,
measurements) and download full-resolution images.

Output:
    products/           -- One JSON file per product: {listing_id}.json
    product_photos/     -- All product images: {listing_id}_photo_{index}.jpg

Each JSON contains a `photos` array of objects. Every photo object includes:
    - filename:       local downloaded file  (e.g. "1234_photo_01.jpg")
    - url:            direct image link       (il_794xN  resolution)
    - url_794xN:      794-pixel-wide variant
    - url_fullxfull:  full-resolution variant
    - url_1588xN:     2× retina variant
    - url_thumbnail:  340×270 thumbnail
    - alt_text:       Etsy-generated image description

Usage:
    python etsy_scraper.py
    python etsy_scraper.py --shop my_etsy_shop
    python etsy_scraper.py --resume

The script opens a Chrome window for you to handle any cookie/captcha prompts.
Once you press Enter, scraping begins automatically.

Dependencies:
    pip install selenium undetected-chromedriver requests
"""

from __future__ import annotations

import argparse
import json
import logging
import os
import random
import re
import time
import traceback
from typing import Optional
from urllib.parse import urljoin, urlparse

import requests
from selenium.common.exceptions import (
    NoSuchElementException,
    TimeoutException,
    WebDriverException,
)
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait

try:
    import undetected_chromedriver as uc
except ImportError:
    raise SystemExit("Please install: pip install undetected-chromedriver")


# ── Constants ──────────────────────────────────────────────────────────────────
DEFAULT_SHOP       = "annunciationshop"
PRODUCTS_DIR       = "products"
PHOTOS_DIR         = "product_photos"
CHECKPOINT_FILE    = "etsy_scraper_checkpoint.json"
LOG_FILE           = "etsy_scraper.log"

PAGE_TIMEOUT          = 60
BETWEEN_PAGES_MIN     = 4.0
BETWEEN_PAGES_MAX     = 8.0
BETWEEN_SHOP_PAGES    = 3.0
MAX_RETRIES           = 2
CONSECUTIVE_FAIL_HALT = 4
IMAGE_DOWNLOAD_DELAY  = 0.5

ETSY_BASE = "https://www.etsy.com"


# ── Logging ────────────────────────────────────────────────────────────────────
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[
        logging.FileHandler(LOG_FILE, encoding="utf-8"),
        logging.StreamHandler(),
    ],
)
log = logging.getLogger(__name__)


# ── Driver ─────────────────────────────────────────────────────────────────────
def init_driver(chrome_major: Optional[int] = None) -> uc.Chrome:
    # Delete stale cached driver to force a fresh download
    import shutil, pathlib, os
    appdata = os.environ.get("APPDATA", "")
    if appdata:
        cache_dir = pathlib.Path(appdata) / "undetected_chromedriver"
    else:
        cache_dir = pathlib.Path.home() / "appdata" / "roaming" / "undetected_chromedriver"
    if cache_dir.exists():
        log.info(f"Clearing cached chromedriver at {cache_dir}")
        shutil.rmtree(cache_dir, ignore_errors=True)

    options = uc.ChromeOptions()
    options.add_argument("--start-maximized")
    options.add_argument("--disable-notifications")
    options.add_argument("--disable-popup-blocking")
    options.add_argument("--disable-blink-features=AutomationControlled")
    options.add_argument("--lang=en-US")
    version = chrome_major or 146
    driver = uc.Chrome(options=options, version_main=version)
    driver.set_page_load_timeout(PAGE_TIMEOUT)
    return driver


# ── Manual ready-check ─────────────────────────────────────────────────────────
def wait_for_user(driver: uc.Chrome, shop_url: str) -> None:
    """Open the shop page and let the user handle any captcha / cookie wall."""
    log.info(f"Opening shop page: {shop_url}")
    try:
        driver.get(shop_url)
    except Exception as e:
        log.warning(f"driver.get() timed out ({e}), retrying via JS navigation...")
        try:
            driver.execute_script(f"window.location.href = '{shop_url}';")
        except Exception:
            pass
    # Give the page a moment to start loading
    import time; time.sleep(3)

    print("\n" + "=" * 60)
    print("  The Etsy shop page is loading in the browser.")
    print("  If there's a captcha or cookie prompt, handle it now.")
    print("  Once the shop page looks normal, come back here")
    print("  and press Enter to begin scraping.")
    print("=" * 60 + "\n")
    input("  Press Enter when ready... ")

    try:
        url = driver.current_url.lower()
    except Exception:
        raise SystemExit(
            "Browser window was closed. Please re-run and keep the browser open."
        )
    if "captcha" in url:
        raise SystemExit(
            "Still on a captcha page. Please re-run and complete the captcha."
        )

    log.info("User confirmed ready. Starting scrape...")


# ── Shop listing discovery ─────────────────────────────────────────────────────
def discover_listings(driver: uc.Chrome, shop_name: str) -> list[dict]:
    """
    Paginate through the shop and collect all listing URLs + IDs.
    Returns list of {id, url, title}.
    """
    listings = {}
    page = 1

    while True:
        url = f"{ETSY_BASE}/shop/{shop_name}?page={page}&ref=pagination"
        if page == 1:
            url = f"{ETSY_BASE}/shop/{shop_name}"

        log.info(f"Fetching shop page {page}: {url}")

        try:
            driver.get(url)
            WebDriverWait(driver, PAGE_TIMEOUT).until(
                lambda d: d.execute_script("return document.readyState") == "complete"
            )
            time.sleep(2)
        except TimeoutException:
            log.warning(f"Timeout loading shop page {page}, stopping pagination.")
            break

        # Find listing cards
        cards = driver.find_elements(
            By.CSS_SELECTOR,
            'a.listing-link[data-listing-id]'
        )

        if not cards:
            # Try alternate selector
            cards = driver.find_elements(
                By.CSS_SELECTOR,
                '[data-listing-card-v2] a[href*="/listing/"]'
            )

        found_new = False
        for card in cards:
            href = card.get_attribute("href") or ""
            listing_id = card.get_attribute("data-listing-id") or ""

            if not listing_id:
                # Try to extract from URL
                m = re.search(r'/listing/(\d+)/', href)
                if m:
                    listing_id = m.group(1)

            if listing_id and listing_id not in listings:
                # Clean the URL (remove tracking params)
                clean_url = re.sub(r'\?.*$', '', href)
                title_attr = card.get_attribute("title") or ""
                listings[listing_id] = {
                    "id": listing_id,
                    "url": clean_url,
                    "title_hint": title_attr,
                }
                found_new = True

        log.info(f"  Page {page}: found {len(cards)} cards, {len(listings)} unique listings total")

        if not found_new:
            log.info("  No new listings found -- end of shop pages.")
            break

        # Check if there's a next page
        next_btns = driver.find_elements(
            By.CSS_SELECTOR, 'a[data-page][rel="next"], a.wt-btn[href*="page="]'
        )
        has_next = False
        for btn in next_btns:
            href = btn.get_attribute("href") or ""
            if f"page={page + 1}" in href:
                has_next = True
                break

        if not has_next:
            # Also try: did we see a pagination link for the next page?
            all_page_links = driver.find_elements(By.CSS_SELECTOR, 'a[data-page]')
            for pl in all_page_links:
                if pl.get_attribute("data-page") == str(page + 1):
                    has_next = True
                    break

        if not has_next:
            log.info("  No next-page link found -- end of shop pages.")
            break

        page += 1
        time.sleep(random.uniform(BETWEEN_SHOP_PAGES, BETWEEN_SHOP_PAGES + 2))

    result = list(listings.values())
    log.info(f"Discovered {len(result)} total listings.")
    return result


# ── Listing data extraction ────────────────────────────────────────────────────
def make_image_url_variants(url: str) -> dict:
    """
    Given any Etsy image URL, produce all useful resolution variants.
    Returns dict with keys: fullxfull, 794xN, 1588xN, 340x270, original.
    """
    variants = {"original": url}
    replacements = {
        "fullxfull": "il_fullxfull.",
        "794xN":     "il_794xN.",
        "1588xN":    "il_1588xN.",
        "340x270":   "il_340x270.",
    }
    for key, prefix in replacements.items():
        variants[key] = re.sub(r'il_[a-zA-Z0-9]+x[a-zA-Z0-9]+\.', prefix, url)
    return variants


def extract_json_ld(driver: uc.Chrome) -> Optional[dict]:
    """Extract the Product JSON-LD from the page if present."""
    scripts = driver.find_elements(By.CSS_SELECTOR, 'script[type="application/ld+json"]')
    for s in scripts:
        try:
            data = json.loads(s.get_attribute("textContent") or "")
            if isinstance(data, dict) and data.get("@type") == "Product":
                return data
        except (json.JSONDecodeError, Exception):
            continue
    return None


def extract_listing_data(driver: uc.Chrome, listing_id: str) -> dict:
    """
    Extract product data from the current listing page.
    Primary source: JSON-LD structured data.
    Fallback: DOM selectors.
    """
    product = {
        "listing_id": listing_id,
        "title": "",
        "description": "",
        "price": "",
        "currency": "USD",
        "materials": [],
        "measurements": "",
        "image_urls": [],
        "photos": [],         # rich photo objects: {url, url_794xN, url_fullxfull, ...}
        "url": driver.current_url,
    }

    # ── Try JSON-LD first (most reliable) ──
    ld = extract_json_ld(driver)
    if ld:
        product["title"] = ld.get("name", "")
        product["description"] = ld.get("description", "")

        offers = ld.get("offers", {})
        if isinstance(offers, dict):
            product["price"] = offers.get("price", "")
            product["currency"] = offers.get("priceCurrency", "USD")

        # Materials from LD
        mat = ld.get("material", "")
        if mat:
            product["materials"] = [m.strip() for m in mat.split("/") if m.strip()]

        # Images from LD -- build rich photo objects
        images = ld.get("image", [])
        for img in images:
            if isinstance(img, dict):
                url = img.get("contentURL", "")
                thumb = img.get("thumbnail", "")
                alt_text = img.get("description", "")
            elif isinstance(img, str):
                url = img
                thumb = ""
                alt_text = ""
            else:
                continue

            if not url:
                continue

            # Ensure we have the fullxfull version
            if "fullxfull" not in url:
                url = re.sub(r'il_\d+xN\.', 'il_fullxfull.', url)
                url = re.sub(r'il_\d+x\d+\.', 'il_fullxfull.', url)

            variants = make_image_url_variants(url)
            photo_obj = {
                "url":           variants["794xN"],
                "url_794xN":     variants["794xN"],
                "url_fullxfull": variants["fullxfull"],
                "url_1588xN":    variants["1588xN"],
                "url_thumbnail": variants["340x270"],
                "alt_text":      alt_text,
            }
            product["image_urls"].append(variants["fullxfull"])
            product["photos"].append(photo_obj)

    # ── DOM fallbacks ──
    if not product["title"]:
        try:
            el = driver.find_element(By.CSS_SELECTOR, 'h1[data-buy-box-listing-title]')
            product["title"] = el.text.strip()
        except NoSuchElementException:
            pass

    if not product["description"]:
        try:
            el = driver.find_element(
                By.CSS_SELECTOR,
                '[data-product-details-description-text-content]'
            )
            product["description"] = el.text.strip()
        except NoSuchElementException:
            pass

    if not product["price"]:
        try:
            el = driver.find_element(
                By.CSS_SELECTOR,
                '[data-buy-box-region="price"] .wt-text-title-larger'
            )
            raw = el.text.strip()
            product["price"] = re.sub(r'[^\d.,]', '', raw.split('\n')[0])
        except NoSuchElementException:
            pass

    if not product["materials"]:
        try:
            el = driver.find_element(
                By.CSS_SELECTOR,
                '#legacy-materials-product-details'
            )
            raw = el.get_attribute("textContent") or ""
            raw = raw.replace("Materials:", "").strip()
            product["materials"] = [m.strip() for m in raw.split(",") if m.strip()]
        except NoSuchElementException:
            pass

    # Extract measurements from description if not already separate
    desc = product["description"]
    if desc:
        m = re.search(
            r'(?:Measurements?|Dimensions?)[:\s]*(.+?)(?:\n\n|\Z)',
            desc,
            re.DOTALL | re.IGNORECASE
        )
        if m:
            product["measurements"] = m.group(1).strip()

    # Fallback: grab image URLs from carousel if JSON-LD missed them
    if not product["image_urls"]:
        imgs = driver.find_elements(
            By.CSS_SELECTOR,
            '[data-carousel-pane] img[data-src-zoom-image]'
        )
        for img in imgs:
            url = img.get_attribute("data-src-zoom-image") or ""
            if url:
                product["image_urls"].append(url)
                variants = make_image_url_variants(url)
                photo_obj = {
                    "url":           variants["794xN"],
                    "url_794xN":     variants["794xN"],
                    "url_fullxfull": variants["fullxfull"],
                    "url_1588xN":    variants["1588xN"],
                    "url_thumbnail": variants["340x270"],
                    "alt_text":      img.get_attribute("alt") or "",
                }
                product["photos"].append(photo_obj)

    # Secondary fallback: grab from any listing image src on the page
    if not product["image_urls"]:
        imgs = driver.find_elements(
            By.CSS_SELECTOR,
            'ul[data-carousel-pagination] img, '
            '.image-carousel-container img[src*="etsystatic.com"]'
        )
        for img in imgs:
            url = (
                img.get_attribute("data-src-zoom-image")
                or img.get_attribute("data-src")
                or img.get_attribute("src")
                or ""
            )
            if url and "etsystatic.com" in url and "/il/" in url:
                product["image_urls"].append(url)
                variants = make_image_url_variants(url)
                photo_obj = {
                    "url":           variants["794xN"],
                    "url_794xN":     variants["794xN"],
                    "url_fullxfull": variants["fullxfull"],
                    "url_1588xN":    variants["1588xN"],
                    "url_thumbnail": variants["340x270"],
                    "alt_text":      img.get_attribute("alt") or "",
                }
                product["photos"].append(photo_obj)

    # Deduplicate images while preserving order (sync both lists)
    seen = set()
    deduped_urls = []
    deduped_photos = []
    for u, p in zip(product["image_urls"], product["photos"]):
        if u not in seen:
            seen.add(u)
            deduped_urls.append(u)
            deduped_photos.append(p)
    product["image_urls"] = deduped_urls
    product["photos"] = deduped_photos

    return product


def scrape_listing(driver: uc.Chrome, listing_url: str, listing_id: str) -> tuple[dict, str]:
    """
    Navigate to a listing page and extract data.
    Returns (product_dict, status) where status is 'ok', 'error', or 'empty'.
    """
    url = listing_url.strip()
    if not url.startswith("http"):
        url = "https://" + url

    for attempt in range(MAX_RETRIES):
        try:
            driver.get(url)
            WebDriverWait(driver, PAGE_TIMEOUT).until(
                lambda d: d.execute_script("return document.readyState") == "complete"
            )
            time.sleep(2)  # let JS settle

            # Check for captcha / auth wall
            current = driver.current_url
            if "captcha" in current.lower():
                log.warning(f"  Captcha hit on {url}")
                return {}, "error"

            data = extract_listing_data(driver, listing_id)

            if data.get("title"):
                return data, "ok"
            else:
                return data, "empty"

        except TimeoutException:
            log.warning(f"  Timeout on {url} (attempt {attempt + 1}/{MAX_RETRIES})")
            if attempt < MAX_RETRIES - 1:
                time.sleep(3)
        except WebDriverException as e:
            log.warning(f"  WebDriver error: {e} (attempt {attempt + 1})")
            if attempt < MAX_RETRIES - 1:
                time.sleep(3)
        except Exception as e:
            log.warning(f"  Unexpected error on {url}: {e}")
            log.debug(traceback.format_exc())
            break

    return {}, "error"


# ── Image downloading ──────────────────────────────────────────────────────────
def download_images(product: dict, photos_dir: str) -> list[dict]:
    """
    Download all images for a product. Updates each photo object with a
    'filename' key pointing to the local file.
    Returns the updated photos list.
    """
    listing_id = product["listing_id"]
    session = requests.Session()
    session.headers.update({
        "User-Agent": (
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/145.0.0.0 Safari/537.36"
        ),
        "Referer": "https://www.etsy.com/",
    })

    photos = product.get("photos", [])
    image_urls = product.get("image_urls", [])

    for idx, img_url in enumerate(image_urls, start=1):
        # Determine file extension from URL
        ext = "jpg"
        parsed = urlparse(img_url)
        path_lower = parsed.path.lower()
        if ".png" in path_lower:
            ext = "png"
        elif ".webp" in path_lower:
            ext = "webp"

        filename = f"{listing_id}_photo_{idx:02d}.{ext}"
        filepath = os.path.join(photos_dir, filename)

        # Attach filename to the corresponding photo object
        if idx - 1 < len(photos):
            photos[idx - 1]["filename"] = filename

        if os.path.exists(filepath):
            log.info(f"    Image already exists: {filename}")
            continue

        try:
            resp = session.get(img_url, timeout=30, stream=True)
            resp.raise_for_status()
            with open(filepath, "wb") as f:
                for chunk in resp.iter_content(chunk_size=8192):
                    f.write(chunk)
            log.info(f"    Downloaded: {filename} ({os.path.getsize(filepath)} bytes)")
            time.sleep(IMAGE_DOWNLOAD_DELAY)
        except Exception as e:
            log.warning(f"    Failed to download {img_url}: {e}")
            if idx - 1 < len(photos):
                photos[idx - 1]["filename"] = f"FAILED_{filename}"

    return photos


# ── Checkpoint ─────────────────────────────────────────────────────────────────
def load_checkpoint() -> dict:
    if os.path.exists(CHECKPOINT_FILE):
        try:
            with open(CHECKPOINT_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            pass
    return {"completed_ids": [], "listings": []}


def save_checkpoint(completed_ids: list[str], listings: list[dict]) -> None:
    with open(CHECKPOINT_FILE, "w", encoding="utf-8") as f:
        json.dump(
            {"completed_ids": completed_ids, "listings": listings},
            f, ensure_ascii=False, indent=2,
        )


# ── Main ───────────────────────────────────────────────────────────────────────
def run(
    shop_name: str = DEFAULT_SHOP,
    chrome_major: Optional[int] = None,
    resume: bool = True,
) -> None:

    os.makedirs(PRODUCTS_DIR, exist_ok=True)
    os.makedirs(PHOTOS_DIR, exist_ok=True)

    checkpoint = load_checkpoint() if resume else {"completed_ids": [], "listings": []}
    completed_ids: list[str] = checkpoint.get("completed_ids", [])

    driver = init_driver(chrome_major=chrome_major)

    try:
        shop_url = f"{ETSY_BASE}/shop/{shop_name}"
        wait_for_user(driver, shop_url)

        # ── Phase 1: Discover listings ──
        if resume and checkpoint.get("listings"):
            listings = checkpoint["listings"]
            log.info(f"Resumed with {len(listings)} listings from checkpoint.")
        else:
            listings = discover_listings(driver, shop_name)
            save_checkpoint(completed_ids, listings)

        if not listings:
            log.warning("No listings found! Check the shop name or page structure.")
            return

        # ── Phase 2: Scrape each listing ──
        consecutive_errors = 0

        for idx, listing_info in enumerate(listings):
            lid = listing_info["id"]
            url = listing_info["url"]

            if lid in completed_ids:
                log.info(f"[{idx + 1}/{len(listings)}] Skipping (cached): {lid}")
                continue

            log.info(
                f"[{idx + 1}/{len(listings)}] Scraping listing {lid}: "
                f"{listing_info.get('title_hint', url)[:80]}"
            )

            product, status = scrape_listing(driver, url, lid)

            if status == "ok":
                log.info(
                    f"  ✓ {product['title'][:60]} -- "
                    f"{len(product['photos'])} photos, ${product['price']}"
                )
                consecutive_errors = 0

                # Download images
                product["photos"] = download_images(product, PHOTOS_DIR)

                # Remove internal image_urls list (all URLs are in photos[])
                product.pop("image_urls", None)

                # Save individual JSON
                json_path = os.path.join(PRODUCTS_DIR, f"{lid}.json")
                with open(json_path, "w", encoding="utf-8") as f:
                    json.dump(product, f, ensure_ascii=False, indent=2)
                log.info(f"  Saved: {json_path}")

            elif status == "empty":
                log.info(f"  -- Empty/no data for listing {lid}")
                consecutive_errors = 0

            elif status == "error":
                log.warning(f"  ✗ Failed to scrape listing {lid}")
                consecutive_errors += 1

                if consecutive_errors >= CONSECUTIVE_FAIL_HALT:
                    log.error(
                        f"\n{'=' * 60}\n"
                        f"SYSTEMIC FAILURE: {consecutive_errors} consecutive errors.\n"
                        f"Etsy may be blocking or rate-limiting.\n"
                        f"Progress saved. Re-run with --resume to continue.\n"
                        f"{'=' * 60}"
                    )
                    save_checkpoint(completed_ids, listings)
                    raise SystemExit("Halting due to systemic failures.")

            completed_ids.append(lid)
            save_checkpoint(completed_ids, listings)

            # Polite delay
            delay = random.uniform(BETWEEN_PAGES_MIN, BETWEEN_PAGES_MAX)
            time.sleep(delay)

    except KeyboardInterrupt:
        log.info("Interrupted. Progress saved -- re-run with --resume to continue.")
    finally:
        try:
            driver.quit()
        except Exception:
            pass

    log.info(
        f"\nDone! Results:\n"
        f"  Product JSON files: {os.path.abspath(PRODUCTS_DIR)}/\n"
        f"  Product photos:     {os.path.abspath(PHOTOS_DIR)}/\n"
        f"  Scraped {len(completed_ids)} / {len(listings)} listings."
    )


# ── CLI ────────────────────────────────────────────────────────────────────────
def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(
        description="Scrape Etsy shop listings into JSON + photos for DTC migration."
    )
    p.add_argument(
        "--shop", default=DEFAULT_SHOP,
        help=f"Etsy shop name (default: {DEFAULT_SHOP})."
    )
    p.add_argument(
        "--chrome-major", type=int, default=None,
        help="Pin Chrome major version (e.g. 145)."
    )
    p.add_argument(
        "--resume", action="store_true", default=True,
        help="Resume from checkpoint (default: on)."
    )
    p.add_argument(
        "--no-resume", dest="resume", action="store_false",
        help="Ignore checkpoint and start fresh."
    )
    return p.parse_args()


if __name__ == "__main__":
    args = parse_args()
    run(
        shop_name=args.shop,
        chrome_major=args.chrome_major,
        resume=args.resume,
    )
