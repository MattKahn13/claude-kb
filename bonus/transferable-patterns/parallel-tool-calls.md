---
name: parallel-tool-calls
description: Batch independent tool calls in a single message -- sequential only for true dependencies
---

# Parallel Tool Calls

## The pattern

When a turn needs several tool calls and they don't depend on each other, issue them all in the same message. The harness runs them concurrently and returns the results together. When a call's arguments depend on a previous call's output, issue them sequentially -- one message, wait for the result, then the next.

## Why it exists

Tool calls are the slow step of a turn. Network latency on a Bash, file I/O on a Read, model time on a subagent -- each call has fixed overhead that's paid whether the call runs alone or alongside others. Batching three Reads in one message takes roughly the wall-clock time of the slowest single Read. Issuing them in three separate messages takes the sum. On a turn with five or six independent calls, the difference is the gap between a snappy response and a slow one.

## What counts as independent

Three checks. Different inputs -- the calls operate on different files, different searches, different URLs. Different outputs -- the result of one is not needed to construct the arguments of another. Order-free composition -- swapping the order of the calls produces the same final state.

Concretely: reading five files to compare them, searching for three different patterns across the same codebase, running `git status` and `git diff` and `git log` at the start of a commit task. None of these need the output of any other to be issued.

## What is not independent

If call B's path, query, or argument is determined by call A's output, B must wait. A `Grep` for a function name followed by a `Read` of the file the Grep returned is sequential. A subagent whose prompt references a fact a previous subagent reported is sequential. A Bash command whose flags depend on the OS detected by a previous Bash is sequential.

The error mode is using placeholders. "I'll Grep for the function then Read the file" -- and Reading a guessed path in the same batch -- produces a failed Read when the guess was wrong, plus a Grep result the model now has to reconcile against. Wait for the real path.

## When to apply

Anywhere two or more tool calls share a turn. Start-of-task reconnaissance is the highest-leverage spot: a typical "look at this codebase and tell me X" turn opens with five or six independent reads and greps, all of which can fire at once.

## When not to apply

When the calls are mutually exclusive in effect -- two writes to the same file, two commands that race on the same lock. The harness will run them in parallel and you'll get a race condition. Sequencing is correctness here, not just style.

## The discipline

Before issuing a tool call alone, ask: is there another call I'm going to make on this same turn that doesn't depend on this one's output? If yes, batch them. The habit is small and the cumulative latency win across a long session is large.
