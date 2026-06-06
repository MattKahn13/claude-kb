---
name: tier-loading
description: Four-tier loading model -- always-on routing, on-demand catalog, triggered entries, deep references.
---

# Tier Loading

Loading everything every session is wasteful and counterproductive: context fills up with material the current task does not need, and the relevant entries get drowned. Loading nothing eagerly means Claude misses obvious context that should always be present. The tier model is the compromise.

## Tier 1 -- always-on routing floor

Loaded at SessionStart, every session, no exceptions. Two things:

- `manifest/INDEX.md` -- the routing table. One line per top-level area, pointers to subdirectory indexes.
- All of `anti-patterns/` -- the behavioral floor.

Typical cost: 1500--3000 tokens. A manifest of ~500 tokens plus an anti-patterns directory of ~1000--2000 tokens. This is the floor that justifies its always-on cost because every session benefits from it: routing prevents Claude from inventing answers when an entry exists, and anti-patterns prevent recurring frustration.

## Tier 2 -- full catalog

The subdirectory `INDEX.md` files (`style/INDEX.md`, `workflows/INDEX.md`, etc.). Read on demand when a task is unfamiliar or spans multiple areas, or when the operator explicitly asks "what do I have on X?". The routing table in `manifest/INDEX.md` is usually enough to know which subdir to consult, so Tier 2 is loaded reactively, not by default.

## Tier 3 -- specific entry

A single `.md` file inside a subdir. Loaded one of two ways:

- A trigger in `triggers/registry.yaml` matched the user prompt and listed this entry in its `loads`.
- The operator ran `/kb-load <path>` explicitly.

This is where the actual rules and facts live. Tier 3 entries are the working surface of the KB.

## Tier 4 -- deep reference

Long-form material cited by Tier 3 entries: a detailed playbook, a vendor's API quirks, a transcript excerpt. Followed by link from a Tier 3 entry when the operator or Claude needs more depth than the entry itself provides. Similar to how the web-wiki pillar uses cite-into pages: the short entry says the rule; the deep page explains the why and the edge cases.

## Token-budget reasoning

A Tier 1 floor of 2000 tokens sounds large until you compare it to the alternative: every session, the operator spends 5--10 messages re-establishing preferences, and Claude still gets some of them wrong. The 2000 tokens are paid once and earn their cost back inside the first task.

As the KB grows, the always-on floor should not. Bigger KBs handle the bulk via triggers: more entries, more trigger keywords, but the same tight manifest and the same compact anti-patterns directory. If the floor itself starts bloating, that is a signal to split the anti-patterns into core (always on) and conditional (loaded by trigger), or to move material out of the manifest into subdir indexes.

The rule of thumb: the floor pays for routing and reflexes. Everything else loads when summoned.
