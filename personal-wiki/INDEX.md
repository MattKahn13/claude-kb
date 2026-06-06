---
name: personal-wiki-index
description: How to build a personal operating KB for Claude -- always-on user context, self-improving via a gated loop.
---

# Personal Wiki

The personal-wiki pillar describes how to build a per-user, always-on context layer for Claude: a file-backed knowledge base that captures preferences, anti-patterns, vocabulary, and workflows so Claude does not have to rediscover them every session, and so the operator does not have to repeat themselves.

## Entries

- `[[01-what-it-is]]` -- What a personal operating KB is, and how it differs from project docs and Claude's built-in memory.
- `[[02-architecture]]` -- Directory layout, frontmatter conventions, cross-linking, with an ASCII tree.
- `[[03-tier-loading]]` -- Four-tier model: always-on routing floor, on-demand catalog, triggered entries, deep references.
- `[[04-triggers-and-routing]]` -- The keyword/regex registry pattern, cross-KB `routes_to`, and the self-adapting loop.
- `[[05-improvement-loop]]` -- Observe, distill, write, wire, reuse: the five-step cycle that keeps the KB compounding.
- `[[06-lesson-capture]]` -- The slash-command capture pattern that keeps per-capture friction below the threshold of "skip it."
- `[[07-self-modification]]` -- The confidence x risk gate governing auto-commit vs surface-for-approval vs hold.
- `[[08-editorial-bar]]` -- Atomic, sourced, specific, revisable: the four properties every entry must satisfy.

## Starter

`starter/` is a fork-ready empty KB skeleton. Copy it, fill in the `<placeholders>` in `starter/CLAUDE.md`, and start capturing. The methodology entries in `starter/methodology/` are intentionally empty; copy them in from entries 05-08 above when you fork.
