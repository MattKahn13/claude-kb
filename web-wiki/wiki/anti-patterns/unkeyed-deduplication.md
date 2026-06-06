# Anti-Pattern -- Unkeyed Deduplication

**The trap:** "Just hash the JSON; if hashes match, it's a duplicate." Fails on near-duplicates with whitespace drift, casing, ordering.

## Why it's tempting

- One-line implementation.
- "It works on the test data."

## Why it fails

- **Whitespace drift.** Different scrape runs produce strings with `\n` vs ` ` vs `\r\n`. Hashes diverge; the same record is stored multiple times.
- **Field reordering.** Scrape A returns `{name, url}`, scrape B returns `{url, name}`. Different hash, same record.
- **Casing.** "Acme Inc." vs "Acme inc." vs "ACME INC." -- three records of one company.
- **Trivial format variation.** Trailing periods, "Co" vs "Company" -- all break hash-based dedup.

## What to do instead

- **Normalize first, then key.** For company records: lowercase, strip punctuation, strip suffixes (`Inc.`, `LLC`, `Co`), collapse whitespace. Then key on the normalized string.
- **Per-domain normalization.** Contact records key on lowercased email. Product listings key on platform-native `listing_id`. People key on lowercased name + lowercased company.
- **Store the canonical form once, keep the original variants.** When dedup merges, preserve `name_variants: ["Acme Inc.", "ACME INC."]` if those distinctions might matter later.

## Reference impl

`reference/startup_researcher.py` -- normalization rules for company names, including suffix stripping and edge cases (e.g., "The" prefix, punctuation in legal entity names).

## Related

- [[../output-schemas/company-profile]] -- `name_normalized` is the dedup key.
- [[../primitives/gap-finding-loop]] -- fails to converge with unkeyed dedup.
