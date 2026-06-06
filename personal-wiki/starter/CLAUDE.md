---
name: starter-claude
description: Schema and conventions for your forked personal KB.
---

# CLAUDE.md -- Your Personal KB

This file describes the conventions of your KB. When Claude reads it at SessionStart, it learns the layout and the rules.

Fill in the `<placeholders>` below with your own values.

## Identity

- Operator: `<your name or handle>`
- Primary timezone: `<e.g., America/New_York>`
- Default working language: `<e.g., English>`

## Layout

```
<your-kb>/
  manifest/INDEX.md         # routing floor, always loaded
  anti-patterns/            # behavioral floor, always loaded
  style/                    # writing voice per audience
  workflows/                # ask-vs-act, brief-vs-comprehensive
  vocabulary/               # term and entity disambiguation
  context/                  # your projects, employers, ventures
  people/                   # recurring third parties
  methodology/              # how the KB itself works
  ops/                      # mutable state
  triggers/registry.yaml    # keyword/regex registry
```

Each subdirectory has its own `INDEX.md` listing entries with one-line descriptions.

## Frontmatter

Every `.md` entry begins with:

```markdown
---
name: <kebab-case-slug-matching-filename>
description: <one-line, <=120 chars>
---
```

## Cross-links

Use `[[link]]` syntax for KB-internal references. Example: `[[anti-patterns/verbose-confirmations]]`.

## Tier loading

- **Tier 1 (always on):** `manifest/INDEX.md` plus all of `anti-patterns/`.
- **Tier 2 (on demand):** subdirectory `INDEX.md` files.
- **Tier 3 (triggered):** specific entries, loaded by `triggers/registry.yaml` matches or `/kb-load <path>`.
- **Tier 4 (deep reference):** long-form material followed by link from Tier 3.

## Self-modification

Claude may edit this KB under the confidence x risk gate. High-confidence + low/medium-risk changes auto-commit and append to `ops/recent-changes.md`. High-risk changes (anything touching `anti-patterns/` or `methodology/`, deletions, renames, top-level facets) surface for approval. Low-confidence changes hold. See `methodology/self-modification.md` once you copy it in from `personal-wiki/07-self-modification.md`.

## Lesson capture

Use `/lesson <facet> <symptom> | <root cause> | <fix>` to capture an observation. See `methodology/` once populated.

## What to fill in first

1. This file's `<placeholders>`.
2. `manifest/INDEX.md` with your top-level areas.
3. At least one `anti-patterns/` entry.
4. At least one trigger in `triggers/registry.yaml`.
5. `methodology/` entries copied from `personal-wiki/05-08`.

Everything else grows organically as you use the KB and capture lessons.
