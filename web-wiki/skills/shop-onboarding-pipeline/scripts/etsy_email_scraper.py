"""
etsy_email_scraper.py
---------------------
Reads shop names from the CSV produced by etsy_shop_scraper.py, searches each
on Google, clicks the first non-marketplace result, and extracts any email
address found on the page (prioritising mailto: links and footer content).

If no email is found on the main page, the scraper will:
  1. Navigate to /contact and /contact-us to search for an email there.
  2. If still no email, attempt to fill and auto-submit any contact form found,
     using the details from email.txt (in the same directory).

Output is a CSV with columns: shop_name, email, website, status
  status values:
    - found          → email extracted successfully
    - form_submitted → no email found, but a contact form was filled & submitted
    - no_email       → website found but no email and no contact form
    - no_website     → only marketplace results (Etsy, Amazon, eBay, etc.)
    - error          → something went wrong during scraping

Usage:
    python etsy_email_scraper.py
    python etsy_email_scraper.py --input my_shops.csv
    python etsy_email_scraper.py --resume
    python etsy_email_scraper.py --no-resume
    python etsy_email_scraper.py --recheck          # re-process no_email entries

Dependencies:
    pip install selenium undetected-chromedriver
"""

from __future__ import annotations

import argparse
import csv
import json
import logging
import os
import random
import re
import time
import traceback
from typing import Optional
from urllib.parse import urlparse, urljoin

from selenium.common.exceptions import (
    TimeoutException,
    WebDriverException,
    NoSuchElementException,
    StaleElementReferenceException,
    ElementNotInteractableException,
)
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait, Select
from selenium.webdriver.support import expected_conditions as EC

try:
    import undetected_chromedriver as uc
except ImportError:
    raise SystemExit("Please install: pip install undetected-chromedriver")


# ── Constants ──────────────────────────────────────────────────────────────────
INPUT_CSV        = "etsy_shops.csv"
OUTPUT_CSV       = "etsy_shop_emails.csv"
CHECKPOINT_FILE  = "email_scraper_checkpoint.json"
LOG_FILE         = "email_scraper.log"
CONTACT_INFO_FILE = "email.txt"

PAGE_TIMEOUT          = 20
BETWEEN_SHOPS_MIN     = 4.0
BETWEEN_SHOPS_MAX     = 8.0
BETWEEN_GOOGLE_MIN    = 3.0
BETWEEN_GOOGLE_MAX    = 6.0
MAX_RETRIES           = 2
CONSECUTIVE_FAIL_HALT = 5

GOOGLE_SEARCH_URL = "https://www.google.com/search?q={query}"

# Contact page paths to try (in order)
CONTACT_PATHS = ["/contact", "/contact-us","/contact-me", "/pages/contact", "/pages/contact-us"]

# ── Domains to skip in Google results ──────────────────────────────────────────
BLOCKED_DOMAINS = {
    "etsy.com",
    "amazon.com",
    "ebay.com",
    "facebook.com",
    "instagram.com",
    "twitter.com",
    "x.com",
    "pinterest.com",
    "walmart.com",
    "target.com",
    "tiktok.com",
    "youtube.com",
    "linkedin.com",
    "reddit.com",
    "yelp.com",
    "aliexpress.com",
    "alibaba.com",
    "wish.com",
    "mercari.com",
    "poshmark.com",
    "depop.com",
    "bonanza.com",
    "zazzle.com",
    "redbubble.com",
    "society6.com",
    "teepublic.com",
    "spreadshirt.com",
    "wayfair.com",
    "overstock.com",
    "zillow.com",
    # Google properties
    "google.com",
    "google.co.uk",
    "maps.google.com",
    "play.google.com",
    "translate.google.com",
    "support.google.com",
}

# ── Email patterns to ignore (false positives) ────────────────────────────────
EMAIL_IGNORE_PATTERNS = [
    r"example@",
    r"test@",
    r"your@",
    r"yourdomain",
    r"yourname",
    r"email@",
    r"name@",
    r"info@example",
    r"user@",
    r"someone@",
    r"\.(?:jpg|jpeg|png|gif|svg|webp|bmp|ico)$",   # image filenames
    r"\.(?:js|css|woff|woff2|ttf|eot)$",           # asset filenames
    r"sentry",
    r"wix\.com$",
    r"shopify\.com$",
    r"judge\.me$",
    r"klaviyo\.com$",
]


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


# ── Helpers ────────────────────────────────────────────────────────────────────
def is_blocked_domain(url: str) -> bool:
    """Check if a URL belongs to a marketplace or social media site."""
    try:
        hostname = urlparse(url).hostname or ""
        hostname = hostname.lower().lstrip("www.")
        for blocked in BLOCKED_DOMAINS:
            if hostname == blocked or hostname.endswith("." + blocked):
                return True
    except Exception:
        return True
    return False


def is_valid_email(email: str) -> bool:
    """Filter out false-positive email addresses."""
    email = email.lower().strip()
    if len(email) < 5 or len(email) > 254:
        return False
    for pattern in EMAIL_IGNORE_PATTERNS:
        if re.search(pattern, email, re.IGNORECASE):
            return False
    # Must have a real-looking TLD
    if not re.match(r'^[a-z0-9._%+-]+@[a-z0-9.-]+\.[a-z]{2,}$', email):
        return False
    return True


def _extract_emails_from_text(text: str) -> list[str]:
    """Find all email addresses in a block of text."""
    raw = re.findall(r'[a-zA-Z0-9._%+\-]+@[a-zA-Z0-9.\-]+\.[a-zA-Z]{2,}', text)
    return [e for e in raw if is_valid_email(e)]


def _get_base_url(url: str) -> str:
    """Extract the scheme + hostname from a URL (e.g. https://example.com)."""
    parsed = urlparse(url)
    return f"{parsed.scheme}://{parsed.netloc}"


# ── Contact info loader ───────────────────────────────────────────────────────
def load_contact_info(path: str) -> dict:
    """
    Parse the email.txt file into a dict with keys:
      first_name, last_name, full_name, email, phone, subject, message
    """
    info = {
        "first_name": "",
        "last_name": "",
        "full_name": "",
        "email": "",
        "phone": "",
        "subject": "",
        "message": "",
    }

    if not os.path.exists(path):
        log.warning(f"Contact info file not found: {path}")
        return info

    with open(path, "r", encoding="utf-8") as f:
        content = f.read()

    # Parse key: value lines
    for line in content.splitlines():
        line_stripped = line.strip()
        if line_stripped.lower().startswith("firstname:"):
            info["first_name"] = line_stripped.split(":", 1)[1].strip()
        elif line_stripped.lower().startswith("lastname:"):
            info["last_name"] = line_stripped.split(":", 1)[1].strip()
        elif line_stripped.lower().startswith("email:"):
            info["email"] = line_stripped.split(":", 1)[1].strip()
        elif line_stripped.lower().startswith("phone:"):
            info["phone"] = line_stripped.split(":", 1)[1].strip()
        elif line_stripped.lower().startswith("subject:"):
            info["subject"] = line_stripped.split(":", 1)[1].strip()

    info["full_name"] = f"{info['first_name']} {info['last_name']}".strip()

    # Extract the message body (everything between the outermost quotes)
    msg_match = re.search(r'"(.*?)"', content, re.DOTALL)
    if msg_match:
        info["message"] = msg_match.group(1).strip()

    return info


# ── Google search: find the shop's standalone website ──────────────────────────
def google_search_for_website(driver: uc.Chrome, shop_name: str) -> Optional[str]:
    """
    Search Google for the shop name and return the first non-blocked result URL.
    Returns None if no suitable result is found.
    """
    query = shop_name
    url = GOOGLE_SEARCH_URL.format(query=query.replace(" ", "+"))

    try:
        driver.get(url)
        WebDriverWait(driver, PAGE_TIMEOUT).until(
            EC.presence_of_element_located((By.CSS_SELECTOR, "div#search"))
        )
        time.sleep(1.5)

        # Handle consent / CAPTCHA
        page_text = driver.page_source[:3000].lower()
        if "captcha" in page_text or "unusual traffic" in page_text:
            log.warning("  Google CAPTCHA detected. Please solve it in the browser.")
            input("  Press Enter after solving the CAPTCHA... ")
            time.sleep(1)

        # Try to dismiss Google consent overlay if present
        try:
            consent_btn = driver.find_element(
                By.XPATH,
                '//button[contains(., "Accept") or contains(., "I agree") or contains(., "Reject")]'
            )
            consent_btn.click()
            time.sleep(1)
        except (NoSuchElementException, StaleElementReferenceException):
            pass

        # Gather all organic result links
        link_elements = driver.find_elements(
            By.CSS_SELECTOR, "div#search a[href]"
        )

        for el in link_elements:
            try:
                href = el.get_attribute("href") or ""
            except StaleElementReferenceException:
                continue

            if not href.startswith("http"):
                continue

            # Skip Google's own links (translate, cache, maps, etc.)
            parsed = urlparse(href)
            if "google" in (parsed.hostname or ""):
                continue

            if is_blocked_domain(href):
                continue

            # Basic sanity: skip PDFs, images, etc.
            if any(href.lower().endswith(ext) for ext in (".pdf", ".jpg", ".png")):
                continue

            log.info(f"  Found website: {href}")
            return href

    except TimeoutException:
        log.warning(f"  Google search timed out for '{shop_name}'")
    except WebDriverException as e:
        log.warning(f"  WebDriver error during Google search: {e}")
    except Exception as e:
        log.warning(f"  Unexpected error during Google search: {e}")
        log.debug(traceback.format_exc())

    return None


# ── Email extraction: shared logic for any loaded page ─────────────────────────
def _extract_email_from_current_page(driver: uc.Chrome) -> Optional[str]:
    """
    Extract an email from whatever page is currently loaded in the driver.
    Shared logic used by both the main page and contact page checks.
    """
    # ── Method 1: mailto: links (highest confidence) ───────────────────────
    try:
        mailto_links = driver.find_elements(By.CSS_SELECTOR, 'a[href^="mailto:"]')
        for link in mailto_links:
            try:
                href = link.get_attribute("href") or ""
                email = href.replace("mailto:", "").split("?")[0].strip()
                if is_valid_email(email):
                    log.info(f"  ✓ Found email via mailto: {email}")
                    return email
            except StaleElementReferenceException:
                continue
    except Exception:
        pass

    # ── Method 2: emails inside <footer> elements ──────────────────────────
    try:
        footer_els = driver.find_elements(
            By.CSS_SELECTOR,
            "footer, [role='contentinfo'], .footer, .site-footer, "
            "#footer, .Footer, [class*='footer'], [id*='footer']"
        )
        for footer in footer_els:
            try:
                text = footer.text or ""
                html = footer.get_attribute("innerHTML") or ""
                for source in [html, text]:
                    emails = _extract_emails_from_text(source)
                    if emails:
                        log.info(f"  ✓ Found email in footer: {emails[0]}")
                        return emails[0]
            except StaleElementReferenceException:
                continue
    except Exception:
        pass

    # ── Method 3: bottom 30% of the page source ───────────────────────────
    try:
        source = driver.page_source
        cutoff = int(len(source) * 0.7)
        bottom_html = source[cutoff:]
        emails = _extract_emails_from_text(bottom_html)
        if emails:
            log.info(f"  ✓ Found email in bottom of page: {emails[0]}")
            return emails[0]
    except Exception:
        pass

    # ── Method 4: anywhere on the page (lowest confidence) ─────────────────
    try:
        source = driver.page_source
        emails = _extract_emails_from_text(source)
        if emails:
            log.info(f"  ✓ Found email on page (full scan): {emails[0]}")
            return emails[0]
    except Exception:
        pass

    return None


# ── Email extraction from a website (main page) ───────────────────────────────
def extract_email_from_site(driver: uc.Chrome, url: str) -> Optional[str]:
    """
    Navigate to a website and extract an email address.
    Returns the best email found, or None.
    """
    try:
        driver.get(url)
        WebDriverWait(driver, PAGE_TIMEOUT).until(
            lambda d: d.execute_script("return document.readyState") == "complete"
        )
        time.sleep(2.0)

        # Scroll to bottom to trigger lazy-loaded footer content
        driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
        time.sleep(1.5)

    except TimeoutException:
        log.warning(f"  Site load timed out: {url}")
    except WebDriverException as e:
        log.warning(f"  WebDriver error loading site: {e}")
        return None
    except Exception as e:
        log.warning(f"  Error loading site: {e}")
        return None

    return _extract_email_from_current_page(driver)


# ── Contact page email extraction ─────────────────────────────────────────────
def try_contact_pages(driver: uc.Chrome, website_url: str) -> Optional[str]:
    """
    Navigate to common contact page paths and try to extract an email.
    Returns the first email found, or None.
    """
    base_url = _get_base_url(website_url)

    for path in CONTACT_PATHS:
        contact_url = urljoin(base_url, path)
        log.info(f"  Trying contact page: {contact_url}")

        try:
            driver.get(contact_url)
            WebDriverWait(driver, PAGE_TIMEOUT).until(
                lambda d: d.execute_script("return document.readyState") == "complete"
            )
            time.sleep(2.0)

            # Check we didn't get redirected to a 404 or the homepage
            current = driver.current_url
            page_source_lower = driver.page_source[:5000].lower()

            # Skip if it looks like a 404 page
            if any(marker in page_source_lower for marker in [
                "page not found", "not found</", "404 error", "404</",
                "doesn't exist", "does not exist", "no longer available",
            ]):
                log.info(f"    → 404 / not found, skipping")
                continue

            # Skip if we got redirected back to the homepage exactly
            parsed_current = urlparse(current)
            if parsed_current.path in ("", "/") and path not in ("", "/"):
                log.info(f"    → Redirected to homepage, skipping")
                continue

            # Scroll down to trigger lazy content
            driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
            time.sleep(1.0)

            email = _extract_email_from_current_page(driver)
            if email:
                log.info(f"  ✓ Found email on contact page: {email}")
                return email

        except TimeoutException:
            log.info(f"    → Timed out loading {contact_url}")
            # Still try to extract from partial load
            email = _extract_email_from_current_page(driver)
            if email:
                return email
        except WebDriverException as e:
            log.info(f"    → WebDriver error: {e}")
        except Exception as e:
            log.info(f"    → Error: {e}")

    return None


# ── Contact form detection and filling ─────────────────────────────────────────
def _try_fill_field(field, value: str) -> bool:
    """Attempt to clear and type into a field. Returns True on success."""
    try:
        field.clear()
        field.send_keys(value)
        return True
    except (ElementNotInteractableException, StaleElementReferenceException):
        return False
    except Exception:
        return False


def _classify_field(field) -> Optional[str]:
    """
    Look at a form field's attributes to guess what kind of data it wants.
    Returns one of: name, first_name, last_name, email, phone, subject, message, None
    """
    try:
        attrs = {}
        for attr in ["name", "id", "placeholder", "aria-label", "autocomplete", "type", "class"]:
            val = field.get_attribute(attr) or ""
            attrs[attr] = val.lower()
    except (StaleElementReferenceException, WebDriverException):
        return None

    blob = " ".join(attrs.values())

    # Order matters -- check specific before general
    if any(k in blob for k in ["email", "e-mail", "e_mail"]):
        return "email"
    if any(k in blob for k in ["phone", "tel", "mobile", "cell"]):
        return "phone"
    if attrs.get("type") == "tel":
        return "phone"
    if attrs.get("type") == "email":
        return "email"

    # Name fields
    if any(k in blob for k in ["first_name", "firstname", "first-name", "fname", "given-name"]):
        return "first_name"
    if any(k in blob for k in ["last_name", "lastname", "last-name", "lname", "family-name", "surname"]):
        return "last_name"
    if any(k in blob for k in ["full_name", "fullname", "your name", "your-name", "contact_name"]):
        return "name"
    # Generic "name" -- but only if it's not part of something else
    if re.search(r'\bname\b', blob) and "user" not in blob and "company" not in blob:
        return "name"

    if any(k in blob for k in ["subject", "topic", "reason", "inquiry"]):
        return "subject"
    if any(k in blob for k in ["message", "comment", "body", "content", "details", "description"]):
        return "message"

    return None


def fill_and_submit_contact_form(
    driver: uc.Chrome,
    website_url: str,
    contact_info: dict,
) -> bool:
    """
    Look for a contact form on the current page (already on a contact page).
    If not found, try each CONTACT_PATHS page.
    Fill and submit the form using contact_info.
    Returns True if a form was successfully submitted.
    """
    base_url = _get_base_url(website_url)

    # We may already be on a contact page from try_contact_pages().
    # Try the current page first, then each contact path.
    pages_to_try = [None] + CONTACT_PATHS  # None = current page

    for path in pages_to_try:
        if path is not None:
            contact_url = urljoin(base_url, path)
            try:
                driver.get(contact_url)
                WebDriverWait(driver, PAGE_TIMEOUT).until(
                    lambda d: d.execute_script("return document.readyState") == "complete"
                )
                time.sleep(2.0)

                # Quick 404 check
                page_lower = driver.page_source[:5000].lower()
                if any(m in page_lower for m in ["page not found", "not found</", "404 error", "404</"]):
                    continue

                # Redirected to homepage?
                parsed_current = urlparse(driver.current_url)
                if parsed_current.path in ("", "/") and path not in ("", "/"):
                    continue

            except (TimeoutException, WebDriverException):
                continue
            except Exception:
                continue

        # ── Look for forms on this page ───────────────────────────────────
        try:
            forms = driver.find_elements(By.TAG_NAME, "form")
        except Exception:
            continue

        for form in forms:
            try:
                form_html = (form.get_attribute("innerHTML") or "")[:500].lower()
                form_action = (form.get_attribute("action") or "").lower()
                form_id = (form.get_attribute("id") or "").lower()
                form_class = (form.get_attribute("class") or "").lower()
            except (StaleElementReferenceException, WebDriverException):
                continue

            # Skip forms that are clearly not contact forms
            skip_keywords = [
                "search", "login", "signup", "sign-up", "register",
                "subscribe", "newsletter", "klaviyo", "mailchimp",
                "cart", "checkout", "payment", "shipping", "password",
            ]
            form_blob = f"{form_html} {form_action} {form_id} {form_class}"
            if any(kw in form_blob for kw in skip_keywords):
                continue

            # ── Gather visible input fields and textareas ─────────────────
            try:
                fields = form.find_elements(
                    By.CSS_SELECTOR,
                    "input:not([type='hidden']):not([type='submit']):not([type='button'])"
                    ":not([type='checkbox']):not([type='radio']):not([type='file']), "
                    "textarea, select"
                )
            except Exception:
                continue

            if not fields:
                continue

            # Classify each field
            field_map: dict[str, list] = {}
            for fld in fields:
                try:
                    if not fld.is_displayed():
                        continue
                except Exception:
                    continue

                kind = _classify_field(fld)
                if kind:
                    field_map.setdefault(kind, []).append(fld)

            # Must have at least an email or message field to be a contact form
            if "email" not in field_map and "message" not in field_map:
                continue

            log.info(f"  📝 Found contact form with fields: {list(field_map.keys())}")

            # ── Fill in the fields ────────────────────────────────────────
            filled_count = 0

            for kind, fld_list in field_map.items():
                fld = fld_list[0]  # use first matching field
                tag = (fld.tag_name or "").lower()

                if kind == "email":
                    val = contact_info.get("email", "")
                elif kind == "phone":
                    val = contact_info.get("phone", "")
                elif kind == "first_name":
                    val = contact_info.get("first_name", "")
                elif kind == "last_name":
                    val = contact_info.get("last_name", "")
                elif kind == "name":
                    val = contact_info.get("full_name", "")
                elif kind == "subject":
                    # Some subject fields are <select> dropdowns
                    if tag == "select":
                        try:
                            sel = Select(fld)
                            for opt in sel.options:
                                opt_text = opt.text.strip().lower()
                                if opt_text and opt_text not in (
                                    "select", "choose", "--", "", "select...",
                                    "choose...", "please select",
                                ):
                                    sel.select_by_visible_text(opt.text)
                                    filled_count += 1
                                    break
                        except Exception:
                            pass
                        continue
                    val = contact_info.get("subject", "")
                elif kind == "message":
                    val = contact_info.get("message", "")
                else:
                    continue

                if val and _try_fill_field(fld, val):
                    filled_count += 1
                    log.info(f"    Filled '{kind}' field")

            if filled_count == 0:
                log.info(f"  -- Could not fill any fields in this form, skipping")
                continue

            log.info(f"  Filled {filled_count} field(s). Submitting...")

            # ── Submit the form ───────────────────────────────────────────
            submitted = False

            # Method 1: Click a visible submit button inside the form
            try:
                submit_btns = form.find_elements(
                    By.CSS_SELECTOR,
                    "button[type='submit'], input[type='submit'], "
                    "button:not([type='button']):not([type='reset'])"
                )
                for btn in submit_btns:
                    try:
                        btn_text = (btn.text or "").lower()
                        btn_val = (btn.get_attribute("value") or "").lower()
                        if any(w in btn_text + btn_val for w in ["cancel", "reset", "clear"]):
                            continue
                        if btn.is_displayed():
                            driver.execute_script("arguments[0].scrollIntoView(true);", btn)
                            time.sleep(0.3)
                            btn.click()
                            submitted = True
                            break
                    except (ElementNotInteractableException, StaleElementReferenceException):
                        continue
            except Exception:
                pass

            # Method 2: JS form.submit()
            if not submitted:
                try:
                    driver.execute_script("arguments[0].submit();", form)
                    submitted = True
                except Exception:
                    pass

            if submitted:
                time.sleep(3.0)  # Wait for submission to process

                # Quick check: did we get a thank-you / confirmation?
                try:
                    page_text = driver.page_source[:5000].lower()
                    success_markers = [
                        "thank you", "thanks", "message sent", "successfully",
                        "received your", "we'll get back", "we will get back",
                        "been submitted", "form submitted", "hear from us",
                    ]
                    if any(m in page_text for m in success_markers):
                        log.info(f"  ✓ Form submitted -- confirmation detected!")
                    else:
                        log.info(f"  ✓ Form submitted (no explicit confirmation detected)")
                except Exception:
                    pass

                return True

        # End of forms loop for this page

    return False


# ── Checkpoint ─────────────────────────────────────────────────────────────────
def load_checkpoint() -> dict:
    if os.path.exists(CHECKPOINT_FILE):
        try:
            with open(CHECKPOINT_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            pass
    return {"results": {}}


def save_checkpoint(results: dict) -> None:
    with open(CHECKPOINT_FILE, "w", encoding="utf-8") as f:
        json.dump({"results": results}, f, ensure_ascii=False, indent=2)


# ── CSV I/O ────────────────────────────────────────────────────────────────────
def read_shop_names(path: str) -> list[str]:
    """Read shop names from the etsy_shop_scraper output CSV."""
    shops = []
    with open(path, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            name = row.get("shop_name", "").strip()
            if name:
                shops.append(name)
    return shops


def write_output_csv(results: dict, path: str) -> None:
    """Write results to the output CSV."""
    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["shop_name", "email", "website", "status"])
        for shop_name in sorted(results.keys()):
            info = results[shop_name]
            writer.writerow([
                shop_name,
                info.get("email", ""),
                info.get("website", ""),
                info.get("status", "error"),
            ])


# ── Core processing logic for a single shop ──────────────────────────────────
def process_shop(
    driver: uc.Chrome,
    shop_name: str,
    website_url: str,
    contact_info: dict,
) -> dict:
    """
    Given a shop's website URL, try to find an email. Falls back to contact
    pages, then contact form submission.

    Returns a result dict: {email, website, status}
    """
    # ── Step A: Try main page ─────────────────────────────────────────────
    log.info(f"  Visiting: {website_url}")
    email = extract_email_from_site(driver, website_url)

    if email:
        log.info(f"  ✓ Email: {email}")
        return {"email": email, "website": website_url, "status": "found"}

    # ── Step B: Try /contact and /contact-us pages ────────────────────────
    log.info(f"  -- No email on main page. Checking contact pages...")
    email = try_contact_pages(driver, website_url)

    if email:
        log.info(f"  ✓ Email found on contact page: {email}")
        return {"email": email, "website": website_url, "status": "found"}

    # ── Step C: Try filling a contact form ────────────────────────────────
    if contact_info.get("email"):
        log.info(f"  -- No email on contact pages. Trying to fill contact form...")
        form_submitted = fill_and_submit_contact_form(driver, website_url, contact_info)

        if form_submitted:
            log.info(f"  ✓ Contact form submitted for {shop_name}")
            return {"email": "", "website": website_url, "status": "form_submitted"}

    log.info(f"  -- No email found and no contact form to fill.")
    return {"email": "", "website": website_url, "status": "no_email"}


# ── Main loop ──────────────────────────────────────────────────────────────────
def run(
    input_csv: str = INPUT_CSV,
    output_csv: str = OUTPUT_CSV,
    chrome_major: Optional[int] = None,
    resume: bool = True,
    recheck: bool = False,
) -> None:

    shops = read_shop_names(input_csv)
    log.info(f"Loaded {len(shops)} shop names from {input_csv}")

    if not shops:
        raise SystemExit(f"No shop names found in {input_csv}")

    # Load contact info for form filling
    contact_info_path = os.path.join(
        os.path.dirname(os.path.abspath(input_csv)), CONTACT_INFO_FILE
    )
    if not os.path.exists(contact_info_path):
        contact_info_path = os.path.join(
            os.path.dirname(os.path.abspath(__file__)), CONTACT_INFO_FILE
        )
    if not os.path.exists(contact_info_path):
        contact_info_path = CONTACT_INFO_FILE  # current working directory

    contact_info = load_contact_info(contact_info_path)
    if contact_info.get("email"):
        log.info(
            f"Loaded contact info -- will fill forms as: "
            f"{contact_info['full_name']} <{contact_info['email']}>"
        )
    else:
        log.warning(
            f"No contact info loaded -- form filling will be skipped. "
            f"Place email.txt alongside the script."
        )

    checkpoint = load_checkpoint() if resume else {"results": {}}
    results: dict = checkpoint.get("results", {})

    already_done = sum(1 for s in shops if s in results)
    log.info(f"Already processed: {already_done} / {len(shops)}")

    if recheck:
        recheck_shops = [
            s for s in shops
            if s in results
            and results[s].get("status") == "no_email"
            and results[s].get("website")
        ]
        log.info(
            f"Recheck mode: {len(recheck_shops)} shops with "
            f"'no_email' + website to retry"
        )
    else:
        recheck_shops = []

    driver = init_driver(chrome_major=chrome_major)

    try:
        # Open Google so user can dismiss cookie banners
        log.info("Opening Google...")
        driver.get("https://www.google.com")
        time.sleep(2)

        print("\n" + "=" * 60)
        print("  The browser has opened Google.")
        print("  Please dismiss any cookie/consent banners.")
        print("  When ready, return here and press Enter.")
        print("=" * 60 + "\n")
        input("  Press Enter when ready... ")
        log.info("User confirmed ready. Starting email scrape...")

        consecutive_errors = 0
        found_count = 0
        no_email_count = 0
        no_website_count = 0
        form_submitted_count = 0

        # ── Phase 1: Main pass (new shops) ────────────────────────────────
        for idx, shop_name in enumerate(shops):
            # Skip already-processed shops
            if resume and shop_name in results:
                status = results[shop_name].get("status", "")
                if status == "found":
                    found_count += 1
                continue

            log.info(
                f"\n[{idx + 1}/{len(shops)}] Searching for: {shop_name}"
            )

            # ── Step 1: Google search for standalone website ──────────────
            website_url = google_search_for_website(driver, shop_name)

            if not website_url:
                log.info(f"  -- No standalone website found for {shop_name}")
                results[shop_name] = {
                    "email": "",
                    "website": "",
                    "status": "no_website",
                }
                no_website_count += 1
                save_checkpoint(results)
                write_output_csv(results, output_csv)

                delay = random.uniform(BETWEEN_GOOGLE_MIN, BETWEEN_GOOGLE_MAX)
                time.sleep(delay)
                consecutive_errors = 0
                continue

            # ── Step 2: Full processing ───────────────────────────────────
            result = process_shop(driver, shop_name, website_url, contact_info)
            results[shop_name] = result

            status = result["status"]
            if status == "found":
                found_count += 1
                consecutive_errors = 0
                log.info(f"  Running total: {found_count} found")
            elif status == "form_submitted":
                form_submitted_count += 1
                consecutive_errors = 0
            else:
                no_email_count += 1
                consecutive_errors += 1
                if consecutive_errors >= CONSECUTIVE_FAIL_HALT:
                    consecutive_errors = 0

            save_checkpoint(results)
            write_output_csv(results, output_csv)

            delay = random.uniform(BETWEEN_SHOPS_MIN, BETWEEN_SHOPS_MAX)
            time.sleep(delay)

        # ── Phase 2: Recheck pass (retry no_email entries) ────────────────
        if recheck_shops:
            log.info(f"\n{'=' * 60}")
            log.info(
                f"RECHECK PHASE: Retrying {len(recheck_shops)} shops "
                f"with contact page + form logic"
            )
            log.info(f"{'=' * 60}")

            for idx, shop_name in enumerate(recheck_shops):
                website_url = results[shop_name].get("website", "")
                if not website_url:
                    continue

                log.info(
                    f"\n[Recheck {idx + 1}/{len(recheck_shops)}] "
                    f"{shop_name} → {website_url}"
                )

                # Go straight to contact pages (main page already checked)
                log.info(f"  Checking contact pages...")
                email = try_contact_pages(driver, website_url)

                if email:
                    results[shop_name] = {
                        "email": email,
                        "website": website_url,
                        "status": "found",
                    }
                    found_count += 1
                    log.info(f"  ✓ Email found on recheck: {email}")
                elif contact_info.get("email"):
                    log.info(f"  -- No email. Trying contact form...")
                    form_ok = fill_and_submit_contact_form(
                        driver, website_url, contact_info
                    )
                    if form_ok:
                        results[shop_name] = {
                            "email": "",
                            "website": website_url,
                            "status": "form_submitted",
                        }
                        form_submitted_count += 1
                    else:
                        log.info(
                            f"  -- No form found either. "
                            f"Status remains no_email."
                        )
                else:
                    log.info(
                        f"  -- No email found on contact pages. "
                        f"Status remains no_email."
                    )

                save_checkpoint(results)
                write_output_csv(results, output_csv)

                delay = random.uniform(BETWEEN_SHOPS_MIN, BETWEEN_SHOPS_MAX)
                time.sleep(delay)

    except KeyboardInterrupt:
        log.info(
            "\nInterrupted by user. Progress saved -- "
            "re-run with --resume to continue."
        )
    finally:
        write_output_csv(results, output_csv)
        try:
            driver.quit()
        except Exception:
            pass

    # Final summary
    total = len(results)
    found_count = sum(1 for v in results.values() if v["status"] == "found")
    form_submitted_count = sum(
        1 for v in results.values() if v["status"] == "form_submitted"
    )
    no_email_count = sum(1 for v in results.values() if v["status"] == "no_email")
    no_website_count = sum(
        1 for v in results.values() if v["status"] == "no_website"
    )
    error_count = sum(1 for v in results.values() if v["status"] == "error")

    log.info(
        f"\n{'=' * 60}\n"
        f"DONE -- {total} shops processed\n"
        f"  Emails found:     {found_count}\n"
        f"  Forms submitted:  {form_submitted_count}\n"
        f"  No email:         {no_email_count}\n"
        f"  No website:       {no_website_count}\n"
        f"  Errors:           {error_count}\n"
        f"Output saved to:    {os.path.abspath(output_csv)}\n"
        f"{'=' * 60}"
    )


# ── CLI ────────────────────────────────────────────────────────────────────────
def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(
        description="Find emails for Etsy shops by searching Google "
                    "for their standalone websites."
    )
    p.add_argument(
        "--input", default=INPUT_CSV,
        help=f"Input CSV with shop names (default: {INPUT_CSV}).",
    )
    p.add_argument(
        "--output", default=OUTPUT_CSV,
        help=f"Output CSV file path (default: {OUTPUT_CSV}).",
    )
    p.add_argument(
        "--chrome-major", type=int, default=None,
        help="Pin Chrome major version (e.g. 124).",
    )
    p.add_argument(
        "--resume", action="store_true", default=True,
        help="Resume from checkpoint (default: on).",
    )
    p.add_argument(
        "--no-resume", dest="resume", action="store_false",
        help="Ignore checkpoint and start fresh.",
    )
    p.add_argument(
        "--recheck", action="store_true", default=False,
        help="Re-process 'no_email' entries using contact page + form logic.",
    )
    return p.parse_args()


if __name__ == "__main__":
    args = parse_args()
    run(
        input_csv=args.input,
        output_csv=args.output,
        chrome_major=args.chrome_major,
        resume=args.resume,
        recheck=args.recheck,
    )
