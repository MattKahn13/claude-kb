---
name: starter-index
description: Fork-ready empty personal KB. Copy this directory, fill in your own entries, point Claude at it.
---

# Personal KB Starter

This is the starter skeleton for a personal operating KB. Fork it, rename it, and fill it in.

The structure mirrors the architecture described in `[[personal-wiki/02-architecture]]`. Every subdirectory has its own `INDEX.md` describing what belongs there. Most are empty on purpose -- they're scaffolding for entries you'll add as you go.

## What to do first

1. Copy `starter/` to your own location (a private repo is recommended; the KB will contain personal preferences and possibly third-party context).
2. Read `CLAUDE.md` (in this directory). It is the schema and conventions for your KB.
3. Fill in `manifest/INDEX.md` with the areas you actually use.
4. Add one anti-pattern to `anti-patterns/` so the always-on floor is non-empty. The illustrative `example.md` shows the shape.
5. Wire up the lesson-capture slash command (see `[[personal-wiki/06-lesson-capture]]`). Then start using `/lesson` whenever you notice a pattern worth capturing.

## Subdirectories

- `manifest/` -- routing floor, always loaded.
- `anti-patterns/` -- behavioral floor, always loaded.
- `style/` -- voice and tone per audience.
- `workflows/` -- how you want Claude to operate.
- `vocabulary/` -- term and entity disambiguation.
- `context/` -- your projects, employers, ventures.
- `people/` -- recurring third parties.
- `methodology/` -- how the KB itself works (copy from `personal-wiki/05-08`).
- `ops/` -- mutable state (`recent-changes.md`, open questions).
- `triggers/registry.yaml` -- keyword/regex registry.

The pillar entries `personal-wiki/01-08` are the reference; this starter is the working skeleton.
