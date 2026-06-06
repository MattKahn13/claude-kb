# Output Schemas -- Index

Canonical JSON shapes for common artifacts. Every scraper outputs into one of these (or adds a new entry if it's truly novel).

Schemas all share:
- `sources`: array of provenance pointers (URL, page snapshot, scrape timestamp).
- `scraped_at`: ISO-8601 timestamp.
- Per-field nullability -- never omit fields, set absent to `null`.

## Entries

- [[contact]] -- name, email, phone, role, sources
- [[product-listing]] -- title, description, price, photos (multi-resolution), materials, measurements
- [[company-profile]] -- name, founders, URL, location, stage, summary
- [[page-snapshot]] -- URL, fetched_at, title, clean_text, links, metadata
- [[etsy-product-catalog]] -- combined-shop wrapper around an array of product-listing entries

## Why canonical schemas matter

Downstream consumers (Claude doing extraction, deduplication, retrieval) reason better when the shape is predictable. Ad-hoc per-scraper schemas multiply the surface area Claude has to learn. Pick from this index; only add a new schema when the data genuinely doesn't fit.
