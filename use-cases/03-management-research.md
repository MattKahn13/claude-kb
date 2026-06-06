---
name: use-case-management-research
description: Structured per-executive dossiers built from web sources, with claims cross-checked and cited
---

# Management Research

## Scenario

Management meetings for ProjectAtlas are next Tuesday. The CEO joined three years ago from a competitor and tells a clean turnaround story; the CFO has been with the business for eight years and lived through a prior PE owner. You want structured workups on both before the meeting -- prior roles, board affiliations, news mentions, litigation history, deal history -- with every claim cited so you can challenge inconsistencies in the room.

## Which pillar

`web-wiki`. This is goal-shaped research across many public sources with a structured deliverable; it lives where the web-research skills live.

## Entries it draws from

- `web-wiki/skills/web-agent/SKILL.md` -- the umbrella that composes the rest
- `web-wiki/skills/deep-research/SKILL.md` -- goal-shaped sweep, claim verification, citation discipline
- `web-wiki/skills/pseudo-api/SKILL.md` -- drive ChatGPT or Gemini as a synthesis engine when scale is needed
- `web-wiki/skills/webscraping/SKILL.md` -- EDGAR, court records portals, structured extraction

## What Claude does

1. Reads the executive list from the target wiki (`targets/projectatlas/people/`). For each person, builds a research brief: name, current role, claimed prior roles from the CIM, claimed tenure ranges.
2. Spawns a deep-research pass per executive. Canvasses LinkedIn for stated roles and tenure; Crunchbase for company affiliations and funding-event mentions; EDGAR full-text search for any S-1, 10-K, or proxy mention; press archives via Google News + specialist trade publications; PACER for federal litigation; state court portals for the executive's domicile.
3. Cross-checks claims. CEO says he ran a $400M division at MedSupply Inc. from 2018-2022 -- but the MedSupply 10-K for 2020 lists a different name as that division head. Claude flags this as an anomaly with both sources cited, not as an accusation.
4. Builds a per-person dossier file: `targets/projectatlas/people/jane-doe-ceo.md` with structured sections -- current role, role history (with verification status per entry), education, board seats (current + past), notable news (last 5 years), litigation (party + nature + outcome), deal history (acquisitions, exits, board involvement), anomalies and open questions.
5. Every factual claim has an inline citation. Where two sources disagree, both are cited and the disagreement is called out.
6. Produces a 1-page meeting-prep brief per executive: "3 things to verify in person, 2 things that look strong, 1 question to ask that probes the anomaly without accusing."

## What you get

One markdown dossier per executive, structured and cited, plus a meeting-prep brief. The dossier slots into the target wiki under `people/` and stays with the deal record. If you re-encounter the same executive on a future deal (it happens), the dossier is already there and just needs an update pass.

## Setup

Clone `web-wiki/`. Read `web-wiki/CLAUDE.md` and install browser-automation dependencies (Playwright or the cited equivalents). Read the four skills above in order: web-agent first for the orientation, then deep-research, pseudo-api, and webscraping. For each new management workup, point Claude at the people list and let the deep-research skill drive; review the citations before trusting any specific claim.
