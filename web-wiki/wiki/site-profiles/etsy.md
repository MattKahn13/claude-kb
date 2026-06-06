# Etsy

Marketplace of independent sellers. Three relevant surfaces: shop pages, listing pages, contact pages. Anti-bot stack uses Cloudflare + bot-detection scripts; static `requests` is rate-limited within a few hundred requests.

## Working approach (verified 2026-Q2)

- `undetected-chromedriver` with `--start-maximized`, real Chrome major matched to local install.
- One Chrome session for both shop scrape + per-listing detail scrape. Cookies persist via [[../primitives/cookie-persistence]].
- 4–8s random delay between listing fetches.
- Manual handoff for the initial captcha/cookie consent on first run. See [[../primitives/captcha-handoff]].

## Listing data -- multi-resolution photo URLs

Photo URLs come in 5 resolutions, all derivable from the `il_794xN` URL by string replacement:

| Variant | Use for |
|---|---|
| `il_thumbnail.{id}_{...}.jpg` (340×270) | grid thumbnails |
| `il_794xN.{id}_{...}.jpg` | default product page |
| `il_1588xN.{id}_{...}.jpg` | 2× retina |
| `il_fullxfull.{id}_{...}.jpg` | full-resolution download |

Grab all four up front; you'll regret not having retina later. Output schema: [[../output-schemas/product-listing]].

## Shop email-finding pattern

Etsy shop pages don't show seller email. The reliable path:

1. Google search: `<shop name> -site:etsy.com -site:amazon.com -site:ebay.com`
2. Click first non-marketplace result (the seller's own website).
3. Look for `mailto:` in HTML and footer.
4. If no email found, try `/contact` and `/contact-us`.
5. If still no email, fill and submit the contact form. See [[../primitives/contact-form-autosubmit]].

Statuses: `found`, `form_submitted`, `no_email`, `no_website`, `error`. Output schema: [[../output-schemas/contact]].

## Known traps

- **Listing page IDs in URL drift.** Don't parse them from page text; extract from the canonical URL only.
- **"Sold out" listings still load.** Don't filter them client-side -- Etsy keeps the data, and you may want it for historical analysis.
- **Photo CDN sometimes serves stale variants.** If `il_fullxfull` 404s, fall back to `il_1588xN`.
- **Cloudflare challenge after ~300 requests/hour.** Slow down or rotate session.

## Reference

- `reference/etsy_shop_scraper.py` -- full listing + photo extraction.
- `reference/etsy_email_scraper.py` -- Google → website → contact form.

Last verified: 2026-05-30.
