---
name: brainstorming-gate
description: The design-before-code rule -- a one-paragraph design check before any non-trivial work
---

# The Brainstorming Gate

## The pattern

Before writing code for any task with judgment in it, write down what you're building and why in three sentences. If you can't, you don't know yet -- and starting to type makes the not-knowing harder to spot. The gate is short by design: a paragraph, not a document. The point is to force the assumptions out of the implicit and into the visible.

## Why it exists

"Simple" tasks routinely turn out to hide three or four open questions the implementer didn't notice on first read. "Add a delete button" smuggles in: delete what, soft or hard, who can press it, what happens to dependent records, what shows after. Diving into the code makes one choice for each question silently. The result compiles, runs, and is wrong in a way the user catches in review, which is the most expensive place to catch it.

Writing the design first surfaces the questions while the cost of answering them is zero. Either you answer them yourself (you knew, you just hadn't said it) or you ask the user once, up front, with all the questions at the same time.

## The three-sentence form

Sentence one: what is being built, named concretely. Sentence two: what problem it solves or which behavior it changes. Sentence three: what the success state looks like -- how you'll know it works. If any of the three resists writing, that's the signal to slow down, not to push through.

## When to apply

Any task with more than one reasonable implementation. Any task touching shared state, auth, data integrity, or external systems. Any task estimated at more than a few minutes. Any task where the request uses an underspecified noun ("the report," "the integration," "the cleanup").

## When this is overkill

Pure mechanical edits with no judgment in them. Rename a variable across files. Reformat to match the linter. Apply a known fix to a known error message. Delete a known-dead block. These have one correct outcome and no design surface; the gate adds friction for nothing.

The line between mechanical and judgment-loaded is fuzzier than it looks. A "rename" can hide a semantic shift; a "format fix" can mask a real bug. When in doubt, the gate is cheap -- a sentence costs nothing and catches the cases that pretended to be mechanical.

## The deletion test, applied to the design itself

If you wrote the three sentences and they say nothing a fresh reader couldn't already infer from the task title, you haven't done the gate -- you've restated the prompt. The gate's job is to surface the choice that wasn't in the prompt. If no such choice exists, the task is in the "mechanical" bucket and the gate isn't needed.
