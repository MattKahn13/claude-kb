---
name: clients-index
description: One directory per recurring entity. Rename this folder to match your domain (targets, accounts, products).
---

# Clients

This directory holds one subdirectory per recurring entity. Rename the folder itself to match your domain: `targets/` for a PE firm, `accounts/` for customer success, `products/` for a product team, `engagements/` for a services business.

Each entity directory uses a consistent file layout so that lookups are predictable:

- `overview.md` -- frontmatter (including `status: active` or `status: archived`) plus a one-paragraph summary.
- `notes.md` -- running log, append-only in practice.
- `decisions.md` -- discrete decisions with brief rationales.
- Any entity-specific docs.

Full guidance on structure, archival, and the anti-patterns to avoid is in `[[company-wiki/05-client-or-domain-entries]]`.

(Empty -- add entries as you go. Consistency across entities is load-bearing.)
