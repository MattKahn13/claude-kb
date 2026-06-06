"""
site_dissector.py
-----------------
Crawls a target website tree, extracting ALL text content, ALL images,
and performing a full brand-identity audit: color palettes, typography,
logos, layout patterns, and content structure.

Uses undetected-chromedriver to avoid bot detection. Walks the site
breadth-first, following internal links, respecting politeness delays
and depth limits.

Output structure:
    output/<domain>/
        brand_report.md         ← human-readable brand audit
        brand_data.json         ← machine-readable brand data
        site_map.json           ← full crawl manifest
        crawl.log               ← detailed log
        content/
            pages/              ← one .txt per page (full extracted text)
            structured/         ← one .json per page (headings, sections, CTAs)
        images/
            logos/              ← detected logo files
            hero/               ← hero / banner images
            icons/              ← icons and favicons
            photos/             ← general photos & illustrations
            backgrounds/        ← background images
            all/                ← every image by page slug (flat archive)
        styles/
            colors.json         ← extracted color palette with frequencies
            typography.json     ← font stacks, sizes, weights
            raw_stylesheets/    ← downloaded CSS files

Usage:
    python site_dissector.py https://example.com
    python site_dissector.py https://example.com --depth 5 --resume
    python site_dissector.py https://example.com --delay-min 2 --delay-max 5

Dependencies:
    pip install selenium undetected-chromedriver requests Pillow colorthief
"""

from __future__ import annotations

import argparse
import colorsys
import hashlib
import json
import logging
import math
import os
import random
import re
import time
import traceback
from collections import Counter, defaultdict, deque
from typing import Any, Optional
from urllib.parse import urljoin, urlparse, urldefrag

import requests
from requests.exceptions import RequestException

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
    raise SystemExit(
        "Missing dependency. Install with:\n"
        "  pip install undetected-chromedriver"
    )

try:
    from PIL import Image
except ImportError:
    Image = None

try:
    from colorthief import ColorThief
except ImportError:
    ColorThief = None


# ── Defaults ──────────────────────────────────────────────────────────────────
DEFAULT_MAX_DEPTH       = 10
DEFAULT_MAX_PAGES       = 500
PAGE_TIMEOUT            = 30
BETWEEN_PAGES_MIN       = 2.0
BETWEEN_PAGES_MAX       = 5.0
MAX_RETRIES             = 2
CONSECUTIVE_FAIL_HALT   = 8
IMAGE_DOWNLOAD_TIMEOUT  = 20
MIN_IMAGE_BYTES         = 500

CHECKPOINT_FILENAME     = "checkpoint.json"

IMAGE_EXTENSIONS = {
    ".jpg", ".jpeg", ".png", ".gif", ".webp", ".svg",
    ".bmp", ".tiff", ".tif", ".ico", ".avif",
}

log = logging.getLogger("site_dissector")


# ═══════════════════════════════════════════════════════════════════════════════
#  DRIVER
# ═══════════════════════════════════════════════════════════════════════════════

def init_driver(chrome_major: Optional[int] = None) -> uc.Chrome:
    """Spin up an undetected Chrome instance."""
    options = uc.ChromeOptions()
    options.add_argument("--start-maximized")
    options.add_argument("--disable-notifications")
    options.add_argument("--disable-popup-blocking")
    options.add_argument("--disable-blink-features=AutomationControlled")
    options.add_argument("--lang=en-US")
    options.add_argument("--allow-running-insecure-content")

    version = chrome_major or 145
    driver = uc.Chrome(options=options, version_main=version)
    driver.set_page_load_timeout(PAGE_TIMEOUT)
    return driver


# ═══════════════════════════════════════════════════════════════════════════════
#  URL HELPERS
# ═══════════════════════════════════════════════════════════════════════════════

def normalise_url(url: str) -> str:
    url, _ = urldefrag(url)
    return url.rstrip("/")


def is_same_domain(url: str, base_domain: str) -> bool:
    host = urlparse(url).netloc.lower()
    base = base_domain.lower()
    return host == base or host.endswith("." + base)


def is_page_link(url: str) -> bool:
    parsed = urlparse(url)
    if parsed.scheme not in ("http", "https", ""):
        return False
    skip_ext = {
        ".pdf", ".zip", ".tar", ".gz", ".exe", ".dmg",
        ".mp3", ".mp4", ".avi", ".mov", ".wmv", ".flv",
        ".doc", ".docx", ".xls", ".xlsx", ".ppt", ".pptx",
        ".css", ".js", ".json", ".xml", ".rss",
    }
    path_lower = parsed.path.lower()
    return not any(path_lower.endswith(ext) for ext in skip_ext)


def get_domain(url: str) -> str:
    return urlparse(url).netloc


def slug_from_url(url: str) -> str:
    parsed = urlparse(url)
    path = parsed.path.strip("/")
    if not path:
        path = "index"
    slug = re.sub(r'[<>:"/\\|?*]', '_', path)
    slug = re.sub(r'_+', '_', slug)
    if parsed.query:
        q_hash = hashlib.md5(parsed.query.encode()).hexdigest()[:8]
        slug += f"_q{q_hash}"
    return slug[:150]


def safe_filename(url: str, max_len: int = 120) -> str:
    parsed = urlparse(url)
    name = os.path.basename(parsed.path)
    if not name or name == "/":
        name = hashlib.md5(url.encode()).hexdigest()[:16]
    _, ext = os.path.splitext(name)
    if ext.lower() not in IMAGE_EXTENSIONS:
        for e in IMAGE_EXTENSIONS:
            if e in url.lower():
                ext = e
                break
        else:
            ext = ".jpg"
        name = name + ext
    name = re.sub(r'[<>:"/\\|?*]', '_', name)
    if len(name) > max_len:
        hash_suffix = hashlib.md5(url.encode()).hexdigest()[:8]
        name = name[:max_len - 12] + "_" + hash_suffix + ext
    return name


# ═══════════════════════════════════════════════════════════════════════════════
#  COLOR UTILITIES
# ═══════════════════════════════════════════════════════════════════════════════

def parse_color(raw: str) -> Optional[tuple[int, int, int, float]]:
    """Parse a CSS color string into (r, g, b, a). Returns None on failure."""
    raw = raw.strip().lower()
    if not raw or raw == "transparent" or raw == "none":
        return None

    # rgba(r, g, b, a)
    m = re.match(r'rgba?\(\s*(\d+)\s*,\s*(\d+)\s*,\s*(\d+)\s*(?:,\s*([\d.]+))?\s*\)', raw)
    if m:
        r, g, b = int(m.group(1)), int(m.group(2)), int(m.group(3))
        a = float(m.group(4)) if m.group(4) else 1.0
        return (r, g, b, a)

    # #hex
    m = re.match(r'#([0-9a-f]{3,8})$', raw)
    if m:
        h = m.group(1)
        if len(h) == 3:
            r, g, b = int(h[0]*2, 16), int(h[1]*2, 16), int(h[2]*2, 16)
            return (r, g, b, 1.0)
        elif len(h) == 6:
            r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
            return (r, g, b, 1.0)
        elif len(h) == 8:
            r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
            a = int(h[6:8], 16) / 255.0
            return (r, g, b, a)

    return None


def rgb_to_hex(r: int, g: int, b: int) -> str:
    return f"#{r:02x}{g:02x}{b:02x}"


def classify_color(r: int, g: int, b: int) -> str:
    """Give a human-readable name bucket to an RGB color."""
    h, s, v = colorsys.rgb_to_hsv(r / 255.0, g / 255.0, b / 255.0)
    h_deg = h * 360

    if v < 0.12:
        return "black"
    if v > 0.92 and s < 0.08:
        return "white"
    if s < 0.10:
        return "gray"
    if h_deg < 15 or h_deg >= 345:
        return "red"
    if h_deg < 45:
        return "orange"
    if h_deg < 70:
        return "yellow"
    if h_deg < 160:
        return "green"
    if h_deg < 200:
        return "cyan"
    if h_deg < 260:
        return "blue"
    if h_deg < 300:
        return "purple"
    return "pink"


def color_distance(c1: tuple[int, int, int], c2: tuple[int, int, int]) -> float:
    """Simple Euclidean distance between two RGB tuples."""
    return math.sqrt(sum((a - b) ** 2 for a, b in zip(c1, c2)))


def dedupe_colors(
    colors: list[tuple[tuple[int, int, int], int]],
    threshold: float = 25.0,
) -> list[tuple[tuple[int, int, int], int]]:
    """Merge colors that are very close together, summing their counts."""
    merged: list[tuple[tuple[int, int, int], int]] = []
    for color, count in colors:
        found = False
        for i, (existing, ecount) in enumerate(merged):
            if color_distance(color, existing) < threshold:
                # Keep the higher-count version as representative
                merged[i] = (existing, ecount + count)
                found = True
                break
        if not found:
            merged.append((color, count))
    merged.sort(key=lambda x: -x[1])
    return merged


# ═══════════════════════════════════════════════════════════════════════════════
#  STYLE EXTRACTION  (colors, typography, raw CSS)
# ═══════════════════════════════════════════════════════════════════════════════

def extract_styles(driver: uc.Chrome, page_url: str) -> dict:
    """
    Extract computed colors, fonts, and sizing from key elements on
    the current page.  Returns a dict of raw observations.
    """
    result: dict[str, Any] = {
        "colors": [],       # list of {"value": "rgba(...)", "property": ..., "selector": ...}
        "fonts": [],        # list of {"family": ..., "size": ..., "weight": ..., "selector": ...}
        "css_variables": {},  # --brand-primary etc.
    }

    # ── Grab CSS custom properties from :root ────────────────────────
    try:
        css_vars = driver.execute_script("""
        var vars = {};
        try {
            var root = getComputedStyle(document.documentElement);
            var sheets = document.styleSheets;
            for (var i = 0; i < sheets.length; i++) {
                try {
                    var rules = sheets[i].cssRules || [];
                    for (var j = 0; j < rules.length; j++) {
                        var rule = rules[j];
                        if (rule.selectorText === ':root' || rule.selectorText === ':root, :host') {
                            for (var k = 0; k < rule.style.length; k++) {
                                var prop = rule.style[k];
                                if (prop.startsWith('--')) {
                                    vars[prop] = rule.style.getPropertyValue(prop).trim();
                                }
                            }
                        }
                    }
                } catch(e) { /* cross-origin stylesheet, skip */ }
            }
        } catch(e) {}
        return vars;
        """)
        result["css_variables"] = css_vars or {}
    except Exception:
        pass

    # ── Computed styles on key elements ───────────────────────────────
    try:
        style_data = driver.execute_script("""
        var colors = [];
        var fonts = [];
        var selectors = [
            'body', 'h1', 'h2', 'h3', 'h4', 'h5', 'h6', 'p', 'a',
            'a:hover', 'button', 'input', 'nav', 'nav a', 'header',
            'footer', '.btn', '.button', '[class*="btn"]',
            '[class*="hero"]', '[class*="banner"]', '[class*="cta"]',
            '[class*="primary"]', '[class*="accent"]',
        ];

        selectors.forEach(function(sel) {
            try {
                var els = document.querySelectorAll(sel);
                if (!els.length) return;
                var el = els[0];
                var cs = getComputedStyle(el);

                // Colors
                ['color', 'backgroundColor', 'borderColor',
                 'borderTopColor', 'borderBottomColor',
                 'outlineColor', 'textDecorationColor'].forEach(function(prop) {
                    var val = cs[prop];
                    if (val && val !== 'rgba(0, 0, 0, 0)' && val !== 'transparent') {
                        colors.push({value: val, property: prop, selector: sel});
                    }
                });

                // Fonts
                fonts.push({
                    family: cs.fontFamily,
                    size: cs.fontSize,
                    weight: cs.fontWeight,
                    lineHeight: cs.lineHeight,
                    letterSpacing: cs.letterSpacing,
                    textTransform: cs.textTransform,
                    selector: sel,
                });
            } catch(e) {}
        });

        return {colors: colors, fonts: fonts};
        """)
        if style_data:
            result["colors"] = style_data.get("colors", [])
            result["fonts"] = style_data.get("fonts", [])
    except Exception:
        pass

    return result


def extract_stylesheet_urls(driver: uc.Chrome, page_url: str) -> list[str]:
    """Get all <link rel=stylesheet> hrefs for download."""
    try:
        urls = driver.execute_script("""
        var links = document.querySelectorAll('link[rel="stylesheet"]');
        var urls = [];
        links.forEach(function(l) {
            var href = l.getAttribute('href');
            if (href) urls.push(href);
        });
        return urls;
        """)
        return [urljoin(page_url, u) for u in (urls or [])]
    except Exception:
        return []


# ═══════════════════════════════════════════════════════════════════════════════
#  LOGO DETECTION
# ═══════════════════════════════════════════════════════════════════════════════

def extract_logo_urls(driver: uc.Chrome, page_url: str) -> list[dict]:
    """
    Identify probable logo images via multiple heuristics.
    Returns list of {"url": ..., "reason": ..., "alt": ...}
    """
    logos: list[dict] = []
    seen_urls: set[str] = set()

    def _add(url: str, reason: str, alt: str = ""):
        if not url or url.startswith("data:"):
            return
        abs_url = urljoin(page_url, url)
        if abs_url not in seen_urls:
            seen_urls.add(abs_url)
            logos.append({"url": abs_url, "reason": reason, "alt": alt})

    try:
        candidates = driver.execute_script("""
        var results = [];

        // 1. Favicon links
        document.querySelectorAll(
            'link[rel*="icon"], link[rel="apple-touch-icon"]'
        ).forEach(function(l) {
            var href = l.getAttribute('href');
            if (href) results.push({url: href, reason: 'favicon', alt: ''});
        });

        // 2. Elements with "logo" in id, class, or alt
        document.querySelectorAll(
            'img[class*="logo"], img[id*="logo"], img[alt*="logo"],'
            + 'img[class*="Logo"], img[id*="Logo"], img[alt*="Logo"],'
            + 'svg[class*="logo"], svg[class*="Logo"],'
            + '[class*="logo"] img, [id*="logo"] img,'
            + '[class*="Logo"] img, [id*="Logo"] img,'
            + '[class*="brand"] img, [class*="Brand"] img,'
            + 'header img:first-of-type'
        ).forEach(function(el) {
            var src = el.getAttribute('src') || el.getAttribute('data-src') || '';
            var alt = el.getAttribute('alt') || '';
            if (src) results.push({url: src, reason: 'logo-element', alt: alt});
        });

        // 3. OG image (often the brand's social card / logo treatment)
        var ogImg = document.querySelector('meta[property="og:image"]');
        if (ogImg) {
            var c = ogImg.getAttribute('content');
            if (c) results.push({url: c, reason: 'og:image', alt: ''});
        }

        // 4. SVG inline logos (grab outerHTML for separate saving)
        document.querySelectorAll(
            '[class*="logo"] svg, [id*="logo"] svg, header svg'
        ).forEach(function(svg) {
            // We'll store the SVG markup as a data URI for identification
            results.push({
                url: '__inline_svg__',
                reason: 'inline-svg-logo',
                alt: svg.outerHTML.substring(0, 500)
            });
        });

        return results;
        """)
        for item in (candidates or []):
            _add(item["url"], item["reason"], item.get("alt", ""))
    except Exception:
        pass

    return logos


# ═══════════════════════════════════════════════════════════════════════════════
#  IMAGE URL EXTRACTION  (same multi-method approach, now with classification)
# ═══════════════════════════════════════════════════════════════════════════════

def extract_image_urls(driver: uc.Chrome, page_url: str) -> list[dict]:
    """
    Exhaustively find every image URL on the page.
    Returns list of {"url": ..., "category": ..., "context": ...}
    where category is one of: logo, hero, icon, background, photo.
    """
    raw_urls: set[str] = set()
    categorized: dict[str, str] = {}  # url -> category
    context_map: dict[str, str] = {}  # url -> context hint

    # ── Method 1: <img> tags ─────────────────────────────────────────
    try:
        imgs = driver.find_elements(By.TAG_NAME, "img")
        for img in imgs:
            for attr in ("src", "data-src", "data-lazy-src", "data-original",
                         "data-srcset", "data-lazy"):
                try:
                    val = img.get_attribute(attr)
                    if val:
                        for part in val.split(","):
                            candidate = part.strip().split()[0]
                            if candidate.startswith(("http", "/")) and not candidate.startswith("data:"):
                                abs_url = urljoin(page_url, candidate)
                                raw_urls.add(abs_url)

                                # Contextual classification hints
                                try:
                                    cls = (img.get_attribute("class") or "").lower()
                                    id_ = (img.get_attribute("id") or "").lower()
                                    alt = (img.get_attribute("alt") or "").lower()
                                    parent_cls = ""
                                    try:
                                        parent = img.find_element(By.XPATH, "..")
                                        parent_cls = (parent.get_attribute("class") or "").lower()
                                    except Exception:
                                        pass

                                    combined = f"{cls} {id_} {alt} {parent_cls}"
                                    context_map[abs_url] = combined

                                    if any(k in combined for k in ("logo", "brand", "site-logo")):
                                        categorized[abs_url] = "logo"
                                    elif any(k in combined for k in ("hero", "banner", "jumbotron", "masthead", "cover")):
                                        categorized[abs_url] = "hero"
                                    elif any(k in combined for k in ("icon", "ico", "fa-", "feather")):
                                        categorized[abs_url] = "icon"
                                except Exception:
                                    pass
                except StaleElementReferenceException:
                    continue
    except Exception:
        pass

    # ── Method 2: <source> tags inside <picture> ─────────────────────
    try:
        sources = driver.find_elements(By.TAG_NAME, "source")
        for src in sources:
            try:
                srcset = src.get_attribute("srcset")
                if srcset:
                    for part in srcset.split(","):
                        candidate = part.strip().split()[0]
                        if candidate and not candidate.startswith("data:"):
                            raw_urls.add(urljoin(page_url, candidate))
            except StaleElementReferenceException:
                continue
    except Exception:
        pass

    # ── Method 3: CSS background-image ───────────────────────────────
    try:
        bg_data = driver.execute_script("""
        var imgs = [];
        var all = document.querySelectorAll('*');
        for (var i = 0; i < all.length; i++) {
            var style = window.getComputedStyle(all[i]);
            var bg = style.getPropertyValue('background-image');
            if (bg && bg !== 'none') {
                var matches = bg.match(/url\\(["']?([^"')]+)["']?\\)/g);
                if (matches) {
                    matches.forEach(function(m) {
                        var u = m.replace(/url\\(["']?/, '').replace(/["']?\\)/, '');
                        if (u && !u.startsWith('data:')) {
                            var cls = (all[i].className || '').toString().toLowerCase();
                            imgs.push({url: u, context: cls});
                        }
                    });
                }
            }
        }
        return imgs;
        """)
        for item in (bg_data or []):
            abs_url = urljoin(page_url, item["url"])
            raw_urls.add(abs_url)
            if abs_url not in categorized:
                categorized[abs_url] = "background"
            context_map.setdefault(abs_url, item.get("context", ""))
    except Exception:
        pass

    # ── Method 4: <meta> og:image, twitter:image ─────────────────────
    try:
        metas = driver.find_elements(By.TAG_NAME, "meta")
        for m in metas:
            try:
                prop = m.get_attribute("property") or m.get_attribute("name") or ""
                if "image" in prop.lower():
                    content = m.get_attribute("content")
                    if content and not content.startswith("data:"):
                        abs_url = urljoin(page_url, content)
                        raw_urls.add(abs_url)
                        categorized.setdefault(abs_url, "hero")
            except StaleElementReferenceException:
                continue
    except Exception:
        pass

    # ── Method 5: <a> tags linking to images ─────────────────────────
    try:
        anchors = driver.find_elements(By.TAG_NAME, "a")
        for a in anchors:
            try:
                href = a.get_attribute("href")
                if href:
                    path_lower = urlparse(href).path.lower()
                    if any(path_lower.endswith(ext) for ext in IMAGE_EXTENSIONS):
                        raw_urls.add(urljoin(page_url, href))
            except StaleElementReferenceException:
                continue
    except Exception:
        pass

    # ── Method 6: <object>/<embed>/<iframe> ──────────────────────────
    try:
        for tag in ("object", "embed", "iframe"):
            elems = driver.find_elements(By.TAG_NAME, tag)
            for el in elems:
                try:
                    for attr in ("data", "src"):
                        val = el.get_attribute(attr)
                        if val:
                            path_lower = urlparse(val).path.lower()
                            if any(path_lower.endswith(ext) for ext in IMAGE_EXTENSIONS):
                                raw_urls.add(urljoin(page_url, val))
                except StaleElementReferenceException:
                    continue
    except Exception:
        pass

    # ── Build final list with categories ─────────────────────────────
    results = []
    for url in raw_urls:
        cat = categorized.get(url, "photo")
        results.append({
            "url": url,
            "category": cat,
            "context": context_map.get(url, ""),
        })
    return results


# ═══════════════════════════════════════════════════════════════════════════════
#  STRUCTURED CONTENT EXTRACTION
# ═══════════════════════════════════════════════════════════════════════════════

def extract_page_text(driver: uc.Chrome) -> str:
    """Extract all visible text -- same as original, returns flat string."""
    sections: list[str] = []

    try:
        title = driver.title or ""
        if title.strip():
            sections.append(f"TITLE: {title.strip()}")
    except Exception:
        pass

    try:
        meta = driver.find_element(By.CSS_SELECTOR, 'meta[name="description"]')
        desc = meta.get_attribute("content") or ""
        if desc.strip():
            sections.append(f"META DESCRIPTION: {desc.strip()}")
    except (NoSuchElementException, Exception):
        pass

    try:
        structured = driver.execute_script("""
        var result = [];
        document.querySelectorAll('h1,h2,h3,h4,h5,h6').forEach(function(h) {
            var text = h.innerText.trim();
            if (text) result.push('[' + h.tagName + '] ' + text);
        });
        document.querySelectorAll('p').forEach(function(p) {
            var text = p.innerText.trim();
            if (text) result.push(text);
        });
        document.querySelectorAll('li').forEach(function(li) {
            var text = li.innerText.trim();
            if (text) result.push('• ' + text);
        });
        document.querySelectorAll('table').forEach(function(table, idx) {
            result.push('\\n[TABLE ' + (idx+1) + ']');
            table.querySelectorAll('tr').forEach(function(row) {
                var cells = [];
                row.querySelectorAll('th,td').forEach(function(c) {
                    var t = c.innerText.trim();
                    if (t) cells.push(t);
                });
                if (cells.length) result.push(cells.join(' | '));
            });
        });
        document.querySelectorAll('blockquote').forEach(function(q) {
            var text = q.innerText.trim();
            if (text) result.push('> ' + text);
        });
        document.querySelectorAll('figcaption').forEach(function(c) {
            var text = c.innerText.trim();
            if (text) result.push('[CAPTION] ' + text);
        });
        return result;
        """)
        if structured:
            sections.append("\n--- STRUCTURED CONTENT ---\n")
            sections.extend(structured)
    except Exception:
        pass

    try:
        body_text = driver.find_element(By.TAG_NAME, "body").text
        if body_text and body_text.strip():
            sections.append("\n--- FULL PAGE TEXT ---\n")
            sections.append(body_text.strip())
    except Exception:
        pass

    try:
        imgs = driver.find_elements(By.TAG_NAME, "img")
        alts = []
        for img in imgs:
            try:
                alt = img.get_attribute("alt")
                if alt and alt.strip():
                    alts.append(alt.strip())
            except StaleElementReferenceException:
                continue
        if alts:
            sections.append("\n--- IMAGE ALT TEXT ---")
            for a in alts:
                sections.append(f"  [{a}]")
    except Exception:
        pass

    return "\n".join(sections)


def extract_structured_content(driver: uc.Chrome, page_url: str) -> dict:
    """
    Pull structured, machine-readable content: heading hierarchy,
    navigation links, call-to-action buttons, and section layout.
    """
    result: dict[str, Any] = {
        "url": page_url,
        "title": "",
        "meta_description": "",
        "headings": [],
        "nav_links": [],
        "ctas": [],
        "sections": [],
        "social_links": [],
    }

    try:
        result["title"] = driver.title or ""
    except Exception:
        pass

    try:
        meta = driver.find_element(By.CSS_SELECTOR, 'meta[name="description"]')
        result["meta_description"] = meta.get_attribute("content") or ""
    except Exception:
        pass

    try:
        data = driver.execute_script("""
        var headings = [];
        document.querySelectorAll('h1,h2,h3,h4,h5,h6').forEach(function(h) {
            headings.push({level: parseInt(h.tagName[1]), text: h.innerText.trim()});
        });

        var navLinks = [];
        document.querySelectorAll('nav a, header a, [role="navigation"] a').forEach(function(a) {
            var text = a.innerText.trim();
            var href = a.getAttribute('href') || '';
            if (text && href) navLinks.push({text: text, href: href});
        });

        var ctas = [];
        document.querySelectorAll(
            'a[class*="btn"], a[class*="cta"], a[class*="button"],'
            + 'button, [role="button"], input[type="submit"],'
            + 'a[class*="Btn"], a[class*="CTA"], a[class*="Button"]'
        ).forEach(function(el) {
            var text = (el.innerText || el.value || '').trim();
            var href = el.getAttribute('href') || '';
            if (text) ctas.push({text: text, href: href});
        });

        var socialLinks = [];
        var socialPatterns = [
            'facebook', 'twitter', 'instagram', 'linkedin', 'youtube',
            'tiktok', 'pinterest', 'threads', 'x.com', 'github', 'dribbble'
        ];
        document.querySelectorAll('a[href]').forEach(function(a) {
            var href = (a.getAttribute('href') || '').toLowerCase();
            socialPatterns.forEach(function(p) {
                if (href.includes(p)) {
                    socialLinks.push({platform: p, url: a.getAttribute('href')});
                }
            });
        });

        return {headings: headings, navLinks: navLinks, ctas: ctas, socialLinks: socialLinks};
        """)
        if data:
            result["headings"] = data.get("headings", [])
            result["nav_links"] = data.get("navLinks", [])
            result["ctas"] = data.get("ctas", [])
            result["social_links"] = data.get("socialLinks", [])
    except Exception:
        pass

    return result


# ═══════════════════════════════════════════════════════════════════════════════
#  LINK EXTRACTION
# ═══════════════════════════════════════════════════════════════════════════════

def extract_links(driver: uc.Chrome, page_url: str, base_domain: str) -> list[str]:
    found: set[str] = set()
    try:
        anchors = driver.find_elements(By.TAG_NAME, "a")
        for a in anchors:
            try:
                href = a.get_attribute("href")
                if not href:
                    continue
                absolute = urljoin(page_url, href)
                normalised = normalise_url(absolute)
                if is_same_domain(normalised, base_domain) and is_page_link(normalised):
                    found.add(normalised)
            except StaleElementReferenceException:
                continue
    except Exception:
        pass
    return list(found)


# ═══════════════════════════════════════════════════════════════════════════════
#  IMAGE DOWNLOADER + CATEGORISED FILING
# ═══════════════════════════════════════════════════════════════════════════════

def download_image(url: str, save_path: str, cookies: dict | None = None) -> bool:
    try:
        headers = {
            "User-Agent": (
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                "AppleWebKit/537.36 (KHTML, like Gecko) "
                "Chrome/135.0.0.0 Safari/537.36"
            ),
            "Referer": url,
        }
        resp = requests.get(
            url, headers=headers, cookies=cookies,
            timeout=IMAGE_DOWNLOAD_TIMEOUT, stream=True,
        )
        resp.raise_for_status()
        content = resp.content
        if len(content) < MIN_IMAGE_BYTES:
            return False
        os.makedirs(os.path.dirname(save_path), exist_ok=True)
        with open(save_path, "wb") as f:
            f.write(content)
        return True
    except (RequestException, OSError) as e:
        log.debug(f"  Failed to download {url}: {e}")
        return False


def get_browser_cookies(driver: uc.Chrome) -> dict:
    cookie_dict = {}
    try:
        for cookie in driver.get_cookies():
            cookie_dict[cookie["name"]] = cookie["value"]
    except Exception:
        pass
    return cookie_dict


def download_and_categorize_images(
    image_list: list[dict],
    page_slug: str,
    output_dir: str,
    downloaded_images: set[str],
    cookies: dict | None = None,
) -> tuple[list[str], int]:
    """
    Download images into categorized subdirectories.
    Returns (list_of_saved_paths, count).
    """
    saved: list[str] = []

    for item in image_list:
        url = item["url"]
        category = item.get("category", "photo")

        if url in downloaded_images or url == "__inline_svg__":
            continue

        filename = safe_filename(url)

        # Save into categorized folder
        cat_dir = os.path.join(output_dir, "images", category)
        cat_path = os.path.join(cat_dir, filename)

        # Also save into flat archive by page
        all_dir = os.path.join(output_dir, "images", "all", page_slug)
        all_path = os.path.join(all_dir, filename)

        if download_image(url, cat_path, cookies=cookies):
            saved.append(cat_path)
            downloaded_images.add(url)

            # Copy to flat archive
            try:
                os.makedirs(os.path.dirname(all_path), exist_ok=True)
                import shutil
                shutil.copy2(cat_path, all_path)
            except Exception:
                pass

    return saved, len(saved)


# ═══════════════════════════════════════════════════════════════════════════════
#  IMAGE-BASED COLOR EXTRACTION (from downloaded images)
# ═══════════════════════════════════════════════════════════════════════════════

def extract_palette_from_image(image_path: str, color_count: int = 5) -> list[tuple[int, int, int]]:
    """Use ColorThief to get dominant colors from an image file."""
    if ColorThief is None:
        return []
    try:
        ct = ColorThief(image_path)
        palette = ct.get_palette(color_count=color_count, quality=5)
        return [tuple(c) for c in palette]
    except Exception:
        return []


# ═══════════════════════════════════════════════════════════════════════════════
#  CHECKPOINT
# ═══════════════════════════════════════════════════════════════════════════════

def load_checkpoint(path: str) -> dict:
    if os.path.exists(path):
        try:
            with open(path, "r", encoding="utf-8") as f:
                data = json.load(f)
            log.info(f"Loaded checkpoint: {len(data.get('visited', []))} pages already crawled.")
            return data
        except (json.JSONDecodeError, KeyError):
            log.warning("Corrupt checkpoint -- starting fresh.")
    return {"visited": [], "queue": [], "images_downloaded": []}


def save_checkpoint(path: str, visited: list, queue: list, images: list) -> None:
    data = {"visited": visited, "queue": queue, "images_downloaded": images}
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def save_site_map(path: str, manifest: list[dict]) -> None:
    with open(path, "w", encoding="utf-8") as f:
        json.dump(manifest, f, ensure_ascii=False, indent=2)


# ═══════════════════════════════════════════════════════════════════════════════
#  SCROLL HELPER
# ═══════════════════════════════════════════════════════════════════════════════

def scroll_page_fully(driver: uc.Chrome, pause: float = 0.8) -> None:
    try:
        last_height = driver.execute_script("return document.body.scrollHeight")
        while True:
            driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
            time.sleep(pause)
            new_height = driver.execute_script("return document.body.scrollHeight")
            if new_height == last_height:
                break
            last_height = new_height
        driver.execute_script("window.scrollTo(0, 0);")
        time.sleep(0.3)
    except Exception:
        pass


# ═══════════════════════════════════════════════════════════════════════════════
#  SINGLE-PAGE PROCESSOR
# ═══════════════════════════════════════════════════════════════════════════════

def process_page(
    driver: uc.Chrome,
    url: str,
    base_domain: str,
    output_dir: str,
    downloaded_images: set[str],
    brand_accumulator: dict,
) -> tuple[str, list[str], list[str], int]:
    """
    Load a page, extract text + images + styles + structure.
    Feeds brand_accumulator with style observations.
    """
    log.info(f"  Loading: {url}")
    try:
        driver.get(url)
    except TimeoutException:
        log.warning(f"  Timeout loading {url} -- attempting to continue.")
    except WebDriverException as e:
        log.error(f"  WebDriver error on {url}: {e}")
        return "", [], [], 0

    try:
        WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((By.TAG_NAME, "body"))
        )
    except TimeoutException:
        pass

    scroll_page_fully(driver)

    # ── Text ─────────────────────────────────────────────────────────
    page_text = extract_page_text(driver)
    page_slug = slug_from_url(url)

    text_dir = os.path.join(output_dir, "content", "pages")
    os.makedirs(text_dir, exist_ok=True)
    text_path = os.path.join(text_dir, f"{page_slug}.txt")
    with open(text_path, "w", encoding="utf-8") as f:
        f.write(f"URL: {url}\n")
        f.write(f"Scraped: {time.strftime('%Y-%m-%d %H:%M:%S')}\n")
        f.write("=" * 80 + "\n\n")
        f.write(page_text)

    # ── Structured content ───────────────────────────────────────────
    structured = extract_structured_content(driver, url)
    struct_dir = os.path.join(output_dir, "content", "structured")
    os.makedirs(struct_dir, exist_ok=True)
    struct_path = os.path.join(struct_dir, f"{page_slug}.json")
    with open(struct_path, "w", encoding="utf-8") as f:
        json.dump(structured, f, ensure_ascii=False, indent=2)

    # Accumulate nav, CTAs, headings for brand report
    brand_accumulator["all_headings"].extend(structured.get("headings", []))
    brand_accumulator["all_ctas"].extend(structured.get("ctas", []))
    for nl in structured.get("nav_links", []):
        brand_accumulator["nav_links"].add(nl.get("text", ""))
    for sl in structured.get("social_links", []):
        brand_accumulator["social_links"].add(sl.get("url", ""))

    # ── Styles ───────────────────────────────────────────────────────
    styles = extract_styles(driver, url)
    brand_accumulator["all_color_observations"].extend(styles.get("colors", []))
    brand_accumulator["all_font_observations"].extend(styles.get("fonts", []))
    for k, v in styles.get("css_variables", {}).items():
        brand_accumulator["css_variables"][k] = v

    # ── Download CSS files (first page only to avoid hammering) ──────
    if brand_accumulator["pages_processed"] == 0:
        css_dir = os.path.join(output_dir, "styles", "raw_stylesheets")
        os.makedirs(css_dir, exist_ok=True)
        css_urls = extract_stylesheet_urls(driver, url)
        for css_url in css_urls:
            try:
                resp = requests.get(css_url, timeout=10)
                fname = safe_filename(css_url).replace(".jpg", ".css")
                with open(os.path.join(css_dir, fname), "w", encoding="utf-8") as f:
                    f.write(resp.text)
            except Exception:
                pass

    # ── Logos ─────────────────────────────────────────────────────────
    logo_data = extract_logo_urls(driver, url)
    brand_accumulator["all_logos"].extend(logo_data)

    # ── Images (extract + download + categorize) ─────────────────────
    image_data = extract_image_urls(driver, url)

    # Tag logo candidates into image_data as well
    logo_urls_set = {l["url"] for l in logo_data}
    for img in image_data:
        if img["url"] in logo_urls_set:
            img["category"] = "logo"

    cookies = get_browser_cookies(driver)
    saved_images, img_count = download_and_categorize_images(
        image_data, page_slug, output_dir, downloaded_images, cookies
    )

    log.info(
        f"  Extracted {len(page_text):,} chars of text  |  "
        f"Downloaded {img_count} images  "
        f"(from {len(image_data)} found)"
    )

    # ── Links ────────────────────────────────────────────────────────
    links = extract_links(driver, url, base_domain)

    brand_accumulator["pages_processed"] += 1

    return page_text, links, saved_images, img_count


# ═══════════════════════════════════════════════════════════════════════════════
#  BRAND ANALYSIS + REPORT GENERATION
# ═══════════════════════════════════════════════════════════════════════════════

def analyze_colors(observations: list[dict], css_vars: dict) -> dict:
    """Aggregate all color observations into a prioritized palette."""
    counter: Counter = Counter()

    for obs in observations:
        parsed = parse_color(obs.get("value", ""))
        if parsed:
            r, g, b, a = parsed
            if a < 0.1:
                continue
            # Skip pure white / pure black from backgrounds (too noisy)
            if (r, g, b) in ((255, 255, 255), (0, 0, 0)):
                # Still count them, but separately
                counter[(r, g, b)] += 1
                continue
            counter[(r, g, b)] += 1

    # Also parse CSS variables that look like colors
    for var_name, var_val in css_vars.items():
        parsed = parse_color(var_val)
        if parsed:
            r, g, b, _ = parsed
            counter[(r, g, b)] += 5  # weight CSS variables higher (intentional)

    # Dedupe similar colors
    color_list = [(rgb, count) for rgb, count in counter.most_common(100)]
    deduped = dedupe_colors(color_list, threshold=30.0)

    palette = []
    for (r, g, b), count in deduped[:20]:
        palette.append({
            "hex": rgb_to_hex(r, g, b),
            "rgb": [r, g, b],
            "name": classify_color(r, g, b),
            "frequency": count,
        })

    return {
        "palette": palette,
        "css_variables": {k: v for k, v in css_vars.items() if parse_color(v)},
    }


def analyze_typography(observations: list[dict]) -> dict:
    """Aggregate font observations into a typography summary."""
    family_counter: Counter = Counter()
    size_counter: Counter = Counter()
    weight_counter: Counter = Counter()
    by_element: dict[str, dict] = {}

    for obs in observations:
        family = obs.get("family", "").strip()
        size = obs.get("size", "")
        weight = obs.get("weight", "")
        selector = obs.get("selector", "")

        if family:
            # Normalize: take the first font in the stack
            primary = family.split(",")[0].strip().strip('"').strip("'")
            family_counter[primary] += 1

            # Store the full stack for reference
            if selector and selector not in by_element:
                by_element[selector] = {
                    "font_family": family,
                    "font_size": size,
                    "font_weight": weight,
                    "line_height": obs.get("lineHeight", ""),
                    "letter_spacing": obs.get("letterSpacing", ""),
                    "text_transform": obs.get("textTransform", ""),
                }

        if size:
            size_counter[size] += 1
        if weight:
            weight_counter[weight] += 1

    # Classify into heading vs body vs UI fonts
    heading_fonts = set()
    body_fonts = set()
    for sel, info in by_element.items():
        primary = info["font_family"].split(",")[0].strip().strip('"').strip("'")
        if any(h in sel for h in ("h1", "h2", "h3", "h4", "h5", "h6")):
            heading_fonts.add(primary)
        elif sel in ("body", "p"):
            body_fonts.add(primary)

    return {
        "primary_fonts": [f for f, _ in family_counter.most_common(5)],
        "heading_fonts": list(heading_fonts),
        "body_fonts": list(body_fonts),
        "font_sizes": {s: c for s, c in size_counter.most_common(15)},
        "font_weights": {w: c for w, c in weight_counter.most_common()},
        "by_element": by_element,
    }


def generate_brand_report(
    brand_data: dict,
    domain: str,
    output_dir: str,
    manifest: list[dict],
) -> None:
    """
    Write brand_data.json and brand_report.md -- the main deliverables.
    """
    # ── Save raw JSON ────────────────────────────────────────────────
    json_path = os.path.join(output_dir, "brand_data.json")
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(brand_data, f, ensure_ascii=False, indent=2, default=str)

    # ── Save color + typography JSON separately too ──────────────────
    styles_dir = os.path.join(output_dir, "styles")
    os.makedirs(styles_dir, exist_ok=True)
    with open(os.path.join(styles_dir, "colors.json"), "w") as f:
        json.dump(brand_data.get("colors", {}), f, indent=2)
    with open(os.path.join(styles_dir, "typography.json"), "w") as f:
        json.dump(brand_data.get("typography", {}), f, indent=2)

    # ── Generate markdown report ─────────────────────────────────────
    md_lines: list[str] = []
    md = md_lines.append

    md(f"# Brand Dissection Report: {domain}")
    md(f"*Generated {time.strftime('%Y-%m-%d %H:%M:%S')}*\n")
    md(f"---\n")

    # Summary stats
    total_pages = len(manifest)
    total_images = sum(p.get("images_downloaded", 0) for p in manifest)
    total_text = sum(p.get("text_length", 0) for p in manifest)
    md(f"## Overview\n")
    md(f"| Metric | Value |")
    md(f"|--------|-------|")
    md(f"| Pages crawled | {total_pages} |")
    md(f"| Total images | {total_images} |")
    md(f"| Total text (chars) | {total_text:,} |")
    md(f"| Unique colors found | {len(brand_data.get('colors', {}).get('palette', []))} |")
    md(f"| Font families | {len(brand_data.get('typography', {}).get('primary_fonts', []))} |")
    md(f"| Logos detected | {len(brand_data.get('logos', []))} |")
    md(f"| Social profiles | {len(brand_data.get('social_links', []))} |")
    md("")

    # Color Palette
    colors = brand_data.get("colors", {})
    palette = colors.get("palette", [])
    if palette:
        md(f"## Color Palette\n")
        md(f"### Primary Brand Colors (by frequency)\n")
        md(f"| Swatch | Hex | RGB | Category | Frequency |")
        md(f"|--------|-----|-----|----------|-----------|")
        for c in palette[:12]:
            hex_val = c['hex']
            rgb_str = f"rgb({c['rgb'][0]}, {c['rgb'][1]}, {c['rgb'][2]})"
            # Unicode block as swatch hint
            md(f"| ■ `{hex_val}` | {hex_val} | {rgb_str} | {c['name']} | {c['frequency']} |")
        md("")

        css_vars = colors.get("css_variables", {})
        if css_vars:
            md(f"### CSS Custom Properties (Design Tokens)\n")
            md(f"| Variable | Value |")
            md(f"|----------|-------|")
            for k, v in list(css_vars.items())[:30]:
                md(f"| `{k}` | `{v}` |")
            md("")

    # Typography
    typo = brand_data.get("typography", {})
    if typo:
        md(f"## Typography\n")
        primary = typo.get("primary_fonts", [])
        if primary:
            md(f"### Font Families (ranked by usage)\n")
            for i, font in enumerate(primary, 1):
                md(f"{i}. **{font}**")
            md("")

        heading_f = typo.get("heading_fonts", [])
        body_f = typo.get("body_fonts", [])
        if heading_f or body_f:
            md(f"### Usage Classification\n")
            if heading_f:
                md(f"- **Headings:** {', '.join(heading_f)}")
            if body_f:
                md(f"- **Body text:** {', '.join(body_f)}")
            md("")

        by_el = typo.get("by_element", {})
        if by_el:
            md(f"### Computed Styles by Element\n")
            md(f"| Element | Font | Size | Weight | Line Height |")
            md(f"|---------|------|------|--------|-------------|")
            for sel in ("body", "h1", "h2", "h3", "h4", "p", "a", "button", "nav a"):
                if sel in by_el:
                    info = by_el[sel]
                    fam = info['font_family'].split(',')[0].strip().strip('"')
                    md(f"| `{sel}` | {fam} | {info['font_size']} | {info['font_weight']} | {info['line_height']} |")
            md("")

    # Logos
    logos = brand_data.get("logos", [])
    if logos:
        md(f"## Logos & Brand Marks\n")
        md(f"Found **{len(logos)}** logo candidate(s):\n")
        for i, logo in enumerate(logos, 1):
            md(f"{i}. `{logo.get('url', 'inline SVG')}` -- detected via *{logo.get('reason', 'N/A')}*")
        md(f"\nLogo files saved to: `images/logos/`\n")

    # Navigation / Site Structure
    nav = brand_data.get("nav_links", [])
    if nav:
        md(f"## Site Navigation Structure\n")
        md("Top-level navigation items:\n")
        for item in sorted(nav):
            if item.strip():
                md(f"- {item}")
        md("")

    # CTAs / Messaging
    ctas = brand_data.get("ctas", [])
    if ctas:
        md(f"## Calls-to-Action & Key Messaging\n")
        seen = set()
        for cta in ctas:
            text = cta.get("text", "").strip()
            if text and text not in seen and len(text) < 200:
                seen.add(text)
        for text in list(seen)[:30]:
            md(f"- \"{text}\"")
        md("")

    # Social
    social = brand_data.get("social_links", [])
    if social:
        md(f"## Social Media Presence\n")
        for url in sorted(social):
            md(f"- {url}")
        md("")

    # Content Hierarchy (heading analysis)
    headings = brand_data.get("heading_summary", {})
    if headings:
        md(f"## Content Hierarchy (Heading Analysis)\n")
        for level, examples in sorted(headings.items()):
            md(f"### {level.upper()} headings ({len(examples)} total)\n")
            for h in examples[:10]:
                md(f"- {h}")
            if len(examples) > 10:
                md(f"- *...and {len(examples) - 10} more*")
            md("")

    # Output directory guide
    md(f"## Output Directory Guide\n")
    md(f"```")
    md(f"{domain}/")
    md(f"├── brand_report.md         ← This file")
    md(f"├── brand_data.json         ← Machine-readable brand data")
    md(f"├── site_map.json           ← Crawl manifest")
    md(f"├── content/")
    md(f"│   ├── pages/              ← Raw text per page")
    md(f"│   └── structured/         ← Structured JSON per page")
    md(f"├── images/")
    md(f"│   ├── logos/              ← Brand logos & favicons")
    md(f"│   ├── hero/               ← Hero / banner images")
    md(f"│   ├── icons/              ← Icons & small graphics")
    md(f"│   ├── photos/             ← General photography")
    md(f"│   ├── backgrounds/        ← Background images")
    md(f"│   └── all/                ← Flat archive by page")
    md(f"└── styles/")
    md(f"    ├── colors.json         ← Color palette data")
    md(f"    ├── typography.json     ← Font / type data")
    md(f"    └── raw_stylesheets/    ← Downloaded CSS files")
    md(f"```\n")

    # Write
    report_path = os.path.join(output_dir, "brand_report.md")
    with open(report_path, "w", encoding="utf-8") as f:
        f.write("\n".join(md_lines))

    log.info(f"Brand report saved to: {report_path}")


# ═══════════════════════════════════════════════════════════════════════════════
#  MAIN CRAWL LOOP
# ═══════════════════════════════════════════════════════════════════════════════

def run(
    start_url: str,
    max_depth: int = DEFAULT_MAX_DEPTH,
    max_pages: int = DEFAULT_MAX_PAGES,
    delay_min: float = BETWEEN_PAGES_MIN,
    delay_max: float = BETWEEN_PAGES_MAX,
    chrome_major: Optional[int] = None,
    resume: bool = False,
    output_root: str = "output",
) -> None:

    start_url = normalise_url(start_url)
    base_domain = get_domain(start_url)
    output_dir = os.path.join(output_root, base_domain.replace(":", "_"))
    os.makedirs(output_dir, exist_ok=True)

    # ── Logging ──────────────────────────────────────────────────────
    log_path = os.path.join(output_dir, "crawl.log")
    file_handler = logging.FileHandler(log_path, encoding="utf-8")
    file_handler.setFormatter(logging.Formatter("%(asctime)s [%(levelname)s] %(message)s"))
    log.addHandler(file_handler)
    stream_handler = logging.StreamHandler()
    stream_handler.setFormatter(logging.Formatter("%(asctime)s [%(levelname)s] %(message)s"))
    log.addHandler(stream_handler)
    log.setLevel(logging.INFO)

    checkpoint_path = os.path.join(output_dir, CHECKPOINT_FILENAME)
    site_map_path = os.path.join(output_dir, "site_map.json")

    # ── Resume / fresh start ─────────────────────────────────────────
    if resume:
        cp = load_checkpoint(checkpoint_path)
        visited: set[str] = set(cp.get("visited", []))
        downloaded_images: set[str] = set(cp.get("images_downloaded", []))
        queue_raw = cp.get("queue", [])
        queue: deque[tuple[str, int]] = deque()
        for item in queue_raw:
            if isinstance(item, list) and len(item) == 2:
                queue.append((item[0], item[1]))
        if not queue and start_url not in visited:
            queue.append((start_url, 0))
    else:
        visited = set()
        downloaded_images = set()
        queue = deque([(start_url, 0)])

    manifest: list[dict] = []
    consecutive_errors = 0

    # ── Brand accumulator: collects observations across all pages ────
    brand_accumulator: dict[str, Any] = {
        "all_color_observations": [],
        "all_font_observations": [],
        "css_variables": {},
        "all_logos": [],
        "all_headings": [],
        "all_ctas": [],
        "nav_links": set(),
        "social_links": set(),
        "pages_processed": 0,
    }

    log.info("=" * 70)
    log.info("  SITE DISSECTOR -- Brand Analysis Edition")
    log.info(f"  Target:     {start_url}")
    log.info(f"  Domain:     {base_domain}")
    log.info(f"  Max depth:  {max_depth}")
    log.info(f"  Max pages:  {max_pages}")
    log.info(f"  Output:     {os.path.abspath(output_dir)}")
    log.info(f"  Delay:      {delay_min}–{delay_max}s")
    if resume:
        log.info(f"  Resuming:   {len(visited)} pages already done")
    log.info("=" * 70)

    # ── Launch browser ───────────────────────────────────────────────
    driver = init_driver(chrome_major=chrome_major)

    try:
        log.info("Opening target site...")
        driver.get(start_url)
        time.sleep(3)

        print("\n" + "=" * 60)
        print("  The browser has opened the target site.")
        print("  Please dismiss any cookie banners or CAPTCHAs.")
        print("  When the page looks normal, return here and")
        print("  press Enter to begin crawling.")
        print("=" * 60 + "\n")
        input("  Press Enter when ready... ")
        log.info("User confirmed ready. Beginning crawl...")

        pages_processed = 0

        while queue and pages_processed < max_pages:
            url, depth = queue.popleft()

            if url in visited:
                continue
            if depth > max_depth:
                continue

            visited.add(url)
            pages_processed += 1

            log.info(
                f"\n{'─' * 60}\n"
                f"Page {pages_processed}/{max_pages}  |  Depth {depth}/{max_depth}\n"
                f"URL: {url}\n"
                f"Queue remaining: {len(queue)}\n"
                f"{'─' * 60}"
            )

            try:
                page_text, new_links, new_images, img_count = process_page(
                    driver, url, base_domain, output_dir,
                    downloaded_images, brand_accumulator,
                )
                consecutive_errors = 0
            except Exception as e:
                consecutive_errors += 1
                log.error(f"  ERROR processing {url}: {e}")
                log.debug(traceback.format_exc())

                if consecutive_errors >= CONSECUTIVE_FAIL_HALT:
                    log.error(
                        f"\n{'=' * 60}\n"
                        f"SYSTEMIC FAILURE: {consecutive_errors} consecutive errors.\n"
                        f"Progress saved. Re-run with --resume to continue.\n"
                        f"{'=' * 60}"
                    )
                    save_checkpoint(
                        checkpoint_path, list(visited),
                        [(u, d) for u, d in queue], list(downloaded_images),
                    )
                    raise SystemExit("Halting due to systemic failures.")

                save_checkpoint(
                    checkpoint_path, list(visited),
                    [(u, d) for u, d in queue], list(downloaded_images),
                )
                time.sleep(random.uniform(delay_min, delay_max))
                continue

            # ── Record in manifest ────────────────────────────────────
            manifest.append({
                "url": url,
                "depth": depth,
                "title": driver.title if driver.title else "",
                "text_length": len(page_text),
                "images_downloaded": img_count,
                "links_found": len(new_links),
            })
            save_site_map(site_map_path, manifest)

            # ── Enqueue discovered links ──────────────────────────────
            new_count = 0
            for link in new_links:
                nlink = normalise_url(link)
                if nlink not in visited and depth + 1 <= max_depth:
                    queue.append((nlink, depth + 1))
                    new_count += 1
            log.info(f"  Enqueued {new_count} new links (queue size: {len(queue)})")

            # ── Checkpoint ────────────────────────────────────────────
            save_checkpoint(
                checkpoint_path, list(visited),
                [(u, d) for u, d in queue], list(downloaded_images),
            )

            delay = random.uniform(delay_min, delay_max)
            time.sleep(delay)

    except KeyboardInterrupt:
        log.info("\nInterrupted by user. Progress saved -- re-run with --resume.")
    finally:
        save_checkpoint(
            checkpoint_path, list(visited),
            [(u, d) for u, d in queue], list(downloaded_images),
        )
        save_site_map(site_map_path, manifest)
        try:
            driver.quit()
        except Exception:
            pass

    # ══════════════════════════════════════════════════════════════════
    #  POST-CRAWL: Analyze & Generate Brand Report
    # ══════════════════════════════════════════════════════════════════
    log.info("\nAnalyzing brand identity from crawl data...")

    # Aggregate colors
    color_analysis = analyze_colors(
        brand_accumulator["all_color_observations"],
        brand_accumulator["css_variables"],
    )

    # Image-based palette extraction (from logo and hero images)
    image_palette_colors: list[tuple[tuple[int, int, int], int]] = []
    for subdir in ("logos", "hero"):
        img_dir = os.path.join(output_dir, "images", subdir)
        if os.path.isdir(img_dir):
            for fname in os.listdir(img_dir):
                fpath = os.path.join(img_dir, fname)
                if os.path.isfile(fpath) and not fname.endswith(".svg"):
                    palette = extract_palette_from_image(fpath, color_count=3)
                    for rgb in palette:
                        image_palette_colors.append((rgb, 3))

    if image_palette_colors:
        deduped_img = dedupe_colors(image_palette_colors, threshold=35.0)
        for (r, g, b), count in deduped_img[:8]:
            color_analysis["palette"].append({
                "hex": rgb_to_hex(r, g, b),
                "rgb": [r, g, b],
                "name": classify_color(r, g, b),
                "frequency": count,
                "source": "image_extraction",
            })

    # Aggregate typography
    typo_analysis = analyze_typography(brand_accumulator["all_font_observations"])

    # Deduplicate logos
    seen_logo_urls: set[str] = set()
    unique_logos = []
    for logo in brand_accumulator["all_logos"]:
        u = logo.get("url", "")
        if u not in seen_logo_urls:
            seen_logo_urls.add(u)
            unique_logos.append(logo)

    # Heading summary
    heading_summary: dict[str, list[str]] = defaultdict(list)
    for h in brand_accumulator["all_headings"]:
        level = f"h{h.get('level', '?')}"
        text = h.get("text", "").strip()
        if text:
            heading_summary[level].append(text)

    # Assemble final brand data
    brand_data = {
        "domain": base_domain,
        "crawl_date": time.strftime("%Y-%m-%d %H:%M:%S"),
        "pages_analyzed": len(manifest),
        "colors": color_analysis,
        "typography": typo_analysis,
        "logos": unique_logos,
        "nav_links": sorted(brand_accumulator["nav_links"]),
        "social_links": sorted(brand_accumulator["social_links"]),
        "ctas": brand_accumulator["all_ctas"][:50],
        "heading_summary": dict(heading_summary),
    }

    generate_brand_report(brand_data, base_domain, output_dir, manifest)

    # ── Summary ──────────────────────────────────────────────────────
    total_images = len(downloaded_images)
    log.info("\n" + "=" * 70)
    log.info("  CRAWL + ANALYSIS COMPLETE")
    log.info(f"  Pages visited:       {len(visited)}")
    log.info(f"  Images downloaded:    {total_images}")
    log.info(f"  Colors in palette:    {len(color_analysis.get('palette', []))}")
    log.info(f"  Font families found:  {len(typo_analysis.get('primary_fonts', []))}")
    log.info(f"  Logos detected:       {len(unique_logos)}")
    log.info(f"  Output directory:     {os.path.abspath(output_dir)}")
    log.info(f"  Brand report:         {os.path.join(output_dir, 'brand_report.md')}")
    log.info("=" * 70)


# ═══════════════════════════════════════════════════════════════════════════════
#  CLI
# ═══════════════════════════════════════════════════════════════════════════════

def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(
        description=(
            "Dissect a website -- extract all text, images, colors, "
            "typography, logos, and generate a brand audit report."
        ),
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python site_dissector.py https://example.com
  python site_dissector.py https://example.com --depth 3 --max-pages 100
  python site_dissector.py https://example.com --resume
  python site_dissector.py https://example.com --delay-min 1 --delay-max 3
        """,
    )
    p.add_argument("url", help="Target website URL to crawl.")
    p.add_argument(
        "--depth", type=int, default=DEFAULT_MAX_DEPTH,
        help=f"Maximum link depth to crawl (default: {DEFAULT_MAX_DEPTH}).",
    )
    p.add_argument(
        "--max-pages", type=int, default=DEFAULT_MAX_PAGES,
        help=f"Maximum total pages to visit (default: {DEFAULT_MAX_PAGES}).",
    )
    p.add_argument(
        "--delay-min", type=float, default=BETWEEN_PAGES_MIN,
        help=f"Minimum delay between pages in seconds (default: {BETWEEN_PAGES_MIN}).",
    )
    p.add_argument(
        "--delay-max", type=float, default=BETWEEN_PAGES_MAX,
        help=f"Maximum delay between pages in seconds (default: {BETWEEN_PAGES_MAX}).",
    )
    p.add_argument(
        "--chrome-major", type=int, default=None,
        help="Pin Chrome major version (e.g. 135).",
    )
    p.add_argument(
        "--resume", action="store_true", default=False,
        help="Resume from checkpoint.",
    )
    p.add_argument(
        "--output", default="output",
        help="Root output directory (default: output/).",
    )
    return p.parse_args()


if __name__ == "__main__":
    args = parse_args()
    run(
        start_url=args.url,
        max_depth=args.depth,
        max_pages=args.max_pages,
        delay_min=args.delay_min,
        delay_max=args.delay_max,
        chrome_major=args.chrome_major,
        resume=args.resume,
        output_root=args.output,
    )
