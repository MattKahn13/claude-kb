# DataDome

TLS fingerprint + behavioral. Common on e-commerce (sneakers, ticketing, airlines). Less behavioral than [[perimeterx]] but more aggressive on TLS.

## Tells

- `datadome` cookie set on response.
- Response body contains `dd-detector` or references to `*.datado.me`.
- 403 with a JSON body `{"url": "...", "captchaUrl": "..."}` -- a JSON-API-style block, unusual for WAFs.

## Bypass ladder

1. **Find the unauthenticated API.** Almost every DataDome-protected e-commerce site has an internal JSON API that's less aggressively protected than the HTML pages. Inspect the network tab.
2. **`curl_cffi` with Chrome impersonation.** Surprisingly effective on DataDome's TLS layer.
3. **`undetected-chromedriver` with residential proxy.** Datacenter IPs are usually blocked at the IP layer regardless of fingerprint.

## What does NOT work

- `requests` -- TLS fingerprint check is the primary signal.
- Headless anything.
- Browser automation from a datacenter IP -- even with perfect fingerprint, IP reputation often dominates.

## Related

- [[tls-fingerprinting]] -- primary detection.
- [[ip-reputation]] -- secondary.
