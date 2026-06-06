---
name: starter-claude
description: Schema and conventions for your forked company wiki.
---

# CLAUDE.md -- Your Company Wiki

This file describes the conventions of your wiki. When Claude reads it at SessionStart, it learns the layout and the rules.

Fill in the `<placeholders>` below with your own values.

## Identity

- Domain: `<the product, team, or business this wiki covers>`
- Editorial owner: `<the single person responsible for the editorial bar>`
- Review cadence: `<e.g., monthly review of systematic-issues.md>`

## Layout

```
<your-wiki>/
  manifest/INDEX.md           # routing skeleton, always loaded
  methodology/                # principles, the "why" behind decisions
  playbooks/                  # ordered processes, the "how"
  systems/                    # technical systems, tooling, infra
  clients/                    # per-entity directories (rename per domain)
  people/                     # recurring third parties
  ops/systematic-issues.md    # pattern tracker
  ops/recent-changes.md       # audit log
```

Rename `clients/` to whatever your domain calls its recurring entities: `targets/`, `accounts/`, `products/`, `engagements/`. Keep one directory per entity, with the same internal file shape (see `[[company-wiki/05-client-or-domain-entries]]`).

## Frontmatter

Every `.md` entry begins with:

```markdown
---
name: <kebab-case-slug-matching-filename>
description: <one-line, <=120 chars>
---
```

Per-entity overview files additionally carry:

```markdown
---
name: <entity-slug>
description: <one-line>
status: active   # or: archived
---
```

## Methodology vs playbooks

When in doubt, see `[[company-wiki/02-methodology-vs-playbooks]]`. The test: if the entry answers "why do we do it this way," it belongs in `methodology/`. If it answers "what do we do next," it belongs in `playbooks/`.

Methodology changes are high-stakes and reviewed deliberately. Playbook changes are continuous and routine.

## Systematic issues

New observations land in `ops/systematic-issues.md` with status `open`. They get promoted to methodology or a playbook when they recur enough to justify it (typically three occurrences, or one severe). The schema and lifecycle are described in `[[company-wiki/04-systematic-issues-tracker]]`.

## Cross-links

Use `[[link]]` syntax for wiki-internal references. Example: `[[methodology/quoting-after-discovery]]`.

## Editorial bar

One person owns the editorial bar at any given time. They review new entries, enforce the methodology/playbook distinction, and keep the manifest consistent. See `[[company-wiki/06-handoff-and-shared-use]]` for why this matters and how it fails when it lapses.
