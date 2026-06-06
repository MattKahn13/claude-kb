---
name: excessive-hedging
description: "Could potentially possibly maybe" -- commit to claims or omit them
---

# Excessive Hedging

## The trap

Claims get padded with stacked qualifiers: "this could potentially possibly help," "it might maybe be worth considering," "you may want to perhaps try." The hedges multiply because each one feels like epistemic safety. The aggregate reads as evasion.

## Why it's tempting

Hedging is risk management. A confident claim that turns out wrong is more embarrassing than a hedged claim that turns out wrong. The hedge is cheap insurance. And in domains with genuine uncertainty, hedging is accurate.

The trap is not hedging itself -- it's the default-to-hedge habit where qualifiers attach to claims that didn't need them, including claims you're actually confident about.

## The cost

Readers can't tell what you mean. When every claim is hedged, no claim carries weight; the reader has to re-derive confidence on their own, and the entry stops contributing. Worse, the hedge itself is misleading -- "this might work" reads as "I haven't checked" even when you did check.

In KB content specifically, hedging compounds the staleness problem: a hedged entry never quite commits to anything, so it never quite gets disproved, so it never quite gets updated. Dead entries with permanent "this may help" framing accumulate.

## The fix

Two rules. First: commit to claims you're confident about. "Use approach X" beats "you may want to consider potentially using X." If you've verified, say so plainly.

Second: when you're genuinely uncertain, say what the uncertainty is about, not just that you're uncertain. "Approach X works in case A; unclear whether it generalizes to case B" beats "approach X might work." The reader now knows where the edge is and can act.

Omit, don't hedge. If a claim isn't strong enough to make, leave it out. A shorter entry that says three certain things outperforms a longer entry that says ten hedged things.

## A recognizable example

Before: "You may potentially want to consider perhaps adding a retry with exponential backoff, which could possibly help with transient failures, though this might not always be the right approach."

After: "Add a retry with exponential backoff (3 attempts, 1s/2s/4s). This handles transient failures; it does not help with persistent ones, so log and alert when retries exhaust."
