# Scraper Doctor Reference

Detailed patterns for diagnosing and fixing webscraper failures.

## Architecture Overview

The scraper-doctor skill provides layered diagnosis following the five-layer failure model:

```
Network Layer → Request Layer → Parser Layer → Logic Layer → Data Layer
     ↓             ↓              ↓            ↓            ↓
  403/429/5xx   Headers/TLS   Selectors     Pagination  Null/Missing
```

**Always debug bottom-up**: Check network issues first before examining selectors.

## 0. Modern WAF Stack (2025–2026)

Enterprise sites (Etsy, Amazon, etc.) layer multiple defenses. Understand them before diagnosing.

| Layer | System | What It Checks | Detection Signal |
|-------|--------|---------------|-----------------|
| Edge/TLS | Cloudflare | JA4 fingerprint -- sorted hash of TLS ClientHello ciphers, ALPN, SNI | JA4 mismatch between User-Agent and actual TLS library (Python urllib vs Chrome BoringSSL) |
| Edge/HTTP | Cloudflare | HTTP/2 SETTINGS frames, HPACK ordering | Automation frameworks use non-browser frame sequences |
| Application | HUMAN Security (PerimeterX) | px.js -- canvas/WebGL fingerprint, prototype chain inspection, `navigator.webdriver`, global variable scan | `Function.prototype.toString.call()` detects JS overrides; headless GPU shows software renderer |
| Behavioral | HUMAN Security | Mouse trajectory, scroll velocity, click timing, Fitts's Law modeling | Pure `time.sleep()` produces biometric silence; `.click()` with no cursor trajectory is impossible for humans |
| IP/Network | Cloudflare | heuristic_ratio_1h -- suspicious request ratio per IP over rolling 1h window | Shared/university NAT aggregates all users' traffic; one scraper poisons the whole IP |

**Key insight**: `--disable-blink-features=AutomationControlled` is counterproductive on Chrome 120+. It masks `navigator.webdriver` but introduces infobar state anomalies and prototype artifacts that px.js detects more reliably. Remove this flag entirely.

### Structured Data Bypass (Best Fix for Supported Sites)

Before touching browser automation, check if the target exposes machine-readable data:

```python
# Option 1: RSS feed (zero bot detection -- served to all aggregators by design)
import xml.etree.ElementTree as ET
import requests

_NS = {"media": "http://search.yahoo.com/mrss/", "g": "http://base.google.com/ns/1.0"}

def fetch_rss_listings(shop_name: str, session) -> list[dict]:
    resp = session.get(f"https://www.etsy.com/shop/{shop_name}/rss", timeout=20)
    root = ET.fromstring(resp.content)
    listings = []
    for item in root.findall(".//item"):
        link = item.findtext("link") or ""
        listing_id = ""
        m = re.search(r'/listing/(\d+)/', link)
        if m: listing_id = m.group(1)
        gid = item.find("g:id", _NS)
        if gid is not None: listing_id = gid.text or listing_id
        if listing_id:
            listings.append({"id": listing_id, "url": re.sub(r'\?.*$', '', link),
                             "title": item.findtext("title") or ""})
    return listings

# Option 2: JSON-LD extraction (SEO structured data -- no JS needed)
import json, re

def extract_json_ld(html: str, schema_type: str = "Product") -> dict | None:
    for match in re.finditer(
        r'<script[^>]+type=["\']application/ld\+json["\'][^>]*>(.*?)</script>',
        html, re.DOTALL | re.IGNORECASE
    ):
        try:
            data = json.loads(match.group(1))
            if isinstance(data, dict):
                if data.get("@type") == schema_type: return data
                for node in data.get("@graph", []):
                    if isinstance(node, dict) and node.get("@type") == schema_type:
                        return node
        except json.JSONDecodeError:
            continue
    return None
```

### Headless-First Pattern

Try HTTP + structured data per listing; only open a browser when it fails:

```python
session = make_http_session()  # curl_cffi Session(impersonate="chrome124")
driver = None  # lazy-init

for listing in listings:
    ld = extract_json_ld(session.get(listing["url"]).text)
    if ld:
        process(ld)
        time.sleep(random.uniform(0.5, 1.5))  # light delay -- no browser fingerprinting
    else:
        if driver is None:
            driver = init_driver()  # only open browser when HTTP path fails
        data, status = scrape_with_selenium(driver, listing["url"])
        time.sleep(random.uniform(4.0, 8.0))  # heavier delay for browser path
```

## 1. Network Layer Failures

### HTTP Status Codes

| Code | Meaning | Primary Fix |
|------|---------|-------------|
| 403 | Bot detected | Headers + proxies |
| 429 | Rate limited | Delays + backoff |
| 404 | URL changed | Verify URL |
| 500-503 | Server issue | Retry + circuit breaker |

### 403 Forbidden Fixes

**Level 1: Proper Headers** (30-40% success)
```python
headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
    "Accept-Language": "en-US,en;q=0.9",
    "Accept-Encoding": "gzip, deflate, br",
    "Connection": "keep-alive",
    "Sec-Fetch-Dest": "document",
    "Sec-Fetch-Mode": "navigate",
    "Sec-Fetch-Site": "none",
    "Sec-Fetch-User": "?1"
}
```

**Level 2: TLS Fingerprint** (additional 20-30%)
```python
from curl_cffi import requests
response = requests.get(url, impersonate="chrome")
```

**Level 3: Session Handling**
```python
session = requests.Session()
session.headers.update(headers)
response = session.get(url)  # Cookies persist
```

**Level 4: Headless Browser** (high complexity)
```python
import undetected_chromedriver as uc
driver = uc.Chrome(headless=True)
driver.get(url)
html = driver.page_source
```

### 429 Too Many Requests Fixes

**Exponential Backoff**:
```python
import time
import random

def fetch_with_backoff(url, max_retries=5):
    for attempt in range(max_retries):
        response = requests.get(url)
        if response.status_code == 429:
            wait = random.uniform(2, 5) * (2 ** attempt)
            print(f"Rate limited. Waiting {wait:.1f}s...")
            time.sleep(wait)
        else:
            return response
    return None
```

**Smart Delays**:
```python
import random
import time

# Always add jitter to avoid pattern detection
delay = random.uniform(3.0, 8.0)
time.sleep(delay)
```

## 2. Request Layer Failures

### Missing Critical Headers

**Check what's missing**:
```python
def diagnose_headers(url):
    """Diagnose header issues causing blocks."""
    tests = [
        {},  # Default (python-requests)
        {"User-Agent": "Mozilla/5.0 Chrome/120"},
        {"User-Agent": "Mozilla/5.0 Chrome/120", "Accept-Language": "en-US"},
        BROWSER_HEADERS  # Full headers
    ]
    
    for headers in tests:
        r = requests.get(url, headers=headers)
        if r.status_code == 200:
            return headers
    return None
```

### IP Blocking Indicators

- 403s cluster by geographic region
- Works from laptop, fails from cloud
- First request succeeds, follow-ups fail

**Fix**: Rotate proxies, use residential IPs

## 3. Parser Layer Failures

### Selector Breaking (Schema Drift)

The #1 silent killer. Scraper runs "successfully" but extracts nulls.

**Debug selector failures**:
```python
def debug_selector(html, selector):
    from bs4 import BeautifulSoup
    soup = BeautifulSoup(html, 'html.parser')
    elements = soup.select(selector)
    
    if not elements:
        # Try alternatives
        alternatives = [
            selector.replace('class-', '.'),
            selector.replace('_', '-'),
            f"[data-{selector}]",
            f"*:has-text({selector})"
        ]
        for alt in alternatives:
            if soup.select(alt):
                return alt
    
    return selector if elements else None
```

### Building Resilient Selectors

**Prefer semantic attributes**:
```python
# Bad - fragile
'.css-1a2b3c4d'
'div.row:nth-child(3)'

# Better - semantic
'[data-testid="product-price"]'
'[aria-label="Current price"]'
'[data-product-id]'
```

**Multi-selector fallback**:
```python
def extract_with_fallback(soup, selectors):
    """Try multiple selectors in order."""
    for selector in selectors:
        elements = soup.select(selector)
        if elements:
            return [e.text.strip() for e in elements]
    return []

selectors = [
    '[data-testid="price"]',      # Test attribute
    '.price-value',               # Common class
    '[class*="price"]',          # Partial match
    'span:has-text("$")'        # Content-based
]
```

### Self-Healing Selectors

For production systems, implement selector versioning:

```python
SELECTOR_VERSION = "2026-04-01"  # Update when site changes

SELECTORS = {
    "price": [
        {"selector": '[data-testid="price"]', "version": "2026-04-01"},
        {"selector": '.product-price', "version": "2025-12-15"},
        {"selector": '[class*="price"]', "version": "2025-06-01"}
    ]
}

def get_active_selector(field):
    """Get the latest working selector for a field."""
    for sel in SELECTORS[field]:
        if sel["version"] <= SELECTOR_VERSION:
            return sel["selector"]
```

## 4. Logic Layer Failures

### Infinite Scroll Handling

**Detect if page needs scrolling**:
```python
async def check_infinite_scroll(page, url):
    """Check if page uses infinite scroll."""
    await page.goto(url)
    
    # Check for scroll triggers
    initial_count = await page.locator('.item').count()
    await page.evaluate('window.scrollTo(0, document.body.scrollHeight)')
    await page.waitForTimeout(2000)
    final_count = await page.locator('.item').count()
    
    return final_count > initial_count
```

**Smart scroll loop**:
```python
async def scroll_and_extract(page, selector, max_scrolls=50):
    """Scroll until no new content loads."""
    previous_count = 0
    no_change_count = 0
    
    while no_change_count < 3:
        current_count = await page.locator(selector).count()
        
        if current_count == previous_count:
            no_change_count += 1
        else:
            no_change_count = 0
            previous_count = current_count
        
        await page.evaluate('window.scrollTo(0, document.body.scrollHeight)')
        await page.waitForTimeout(2000)
    
    return await page.locator(selector).all()
```

### Lazy Loading

```python
# Force lazy images to load
await page.evaluate('''
    Array.from(document.querySelectorAll('img')).forEach(img => {
        if (img.dataset.src) img.src = img.dataset.src;
        if (img.dataset.lazySrc) img.src = img.dataset.lazySrc;
    })
''')
```

### SPA Hydration

```python
# Wait for React/Vue to hydrate
await page.waitForSelector('.content', timeout=10000)
# Or wait for network idle
await page.waitForLoadState('networkidle')
```

## 5. Data Layer Failures

### Data Quality Checks

```python
def validate_data(data, expected_schema):
    """Validate extracted data quality."""
    issues = []
    
    for field, rules in expected_schema.items():
        value = data.get(field)
        
        # Check nulls
        if rules.get('required') and not value:
            issues.append(f"Required field '{field}' is null")
            continue
        
        # Check type
        if value and rules.get('type') == 'number':
            try:
                float(value)
            except:
                issues.append(f"Field '{field}' is not a number: {value}")
        
        # Check range
        if rules.get('min') and float(value) < rules['min']:
            issues.append(f"Field '{field}' below minimum: {value}")
        if rules.get('max') and float(value) > rules['max']:
            issues.append(f"Field '{field}' above maximum: {value}")
    
    return issues
```

### Null Detection

```python
def detect_null_spikes(items, null_threshold=0.5):
    """Detect when too many fields are null."""
    field_nulls = {}
    
    for item in items:
        for field, value in item.items():
            if not value or value.strip() == '':
                field_nulls[field] = field_nulls.get(field, 0) + 1
    
    problematic = {
        f: n/len(items) 
        for f, n in field_nulls.items() 
        if n/len(items) > null_threshold
    }
    
    return problematic
```

## Testing Fixes

### Test Selector Validity

```javascript
// In browser DevTools console
$$('.your-selector')  // CSS
$x('//your/xpath')   // XPath

// Returns elements or empty array
```

### Test Headers Fix

```python
def test_header_fix(url):
    """Test if headers fix the issue."""
    from curl_cffi import requests
    
    fixes = [
        ("default", {}),
        ("browser", {"impersonate": "chrome"}),
        ("firefox", {"impersonate": "firefox"})
    ]
    
    for name, opts in fixes:
        try:
            r = requests.get(url, **opts)
            if r.status_code == 200:
                print(f"Success with {name}")
                return True
        except Exception as e:
            print(f"{name}: {e}")
    
    return False
```

### Test with Playwright

```python
async def test_js_rendering(url):
    """Test if page needs JavaScript."""
    from playwright.sync_api import sync_playwright
    
    async with sync_playwright() as p:
        browser = p.chromium.launch()
        page = await browser.newPage()
        
        # HTTP fetch
        http_response = await page.goto(url)
        http_html = await page.content()
        
        # Wait for JS
        await page.wait_for_timeout(3000)
        js_html = await page.content()
        
        if len(js_html) > len(http_html) * 1.5:
            print("Page requires JavaScript rendering")
        
        await browser.close()
```

## Decision Tree Reference

### Quick Diagnosis Flow

```
Scraper fails?
    ├─ HTTP error (403/429/5xx)
    │   └─ Network layer fix
    │       ├─ 403 → Headers + proxies
    │       ├─ 429 → Delays + backoff
    │       └─ 5xx → Retry + circuit breaker
    │
    ├─ HTTP 200 but empty
    │   ├─ HTML empty → JS render needed
    │   └─ HTML has content
    │       └─ Parser layer fix
    │           └─ Broader selectors
    │
    └─ Some fields null
        └─ Selector broken (schema drift)
            ├─ Check live page
            └─ Update selectors
```

### Fix Escalation Path

| Level | Complexity | Action |
|-------|------------|--------|
| 0 | None | Check for RSS feed or JSON-LD bypass -- avoids bot detection entirely |
| 1 | Low | Add full Chrome headers (User-Agent, Sec-Fetch-*, Sec-Ch-Ua) |
| 2 | Low | TLS fingerprint -- `curl_cffi` `Session(impersonate="chrome124")` |
| 3 | Low | Add random delays with jitter |
| 4 | Medium | Persistent session (cookies) |
| 5 | High | `nodriver` (direct CDP, no WebDriver layer) or `undetected_chromedriver` without `--disable-blink-features=AutomationControlled` |
| 6 | High | Residential proxy -- mandatory for shared/university NAT |

Start at Level 0, escalate only if needed.

## Scripts Reference

| Script | Purpose |
|--------|---------|
| `doctor.py diagnose` | Run full diagnostic |
| `doctor.py fix-headers` | Test and apply header fixes |
| `doctor.py test-selector` | Verify selector works |
| `doctor.py fix-selector` | Suggest selector fixes |
| `doctor.py check-js` | Detect JS rendering needs |
| `doctor.py verify` | Validate data quality |

See [scripts/doctor.py](scripts/doctor.py) for implementation details.