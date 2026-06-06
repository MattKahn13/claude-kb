---
name: self-modification
description: Confidence x risk gate decides auto-commit vs surface-for-approval vs hold for KB edits.
---

# Self-Modification

A KB that only its operator can edit will not improve fast enough. A KB that Claude can edit freely will drift, contradict itself, or quietly delete things the operator depended on. The self-modification gate is the middle path: Claude can edit, but only inside a bounded confidence-by-risk envelope, and every change is auditable and revertible in one step.

## Confidence (axis 1)

How sure are we this change is correct?

- **High**: three or more corroborating instances of the pattern, OR an explicit statement from the operator, OR a purely mechanical change (rename, typo, broken link, dead file removal).
- **Low**: a single observation, an ambiguous source, or a contested inference where the operator's stated preference and the recent evidence disagree.

There is no middle "medium" tier on purpose. If you can't decide between high and low, treat it as low. Sandbagging confidence is cheap; over-claiming it pollutes the KB.

## Risk (axis 2)

How much damage does this change do if it's wrong?

- **Low**: a new entry in an existing facet, a refinement of an existing entry's wording, an additive trigger keyword, a new cross-link.
- **Medium**: splitting an entry into two, merging two entries, moving an entry between subdirs, replacing example text.
- **High**: creating a new top-level facet, archiving or deleting an entry, renaming a `name` slug, editing anything inside `anti-patterns/` or `methodology/`, editing the `routes_to` field of a trigger.

`anti-patterns/` and `methodology/` are high-risk by definition because they govern Claude's behavior at the floor level. A wrong edit there reshapes every session.

## The decision matrix

- **High confidence + low/medium risk -> auto-commit.** The change happens, the log is updated, and the operator sees it in `ops/recent-changes.md` next time they open the KB.
- **High risk, regardless of confidence -> surface for approval.** The change is staged (commit message and diff) but not applied until the operator confirms.
- **Low confidence -> hold or surface, never auto-commit.** If the observation is interesting but thin, log it in `ops/open-questions.md` for the next pass.

## The audit trail

Every auto-commit appends one line to `ops/recent-changes.md`:

```
2026-01-15 a1b2c3d  add workflows/response-length.md (terse default for bug fixes)
```

Timestamp, short sha, one-sentence summary. The log is the audit. If the operator skims it weekly and nothing surprising is there, the gate is working. If something surprising is there, one command reverts it.

## One-step revert

`/kb-revert <sha>` reverts the named commit and force-pushes the result. The blast radius is bounded because each auto-commit is one small change to one or two files. Reverting a bad capture does not unwind anything else.

## Why this is safe

Three reasons. First, git is the ground truth: every state is reproducible, every change is diffable. Second, edits are atomic: one capture, one commit, one diff to review. Third, the audit trail is one file long: `ops/recent-changes.md` is the only place the operator has to look to know what happened. The gate is conservative on purpose; the cost of over-caution is one extra approval click, the cost of under-caution is silent KB drift.
