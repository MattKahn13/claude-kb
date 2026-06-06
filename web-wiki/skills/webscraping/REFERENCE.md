# Web Scraping Reference

## Dependencies

```bash
npm install cheerio playwright playwright-extra puppeteer-extra-plugin-stealth
npx playwright install chromium
```

## Playwright vs Puppeteer

**Playwright** is recommended for new projects:
- Auto-wait for elements (reduces flakiness)
- Multi-browser (Chromium, Firefox, WebKit)
- First-class TypeScript support
- Better network interception API

## Basic Playwright Patterns

### Launch and Navigate
```javascript
const { chromium } = require('playwright');

const browser = await chromium.launch({ headless: true });
const page = await browser.newPage();
await page.goto(url, { waitUntil: 'networkidle' });
```

### Wait Strategies
```javascript
// Wait for selector (recommended)
await page.waitForSelector('.content', { timeout: 10000 });

// Wait for network idle
await page.waitForLoadState('networkidle');

// Wait for function
await page.waitForFunction(() => document.querySelectorAll('.item').length > 10);
```

## API Interception (Best for SPAs)

Extract clean JSON directly from API responses:

```javascript
const apiData = [];

page.on('response', async response => {
  if (response.url().includes('/api/') && response.status() === 200) {
    try {
      const data = await response.json();
      apiData.push(...data);
    } catch (e) {}
  }
});

await page.goto(url);
await page.waitForLoadState('networkidle');
```

## Network Optimization

Block unnecessary resources for 40-60% faster loading:

```javascript
await page.route('**/*.{png,jpg,jpeg,gif,svg,css,woff,woff2}', 
  route => route.abort());
```

## Pagination Patterns

### Sequential Pages
```javascript
const results = [];
for (let page = 1; page <= maxPages; page++) {
  await page.goto(`${baseUrl}?page=${page}`);
  const items = await page.locator('.item').allTextContents();
  results.push(...items);
  await page.waitForTimeout(randomBetween(1000, 3000));
}
```

### Infinite Scroll
```javascript
let prevCount = 0;
for (let i = 0; i < maxScrolls; i++) {
  await page.evaluate(() => window.scrollTo(0, document.body.scrollHeight));
  await page.waitForTimeout(1500);
  
  const items = await page.locator('.item').count();
  if (items === prevCount) break;  // No new content
  prevCount = items;
}
```

### Click Next Button
```javascript
while (await page.locator('.next-button').isVisible()) {
  await page.locator('.next-button').click();
  await page.waitForLoadState('networkidle');
  // Extract items...
}
```

## Anti-Bot Evasion

### Stealth Plugin
```javascript
const { chromium } = require('playwright-extra');
const stealth = require('puppeteer-extra-plugin-stealth')();

chromium.plugins([stealth]);
const browser = await chromium.launch();
```

### Random Delays
```javascript
const delay = (ms) => new Promise(resolve => setTimeout(resolve, ms));
const randomBetween = (min, max) => Math.floor(Math.random() * (max - min + 1)) + min;

// Between actions
await delay(randomBetween(800, 2000));
```

### Realistic Viewport
```javascript
await page.setViewportSize({ width: 1920, height: 1080 });
await page.setExtraHTTPHeaders({ 'Accept-Language': 'en-US,en;q=0.9' });
```

## Error Handling with Retries

```javascript
async function scrapeWithRetry(url, retries = 3) {
  for (let i = 0; i < retries; i++) {
    try {
      await page.goto(url, { timeout: 30000 });
      await page.waitForSelector('.content', { timeout: 15000 });
      return await page.content();
    } catch (err) {
      if (i === retries - 1) throw err;
      await page.waitForTimeout(1000 * (i + 1));
    }
  }
}
```

## Parallel Browser Contexts

For scraping multiple accounts/cookies simultaneously:

```javascript
const context1 = await browser.newContext();
const context2 = await browser.newContext();

const page1 = await context1.newPage();
const page2 = await context2.newPage();
// Each context has separate cookies/storage

await context1.close();
await context2.close();
```

## Content Extraction

### Extract Multiple Elements
```javascript
const products = await page.evaluate(() => {
  return Array.from(document.querySelectorAll('.product')).map(el => ({
    title: el.querySelector('h2')?.textContent?.trim(),
    price: el.querySelector('.price')?.textContent?.trim(),
    link: el.querySelector('a')?.href
  }));
});
```

### Extract Tables
```javascript
const rows = await page.evaluate(() => {
  const headers = Array.from(document.querySelectorAll('th')).map(h => h.textContent.trim());
  return Array.from(document.querySelectorAll('tr')).slice(1).map(tr => {
    return Array.from(tr.querySelectorAll('td')).map(td => td.textContent.trim());
  });
});
```

## Common Selectors

| Target | Selector |
|--------|----------|
| All links | `a[href]` |
| Images | `img[src]` |
| Product cards | `.product`, `[class*="product"]`, `[data-product]` |
| Article titles | `h1, h2`, `article h1` |
| Prices | `[class*="price"]`, `[class*="cost"]`, `[data-price]` |
| Forms | `form`, `input`, `button[type="submit"]` |

## robots.txt Check

```javascript
const robotsParser = require('robots-parser');
const robots = robotsParser(url, await fetch(`${new URL(url).origin}/robots.txt`));

if (!robots.canFetch('*', url)) {
  console.warn('Blocked by robots.txt');
}
```

## Detection Checklist

Before deploying a scraper:
- [ ] Error handling for failed loads
- [ ] Rate limiting between requests
- [ ] Retry logic for transient failures
- [ ] Timeout configuration
- [ ] Stealth measures for anti-bot sites
- [ ] Proxy rotation for high-volume
- [ ] Monitoring for site changes

---

# Undetected ChromeDriver (Selenium) Patterns

For sites with strong anti-bot detection, use `undetected-chromedriver`:

## Python Setup

```bash
pip install selenium undetected-chromedriver beautifulsoup4 lxml
```

## HTTP Session with TLS Fingerprinting (Preferred over browser)

```python
try:
    from curl_cffi import requests as _cffi_requests
    def make_http_session():
        # Spoofs Chrome's JA4 TLS fingerprint -- bypasses Cloudflare edge checks
        return _cffi_requests.Session(impersonate="chrome124")
except ImportError:
    import requests as _stdlib_requests
    def make_http_session():
        s = _stdlib_requests.Session()
        s.headers.update({
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36",
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,*/*;q=0.8",
            "Accept-Language": "en-US,en;q=0.9",
            "Accept-Encoding": "gzip, deflate, br",
            "Sec-Ch-Ua": '"Chromium";v="124", "Google Chrome";v="124", "Not-A.Brand";v="99"',
            "Sec-Ch-Ua-Mobile": "?0",
            "Sec-Ch-Ua-Platform": '"Windows"',
            "Sec-Fetch-Dest": "document",
            "Sec-Fetch-Mode": "navigate",
            "Sec-Fetch-Site": "none",
            "Sec-Fetch-User": "?1",
            "Upgrade-Insecure-Requests": "1",
        })
        return s
```

## RSS Feed Consumption (Zero Bot Detection)

RSS feeds are served to all aggregators by design -- they completely bypass Cloudflare JS challenges and PerimeterX. Check for `site.com/feed`, `site.com/rss`, `site.com/shop/{name}/rss`.

```python
import xml.etree.ElementTree as ET
import re

_NS = {
    "media": "http://search.yahoo.com/mrss/",
    "g":     "http://base.google.com/ns/1.0",
}

def fetch_rss(url: str, session) -> list[dict]:
    resp = session.get(url, timeout=20,
                       headers={"Accept": "application/rss+xml, application/xml, */*"})
    if resp.status_code != 200:
        return []
    root = ET.fromstring(resp.content)
    items = []
    for item in root.findall(".//item"):
        link  = item.findtext("link") or ""
        title = item.findtext("title") or ""
        price_el = item.find("g:price", _NS)
        thumb_el = item.find("media:thumbnail", _NS)
        items.append({
            "url":       re.sub(r'\?.*$', '', link),
            "title":     title,
            "price":     price_el.text if price_el is not None else "",
            "thumbnail": thumb_el.get("url", "") if thumb_el is not None else "",
        })
    return items
```

## JSON-LD Extraction (Structured SEO Data -- No Browser Needed)

Many e-commerce and content sites embed full product/article schemas in `<script type="application/ld+json">` for SEO. Extract it with a plain HTTP GET -- no JavaScript execution required.

```python
import json, re

def extract_json_ld(html: str, schema_type: str = "Product") -> dict | None:
    for match in re.finditer(
        r'<script[^>]+type=["\']application/ld\+json["\'][^>]*>(.*?)</script>',
        html, re.DOTALL | re.IGNORECASE
    ):
        try:
            data = json.loads(match.group(1))
            if isinstance(data, dict):
                if data.get("@type") == schema_type:
                    return data
                # Handle @graph arrays (common on larger sites)
                for node in data.get("@graph", []):
                    if isinstance(node, dict) and node.get("@type") == schema_type:
                        return node
        except json.JSONDecodeError:
            continue
    return None

# Usage
session = make_http_session()
resp    = session.get("https://www.example.com/product/123", timeout=20)
product = extract_json_ld(resp.text, "Product")
# product["name"], product["offers"]["price"], product["image"], etc.
```

## UC Driver Init

**NOTE:** Do NOT include `--disable-blink-features=AutomationControlled` on Chrome 120+. It masks `navigator.webdriver` but introduces infobar state anomalies and prototype artifacts that PerimeterX detects *more* reliably. Omit it.

**On Windows:** Call `driver.minimize_window()` immediately after init. Chrome won't fully load pages until the window has focus -- minimizing keeps it active but in the background.

```python
import undetected_chromedriver as uc

def init_driver(chrome_major=None):
    options = uc.ChromeOptions()
    options.add_argument("--start-maximized")
    options.add_argument("--disable-notifications")
    options.add_argument("--disable-popup-blocking")
    options.add_argument("--lang=en-US")
    # --disable-blink-features=AutomationControlled intentionally omitted
    
    driver = uc.Chrome(options=options, version_main=chrome_major or 124)
    driver.set_page_load_timeout(30)
    try:
        driver.minimize_window()  # Windows: load in background without requiring focus
    except Exception:
        pass
    return driver
```

## Cookie Persistence

```python
import json
from pathlib import Path

COOKIE_FILE = "browser_cookies.json"

def save_cookies(driver, path=COOKIE_FILE):
    cookies = driver.get_cookies()
    Path(path).write_text(json.dumps(cookies, indent=2), encoding="utf-8")

def load_cookies(driver, path=COOKIE_FILE):
    if not Path(path).exists():
        return False
    cookies = json.loads(Path(path).read_text())
    
    # Group by domain
    domain_cookies = {}
    for c in cookies:
        domain = c.get("domain", "").lstrip(".")
        domain_cookies.setdefault(domain, []).append(c)
    
    loaded = 0
    for domain, clist in domain_cookies.items():
        driver.get(f"https://{domain}")
        time.sleep(1)
        for c in clist:
            c.pop("sameSite", None)
            try:
                driver.add_cookie(c)
                loaded += 1
            except:
                pass
    return loaded > 0
```

## Browser Warm-up

```python
def warm_up_browser(driver, url="https://google.com"):
    driver.get(url)
    time.sleep(2)
    input("Accept cookies/CAPTCHAs in browser, then press Enter...")

def setup_session(driver, headless, cookie_file=COOKIE_FILE):
    if Path(cookie_file).exists():
        if load_cookies(driver, cookie_file):
            print("Cookies loaded.")
        else:
            if not headless:
                interactive_login(driver)
    else:
        if not headless:
            interactive_login(driver)
    
    if not headless:
        warm_up_browser(driver)
```

## Early-Exit Pagination

When you only need N items, stop discovery the moment you have enough -- don't collect everything then slice. Break out of both the inner item loop and the outer page loop:

```python
def paginate_with_cap(driver, base_url: str, max_items: int) -> list[dict]:
    collected = {}
    page = 1
    while True:
        driver.get(f"{base_url}?page={page}")
        cards = driver.find_elements(By.CSS_SELECTOR, '[data-item-id]')
        for card in cards:
            item_id = card.get_attribute("data-item-id")
            if item_id and item_id not in collected:
                collected[item_id] = {"id": item_id, "url": card.get_attribute("href")}
                if len(collected) >= max_items:
                    break  # inner break
        if len(collected) >= max_items:
            break  # outer break -- don't load next page
        if not has_next_page(driver, page):
            break
        page += 1
    return list(collected.values())
```

## Google Search Pattern

```python
from urllib.parse import quote_plus, urlparse
from selenium.webdriver.common.by import By

MAX_RESULTS_PER_QUERY = 10

def google_search(driver, query):
    encoded = quote_plus(query)
    url = f"https://www.google.com/search?q={encoded}"
    
    driver.get(url)
    WebDriverWait(driver, 30).until(
        lambda d: d.execute_script("return document.readyState") == "complete"
    )
    time.sleep(1.5)
    
    # Check for CAPTCHA
    page = driver.page_source.lower()
    if "unusual traffic" in page or "captcha" in page:
        print("CAPTCHA detected - solve in browser")
        input("Press Enter after solving...")
    
    # Extract result URLs
    elements = driver.find_elements(By.CSS_SELECTOR, "div#search a[href]")
    urls = []
    for el in elements:
        href = el.get_attribute("href") or ""
        if not href.startswith("http"):
            continue
        domain = urlparse(href).netloc
        # Skip Google domains
        if any(s in domain for s in ["google.com", "google.", "gstatic"]):
            continue
        urls.append(href)
        if len(urls) >= MAX_RESULTS_PER_QUERY:
            break
    return urls
```

## Page Scraping Pattern

```python
from bs4 import BeautifulSoup

MAX_PAGE_CHARS = 60000
MAX_RETRIES = 3

def scrape_page(driver, url, cache=None):
    if cache is None:
        cache = {}
    if url in cache:
        return cache[url], "ok"
    
    for attempt in range(MAX_RETRIES):
        try:
            driver.get(url)
            WebDriverWait(driver, 30).until(
                lambda d: d.execute_script("return document.readyState") == "complete"
            )
            time.sleep(1.5)
            
            soup = BeautifulSoup(driver.page_source, "lxml")
            
            # Remove noise elements
            for tag in soup(["script", "style", "nav", "footer", "header",
                            "aside", "form", "noscript", "iframe", "svg"]):
                tag.decompose()
            
            # Find main content
            container = (soup.find("article") or soup.find("main")
                       or soup.find("div", {"role": "main"}) or soup.find("body"))
            if not container:
                return "", "empty"
            
            text = container.get_text(separator="\n", strip=True)
            text = re.sub(r"\n{3,}", "\n\n", text)[:MAX_PAGE_CHARS]
            
            if len(text) < 50:
                return "", "empty"
            
            cache[url] = text
            return text, "ok"
        except Exception:
            if attempt < MAX_RETRIES - 1:
                time.sleep(3)
    return "", "error"
```

## Session Memory Management

```python
RESTART_EVERY = 200  # Restart browser every N pages

def maybe_restart_browser(driver, pages_since_restart):
    if pages_since_restart > RESTART_EVERY:
        save_cookies(driver)
        driver.quit()
        driver = init_driver()
        load_cookies(driver)
        return 0  # Reset counter
    return pages_since_restart
```
