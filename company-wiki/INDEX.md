---
name: company-wiki-index
description: How to build a product/team/business KB for Claude
---

# Company Wiki -- Index

The company-wiki pillar covers how to build a knowledge base scoped to a product, team, or business -- not to a single operator. It captures the methodology, playbooks, recurring entities (clients, products, targets), and the systematic-issues loop that turns one-off observations into pattern recognition. Use it when a single domain spans multiple contributors, multiple Claude sessions, or multiple repos and someone needs the through-line to live in a durable place.

## Entries

- [`01-what-it-is.md`](01-what-it-is.md) -- What a company wiki is, when to spin one up, how it differs from a personal-wiki and from a codebase's docs.
- [`02-methodology-vs-playbooks.md`](02-methodology-vs-playbooks.md) -- The principle/process distinction, why they live in separate directories, and the anti-pattern of conflating them.
- [`03-improvement-loop-in-product.md`](03-improvement-loop-in-product.md) -- Observe, distill, write, wire, reuse, applied to a product or service; where the signals come from and where the loop breaks.
- [`04-systematic-issues-tracker.md`](04-systematic-issues-tracker.md) -- The schema, lifecycle, and promotion criteria for converting one-off issues into methodology updates with evidence.
- [`05-client-or-domain-entries.md`](05-client-or-domain-entries.md) -- Structuring per-entity directories (clients, targets, accounts, products) with a consistent shape and an archive convention.
- [`06-handoff-and-shared-use.md`](06-handoff-and-shared-use.md) -- LLM density vs human readability, who owns the editorial bar, and why team wikis fail when they do.

## Starter

A fork-ready empty skeleton lives at [`starter/`](starter/). Copy it, rename `clients/` to whatever your domain calls its recurring entities, fill in `CLAUDE.md` with your domain and editorial owner, and start logging into `ops/systematic-issues.md`.
