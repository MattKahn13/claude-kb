"""
main.py
-------
End-to-end pipeline for a single Etsy shop:
  1. Find the shop's email (via Google search → website scrape)
  2. Scrape all product listings from the Etsy shop
  3. Combine product JSONs into one file named after the shop
  4. Upload the combined JSON to the mockup generator

Uses a single shared browser session with cookie persistence so you
only need to press Enter once (first run). Subsequent runs reuse
saved cookies automatically.

Usage:
    python main.py MyEtsyShop
    python main.py MyEtsyShop --no-resume
    python main.py MyEtsyShop --chrome-major 130
    python main.py MyEtsyShop --skip-email
    python main.py MyEtsyShop --skip-upload

Dependencies:
    pip install selenium undetected-chromedriver requests
"""

from __future__ import annotations

import argparse
import glob
import json
import logging
import os
import pickle
import sys
import time
from typing import Optional

from selenium.common.exceptions import TimeoutException, WebDriverException
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

try:
    import undetected_chromedriver as uc
except ImportError:
    raise SystemExit("Please install: pip install undetected-chromedriver")

# ── Import functions from sibling scripts ─────────────────────────────────────
# Email scraper
from etsy_email_scraper import (
    google_search_for_website,
    process_shop as email_process_shop,
    load_contact_info,
    CONTACT_INFO_FILE,
)

# Shop scraper
from etsy_shop_scraper import (
    discover_listings,
    scrape_listing,
    download_images,
)

# Mockup uploader
from mockup_uploader import upload_json


# ── Constants ─────────────────────────────────────────────────────────────────
COOKIES_FILE = "cookies.pkl"
LOG_FILE = "main_pipeline.log"
PRODUCTS_DIR = "products"
PHOTOS_DIR = "product_photos"

PAGE_TIMEOUT = 60
BETWEEN_PAGES_MIN = 4.0
BETWEEN_PAGES_MAX = 8.0

MOCKUP_URL = "https://<your-mockup-app>.lovable.app/internal"


# ── Logging ───────────────────────────────────────────────────────────────────
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[
        logging.FileHandler(LOG_FILE, encoding="utf-8"),
        logging.StreamHandler(),
    ],
)
log = logging.getLogger(__name__)


# ── Driver + Cookie Management ────────────────────────────────────────────────
def init_driver(chrome_major: Optional[int] = None) -> uc.Chrome:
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


def save_cookies(driver: uc.Chrome, path: str = COOKIES_FILE) -> None:
    with open(path, "wb") as f:
        pickle.dump(driver.get_cookies(), f)
    log.info(f"Cookies saved to {path}")


def load_cookies(driver: uc.Chrome, path: str = COOKIES_FILE) -> bool:
    """Load cookies into the driver. Returns True if cookies were loaded."""
    if not os.path.exists(path):
        return False
    try:
        with open(path, "rb") as f:
            cookies = pickle.load(f)
        for cookie in cookies:
            # Some cookie fields can cause issues; drop problematic ones
            cookie.pop("sameSite", None)
            cookie.pop("expiry", None)
            try:
                driver.add_cookie(cookie)
            except Exception:
                pass
        log.info(f"Loaded {len(cookies)} cookies from {path}")
        return True
    except Exception as e:
        log.warning(f"Failed to load cookies: {e}")
        return False


def warm_up_driver(driver: uc.Chrome) -> None:
    """
    Navigate to Google and Etsy to seed domains for cookies.
    If saved cookies exist, load them and skip the manual prompt.
    Otherwise, prompt the user once, then save cookies for next time.
    """
    has_cookies = os.path.exists(COOKIES_FILE)

    # Visit Google first (needed for email scraper's google search)
    log.info("Opening Google...")
    driver.get("https://www.google.com")
    time.sleep(2)
    if has_cookies:
        load_cookies(driver, COOKIES_FILE)
        driver.refresh()
        time.sleep(1)

    # Visit Etsy (needed for shop scraper)
    log.info("Opening Etsy...")
    driver.get("https://www.etsy.com")
    time.sleep(2)
    if has_cookies:
        load_cookies(driver, COOKIES_FILE)
        driver.refresh()
        time.sleep(1)

    if not has_cookies:
        print("\n" + "=" * 60)
        print("  Browser is open on Etsy.")
        print("  Please dismiss any cookie/captcha/consent banners")
        print("  on BOTH Google and Etsy tabs if needed.")
        print("  (This is a one-time setup -- cookies will be saved.)")
        print("=" * 60 + "\n")
        input("  Press Enter when ready... ")

    # Save cookies from both domains
    # Navigate back to Google to grab its cookies too
    driver.get("https://www.google.com")
    time.sleep(1)
    save_cookies(driver)

    log.info("Browser warmed up and ready.")


# ── Step 1: Find Email ────────────────────────────────────────────────────────
def step_find_email(driver: uc.Chrome, shop_name: str) -> dict:
    """
    Google the shop name, find its website, extract email.
    Returns {email, website, status}.
    """
    log.info(f"\n{'=' * 60}")
    log.info(f"STEP 1: Finding email for '{shop_name}'")
    log.info(f"{'=' * 60}")

    website_url = google_search_for_website(driver, shop_name)

    if not website_url:
        log.info(f"  No standalone website found for {shop_name}")
        return {"email": "", "website": "", "status": "no_website"}

    # Load contact info for form filling fallback
    contact_info = load_contact_info(CONTACT_INFO_FILE)
    result = email_process_shop(driver, shop_name, website_url, contact_info)

    log.info(f"  Email result: {result['status']} -- {result.get('email', 'n/a')}")

    # Save locally
    email_file = f"{shop_name}_email.json"
    with open(email_file, "w", encoding="utf-8") as f:
        json.dump({"shop_name": shop_name, **result}, f, indent=2)
    log.info(f"  Saved to {email_file}")

    return result


# ── Step 2: Scrape Shop ──────────────────────────────────────────────────────
def step_scrape_shop(
    driver: uc.Chrome, shop_name: str, resume: bool = True
) -> list[str]:
    """
    Scrape all listings from the Etsy shop. Downloads images and saves
    per-product JSONs to products/.
    Returns list of JSON file paths created.
    """
    log.info(f"\n{'=' * 60}")
    log.info(f"STEP 2: Scraping Etsy shop '{shop_name}'")
    log.info(f"{'=' * 60}")

    os.makedirs(PRODUCTS_DIR, exist_ok=True)
    os.makedirs(PHOTOS_DIR, exist_ok=True)

    import random

    # Checkpoint
    checkpoint_file = f"{shop_name}_scrape_checkpoint.json"
    completed_ids: list[str] = []
    cached_listings: list[dict] = []

    if resume and os.path.exists(checkpoint_file):
        try:
            with open(checkpoint_file, "r") as f:
                cp = json.load(f)
            completed_ids = cp.get("completed_ids", [])
            cached_listings = cp.get("listings", [])
            log.info(f"  Resumed checkpoint: {len(completed_ids)} already done")
        except Exception:
            pass

    def _save_cp(cids, listings):
        with open(checkpoint_file, "w") as f:
            json.dump({"completed_ids": cids, "listings": listings}, f)

    # Discover listings
    if cached_listings:
        listings = cached_listings
        log.info(f"  Using {len(listings)} cached listings from checkpoint")
    else:
        shop_url = f"https://www.etsy.com/shop/{shop_name}"
        log.info(f"  Navigating to {shop_url}")
        driver.get(shop_url)
        time.sleep(3)
        listings = discover_listings(driver, shop_name)
        _save_cp(completed_ids, listings)

    if not listings:
        log.warning("  No listings found!")
        return []

    json_paths = []

    for idx, listing_info in enumerate(listings):
        lid = listing_info["id"]
        url = listing_info["url"]

        if lid in completed_ids:
            path = os.path.join(PRODUCTS_DIR, f"{lid}.json")
            if os.path.exists(path):
                json_paths.append(path)
            continue

        log.info(
            f"  [{idx + 1}/{len(listings)}] Scraping {lid}: "
            f"{listing_info.get('title_hint', '')[:60]}"
        )

        product, status = scrape_listing(driver, url, lid)

        if status == "ok":
            product["photos"] = download_images(product, PHOTOS_DIR)
            product.pop("image_urls", None)

            path = os.path.join(PRODUCTS_DIR, f"{lid}.json")
            with open(path, "w", encoding="utf-8") as f:
                json.dump(product, f, ensure_ascii=False, indent=2)
            json_paths.append(path)
            log.info(f"    ✓ {product['title'][:50]} -- {len(product['photos'])} photos")
        elif status == "error":
            log.warning(f"    ✗ Failed: {lid}")

        completed_ids.append(lid)
        _save_cp(completed_ids, listings)

        delay = random.uniform(BETWEEN_PAGES_MIN, BETWEEN_PAGES_MAX)
        time.sleep(delay)

    log.info(f"  Scraped {len(json_paths)} products total.")
    return json_paths


# ── Step 3: Combine JSONs ────────────────────────────────────────────────────
def step_combine_json(shop_name: str) -> str:
    """
    Combine all per-product JSONs in products/ into one file
    named {shop_name}.json. Returns the output path.
    """
    log.info(f"\n{'=' * 60}")
    log.info(f"STEP 3: Combining product JSONs → {shop_name}.json")
    log.info(f"{'=' * 60}")

    combined = []
    for filepath in sorted(glob.glob(os.path.join(PRODUCTS_DIR, "*.json"))):
        try:
            with open(filepath, "r", encoding="utf-8") as f:
                combined.append(json.load(f))
        except Exception as e:
            log.warning(f"  Skipping {filepath}: {e}")

    output_file = f"{shop_name}.json"
    with open(output_file, "w", encoding="utf-8") as f:
        json.dump(combined, f, indent=2, ensure_ascii=False)

    log.info(f"  Combined {len(combined)} products into {output_file}")
    return output_file


# ── Step 4: Upload to mockup generator ────────────────────────────────────────────────
def step_upload(driver: uc.Chrome, json_path: str) -> bool:
    """Upload the combined JSON to mockup generator."""
    log.info(f"\n{'=' * 60}")
    log.info(f"STEP 4: Uploading {json_path} to mockup generator")
    log.info(f"{'=' * 60}")

    return upload_json(driver, json_path)


# ── Main ──────────────────────────────────────────────────────────────────────
def run(
    shop_name: str,
    chrome_major: Optional[int] = None,
    resume: bool = True,
    skip_email: bool = False,
    skip_upload: bool = False,
) -> None:

    driver = init_driver(chrome_major=chrome_major)

    try:
        warm_up_driver(driver)

        # Step 1
        if not skip_email:
            email_result = step_find_email(driver, shop_name)
        else:
            log.info("Skipping email step (--skip-email)")

        # Step 2
        step_scrape_shop(driver, shop_name, resume=resume)

        # Step 3
        combined_path = step_combine_json(shop_name)

        # Step 4
        if not skip_upload:
            ok = step_upload(driver, combined_path)
            if ok:
                log.info("Pipeline complete -- mockup should be generating.")
            else:
                log.error("Upload step failed.")
        else:
            log.info("Skipping upload step (--skip-upload)")

        log.info(f"\n{'=' * 60}")
        log.info("ALL DONE")
        log.info(f"{'=' * 60}")

    except KeyboardInterrupt:
        log.info("Interrupted by user. Progress is saved -- rerun with --resume.")
    finally:
        # Save cookies before quitting so next run skips the prompt
        try:
            save_cookies(driver)
        except Exception:
            pass
        try:
            driver.quit()
        except Exception:
            pass


# ── CLI ───────────────────────────────────────────────────────────────────────
def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(
        description="Full pipeline: email -> scrape -> combine -> upload to mockup generator."
    )
    p.add_argument("shop_name", help="Etsy shop name to process.")
    p.add_argument(
        "--chrome-major", type=int, default=None,
        help="Pin Chrome major version (e.g. 130).",
    )
    p.add_argument(
        "--resume", action="store_true", default=True,
        help="Resume scraping from checkpoint (default: on).",
    )
    p.add_argument(
        "--no-resume", dest="resume", action="store_false",
        help="Start fresh, ignoring any checkpoint.",
    )
    p.add_argument(
        "--skip-email", action="store_true", default=False,
        help="Skip the email-finding step.",
    )
    p.add_argument(
        "--skip-upload", action="store_true", default=False,
        help="Skip the mockup generator upload step.",
    )
    return p.parse_args()


if __name__ == "__main__":
    args = parse_args()
    run(
        shop_name=args.shop_name,
        chrome_major=args.chrome_major,
        resume=args.resume,
        skip_email=args.skip_email,
        skip_upload=args.skip_upload,
    )
