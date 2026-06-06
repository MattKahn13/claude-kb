---
name: what-it-is
description: A personal operating KB is a per-user always-on context layer Claude reads at session start.
---

# What a Personal Operating KB Is

A personal operating knowledge base is a small, file-backed repository of facts, preferences, and rules about a single user that Claude reads at the start of (and during) every session. It is not project documentation, and it is not a journal. It is the layer of context that would otherwise live in the user's head and have to be repeated, session after session, until both parties get tired.

## The problem it solves

Without a personal KB, three failure modes recur. Claude rediscovers preferences from scratch every session ("what testing framework do you use?", "how formal should this email be?"). The user repeats the same context every session, or stops bothering and accepts worse output. Behavior drifts between sessions because nothing is anchored: a stylistic choice that was made on Monday is gone by Friday.

A personal KB writes those answers down once, in a form Claude can consult on demand, so the rediscovery loop stops.

## How it differs from project docs

Project docs (`README`, `CLAUDE.md` inside a repo, architecture notes) live with the code and serve every contributor to that project. They describe the project. A personal KB describes the operator. It travels with the operator across every project they touch, including private notes, side projects, and one-off tasks that have no repo at all.

## How it differs from Claude's built-in memory

Claude's built-in memory (auto-memory, conversation summaries) is opaque, capped, and not portable. You cannot grep it, branch it, share a subset of it with a teammate, or revert a bad entry. A file-based KB is the opposite on every axis: auditable (it is just text), versioned (git), branchable (try a new convention on a branch before merging), portable (clone it on a new machine), and selectively loadable (the manifest decides what enters context, not a black box).

## Concrete shape

A developer who always uses pytest with a specific fixture pattern wants Claude to default to that without being told. The KB has a `workflows/testing.md` entry: "default to pytest, use the `tmp_path` fixture for filesystem tests, never use `unittest.TestCase` subclasses." A trigger on the keyword `test` surfaces it. Next session, Claude writes tests in the right shape without being asked.

That is the whole pitch: rediscovery becomes lookup.
