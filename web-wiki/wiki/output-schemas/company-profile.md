# Schema -- Company Profile

For research output: startups, agencies, businesses. Used by [[../primitives/gap-finding-loop]] and deep-research workflows.

## Shape

```json
{
  "name": "Display Name",
  "name_normalized": "lowercased, stripped of punctuation, canonical",
  "url": "https://... | null",
  "founders": [
    { "name": "string", "role": "string | null", "linkedin": "url | null", "sources": [...] }
  ],
  "location": { "city": "string | null", "region": "string | null", "country": "ISO 3166-1 alpha-2 | null" },
  "stage": "pre-seed | seed | series-a | series-b | growth | public | unknown",
  "affiliation": "string | null (e.g., university, accelerator)",
  "summary": "1-3 sentence description, sourced",
  "founded_year": "integer | null",
  "sources": [{ "url": "...", "fetched_at": "...", "evidence": "what this URL contributed" }],
  "scraped_at": "ISO 8601",
  "completeness": "fraction 0.0-1.0 of fields populated"
}
```

## Field rules

- `name_normalized` is the dedup key. Lowercased, stripped of punctuation, "Inc"/"LLC"/"Co" suffixes removed, whitespace collapsed.
- Every field has a per-source provenance pointer (the `sources[].evidence` describes what that source contributed).
- `stage` is from the enum or `unknown`. Don't invent stages.
- `completeness` is computed, not stored input -- set by the gap-finder for prioritization.

## Why `name_normalized` matters

The gap-finding loop dedups by this key. "Acme Inc.", "Acme, Inc", and "Acme Incorporated" must merge. Without normalization, the loop accumulates duplicates and never converges.

## Reference

- `reference/startup_researcher.py` -- full impl, including normalization rules.

## Related

- [[../primitives/gap-finding-loop]] -- primary consumer/producer.
- [[../../skills/deep-research/SKILL]] -- uses this schema.
