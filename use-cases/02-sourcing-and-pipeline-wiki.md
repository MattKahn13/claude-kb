---
name: use-case-sourcing-and-pipeline-wiki
description: Personal sourcing KB that scores incoming CIMs against your thesis library and banker context
---

# Sourcing and Pipeline Wiki

## Scenario

Forty CIMs hit your inbox last quarter. You passed on 35, dug into 5, and IC-presented 1. Three months later a banker sends a "refreshed" book on a target you already passed on -- but you do not remember why, and you re-do the work. Meanwhile your industrials thesis has evolved twice and the screening criteria in your head no longer match what you wrote down in February. You want sourcing to be a system, not a memory game.

## Which pillar

`personal-wiki`. Sourcing preferences, theses, and banker relationships are operator-specific. Two partners at the same fund will screen the same deal differently; this is yours.

## Entries it draws from

- `personal-wiki/02-architecture.md` -- the durable-context model (sectors, theses, screens as long-lived entries)
- `personal-wiki/04-triggers-and-routing.md` -- how an incoming CIM auto-routes against the thesis library
- `personal-wiki/05-improvement-loop.md` -- every pass and every win refines the screening criteria
- `personal-wiki/01-what-it-is.md` -- the personal-KB pattern itself

## What Claude does

1. Maintains `theses/` -- one entry per sector thesis. Each is short: what's interesting (sub-sectors, business models, unit economics), what's not, what would change my mind, and the last 3 deals that informed it. Example: `theses/specialty-industrials-distribution.md`.
2. Maintains `bankers/` -- one entry per banker relationship. Captures their deal-flow pattern (size range, typical sectors, quality tier), what they have shown me before, what landed and what did not. Example: `bankers/houlihan-mid-market-industrials.md`.
3. Maintains `passes/` -- one entry per pass, indexed by target name and aliased to known prior names. Captures: target, banker, date, thesis it was screened against, reason for pass, would-reconsider-if criteria. Tiny: 4-6 sentences each.
4. When a new CIM lands, Claude reads the cover page, identifies sector and size, routes to the relevant thesis, and produces a one-page screen: "this is a Tier-2 match against your specialty-industrials thesis (3 of 5 criteria hit). Banker is Meridian Capital -- their last two industrials books were both solid. WARNING: this target ('Hawthorne Distribution') matches a pass from Q2 on size+sector; see `passes/hawthorne-distribution-2026q2.md` -- you passed because customer concentration was 47% in one account. Confirm whether that has changed before re-engaging."
5. On a quarterly cadence, Claude reviews the `passes/` log against deals that closed at other firms. Surfaces: "you passed on VantageOps in March; it closed at 11x to a strategic. Your stated reason was 'too services-heavy.' Worth revisiting that line in the thesis?"
6. Feeds learnings back into `theses/` -- each thesis entry has a "recent updates" tail that Claude appends to.

## What you get

A personal sourcing KB that turns the inbox from noise into a ranked queue. Every screen is grounded in the thesis library, every "is this familiar?" question has a fast answer, and the thesis itself sharpens over time instead of drifting.

## Setup

Fork `personal-wiki/starter/`. Populate `context/` with your firm, role, check size, and sectors. Extend the starter by adding `theses/`, `bankers/`, and `passes/` subdirectories -- these are not in the default scaffold but follow the same entry pattern. Seed `theses/` with your current 3-5 sector theses (one page each) and `bankers/` with your top 10 relationships. The rest accretes naturally.
