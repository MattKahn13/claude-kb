---
name: use-case-deal-target-wiki
description: Spin up a per-target diligence KB at IC kick-off that survives into the IC memo
---

# Deal-Target Wiki

## Scenario

You just took ProjectAtlas to IC kick-off -- a $120M EBITDA specialty distribution business, dual-track process, four-week confirmatory window. The deal team is six people across diligence workstreams (commercial, financial, legal, ops, IT, HR). Notes are already scattered across email threads, the data room, and three private Slack channels. You want a single working knowledge base the team can write into during diligence and that becomes feedstock for the IC memo at the end.

## Which pillar

`company-wiki`. The target is an entity with structure, sub-entries, and a lifecycle; this is the canonical per-entity KB pattern.

## Entries it draws from

- `company-wiki/01-what-it-is.md` -- the per-entity KB model and why a target qualifies
- `company-wiki/05-client-or-domain-entries.md` -- the per-target directory shape (overview, notes, decisions, open-questions, people)
- `company-wiki/04-systematic-issues-tracker.md` -- pattern library of recurring red flags from prior deals
- `company-wiki/03-improvement-loop-in-product.md` -- how each diligence cycle refines the template for the next

## What Claude does

1. Creates `targets/projectatlas/` with the standard skeleton: `overview.md`, `notes/`, `decisions/`, `open-questions.md`, `people/`, `workstreams/{commercial,financial,legal,ops,it,hr}/`, and a top-level `STATUS.md`.
2. Ingests the CIM and the management presentation. Extracts revenue mix, customer concentration, contract structure, and management bios. Drops one structured summary per doc into `notes/cim-summary.md` and `notes/mgmt-deck-summary.md`.
3. Spawns one entry per executive in `people/` (CEO, CFO, COO, VP Sales). Each has current role, prior roles, tenure, and a "to-verify" block flagging claims Claude cannot confirm without web sources (see use-case 03).
4. Populates `open-questions.md` with a tracked list: each question has owner, status (open / answered / blocked), source-link, and target-response-by date. As diligence calls happen, the team writes answers directly into this file.
5. Pattern-matches the target against `company-wiki/04-systematic-issues-tracker.md`. Flags: "specialty distribution + family-owned + bolt-on M&A history -- in 3 of the last 7 deals with this profile, working-capital normalization was understated by 8-15%. Confirm via QofE." Surfaces these as `notes/red-flags.md`.
6. Maintains `decisions/` -- one file per material call (e.g., "decided not to pursue commercial DD on Asia segment because <2% of revenue"). These are gold for post-mortem and for IC questions.
7. At IC, Claude assembles the memo by stitching the structured sections together: overview, thesis, diligence findings by workstream, red flags, open questions remaining, recommendation.
8. Post-IC (win or lose), updates `STATUS.md` to `archived` with outcome and a 3-bullet retrospective fed back into the systematic-issues tracker.

## What you get

A living per-target KB that the whole deal team writes into during diligence; a structured IC memo that's assembled rather than written from scratch; and, win or lose, a retrospective that improves the diligence template for the next deal.

## Setup

Spin up a `company-wiki` from `company-wiki/starter/`. Copy in the methodology entries 01-06 so the team shares vocabulary. Create `targets/<slug>/` per live deal. Establish the convention that every diligence call ends with someone writing into `notes/` and `open-questions.md` -- the wiki only works if it gets fed.
