# Google Search

`google.com/search?q=...` is the primary entry point for discovery scraping (find a person's website, find a startup's homepage, find press coverage).

Anti-bot: aggressive on programmatic access. Static `requests` returns a captcha page within ~20 queries. `undetected-chromedriver` with realistic delays survives much longer.

## Working approach

- `undetected-chromedriver`, non-headless, with persistent cookies via [[../primitives/cookie-persistence]].
- 4–10s jittered delay between searches. See [[../anti-patterns/polling-without-jitter]].
- One captcha handoff per session, then steady state. See [[../primitives/captcha-handoff]].

## Result extraction

Google's result HTML changes regularly. Don't depend on visual classes -- use the structural pattern:

- Results are `<div>` ancestors of an `<a href>` whose target is not a Google subdomain.
- Title is the `<h3>` inside that anchor.
- Snippet is the next-sibling block-level element.

Programmatic extraction example: filter to anchors with `href` not starting with `https://www.google.`, then walk up to find the result container.

## Filtering anti-patterns

When using Google to find a seller's own site, exclude marketplaces:

```
<query> -site:etsy.com -site:amazon.com -site:ebay.com -site:pinterest.com -site:facebook.com
```

The exclusions are part of the query, not a post-filter. Google's relevance is much better when the marketplace results are removed up front.

## Known traps

- **"Did you mean..." page.** If Google rewrites the query, parse the rewritten version, not the typed one.
- **Instant-answer block above results.** Skip the answer block; it's not in the result list and doesn't link to a real source.
- **Captcha after rapid queries.** Backoff; don't retry-in-loop. See [[../anti-patterns/infinite-retry]].

## Reference

- `reference/etsy_email_scraper.py` -- `google_search_for_website()` function.
- `reference/startup_researcher.py` -- search loop with gap-finding.

Last verified: 2026-05-30.
