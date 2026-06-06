---
name: webscraping
description: Fetch and extract content from web pages. Use when user wants to scrape, extract, or pull data from URLs, or mentions fetching web content, scraping pages, or extracting structured data from websites. For multi-stage pipelines or driving a web app (Lovable, multi-step UIs), use the web-agent umbrella instead.
---

# Web Scraping

## Read first

- [[../../wiki/escalation-ladders/static-fetch]] -- the canonical "which technique by symptom" ladder.
- [[../../wiki/escalation-ladders/js-render]] -- same, for JS-heavy pages.
- [[../../wiki/site-profiles/INDEX]] -- check if the target already has a known-working profile before writing anything.
- [[../../wiki/output-schemas/INDEX]] -- match output to a canonical schema; don't invent shapes.

## When NOT to use this skill

- Multi-stage pipeline (extract + interact + upload). Use [[../web-agent/SKILL]] for the composition.
- Driving a web app (Lovable, multi-step UI, file upload). Use [[../web-agent/SKILL]].
- Diagnosing a failing scraper. Use [[../scraper-doctor/SKILL]] first.
- Open-ended "find everything about X." Use [[../deep-research/SKILL]].

## Augmented patterns

- **`undetected-chromedriver` is the workhorse tier above `nodriver`.** The base ladder above tops out at `nodriver`. In practice, sites with hard Cloudflare + persistent login + behavioral checks need full uc. See [[../../wiki/escalation-ladders/js-render]] rung 5 and [[../../wiki/site-profiles/etsy]].
- **Shared session across pipeline stages.** If this scrape feeds another stage (upload, second-pass enrich, classify), use the shared-session pattern in [[../web-agent/SKILL]] / [[../../wiki/primitives/shared-browser-session]]. Don't spawn a fresh browser per stage.
- **Multi-resolution asset extraction.** When a site templates image URLs by size (Etsy `il_794xN` / `il_1588xN` / `il_fullxfull`), capture all variants up front. Re-scraping later for retina is more expensive than the one extra string-replace at first capture. See [[../../wiki/output-schemas/product-listing]] and [[../../wiki/site-profiles/etsy]].
- **Contact-form auto-submit fallback.** For email-finding pipelines: when no email is visible on the page, the next rung is to fill and submit the contact form. See [[../../wiki/primitives/contact-form-autosubmit]].
- **Resume / checkpoint per unit, not per batch.** Per-listing JSON files, keyed by stable platform ID. See [[../../wiki/primitives/resume-checkpoint]].

## Quick Start

**Python (recommended for most tasks):**
```bash
pip install requests beautifulsoup4 playwright
python -m playwright install chromium
```

```python
# Static page
import requests
from bs4 import BeautifulSoup
html = requests.get(url, headers={"User-Agent": "Mozilla/5.0"}).text
soup = BeautifulSoup(html, "html.parser")
items = [el.text.strip() for el in soup.select(".item")]
```

**Node.js (if existing scripts use it):**
```bash
node scripts/fetch-page.js <url> [selector]
node scripts/extract-structured.js <url> <selector>
```

## Choosing the Right Approach

| Scenario | Use | Why |
|----------|-----|-----|
| Site has RSS feed | HTTP + XML parse | Zero bot detection; designed for aggregators |
| Site embeds JSON-LD | HTTP + regex extract | Full structured data, no JS execution |
| Static HTML | `requests` + BeautifulSoup | Fast, reliable |
| JavaScript-rendered | Playwright / nodriver | Full browser |
| Login required | Playwright | Cookies + form fill |
| API available | Intercept network requests | Clean JSON |
| WAF-protected (Cloudflare + PerimeterX) | `curl_cffi` → nodriver | TLS fingerprint + CDP |
| Hard WAF + login + behavioral | `undetected-chromedriver` | Real Chrome + human-like fingerprint |
| Multi-stage pipeline | Shared `undetected-chromedriver` session | Cookies + captcha clear once across stages |

**Rule:** Prefer structured data bypasses (RSS, JSON-LD) over browser automation. Use `curl_cffi` before opening a full browser. Only launch a browser when HTTP is definitively blocked.

## Workflows

### Basic Fetch
1. Try HTTP first
2. Fall back to Playwright for JS-rendered pages
3. Extract with CSS selectors

### Structured Data
1. Identify repeating elements (tables, cards, listings)
2. Extract: text, attributes, nested elements
3. Normalize to consistent schema

### Long-Running Scrapes (Checkpoint/Resume)
1. Save state after each page/batch
2. Check for existing checkpoint on start
3. Resume from last position on interrupt

## Examples

Extract listings with data attributes:
```javascript
document.querySelectorAll('[data-product-id]').map(el => ({
  name: el.textContent, id: el.dataset.productId
}))
```

Checkpoint resume:
```python
data, page = load_checkpoint()  # Resume from last page
```

Multi-method extraction:
1. Data attributes: `querySelectorAll('[data-*]')`
2. JSON-LD: `JSON.parse(document.querySelector('script[type="application/ld+json"]'))`
3. Regex fallback: `[...page.matchAll(/pattern/g)]`

## Rate Limiting

```python
time.sleep(random.uniform(3.0, 8.0))
```

## Anti-Bot

| System | Mitigation |
|--------|------------|
| Cloudflare JA4 fingerprint | `curl_cffi` `Session(impersonate="chrome124")` |
| PerimeterX behavioral biometrics | Headless-first (no browser); or `nodriver` with human-like delays |
| CAPTCHA | 2Captcha API or manual solve in visible browser |
| Rate limits | Random delays with jitter; exponential backoff on 429 |
| Shared/university NAT | Residential proxy (sticky sessions) |

**Do not use `--disable-blink-features=AutomationControlled` on Chrome 120+** -- it introduces detectable prototype artifacts that PerimeterX catches. Omit it entirely.

**Minimize browser windows on Windows** -- Chrome windows don't fully load until they have focus. Call `driver.minimize_window()` immediately after `uc.Chrome()` to send it to the taskbar while still running:
```python
driver = uc.Chrome(options=options, version_main=version)
driver.set_page_load_timeout(30)
try:
    driver.minimize_window()
except Exception:
    pass
```

See [REFERENCE.md](REFERENCE.md) for Playwright snippets, RSS/JSON-LD patterns, and proxy config.
