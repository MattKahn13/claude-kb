---
name: afk-batched-work
description: Long-running unattended mode -- structuring work so it doesn't block, logs every decision, and resumes after interruption
---

# AFK Batched Work

## The pattern

Some tasks take hours and benefit from running while the user is away from the keyboard -- a long migration, a large codebase audit, a multi-hour scrape, a fan-out across hundreds of items. These tasks have to be structured differently than interactive work. Three constraints define the shape: no blocking on user input, every non-obvious decision logged so it's auditable later, every step resumable if the run is interrupted.

## Why it exists

Interactive work assumes the user is in the loop. A clarifying question, a "should I proceed," a "I noticed X, want me to handle it" -- each one pauses the run until the user returns. For a five-minute task that's fine. For a five-hour task the pauses are catastrophic: the user comes back to find the run stalled in minute eleven, having waited five hours on a question that needed a one-word answer.

The fix is to design the run so it never stalls. Every question that could come up has a pre-decided answer, or a default that's documented in the log so the user can audit it later. Every interruption -- a network hiccup, a rate limit, a partial failure -- has a recovery path that doesn't need a human.

## The three constraints, applied

No blocking on user input. Every decision the run might encounter -- "this row has a missing field, skip or error," "this URL returns 429, retry or move on," "this file already exists, overwrite or rename" -- has a rule decided up front. Edge cases get a default with a logged note. The run never stops because the model wanted to ask something.

Decisions logged for audit. Every default applied, every edge case skipped, every retry exhausted gets a line in a run log -- timestamp, item, decision, reason. The user reviews the log at the end and can spot calls they'd have made differently. This is the trade for not asking: the audit happens after, not during.

Resumable on interruption. The run writes checkpoint state often enough that a kill-and-restart picks up where it left off. For an iteration over N items, a manifest file marks each one as pending, in-progress, done, or failed, and the runner reads the manifest at start. For long single tasks, intermediate state goes to disk so a restart can skip work already done.

## When to use it

Tasks estimated at more than thirty minutes and consisting of repetitive steps over a list of items. Large migrations. Codebase-wide audits. Multi-hour scrapes. Fan-out research across dozens of targets. Anything where "I'll come back in two hours and check" is the realistic interaction model.

## When not to

Short tasks. Tasks with judgment-heavy steps the user genuinely wants to weigh in on. Tasks with destructive operations where a wrong default is expensive -- destructive AFK work should be batched in dry-run mode first, audited, then re-run with execution enabled.

## The starting checklist

Before starting an AFK run, write down: the success state, the rules for the three or four edge cases you've already thought of, the default for anything else, the log file path, the checkpoint format, and the resume command. Five minutes up front saves the five-hour pause at minute eleven.
