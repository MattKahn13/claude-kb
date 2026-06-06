# Schema -- Contact

For lead/outreach data. Output of email-finding scrapers, contact-form-autosubmit primitive, person-discovery research.

## Shape

```json
{
  "name": "Display Name | null",
  "email": "person@example.com | null",
  "phone": "+1-555-555-5555 | null",
  "role": "Founder / Owner / etc. | null",
  "company": "Company / Shop Name | null",
  "company_url": "https://example.com | null",
  "status": "found | form_submitted | no_email | no_website | error",
  "sources": [
    { "url": "https://...", "fetched_at": "2026-05-30T14:00:00Z", "evidence": "mailto: link in footer" }
  ],
  "scraped_at": "2026-05-30T14:00:00Z",
  "notes": "string | null"
}
```

## Field rules

- Every field is always present (set to `null` if absent -- never omitted). Predictable shape helps consumers.
- `status` is required and from the enum.
- `sources` is always an array, possibly empty. Each source has its own `fetched_at`.
- `email` should be lowercased.
- `phone` should be E.164 when known; raw otherwise.

## Status meanings

| Status | What it means |
|---|---|
| `found` | Email extracted with confidence |
| `form_submitted` | No email but contact form was filled and submitted |
| `no_email` | Site found but no email and no submittable form |
| `no_website` | Only marketplace results in search; no own-site found |
| `error` | Scrape failed (network, parse, anti-bot) -- see `notes` |

## Reference

- `reference/etsy_email_scraper.py` -- produces this schema.

## Related

- [[../primitives/contact-form-autosubmit]] -- emits status `form_submitted`.
