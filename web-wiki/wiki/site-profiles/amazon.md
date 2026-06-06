# Amazon

Amazon product pages (`amazon.com/dp/<ASIN>`) -- listings, prices, images, bullets. Used to migrate a third-party seller's full Amazon catalog into Shopify without depending on the seller's Seller Central CSV export.

Anti-bot: TLS fingerprinting + IP-reputation + occasional CAPTCHA at high request volume from one IP. Bypassed by `curl_cffi` Chrome impersonation; rung 4 of [[../escalation-ladders/static-fetch]].

## Working approach -- single-listing scrape

**Verified 2026-06-01 across 7 sample ASINs from one engraving-vertical storefront (B01E4SWN9Y, B08KTWMSM8, B08L482396, B01E35I0CC, B0BRBPYJ7Y, B0F9LSGJWM, B08YD5Z8YJ) -- 7/7 HTTP 200, no CAPTCHA, no IP block.**

```python
from curl_cffi import requests
r = requests.get(f"https://www.amazon.com/dp/{asin}",
                 impersonate="chrome120",
                 headers={"Accept-Language": "en-US,en;q=0.9", ...},
                 timeout=30)
```

That is the entire bypass. Plain `requests` (no impersonation) hits TLS fingerprinting and fails; UC is overkill for single-page reads. Stay at rung 4.

## What's reliably extractable

| Field | Source | Selector |
|---|---|---|
| Title | `<span id="productTitle">` | regex on id |
| Brand byline | `<a id="bylineInfo">` | regex on id |
| Price (USD) | `<span class="a-offscreen">$X.XX</span>` | regex on class |
| Availability | `<div id="availability">` | regex |
| Image URLs (hi-res) | inline JS -- `"hiRes":"https://m.media-amazon.com/images/I/...._SL1500_.jpg"` | regex on `"hiRes":` keys |
| Feature bullets | `.a-list-item` spans inside `#feature-bullets` | scope the regex to the parent div -- plain `.a-list-item` grabs breadcrumbs too |
| Variants | `dimensionValuesDisplayData` inline JS blob | enumerate per-variant ASINs separately |

The hi-res image URLs are the **only** form worth capturing -- Amazon's URL templating produces `_SL75_`, `_SL500_`, `_SL1500_` size variants from the same base. Keep `_SL1500_`; the others are derivable.

## Politeness ladder

Single ASIN: no delay needed.
Sequential batch (10+ ASINs): randomize 3–6s between requests via [[../primitives/polite-jitter]].
Full catalog (~1,300 ASINs): expect occasional `503` mid-run after ~200+ requests. Mitigations:
- Checkpoint via [[../primitives/resume-checkpoint]].
- On `503` → backoff 60–120s and retry; if second retry fails, switch that ASIN to a UC pass.
- Per-IP rate ceiling unconfirmed; budget for ~5s/req × 1,300 = ~110 min runtime, plus 10–20% retries.

## Critical traps

- **Don't use plain `requests` library** -- TLS fingerprint trips immediately, 503 on first call. `curl_cffi` is mandatory.
- **Don't grab `.a-list-item` indiscriminately** -- Amazon uses it for breadcrumbs, navigation, footer links, AND product bullets. Scope to the feature-bullets parent div, or filter by length + content heuristics.
- **Don't trust the first hi-res image as the hero.** Amazon's gallery order in the JS blob matches the page display order; the first URL IS the main product image, but some sellers' first image is a banner/marketing graphic. Spot-check the first 3 for the actual catalog mapping.
- **Variant ASINs need separate fetches.** The parent ASIN's HTML lists variant labels and ASINs in `dimensionValuesDisplayData`, but pricing and per-variant images live at each child ASIN's own page.
- **Title contains HTML entities** (`&amp;`, `&#39;`). Run through `html.unescape()` before storing.
- **The `Brand` byline is "Visit the X Store"** -- strip that prefix before treating it as a brand name.

## Output schema

Produces [[../output-schemas/product-listing]]. Same shape as Etsy listings; `platform: "amazon"`, `listing_id: <ASIN>`.

## Paginated surfaces: `/product-reviews/<ASIN>/` (the multi-sort discovery)

**Lesson FORMATTING-011 (review-audit project, 2026-06-02).** Amazon's product-reviews surface accepts a `pageNumber` query param but, under a lightly-authenticated browser session (no SP-API), **silently returns the same first 10 reviews on every page**. Walking `pageNumber=1..N` produces a duplicate-only collection -- in the audit, 50 records for ASIN `B01KBKHYHA` (Amazon Basics, 36k displayed reviews) deduped to exactly 10 unique texts, each repeated 5 times.

The repair pattern is **multi-sort, multi-filter sweep**, modeling the user-facing UI rather than the pagination param. Each combo surfaces a different slice of the review base; combine ~12 slices and dedupe by review text -> 50-110 unique reviews per ASIN without touching SP-API.

The 12 combos used in a working `scrape_reviews.py`:
```
sortBy=recent&pageNumber=1
sortBy=helpful&pageNumber=1
filterByStar=five_star&sortBy=recent&pageNumber=1
filterByStar=four_star&sortBy=recent&pageNumber=1
filterByStar=three_star&sortBy=recent&pageNumber=1
filterByStar=two_star&sortBy=recent&pageNumber=1
filterByStar=one_star&sortBy=recent&pageNumber=1
filterByStar=all_critical&sortBy=helpful&pageNumber=1
filterByStar=positive&sortBy=helpful&pageNumber=1
filterByStar=all_stars&sortBy=recent&pageNumber=2
sortBy=recent&pageNumber=2
sortBy=helpful&pageNumber=2
```

Dedupe by normalized `text` field. 1.2-2.8s jitter between combos. Early-stop when target reached. Tag each review with `sweep_combo` for audit.

**Observed ceiling**: ~50-60 unique reviews per SKU even with all 12 combos, because the surface saturates. The 100/SKU target was only attainable for SKUs with >100 displayed reviews where multi-page combos kept producing fresh records. SKUs with genuinely few reviews (e.g. 0 displayed) correctly return 0 unique.

**Generalization**: whenever a paginated surface returns identical first-page content on every increment, diagnose by inspecting the raw response. If the param is silently dropped (URL contains it, response body identical), switch from pagination-walk to UI-surface-mirroring (sort + filter combos the live page exposes).

## Reference scripts

- Test harness: `clients/<slug>/intake/amazon-scrape-test/amazon_test_scrape.py` (in a sibling agency KB)
- Full catalog scraper: TODO -- productionize as `skills/shop-onboarding-pipeline/scripts/amazon_shop_scraper.py` (modeled on `etsy_shop_scraper.py` with the bypass swapped to `curl_cffi`)

## Last verified

2026-06-01 -- 7/7 sample ASINs from one engraving-vertical storefront, all HTTP 200 first try, no CAPTCHA, no rate limit.

2026-06-02 -- multi-sort review sweep verified on a 6-ASIN review-audit cohort: 12 combos each, 225 unique reviews (vs ~60 with the broken pageNumber loop). No CAPTCHA, no rate limit, ~14 minutes wall-clock for the full sweep.

## Related

- [[../escalation-ladders/static-fetch]] -- rung 4 is the right entry point
- [[../anti-bot/tls-fingerprinting]] -- why `requests` fails where `curl_cffi` succeeds
- [[../primitives/resume-checkpoint]] -- for full-catalog runs
- [[../output-schemas/product-listing]] -- output shape
- [[etsy]] -- sibling marketplace; same listing patterns, different anti-bot stack
