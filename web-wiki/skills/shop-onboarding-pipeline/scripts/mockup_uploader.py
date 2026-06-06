"""
mockup_uploader.py
--------------------
Uploads a JSON file to the mockup generator via Selenium,
then waits for the subsequent page to load before exiting.

Usage:
    python mockup_uploader.py shop_data.json
    python mockup_uploader.py --input shop_data.json
    python mockup_uploader.py --chrome-major 130

Dependencies:
    pip install selenium undetected-chromedriver
"""

from __future__ import annotations

import argparse
import logging
import os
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


# ── Constants ─────────────────────────────────────────────────────────────────
MOCKUP_URL = "https://<your-mockup-app>.lovable.app/internal"
PAGE_TIMEOUT = 20
POST_UPLOAD_TIMEOUT = 15
LOG_FILE = "mockup_uploader.log"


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


# ── Driver ────────────────────────────────────────────────────────────────────
def init_driver(chrome_major: Optional[int] = None) -> uc.Chrome:
    options = uc.ChromeOptions()
    options.add_argument("--start-maximized")
    options.add_argument("--disable-notifications")
    options.add_argument("--disable-popup-blocking")
    options.add_argument("--disable-blink-features=AutomationControlled")
    options.add_argument("--lang=en-US")
    version = chrome_major or 145
    driver = uc.Chrome(options=options, version_main=version)
    driver.set_page_load_timeout(PAGE_TIMEOUT)
    return driver


# ── Core logic ────────────────────────────────────────────────────────────────
def upload_json(driver: uc.Chrome, json_path: str) -> bool:
    """
    Navigate to the mockup generator, upload the JSON file via the hidden file input,
    and wait for the next page to finish loading.

    Returns True on success, False on failure.
    """
    abs_path = os.path.abspath(json_path)

    if not os.path.isfile(abs_path):
        log.error(f"JSON file not found: {abs_path}")
        return False

    # ── Step 1: Load the page ─────────────────────────────────────────────
    log.info(f"Navigating to {MOCKUP_URL}")
    driver.get(MOCKUP_URL)

    try:
        WebDriverWait(driver, PAGE_TIMEOUT).until(
            EC.presence_of_element_located((By.ID, "file-input"))
        )
    except TimeoutException:
        log.error("Timed out waiting for the upload page to load.")
        return False

    log.info("Page loaded. Uploading file...")

    # ── Step 2: Send the file path to the hidden <input type="file"> ─────
    file_input = driver.find_element(By.ID, "file-input")
    file_input.send_keys(abs_path)
    log.info(f"Sent file: {abs_path}")

    # ── Step 3: Wait for the page to change (URL or DOM shift) ───────────
    log.info("Waiting for post-upload page to load...")
    try:
        WebDriverWait(driver, POST_UPLOAD_TIMEOUT).until(
            lambda d: (
                # Either the URL changes away from the upload page…
                d.current_url.rstrip("/") != MOCKUP_URL.rstrip("/")
                # …or the file-input disappears (page re-rendered)
                or len(d.find_elements(By.ID, "file-input")) == 0
            )
        )
        # Give the new page a moment to fully settle
        time.sleep(2)
        log.info(f"Post-upload page loaded. Current URL: {driver.current_url}")
    except TimeoutException:
        log.warning(
            "Timed out waiting for post-upload transition. "
            "The upload may still have succeeded -- check the browser."
        )
        return False

    return True


# ── Entrypoint ────────────────────────────────────────────────────────────────
def run(json_path: str, chrome_major: Optional[int] = None) -> None:
    driver = init_driver(chrome_major=chrome_major)
    try:
        ok = upload_json(driver, json_path)
        if ok:
            log.info("Upload complete.")
        else:
            log.error("Upload failed -- see logs above.")
            sys.exit(1)
    except KeyboardInterrupt:
        log.info("Interrupted by user.")
    except WebDriverException as e:
        log.error(f"WebDriver error: {e}")
        sys.exit(1)
    finally:
        try:
            driver.quit()
        except Exception:
            pass


# ── CLI ───────────────────────────────────────────────────────────────────────
def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(
        description="Upload a JSON file to the mockup generator."
    )
    p.add_argument(
        "json_file",
        nargs="?",
        default=None,
        help="Path to the JSON file to upload.",
    )
    p.add_argument(
        "--input",
        default=None,
        help="Path to the JSON file (alternative to positional arg).",
    )
    p.add_argument(
        "--chrome-major",
        type=int,
        default=None,
        help="Pin Chrome major version (e.g. 130).",
    )
    return p.parse_args()


if __name__ == "__main__":
    args = parse_args()
    path = args.json_file or args.input
    if not path:
        print("Error: provide a JSON file path, e.g.:\n"
              "  python mockup_uploader.py shop_data.json", file=sys.stderr)
        sys.exit(1)
    run(json_path=path, chrome_major=args.chrome_major)
