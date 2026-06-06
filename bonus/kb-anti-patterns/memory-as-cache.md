---
name: memory-as-cache
description: Storing info that can be re-derived cheaply -- git history, file paths, code patterns -- wastes the KB
---

# Memory as Cache

## The trap

The KB becomes a cache of facts the system can already retrieve from primary sources. "The auth module is in `src/auth/`." "We added rate limiting in commit abc123." "The User class has fields name, email, created_at." All true; all available in seconds from grep, git log, or reading the file.

## Why it's tempting

These facts feel KB-shaped. They're discrete, named, retrievable. Writing them down feels like building institutional memory. The system also writes them naturally during conversation, and capturing what just came up is easier than deciding whether it deserves capture.

## The cost

Two costs. First, the cached fact goes stale the moment the underlying source changes -- the auth module moves, the commit gets rebased, the User class adds a field. Stale cache entries are worse than no entry (see staleness).

Second, KB entries compete for retrieval attention. A KB full of derivable facts dilutes the signal of the entries that genuinely encode judgment, methodology, or hard-won lessons. The reader scrolls past four cache entries to find the one entry that says something the source code doesn't.

## The fix

Apply the deletion test: if removing the entry wouldn't change a reader's behavior, don't write it. For cached facts, the test almost always fails -- the reader could re-derive the fact in less time than it takes to retrieve the entry.

What does belong in the KB: the reason something is the way it is, the constraint that explains a choice, the lesson from a failure, the pattern that recurs across cases. Not what; why. Not the structure of the User class, but the reason `email` is the foreign key everywhere instead of `id`.

## A recognizable example

Entry titled "Database tables." Contents: a list of table names and columns. This is `\d` in psql or one query against information_schema. Delete the entry. Replace it, if anything, with "why we denormalized the events table" -- a paragraph capturing the constraint and the tradeoff, which the schema itself cannot tell you.
