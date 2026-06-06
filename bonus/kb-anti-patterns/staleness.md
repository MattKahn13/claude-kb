---
name: staleness
description: Entries that describe yesterday's state -- verify before recommend, cite source and date
---

# Staleness

## The trap

An entry captures a fact at write time: the prod database is on Postgres 14, the deploy command is `make ship`, the API key lives in vault path X. Months pass. The database moves to Postgres 16, the deploy command becomes `./deploy.sh`, the vault path changes. The entry doesn't move. Retrievals continue to surface the old answer.

## Why it's tempting

When the entry was written, it was true. Updating it requires noticing it has gone stale, which requires reading it again with current eyes -- the exact opposite of how KBs are normally used (read once, trust thereafter). Staleness is the default unless something pushes against it.

## The cost

Wrong answers given with KB-backed confidence. A reader retrieves the entry, sees authoritative-looking content, follows it, and hits the wall of a real environment that no longer matches. The failure mode is worse than no entry at all -- no entry means the reader investigates current state; a stale entry skips the investigation.

The cost compounds: each stale entry erodes trust in every other entry. Once a KB is known to be unreliable, retrieval gets cross-checked manually, and the KB's value collapses.

## The fix

Three habits that hold the line.

Cite source and date inline for any fast-changing state. "As of 2026-04, the deploy command is X (see ops/deploy.md, last verified 2026-05-22)." A reader sees the date and weighs it.

Verify before recommend for any retrieved fact about current state -- one quick check (run the command, read the config file, hit the endpoint) before quoting the KB.

Periodic sweeps. Once a month or once a quarter, walk the entries most likely to drift (infra, tooling, credentials, third-party APIs) and update or delete.

## A recognizable example

An entry says "use `npm run build` to produce the bundle." The repo's package.json now defines `build:prod` and `build:dev` and no longer has `build`. Anyone following the entry hits an error. The fix at retrieval time is a 5-second check of package.json before recommending; the structural fix is dating the entry and reviewing it on a cadence.
