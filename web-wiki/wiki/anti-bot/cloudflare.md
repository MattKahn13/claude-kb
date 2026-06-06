# Cloudflare

The most common WAF on the public web. Layers: TLS fingerprint check (JA3/JA4), JS challenge ("Checking your browser..."), IP reputation, behavioral.

## Tells

- HTTP 403 with body containing `Cloudflare` or `cf-ray` header on response.
- "Just a moment..." or "Checking your browser..." HTML.
- `__cf_bm` cookie set by server.
- HTTP 503 with `cf-mitigated: challenge` header.

## Bypass ladder

1. **`curl_cffi` impersonating Chrome.** `pip install curl_cffi`. Mimics Chrome's TLS fingerprint, which kills most basic CF blocks instantly. Cheapest viable bypass.
2. **`nodriver` (CDP-based).** No webdriver flag, lightweight, handles JS challenge.
3. **`undetected-chromedriver`.** Full Chrome, looks human, handles JS challenge + many behavioral checks. Slower.
4. **Residential proxy + above.** When IP reputation is the dominant signal (shared NAT, university IP), even a perfect fingerprint won't get through.

## What does NOT work

- `requests` with a custom `User-Agent`. CF checks TLS fingerprint, not just UA. See [[tls-fingerprinting]].
- `playwright` in default mode. Playwright's CDP signature is fingerprinted; use `playwright-stealth` or jump to `nodriver`.
- Solving the JS challenge in-process via `js2py`. The challenge changes; you'll spend forever chasing it.

## Specific tactic -- `__cf_bm` reuse

Once you have a valid `__cf_bm` cookie, reuse it across requests within its TTL (typically 30 min). Don't fetch a new one for every request -- that itself is a tell.

## Reference

- See real-world use: any of the `reference/etsy_*.py` files hit Cloudflare and survive via `undetected-chromedriver`.

## Related

- [[tls-fingerprinting]] -- the underlying detection mechanism for the cheap-bypass tier.
- [[ip-reputation]] -- when fingerprint is fine but IP is poison.
- [[../escalation-ladders/static-fetch]] -- overall fetching ladder.
