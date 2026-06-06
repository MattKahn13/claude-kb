# Schema -- Etsy Product Catalog (Combined)

The combined-shop JSON produced by `combine_json.py` and consumed by a downstream mockup generator. Wraps an array of [[product-listing]] objects with shop-level metadata.

## Shape

```json
{
  "shop_name": "string (exact Etsy shop URL slug -- case-sensitive)",
  "shop_url": "https://www.etsy.com/shop/<shop_name>",
  "scraped_at": "ISO 8601",
  "product_count": 33,
  "products": [
    { /* product-listing object -- see ../output-schemas/product-listing.md */ }
  ]
}
```

In practice the orchestrator (`main.py`) writes a *bare array* -- `[{product}, {product}, ...]` -- at `<shop_name>.json`, because the downstream mockup generator accepts either shape. The wrapped object is the canonical schema; the bare array is the on-disk artifact for backward compat.

## Field rules

- `shop_name` is the Etsy slug, not a display name. Case matters -- `AlianaByDesign`, not `alianabydesign`.
- `products` preserves discovery order (Etsy's default sort), not alphabetical. Don't re-sort.
- Each product retains its full `photos` array with all four URL variants (see [[product-listing]]).
- Sold-out / inactive listings are included with `available: false`, not dropped. The site builder may want to surface them as "previously offered".

## Consumers

- `skills/shop-onboarding-pipeline/scripts/mockup_uploader.py` -- uploads to [[../site-profiles/mockup-generator]]
- Lovable build briefs -- used as the seed product catalog for collection/PDP pages
- Brand-audit synthesis -- descriptions feed `client_ethos.md` voice extraction

## Storage convention

- Per-client working copy: `<agency-kb>/clients/<slug>/intake/scrape/<ShopName>.json`
- Never committed: `products/`, `product_photos/`, `cookies.pkl`, `*_checkpoint.json`

## Related

- [[product-listing]] -- per-product shape
- [[../site-profiles/etsy]] -- primary producer
- [[../site-profiles/mockup-generator]] -- primary consumer
