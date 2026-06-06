---
name: use-case-cim-10k-earnings-digestion
description: Structured per-doc summaries plus cross-doc contradiction reports on long-form diligence inputs
---

# CIM, 10-K, and Earnings-Transcript Digestion

## Scenario

You have the ProjectAtlas CIM (180 pages), three years of audited financials, two years of board decks from the seller, and -- because ProjectAtlas has a publicly-traded comp set -- the last eight 10-Ks and twenty earnings transcripts from four comps. An analyst could spend two weeks doing mechanical extraction. You want that extraction done overnight and the analyst's time spent on judgment.

## Which pillar

`web-wiki`. The LLM-in-loop research and synthesis patterns live here -- this is the same machinery as deep web research, just pointed at PDFs and transcripts instead of websites.

## Entries it draws from

- `web-wiki/skills/deep-research/SKILL.md` -- LLM-in-loop synthesis, claim verification, citation discipline
- `web-wiki/skills/pseudo-api/SKILL.md` -- push documents through ChatGPT or Gemini for summarization at scale when API costs matter
- `web-wiki/wiki/output-schemas/` -- canonical extraction shapes so every doc produces a comparable record

## What Claude does

1. Defines or loads the canonical CIM / 10-K extraction schema from `web-wiki/wiki/output-schemas/`. Fields include: revenue by segment, revenue by customer-concentration tier, gross margin trajectory, working-capital ratios, top-10 customer disclosure (where present), top-10 supplier disclosure, contract structures (auto-renew, term length, termination clauses), IP (patents, trademarks, trade-secret programs), key personnel and change-of-control triggers, risk factors, accounting policy changes.
2. Chunks each doc and runs structured extraction one section at a time. Every field captured carries a page-and-line citation back to the source.
3. Produces one summary file per doc: `targets/projectatlas/docs/cim-summary.md`, `targets/projectatlas/docs/audit-2025-summary.md`, etc. Same shape for every file -- comparable across docs.
4. Runs cross-doc reconciliation. The CIM claims "550 customers across 4 verticals"; the audit footnotes disclose top-10 customer concentration at 38% of revenue, which is consistent. But the seller's board deck from Q4 last year breaks the customer count down by vertical and the sum is 612, not 550. Flag as contradiction with both citations.
5. Builds a contradictions report: `targets/projectatlas/notes/cross-doc-contradictions.md`. Each entry has the claim, the conflicting claim, both citations, and a "likely benign / worth verifying / red flag" classification.
6. For the comp set, runs the same extraction across the 10-Ks and earnings transcripts. Produces a comps datapack: revenue mix, margin trajectory, working-capital seasonality, management commentary themes per quarter.
7. Updates the canonical diligence checklist with answers wherever extraction provided them; surfaces the remaining unanswered items for the deal team.

## What you get

A uniform per-document summary library (every doc has the same structured shape), a contradictions report, a comps datapack, and a partially-answered diligence checklist. The analyst opens the checklist, sees what's already answered with citations, and focuses on the 30% that requires judgment or external verification.

## Setup

Clone `web-wiki/`. Read `web-wiki/skills/deep-research/SKILL.md` for the LLM-in-loop pattern and how to keep extractions grounded. Define your firm's canonical extraction schema in `web-wiki/wiki/output-schemas/cim.yaml` and `web-wiki/wiki/output-schemas/10k.yaml` -- mirror your standard diligence checklist so the extracted fields drop straight in. Pseudo-api is the right tool when you have many docs and want to route through ChatGPT or Gemini for cost reasons; the direct API path is better when the deal is hot and latency matters.
