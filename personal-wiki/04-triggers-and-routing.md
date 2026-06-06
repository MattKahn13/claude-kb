---
name: triggers-and-routing
description: Keyword/regex registry surfaces Tier 3 entries and routes across sibling KBs.
---

# Triggers and Routing

The trigger registry is a YAML file mapping prompt patterns to entries that should be surfaced. It is the bridge between Tier 1 (always-on routing floor) and Tier 3 (specific entries). The registry is read at every user prompt by a hook; matching triggers cause their `loads` entries to be injected into context.

## Shape

```yaml
triggers:
  - id: writing-email
    description: User is drafting an email; load voice and recipient conventions.
    when:
      - keyword: "email"
      - keyword: "draft"
    loads:
      - style/email/INDEX.md
    routes_to: []

  - id: testing-code
    description: User is writing or fixing tests.
    when:
      - keyword: "test"
      - regex: "\\bpytest\\b"
    loads:
      - workflows/testing.md
    routes_to: []
```

`when` is an OR list of conditions: any match fires the trigger. `loads` is the list of entries to inject. `routes_to` names sibling KBs that should also be consulted (see below). `id` is stable; `description` is for humans.

## Why a registry beats relying on Claude

If routing lives in Claude's head ("remember to load `workflows/testing.md` when you see test-related prompts"), it is non-deterministic, unauditable, and forgotten the moment context gets crowded. Putting routing in a file makes it deterministic (the same prompt fires the same triggers every time), auditable (you can grep the registry), and revisable (a missed trigger is a one-line PR). It also separates concerns cleanly: the registry says *how* to route; the entries say *what* to know.

## Cross-KB routing

A personal KB rarely stands alone. The same operator might also maintain a company KB, a research KB, and a tooling KB. Rather than duplicating entries, the personal KB acts as the meta-router: its triggers name sibling KBs in `routes_to`.

```yaml
  - id: deploying-to-prod
    when:
      - keyword: "deploy"
      - keyword: "production"
    loads:
      - workflows/deploys.md
    routes_to:
      - company-wiki:ops/release-checklist
```

The hook that consumes `routes_to` knows how to resolve `company-wiki:` to the right path on disk. The personal KB stays small; the company KB stays company-scoped; cross-KB context arrives when relevant.

## The self-adapting loop

A routing miss is the most common form of KB feedback. Claude needed an entry that did not auto-fire; the operator noticed and surfaced it manually. That moment is the cue for `/kb-learn`: the operator (or Claude) captures "this prompt should have triggered that entry," and the capture proposes a registry edit.

Additive trigger changes (adding a new keyword to an existing trigger, adding a new trigger for an existing entry) are low risk and high confidence by default. They can auto-commit under the gate described in `[[methodology/self-modification]]` (see `07-self-modification.md`). Risky changes (deleting a trigger, renaming an `id`, editing `routes_to` to point at a different KB) surface for approval.

The result is a registry that improves by use. Every routing miss is one observation away from being fixed permanently, and the fix is one YAML line.
