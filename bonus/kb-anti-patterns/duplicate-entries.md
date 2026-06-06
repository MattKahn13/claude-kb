---
name: duplicate-entries
description: Writing a new entry when an existing one should be updated -- search before write
---

# Duplicate Entries

## The trap

A topic comes up, you write a fresh entry on it. Two months later, the same topic comes up again, and a different session writes a second fresh entry. Now the KB has two entries on rate-limit handling, partially overlapping, partially contradicting, both retrieved together.

## Why it's tempting

Writing is faster than reading. Searching the KB for prior coverage takes a deliberate step; writing from scratch flows naturally from the conversation that prompted it. The cost of duplication is invisible at write time and only surfaces later, on retrieval.

## The cost

Retrieval surfaces both entries. The reader has to reconcile them, which costs attention and often produces a compromise answer that follows neither entry cleanly. Worse, when one entry gets updated and the other doesn't, the KB now contains drift -- two answers to the same question, one stale, no signal which.

Over time the KB fragments. Topics that should have one authoritative entry have three partial ones, and the index loses its shape.

## The fix

Search before write. Before creating a new entry, run a grep or search for two or three terms that would name the topic. If anything close exists, update it instead. If you genuinely need a new entry adjacent to an existing one, link them and explain the split in the first sentence of each.

When you find a duplicate after the fact, merge ruthlessly: pick the better entry as the home, port any unique content from the other, delete the loser, and update the index. Half-measures (leaving both with a "see also" link) compound the problem.

## A recognizable example

The KB has `error-handling.md` from January and `handling-errors.md` from March. Both cover try/except patterns, the March one adds context-manager examples. The fix is not "leave both, cross-link." The fix is: rename `error-handling.md` if needed, fold the context-manager content in, delete `handling-errors.md`, fix the index. Five minutes of cleanup saves every future retrieval.
