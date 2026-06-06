---
name: editorial-bar
description: Atomic, sourced, specific, revisable -- the four properties every KB entry must satisfy.
---

# The Editorial Bar

A KB is only as useful as its entries are actionable. Most entries that get written do not meet that bar; they describe a feeling, restate a generic best practice, or pile two unrelated ideas into one paragraph. The bar below is what separates entries that change Claude's behavior from entries that take up space.

## Atomic

One fact, rule, or decision per bullet or section. If an entry contains "and also" or "in addition," it is two entries trying to share a file. Split them. Atomicity makes entries easier to refine (you can change one without touching others), easier to trigger (one keyword maps cleanly to one entry), and easier to revert (a bad capture undoes the smallest possible thing).

## Sourced

Where did this come from? Make it explicit. The acceptable sources are:

- An explicit statement from the operator ("I prefer X").
- An inferred pattern from N concrete observations ("noticed across three sessions that ...").
- A derived rule from a public reference (cite the reference).

Unsourced entries are unfalsifiable. If the operator later says "I don't actually prefer that," there's no way to know whether the original entry was wrong or whether the preference changed, because there is no record of where the claim came from. A one-line source note ("source: operator statement, 2026-01-12") is enough.

## Specific

Concrete enough to act on. The weak version: "the operator prefers warm professional emails." The right version: "opens with 'Hi [Name],' on a new line; no 'I hope this finds you well' or similar filler; closes with 'Kind regards,' on its own line, followed by a signature block." The first version is a vibe; the second is a behavior Claude can produce.

The test: read the entry, then try to act on it without asking a follow-up question. If you can't, it is not specific enough.

## Revisable

Every entry is one new observation away from refinement or contradiction. Write entries as if they will be edited next week, because they probably will be. Avoid finality language ("always," "never," "the definitive rule"). Prefer language that invites revision ("default to X unless Y," "current preference: X").

## The deletion test

The hardest test, and the most useful: if removing this entry wouldn't confuse a reader or change Claude's behavior, don't write it. Generic copy-paste best practices fail this test. "Write clear code comments" fails because it carries no domain-specific information; Claude already does that by default. "Comments only when removing them would confuse a future reader, never restate WHAT the code does, only WHY a non-obvious choice was made" passes, because it is a specific calibration that changes Claude's output.

Apply the deletion test before every capture. If the entry passes, write it. If it fails, it was a feeling, not a lesson.
