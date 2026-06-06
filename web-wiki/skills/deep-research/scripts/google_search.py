#!/usr/bin/env python3
"""
google_search.py
-------------
Performs Google searches using undetected-chromedriver to bypass CAPTCHA.
Extracts organic results including title, url, and snippet.
Also supports full page scraping with caching.

Usage:
    python google_search.py "query"
    python google_search.py "query" --num 20
    python google_search.py "query" --output results.json

Dependencies:
    pip install selenium undetected-chromedriver beautifulsoup4 lxml
"""

from __future__ import annotations

import argparse
import json
import logging
import random
import re
import time
import traceback
from dataclasses import dataclass, asdict
from typing import Optional
from urllib.parse import urlparse

from bs4 import BeautifulSoup
from selenium.common.exceptions import (
    TimeoutException,
    WebDriverException,
    NoSuchElementException,
    StaleElementReferenceException,
)
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

try:
    import undetected_chromedriver as uc
except ImportError:
    raise SystemExit("Please install: pip install undetected-chromedriver")


PAGE_TIMEOUT = 20
BETWEEN_SEARCHES_MIN = 3.0
BETWEEN_SEARCHES_MAX = 6.0
BETWEEN_PAGES_MIN = 2.0
BETWEEN_PAGES_MAX = 5.0
MAX_PAGE_CHARS = 60_000
MAX_RETRIES = 3

GOOGLE_SEARCH_URL = "https://www.google.com/search?q={query}"

BLOCKED_DOMAINS = {
    "google.com",
    "google.co.uk",
    "maps.google.com",
    "play.google.com",
    "translate.google.com",
    "support.google.com",
    "youtube.com",
    "facebook.com",
    "instagram.com",
    "twitter.com",
    "x.com",
    "linkedin.com",
    "reddit.com",
}


logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[
        logging.StreamHandler(),
    ],
)
log = logging.getLogger(__name__)


@dataclass
class SearchResult:
    title: str
    url: str
    snippet: str = ""
    source: str = ""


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


def is_blocked_domain(url: str) -> bool:
    try:
        hostname = urlparse(url).hostname or ""
        hostname = hostname.lower().lstrip("www.")
        for blocked in BLOCKED_DOMAINS:
            if hostname == blocked or hostname.endswith("." + blocked):
                return True
    except Exception:
        return True
    return False


def search_google(
    driver: uc.Chrome,
    query: str,
    num_results: int = 10,
) -> list[SearchResult]:
    """
    Search Google for a query and return organic results.
    """
    results: list[SearchResult] = []
    query_encoded = query.replace(" ", "+")
    url = GOOGLE_SEARCH_URL.format(query=query_encoded)

    try:
        log.info(f"Searching: {query}")
        driver.get(url)

        WebDriverWait(driver, PAGE_TIMEOUT).until(
            EC.presence_of_element_located((By.CSS_SELECTOR, "div#search"))
        )
        time.sleep(1.5)

        page_text = driver.page_source[:3000].lower()
        if "captcha" in page_text or "unusual traffic" in page_text:
            log.warning("  CAPTCHA detected. Please solve in browser.")
            input("  Press Enter after solving... ")
            time.sleep(1)

        try:
            consent_btn = driver.find_element(
                By.XPATH,
                '//button[contains(., "Accept") or contains(., "I agree")]'
            )
            consent_btn.click()
            time.sleep(1)
        except (NoSuchElementException, StaleElementReferenceException):
            pass

        result_containers = driver.find_elements(
            By.CSS_SELECTOR,
            "div.g, div[data-hveid], div[data-snc]"
        )

        for container in result_containers:
            try:
                if len(results) >= num_results:
                    break

                link_el = container.find_element(By.CSS_SELECTOR, "a[href]")
                href = link_el.get_attribute("href") or ""

                if not href or not href.startswith("http"):
                    continue
                if is_blocked_domain(href):
                    continue

                title_el = container.find_element(By.CSS_SELECTOR, "h3")
                title = title_el.text if title_el.text else ""

                try:
                    snippet_el = container.find_element(
                        By.CSS_SELECTOR,
                        "div[data-sncf], div[role='heading'] + div, span.aLFJe"
                    )
                    snippet = snippet_el.text[:300]
                except NoSuchElementException:
                    snippet = ""

                if title and href:
                    results.append(SearchResult(
                        title=title.strip(),
                        url=href,
                        snippet=snippet.strip(),
                    ))
                    log.info(f"  Found: {title[:50]}")

            except (NoSuchElementException, StaleElementReferenceException):
                continue
            except Exception as e:
                log.debug(f"  Error extracting result: {e}")
                continue

    except TimeoutException:
        log.warning(f"  Search timed out: {query}")
    except WebDriverException as e:
        log.warning(f"  WebDriver error: {e}")
    except Exception as e:
        log.warning(f"  Unexpected error: {e}")
        log.debug(traceback.format_exc())

    return results


def search_batch(
    queries: list[str],
    chrome_major: Optional[int] = None,
    num_results_per_search: int = 10,
    store=None,
) -> dict[str, list[SearchResult]]:
    """
    Execute multiple searches with rate limiting.
    """
    try:
        from data_store import DataStore as _DataStore
        has_datastore = True
    except ImportError:
        has_datastore = False
        store = None

    all_results: dict[str, list[SearchResult]] = {}

    driver = init_driver(chrome_major)

    try:
        driver.get("https://www.google.com")
        time.sleep(2)
        log.info("Browser ready. Starting searches...")

        for idx, query in enumerate(queries):
            log.info(f"\n[{idx + 1}/{len(queries)}] {query}")

            results = search_google(driver, query, num_results_per_search)
            all_results[query] = results

            if idx < len(queries) - 1:
                delay = random.uniform(BETWEEN_SEARCHES_MIN, BETWEEN_SEARCHES_MAX)
                log.info(f"  Waiting {delay:.1f}s...")
                time.sleep(delay)

    finally:
        try:
            driver.quit()
        except Exception:
            pass

    return all_results


def save_results(results: dict[str, list[SearchResult]], path: str) -> None:
    output = {}
    for query, result_list in results.items():
        output[query] = [asdict(r) for r in result_list]

    with open(path, "w", encoding="utf-8") as f:
        json.dump(output, f, ensure_ascii=False, indent=2)

    log.info(f"Saved {sum(len(v) for v in results.values())} results to {path}")


def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(description="Google search with Selenium")
    p.add_argument("query", help="Search query", nargs="?")
    p.add_argument("--num", type=int, default=10, help="Number of results")
    p.add_argument("--output", "-o", help="Output JSON file")
    p.add_argument("--chrome-major", type=int, help="Chrome version")
    p.add_argument("--batch", "-b", help="File with queries (one per line)")
    return p.parse_args()


def load_queries_from_file(path: str) -> list[str]:
    with open(path, "r", encoding="utf-8") as f:
        return [line.strip() for line in f if line.strip()]


# ══════════════════════════════════════════════════════════════════════════════
#  PAGE SCRAPING  (from research_agent.py patterns)
# ══════════════════════════════════════════════════════════════════════════════

def scrape_page(driver: uc.Chrome, url: str,
              store=None) -> tuple[str, str]:
    """
    Visit a URL → (extracted_text, status). Status: 'ok'|'empty'|'error'.
    Captures FULL page content (up to MAX_PAGE_CHARS).
    """
    if store:
        cached = store.get_cached_page(url)
        if cached:
            return cached, "ok"

    for attempt in range(MAX_RETRIES):
        try:
            driver.get(url)
            WebDriverWait(driver, PAGE_TIMEOUT).until(
                lambda d: d.execute_script("return document.readyState") == "complete"
            )
            time.sleep(1.5)

            soup = BeautifulSoup(driver.page_source, "lxml")

            title = ""
            title_tag = soup.find("title")
            if title_tag:
                title = title_tag.get_text(strip=True)

            for tag in soup(["script", "style", "nav", "footer", "header",
                             "aside", "form", "noscript", "iframe",
                             "svg", "button", "input", "select", "textarea"]):
                tag.decompose()

            container = (
                soup.find("article")
                or soup.find("main")
                or soup.find("div", {"role": "main"})
                or soup.find("body")
            )
            if not container:
                return "", "empty"

            text = container.get_text(separator="\n", strip=True)
            text = re.sub(r"\n{3,}", "\n\n", text)
            text = text[:MAX_PAGE_CHARS]

            if len(text) < 50:
                return "", "empty"

            if title:
                text = f"[Page title: {title}]\n[URL: {url}]\n\n{text}"

            if store:
                store.cache_page(url, text)

            return text, "ok"

        except TimeoutException:
            log.warning(f"Timeout on {url} (attempt {attempt+1})")
            if attempt < MAX_RETRIES - 1:
                time.sleep(3)
        except WebDriverException as e:
            log.warning(f"WebDriver error on {url}: {e}")
            if attempt < MAX_RETRIES - 1:
                time.sleep(3)
        except Exception as e:
            log.warning(f"Error on {url}: {e}")
            break

    return "", "error"


__all__ = [
    "init_driver", "search_google", "search_batch", "scrape_page",
    "SearchResult", "save_results", "load_queries_from_file",
]


def main():
    args = parse_args()

    if args.batch:
        queries = load_queries_from_file(args.batch)
        log.info(f"Loaded {len(queries)} queries from {args.batch}")
        results = search_batch(queries, args.chrome_major, args.num)
        if args.output:
            save_results(results, args.output)
        return

    if not args.query:
        raise SystemExit("Usage: python google_search.py <query>")

    results = search_batch([args.query], args.chrome_major, args.num)
    results_list = list(results.values())[0]

    print(f"\n{'=' * 60}")
    print(f"Results for: {args.query}")
    print(f"{'=' * 60}")
    for r in results_list:
        print(f"\nTitle: {r.title}")
        print(f"URL: {r.url}")
        if r.snippet:
            print(f"Snippet: {r.snippet[:150]}...")

    if args.output:
        output = [asdict(r) for r in results_list]
        with open(args.output, "w", encoding="utf-8") as f:
            json.dump(output, f, ensure_ascii=False, indent=2)
        print(f"\nSaved to: {args.output}")


if __name__ == "__main__":
    main()