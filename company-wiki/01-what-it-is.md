---
name: what-it-is
description: A company wiki is a KB about a product, team, or business -- not a person.
---

# What a Company Wiki Is

A company wiki is a file-backed knowledge base scoped to a product, a team, or a business unit. It captures playbooks, methodology, systematic issues, and recurring entities (clients, products, market segments, target companies, vendors). Claude reads it the same way it reads a personal-wiki: through a manifest at session start, with deeper entries loaded on demand. The difference is the subject. A personal-wiki captures a single operator. A company wiki captures the work itself.

## When to spin one up

Three signals tend to arrive together. A project crosses a size where one person's head no longer holds all the relevant context. Multiple Claude sessions converge on the same domain and keep re-deriving the same conclusions. A handoff -- between humans, between Claude sessions, or between humans and Claude -- needs durable artifacts that survive the people involved.

If none of those signals are present, a `docs/` folder inside the relevant repo is usually enough. The company wiki earns its complexity when the same questions get asked across weeks or contributors and the answers need a stable home.

## How it differs from a personal-wiki

A personal-wiki is keyed to one operator's preferences, vocabulary, and anti-patterns. It travels with that person across every project they touch. A company wiki is keyed to a domain. It stays put when contributors rotate in and out, and a new contributor inherits the accumulated knowledge by reading it.

## How it differs from a codebase's docs

A repo's `docs/` directory serves contributors of that specific code: setup, architecture, API reference. The company wiki sits one altitude higher. It serves anyone working in the domain, whether or not they touch the code -- customer success, ops, the partner managing the engagement, the Claude session running diligence. When a single domain spans multiple repos plus non-code work (client comms, contracts, market research), the wiki is where the through-line lives.

## Concrete framings

A SaaS company's customer-success team running structured diligence on every new account. An agency onboarding e-commerce clients through a repeatable intake and discovery process. A private-equity firm tracking diligence and ongoing observations across every portfolio target. In each case the operators rotate, the work repeats with variation, and the lessons from one engagement should benefit the next.

That is the unit of value: a domain where the same patterns recur and the next iteration should not have to rediscover them.
