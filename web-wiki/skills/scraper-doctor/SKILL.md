---
name: scraper-doctor
description: Diagnose and fix webscraper failures including 403 errors, selector breaks, rate limiting, JavaScript rendering issues, and Chrome version mismatches. Use when scraper fails, returns empty data, or has extraction errors.
---

# Scraper Doctor

Diagnose and fix common webscraper issues systematically.

## Read first

- [[../../wiki/anti-bot/INDEX]] -- identify the specific stack you're up against before picking a fix.
- [[../../wiki/escalation-ladders/static-fetch]] / [[../../wiki/escalation-ladders/js-render]] -- the bypass ladders.

## Augmented patterns

- **First-run vs Nth-run distinction.** Many failures only appear after a session has been alive for a while: cookie rot, accumulated rate counters, IP reputation erosion. Diagnose differently based on whether the very first request fails (fingerprint, IP, headers) vs the 200th (session, rate, behavioral). See [[../../wiki/anti-bot/ip-reputation]].
- **Chrome-major mismatch.** `undetected-chromedriver` ties itself to a specific Chrome major version. When the local Chrome updates, uc breaks with cryptic "session not created" or "cannot connect to chrome" errors. Surface `--chrome-major` as a CLI flag in every uc scraper. Fix: check `chrome://version`, pass matching `version_main=N`.
- **WAF identification one-shot.** Before diving into the decision tree, identify which stack you're up against -- the bypass ladder is stack-specific. Tells:
  - `cf-ray` header / `__cf_bm` cookie → [[../../wiki/anti-bot/cloudflare]]
  - `_px*` cookies / `*.pxcdn.net` script → [[../../wiki/anti-bot/perimeterx]]
  - `datadome` cookie / `datado.me` script → [[../../wiki/anti-bot/datadome]]
  - `g-recaptcha-response` form field → [[../../wiki/anti-bot/recaptcha]]
  - `curl` works but `requests` 403s → [[../../wiki/anti-bot/tls-fingerprinting]]

## Quick Start

```bash
python scripts/doctor.py diagnose <url> [selector]
python scripts/doctor.py fix-headers <url>
python scripts/doctor.py test-selector <url> <selector>
```

## Diagnosis Decision Tree

| Symptom | Likely Cause | Fix |
|---------|-------------|-----|
| 403 on first request | Missing headers, blocked IP | Add browser headers |
| 403 after successes | Rate limit / cookie expired | Delays + session |
| "Access temporarily restricted" page | WAF hard block (Cloudflare + PerimeterX) | RSS/JSON-LD bypass or nodriver |
| 200 but empty HTML | JS render needed | Switch to Playwright |
| 200 HTML has content but selector empty | Selector drift | Rebuild selectors |
| 429 Too Many Requests | Rate limiting | Exponential backoff + proxies |
| Works in browser, fails in code | TLS fingerprint (JA4 mismatch) | curl_cffi impersonation |
| Some fields null, rest fine | Schema drift | Broader / fallback selectors |
| Shared/university network blocked | NAT IP reputation erosion | Residential proxy or off-campus run |
| `undetected-chromedriver` "session not created" | Chrome major version drift | Check `chrome://version`, pass `version_main=N` |
| First request OK, 100th request fails | Behavioral / cookie rot | Backoff with jitter; refresh cookies via captcha-handoff |

## Workflows

### 1. Diagnose Failure

Run the full diagnostic to identify what's wrong:

```bash
python scripts/doctor.py diagnose <url> <selector>
```

Checks: HTTP status, headers, JS rendering needs, selector match, data quality.

### 2. Fix 403 Errors

**First ask: does the site have a structured data bypass?**

Before escalating to browser automation, check if the target exposes data via:
- **RSS feeds** -- e.g. `site.com/shop/{name}/rss`. Served to all aggregators by design; bypasses Cloudflare JS challenges and PerimeterX entirely.
- **JSON-LD** -- `<script type="application/ld+json">` embedded in HTML for SEO. A plain HTTP GET + regex parse extracts full product/article schemas with zero JS execution.

If a bypass exists, use it. Browser automation is maintenance-heavy and fragile by comparison.

**If bypass is not available, escalate through these levels:**

1. **Headers** -- add full Chrome-like headers (User-Agent, Sec-Fetch-*, Sec-Ch-Ua, Accept-Language)
2. **TLS fingerprint** -- `curl_cffi` with `impersonate="chrome124"` fixes JA4 mismatch
3. **Delays** -- random delays between requests; pure `time.sleep()` is insufficient alone
4. **Session** -- handle cookies with persistent session
5. **Headless browser** -- use `nodriver` (direct CDP, no WebDriver layer) or `undetected_chromedriver`
6. **Residential proxy** -- mandatory when operating from shared/university NAT

```bash
python scripts/doctor.py fix-headers <url>
```

**Critical: do NOT use `--disable-blink-features=AutomationControlled` on Chrome 120+**
This flag was useful in Chrome <120 but now triggers secondary infobar artifacts and prototype chain anomalies that PerimeterX detects *more* reliably than the `navigator.webdriver` flag it hides. Remove it.

### 3. Fix Broken Selectors

When selectors return empty:

1. Inspect live page DOM in browser DevTools
2. Prefer semantic attributes (`data-*`, `aria-*`, `[data-testid]`)
3. Build a fallback chain: specific → partial match → content-based
4. Test updated selector before deploying

```bash
python scripts/doctor.py test-selector <url> <selector>
python scripts/doctor.py fix-selector <url> <field>
```

### 4. Fix JavaScript Rendering

Detect and handle dynamic content:

```bash
python scripts/doctor.py check-js <url>
```

Signs JS is needed: empty `<body>` in raw HTML, React/Vue app shell, items load on scroll.

### 5. Verify Data Quality

Check extracted data completeness:

```bash
python scripts/doctor.py verify <url> <selector> [expected_count]
```

## Common Fixes Reference

| Issue | Quick Fix |
|-------|-----------|
| 403 Forbidden | Browser headers, rotate UA |
| Missing data | Playwright browser |
| Selector breaks | Broader selectors, fallback chain |
| Rate limited | Random delays, backoff, proxies |
| TLS block | `curl_cffi` impersonation |

See [REFERENCE.md](REFERENCE.md) for detailed patterns, code snippets, and fix escalation path.
