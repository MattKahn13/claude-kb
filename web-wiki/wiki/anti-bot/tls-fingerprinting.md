# TLS Fingerprinting (JA3 / JA4)

The most important detection mechanism for "works in curl, fails in requests" problems. The server hashes your TLS Client Hello (cipher suites, extensions, elliptic curves) into a JA3 or JA4 fingerprint and checks it against known browser fingerprints.

`python-requests` has its own fingerprint that no real browser shares. CDNs and WAFs know this fingerprint.

## Tells

- `curl` works, `requests` returns 403.
- `requests` with full browser headers (including `User-Agent`, `Accept`, `Sec-Fetch-*`) still returns 403.
- Browser via webdriver works, but a freshly-spawned requests session does not.

## Bypass ladder

1. **`curl_cffi`** -- `pip install curl_cffi`. Uses `libcurl` underneath, can impersonate Chrome's TLS fingerprint:

   ```python
   from curl_cffi import requests
   r = requests.get(url, impersonate="chrome120")
   ```

   This kills 90% of "works in curl, fails in requests" problems. Cheap, fast, no browser overhead.
2. **`tls_client`** -- alternative library, similar idea.
3. **A real browser** -- `nodriver`, Playwright, or undetected-chromedriver. Always passes TLS check; expensive.

## What does NOT work

- Spoofing headers without spoofing the fingerprint. Headers are layer 7; fingerprint is the layer 4 handshake. They're checked separately.
- Setting `verify=False` or similar SSL config. The check happens client-side first.

## Why this matters more than people think

Most "anti-bot" failures are TLS fingerprint failures, not behavioral. Bot detection vendors lean heavily on fingerprint because it's cheap and accurate. Try `curl_cffi` before any browser.

## Reference

- Existing skill has good `curl_cffi` examples: see `skills/webscraping/REFERENCE.md`.

## Related

- [[cloudflare]], [[datadome]], [[perimeterx]] -- all use this signal.
- [[../escalation-ladders/static-fetch]] -- `curl_cffi` lives on this ladder.
