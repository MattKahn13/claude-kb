---
name: improvement-loop-in-product
description: Observe-distill-write-wire-reuse, applied to a product or service rather than a person.
---

# The Improvement Loop in a Product Context

The same loop that powers a personal-wiki -- observe, distill, write, wire, reuse -- powers a company wiki. The mechanics are identical. The source signals are different, and the consequences of each cycle compound across every contributor working in the domain.

## Where the signals come from

In a personal-wiki the signal is usually a single operator noticing friction during a session. In a company wiki the signal sources multiply. Client feedback (the customer who pushed back on the quote, the account who churned with a parting note). Support tickets that cluster around the same root cause. Retro insights from end-of-engagement reviews. Direct user observation captured during onboarding calls or usability sessions. Incident postmortems when something broke in production.

Each of those is raw signal. None of them are yet a lesson. The distillation step is what turns observation into something the next engagement can use.

## What distillation produces

A distilled lesson lands in one of two places. If the cause is well-understood and the fix is clear, it goes directly to a methodology or playbook update -- the relevant entry gets edited, the trigger registry gets a new keyword if needed, and the lesson is wired for reuse. If the cause is still hypothesized or the issue might or might not recur, it goes to the systematic-issues tracker as a logged observation with a current-best-guess root cause.

The tracker is the holding pen for patterns that have not yet earned the right to be methodology. The promotion criteria are explicit (see `04-systematic-issues-tracker.md`).

## Why this is the engine

A static company wiki documents what the team already knows on the day it was written. It decays from that point forward as the world moves. A self-improving wiki compounds: each engagement contributes at least one observation, each cycle promotes proven patterns into methodology, and the next contributor inherits everything that came before. Over a year the difference between the two is the difference between a snapshot and a living asset.

The compounding is most visible in the second instance of a problem. The first time a customer raises an objection the team has not seen before, the team improvises. If the response is logged, the second time the same objection appears the team (or the Claude session drafting the response) finds a tested answer instead of improvising again. The third occurrence promotes it to methodology.

## Where it breaks

Three failure modes account for nearly every wiki that stalls. Lessons get captured but never promoted: the systematic-issues tracker fills up with logged observations that no one revisits, and the methodology stays frozen while the team's actual practice evolves elsewhere. Methodology gets updated but the trigger registry does not, so future Claude sessions never load the new entry and behave as if the lesson never happened. The systematic-issues tracker turns into a complaint log -- a place to vent about clients or tooling -- rather than a pattern-recognition tool with promotion discipline.

The fix to all three is the same: treat the loop as a process with named owners and a review cadence, not a passive collection of files.
