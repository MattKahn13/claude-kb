---
name: use-case-portfolio-monitoring
description: Long-lived per-portco KB that improves with every board cycle and surfaces cross-portfolio patterns
---

# Portfolio Monitoring

## Scenario

You have twelve portfolio companies across two funds. Average hold is five years; some are at year one, some at year four. Board materials, KPI dashboards, integration playbooks, and 100-day plans pile up. The partner on each board is often the only person with deep context, and that context lives in their head. When attention is bursty -- a covenant scare at one portco, a CEO transition at another -- the wiki should already be loaded. And patterns that recur across the portfolio (services businesses hitting a margin wall at 200 FTE, distribution businesses needing an ERP cutover in year two) should compound, not get re-learned every time.

## Which pillar

`company-wiki`. This is the canonical long-lived per-entity KB use case -- a portco is exactly the kind of entity company-wiki is built around, and twelve of them is exactly the kind of portfolio where the structure pays off.

## Entries it draws from

- `company-wiki/05-client-or-domain-entries.md` -- the per-portco directory pattern (a portco is the "client / domain" entity)
- `company-wiki/03-improvement-loop-in-product.md` -- each board cycle is a loop iteration that improves the KB
- `company-wiki/04-systematic-issues-tracker.md` -- recurring portco problems patterns over time
- `company-wiki/02-methodology-vs-playbooks.md` -- post-acquisition integration playbooks accumulate as durable knowledge, separate from one-off observations

## What Claude does

1. Maintains `portfolio/<portco-slug>/` per portco -- e.g., `portfolio/hawthorne-holdings/`, `portfolio/vantageops/`. Standard skeleton: `overview.md`, `board-materials/` (one folder per board meeting), `kpi-tracker.yaml` plus narrative in `kpi-notes.md`, `playbooks/` (integration, pricing, sales-team-rebuild, ERP cutover), `decisions/`, `people/`, `risks.md`, `STATUS.md`.
2. On every board cycle, ingests the new board materials. Updates `kpi-tracker.yaml` with the latest period; appends a one-page board-cycle note to `kpi-notes.md` summarizing what changed, what management committed to, and what is now off-track.
3. Surfaces patterns proactively. "Hawthorne EBITDA margin has compressed for two consecutive quarters; this is the third portco in your services book to show the same pattern, and in the prior two cases it preceded a pricing-discipline initiative. See `playbooks/pricing-discipline-rollout.md` from VantageOps."
4. Maintains the playbooks library at portfolio level (not per portco) under `playbooks-library/`. Every time a portco runs a playbook, the result is appended -- what worked, what did not, what would do differently. The library improves monotonically.
5. Cross-portfolio scan on a quarterly cadence: identifies recurring issues (e.g., "every services portco hits a hiring-to-margin wall around 200 FTE") and writes the pattern into `company-wiki/04-systematic-issues-tracker.md` at the portfolio level. The next acquisition's diligence inherits these patterns.
6. For oncall coverage, generates a per-portco "context brief" on demand: 1 page covering current KPI trajectory, last three material decisions, open risks, key people, last board commitments. The covering partner reads this instead of re-reading two years of decks.
7. At exit, the portco directory gets a retrospective and is archived with status: exited -- but the playbooks and the patterns stay in the library and the issues tracker.

## What you get

A portfolio-wide KB where the marginal cost of remembering one more portco approaches zero. Pattern recognition that compounds across funds and across vintages. A covering partner can step into a board on short notice with a real brief, not a panicked deck re-read.

## Setup

Spin up a `company-wiki` from the starter. Create `portfolio/<slug>/` per active portco; backfill the last 4-6 board cycles where worth the time, otherwise start from the current cycle and accrete. Stand up `playbooks-library/` at the top level with the 5-10 playbooks the firm already uses. Establish the rule that every board cycle ends with someone (analyst, associate, or Claude) writing the cycle note -- the loop only works if the inputs land.
