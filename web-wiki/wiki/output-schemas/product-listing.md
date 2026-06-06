# Schema -- Product Listing

For e-commerce product/listing scrapes (Etsy, Amazon, Shopify stores).

## Shape

```json
{
  "listing_id": "string (platform-native, never invented)",
  "platform": "etsy | shopify | amazon | other",
  "url": "https://...",
  "title": "string",
  "description": "string (cleaned, no HTML)",
  "price": { "amount": 12.34, "currency": "USD" },
  "materials": ["string", "..."],
  "measurements": { "free_form": "string | null", "structured": { "length_mm": null, "width_mm": null, "height_mm": null } },
  "photos": [
    {
      "filename": "1234_photo_01.jpg",
      "url": "il_794xN URL (default)",
      "url_thumbnail": "340x270 variant",
      "url_794xN": "default product page variant",
      "url_1588xN": "2x retina variant",
      "url_fullxfull": "full resolution variant",
      "alt_text": "string | null"
    }
  ],
  "sources": [{ "url": "...", "fetched_at": "..." }],
  "scraped_at": "ISO 8601",
  "available": true
}
```

## Field rules

- `listing_id` is the platform's own ID, extracted from canonical URL. Never invented; never parsed from page text.
- `photos` array: each photo's `url` is the default, `url_*` variants are derived from URL template (when platform supports).
- `price.currency` is ISO 4217.
- `measurements.free_form` preserves what the seller wrote; `structured` is best-effort parse.
- `available` reflects platform's flag, not a guess. Sold-out items still have valid data.

## Multi-resolution photos

For platforms that template URLs by size, capture all variants up front. Cheaper than re-scraping when you decide you want retina.

Etsy mapping is documented in [[../site-profiles/etsy]].

## Reference

- `reference/etsy_shop_scraper.py` -- produces this schema with all four photo variants.

## Related

- [[../site-profiles/etsy]] -- primary producer.
