# PerimeterX (HUMAN Security)

Behavioral + device fingerprinting. More aggressive than [[cloudflare]] -- checks mouse movement patterns, canvas fingerprint, WebGL renderer, font enumeration, and timing of interactions.

## Tells

- HTML body contains `_px*` cookies or `<script src="*.pxcdn.net">`.
- Page is "Access temporarily restricted" with no other content.
- Sometimes layered on top of Cloudflare (see [[cloudflare]]) -- both must be bypassed.

## Bypass ladder

1. **RSS / JSON-LD bypass.** PerimeterX-protected sites often expose data via RSS, JSON-LD `<script type="application/ld+json">`, or an unauthenticated mobile API. Check these first. Costs zero detection budget.
2. **`undetected-chromedriver`, non-headless, with realistic mouse jitter.** Headless is detected immediately.
3. **Residential proxy + undetected-chromedriver.** Datacenter IP + PerimeterX = guaranteed block, regardless of fingerprint quality.
4. **Pay for a bypass-as-a-service.** Not a recommendation; just acknowledging the option exists for high-value targets.

## What does NOT work

- `requests` of any kind. Behavioral signals are off-limits to non-browser fetchers.
- Headless Playwright/Chromium. See [[../anti-patterns/headless-default]].
- "Realistic" `time.sleep()` between requests. The sleep pattern itself is fingerprintable -- uniform sleeps are a tell.

## Related

- [[../anti-patterns/headless-default]] -- instant detection on PerimeterX.
- [[../anti-patterns/polling-without-jitter]] -- uniform timing is a fingerprint.
- [[ip-reputation]] -- almost always the second-most-important factor here.
