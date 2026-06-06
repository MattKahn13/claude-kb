---
name: manifest-index
description: Routing skeleton -- what Claude loads at session start and what it loads on demand.
---

# Manifest

This is the routing layer. At session start Claude reads this file plus anything marked always-on. Everything else loads on demand via the trigger registry.

Fill this in to match your domain.

## Always-on (loaded every session)

- `CLAUDE.md` (the schema and conventions at the wiki root)
- `manifest/INDEX.md` (this file)
- One-line summaries of each top-level area (below)

## Area summaries

- `methodology/` -- principles shaping recurring decisions. Load specific entries when the decision they govern is in play.
- `playbooks/` -- ordered processes. Load the relevant playbook when its process is being executed.
- `systems/` -- technical notes on tooling and infrastructure. Load when working in the system.
- `clients/` (or `targets/`, `accounts/`, etc.) -- per-entity directories. Load the relevant entity when it is named.
- `people/` -- recurring third parties. Load when named.
- `ops/systematic-issues.md` -- the pattern tracker. Load when reviewing the loop or considering a promotion.

## On-demand routing

Add a `triggers/registry.yaml` here when you wire keyword routing. The pattern matches the personal-wiki version: keyword or regex -> path to load. See `[[company-wiki/03-improvement-loop-in-product]]` for why keeping the trigger registry current is the difference between a methodology that gets used and one that gathers dust.

(Empty -- add entries as you go.)
