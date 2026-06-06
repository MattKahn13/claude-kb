# Escalation Ladder -- Static Fetch

For pages where the data is in the initial HTML (no JS rendering required). Top-to-bottom; stop at the first rung that returns the data.

## Rungs

### 1. RSS / JSON-LD / sitemap
- Cheapest. Zero anti-bot exposure -- these endpoints are designed for aggregators.
- Check `<link rel="alternate" type="application/rss+xml">` in HTML.
- Check `<script type="application/ld+json">` for structured data.
- Check `/sitemap.xml`, `/robots.txt`.

### 2. Internal JSON API
- Open browser dev tools, watch the network tab. Most modern sites use an internal API that returns JSON, then renders client-side.
- The API is almost always less aggressively protected than the HTML.
- Extract endpoint, query params, headers -- call directly.

### 3. `requests` with browser-shaped headers
- `User-Agent`, `Accept`, `Accept-Language`, `Sec-Fetch-*`.
- Works for sites without TLS fingerprint checking.

### 4. `curl_cffi` impersonating Chrome
- `pip install curl_cffi`
- `requests.get(url, impersonate="chrome120")`.
- Bypasses [[../anti-bot/tls-fingerprinting]]. Resolves 90% of "works in browser, fails in requests."

### 5. Browser (escalate to [[js-render]])
- If all of the above fail, the issue isn't static -- either the data isn't in the HTML or the site requires JS execution / behavioral signals.

## Decision triggers

| Symptom | Rung |
|---|---|
| Just needs data, site has RSS | 1 |
| Network tab shows JSON API call | 2 |
| 200 but selector empty / data not in HTML | Escalate to [[js-render]] |
| 403 immediately | Skip to 4 (TLS fingerprint) |
| 403 after success | [[../anti-bot/ip-reputation]] or [[../anti-bot/cloudflare]] |

## Anti-patterns to skip past

- **Spoofing only the User-Agent.** Doesn't address TLS fingerprint. See [[../anti-bot/tls-fingerprinting]].
- **Rotating proxies on rung 3.** If TLS is the issue, no proxy will help.
