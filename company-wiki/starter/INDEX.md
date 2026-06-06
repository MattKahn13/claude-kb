---
name: starter-index
description: Fork-ready empty company wiki skeleton. Copy this directory, fill in your own entries, point Claude at it.
---

# Company Wiki Starter

This is the starter skeleton for a company wiki -- a KB about a product, team, or business. Fork it, rename it to match your domain, and fill it in.

The structure follows the architecture described in `[[company-wiki/01-what-it-is]]` and the distinctions in `[[company-wiki/02-methodology-vs-playbooks]]`. Every subdirectory has its own `INDEX.md` describing what belongs there. Most are empty on purpose -- they are scaffolding for entries you will add as you go.

## What to do first

1. Copy `starter/` to your own location (a private repo is recommended; the KB will contain client, partner, or internal context).
2. Read `CLAUDE.md` (in this directory). It is the schema and conventions for your wiki.
3. Fill in `manifest/INDEX.md` with the areas you actually use.
4. Decide who owns the editorial bar. Write that name into `CLAUDE.md`.
5. Start logging observations into `ops/systematic-issues.md` as they happen. Promote to methodology or playbooks when patterns earn it (see `[[company-wiki/04-systematic-issues-tracker]]`).

## Subdirectories

- `manifest/` -- routing skeleton, what Claude loads at session start.
- `methodology/` -- principles and the reasoning behind decisions.
- `playbooks/` -- step-by-step ordered processes.
- `systems/` -- technical systems, tooling, infrastructure notes.
- `clients/` -- one directory per recurring entity (rename per domain: `targets/`, `accounts/`, `products/`).
- `people/` -- recurring third parties (vendors, partners, key contacts at clients).
- `ops/` -- mutable state (`systematic-issues.md`, `recent-changes.md`).

The pillar entries `company-wiki/01-06` are the reference; this starter is the working skeleton.
