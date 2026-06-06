---
name: chronological-organization
description: Organizing entries by date written -- a journal, not a KB -- slot semantically at write time
---

# Chronological Organization

## The trap

Entries land in folders named by date: `2026-04/`, `2026-05/`, `notes-jan/`. Or they accumulate in one long file ordered by when they were added. The KB looks like a journal -- everything is there, but finding anything requires remembering when you wrote it.

## Why it's tempting

Date-stamping is the path of least resistance. At write time, "now" is the only fact you know for certain about the entry. Picking a semantic location requires deciding what the entry is about, which is harder than dropping it in today's folder.

## The cost

Retrieval breaks. A reader looking for "how we handle webhook retries" has to either scan every date folder or run a full-text search across the KB. The folder structure carries no signal. The index, if there is one, becomes a timeline rather than a map.

Worse, related entries scatter. The webhook-retry entry from April and the webhook-signature entry from June live in different folders and never meet. A semantically organized KB would have surfaced them together; the chronological KB hides the connection.

## The fix

Slot at write time. Before saving, decide what topic the entry serves, and put it in the folder for that topic. If no folder fits, that's a signal -- either the KB needs a new section, or the entry doesn't belong in the KB at all.

Date metadata still matters for staleness checks, but it goes in the frontmatter (`last_verified: 2026-05-22`), not in the directory path. The path encodes meaning; the metadata encodes time.

For genuinely time-series content -- session logs, daily standups, weekly digests -- a chronological folder is correct. But those are journals, not KB entries. Keep them separate, and don't let the journal pattern leak into the KB.

## A recognizable example

A folder `notes/2026-04/` containing `auth-thoughts.md`, `db-migration.md`, `client-feedback.md`. Three months later, nobody can find any of them. The fix: move `auth-thoughts.md` to `auth/`, `db-migration.md` to `infra/migrations/`, `client-feedback.md` to wherever client feedback lives (or out of the KB into a CRM). The April folder gets deleted.
