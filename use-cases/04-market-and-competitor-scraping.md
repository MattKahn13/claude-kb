---
name: use-case-market-and-competitor-scraping
description: Normalized competitive datasets -- pricing, review sentiment, hiring momentum, complaint themes -- with citations
---

# Market and Competitor Scraping

## Scenario

ProjectAtlas's CIM claims "premium pricing position with low churn and accelerating new-logo wins." You want independent evidence. Specifically: how does ProjectAtlas's pricing compare to its three closest competitors, what are customers actually saying on review sites, is the hiring pattern consistent with growth, and is there forum chatter suggesting product-quality problems management is not disclosing?

## Which pillar

`web-wiki`. This is structured extraction from public web sources at scale -- the home turf of the scraping skill and its companions.

## Entries it draws from

- `web-wiki/skills/webscraping/SKILL.md` -- the primary skill, primitives for resilient extraction
- `web-wiki/wiki/site-profiles/` -- per-site how-to-extract patterns (G2, Trustpilot, Capterra, LinkedIn jobs, Reddit)
- `web-wiki/wiki/output-schemas/` -- canonical shapes for reviews, pricing rows, job postings
- `web-wiki/skills/web-agent/SKILL.md` -- composition layer when a multi-site pipeline is needed

## What Claude does

1. Builds the competitor list with the deal team: ProjectAtlas plus three to five close competitors -- say, Hawthorne Distribution, VantageOps, MedSupply Inc., NorthRange Logistics.
2. Scrapes each competitor's pricing page (where visible) into a normalized table: SKU or tier, list price, billing cadence, included features, contract terms. Where pricing is gated, scrapes whatever public pricing signals exist (case studies, press, reseller listings) and notes the gap.
3. Pulls reviews from G2, Trustpilot, and Capterra per competitor. Normalizes into the review schema (reviewer role, company size, date, rating, pros, cons, alternatives considered). Runs sentiment and thematic clustering: which themes are positive (product reliability), which are negative (support response time, billing surprises).
4. Scrapes LinkedIn job postings as a hiring proxy. Normalizes by function (sales, engineering, customer success, ops) and location, with posting-date time-series. A 6-month surge in sales hiring corroborates a growth story; a 6-month surge in customer-success hiring may indicate a retention problem.
5. Sweeps relevant Reddit subs and industry forums for complaint chatter on each competitor. Extracts threads where the company is named, classifies by issue type (quality, support, pricing, billing).
6. Assembles a competitive datapack: one normalized table per dimension (pricing, reviews, hiring, complaints), one short narrative per competitor synthesizing the four dimensions, and a head-to-head comparison row for ProjectAtlas.
7. Surfaces contradictions with the CIM. Example: CIM claims "industry-leading NPS"; G2 reviews show ProjectAtlas at 3.8/5 while Hawthorne is at 4.4/5. Flag with citations.

## What you get

A competitive datapack -- four normalized tables plus per-competitor narratives -- with citation to every row. Slots directly into the commercial DD section of the IC memo. Also gives the commercial-DD vendor a head start so they can focus on primary research instead of mechanical data assembly.

## Setup

Clone `web-wiki/`. Read `web-wiki/skills/webscraping/SKILL.md` end-to-end. Before scraping, check `web-wiki/wiki/site-profiles/` for the specific sites you will hit -- the profiles call out anti-bot specifics, rate limits, and the right primitive to use. Confirm the output shape against `web-wiki/wiki/output-schemas/` so the resulting datapack is reusable on the next deal.
