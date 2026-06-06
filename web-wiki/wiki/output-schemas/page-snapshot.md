# Schema -- Page Snapshot

Lightweight record of a fetched page. Used when you need raw page content for downstream processing, or as a citation receipt.

## Shape

```json
{
  "url": "https://...",
  "final_url": "https://... (after redirects)",
  "fetched_at": "ISO 8601",
  "status": 200,
  "title": "string | null",
  "clean_text": "string (HTML stripped, whitespace collapsed)",
  "links": [{ "href": "url", "text": "anchor text", "rel": "string | null" }],
  "metadata": {
    "description": "from <meta name='description'> | null",
    "og": { "title": "...", "image": "...", "type": "..." },
    "json_ld": [/* parsed JSON-LD blocks */],
    "canonical": "from <link rel='canonical'> | null"
  },
  "fetch_method": "requests | curl_cffi | playwright | undetected-chromedriver | nodriver"
}
```

## Field rules

- `final_url` may differ from `url` (redirects). Preserve both.
- `clean_text` is structural -- preserve paragraph breaks (`\n\n`), drop other whitespace runs.
- `links` is all `<a>` tags, including in-page anchors. Filter downstream.
- `fetch_method` records which rung of the [[../escalation-ladders/static-fetch]] or [[../escalation-ladders/js-render]] ladder succeeded. Useful for diagnosing later failures.

## When to use this schema vs. domain schemas

Use `page-snapshot` when:
- You need a citation receipt for later (e.g., "this fact came from this page on this date").
- You're storing pages for downstream LLM extraction and the structured schema isn't fixed yet.

Use a domain schema ([[contact]], [[product-listing]], [[company-profile]]) when:
- The data shape is known at scrape time.
- Downstream consumers reason in terms of the domain, not raw pages.

## Related

- [[../../skills/webscraping/SKILL]] -- common producer.
