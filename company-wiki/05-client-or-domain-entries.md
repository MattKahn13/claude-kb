---
name: client-or-domain-entries
description: How to structure recurring entities (per-client, per-product, per-target) without bloating the KB.
---

# Client, Product, and Domain Entries

Most company wikis accumulate one folder type that grows faster than any other: the per-entity folder. Per-client for an agency. Per-target for a PE firm. Per-product for a multi-product team. Per-account for customer success. The structure of these folders is where company wikis most often go wrong, because the volume is high and the discipline required is boring.

## One directory per entity

Each recurring entity gets its own directory under the relevant top-level folder (`clients/`, `targets/`, `products/`, `accounts/`). Inside each entity directory, a consistent file layout:

- `overview.md`: frontmatter plus a single paragraph summarizing what the entity is, when the relationship started, and current status. The file Claude reads first when the entity is mentioned.
- `notes.md`: a running log, dated entries, append-only in practice. Where raw observations land before they are distilled.
- `decisions.md`: discrete decisions made about or with the entity, each with a brief rationale. The "why we chose X" record that prevents re-litigating settled questions.
- Any entity-specific docs: a contract summary, a technical-integration spec, a market analysis. Whatever the work actually produces for this entity.

Consistency across entities is the load-bearing property. When every entity directory has the same shape, a Claude session asked about "the integration spec for entity X" knows exactly which file to read. When the shape varies per entity, every lookup becomes a hunt.

## Frontmatter status

Entity overview files carry a `status` field in frontmatter:

- `status: active` for current engagements.
- `status: archived` for entities the team no longer actively works with.

The trigger registry can filter on status so that routine sessions only load active entities, while a session explicitly asking about historical patterns can scan archived ones.

## When to archive

The criteria are domain-specific but the pattern is consistent. An agency archives a client when the engagement ends. A PE firm archives a target when the hold period closes or the deal dies. A customer-success team archives an account when it churns. A product team archives a product line when it is sunsetted.

Archiving is not deletion. The directory stays where it is, the status flips, and the entity stops appearing in default trigger results.

## Why archived entries stay in the repo

History is the most useful input to the next similar entity. The lessons learned during a closed engagement are exactly the lessons the next engagement needs, and they are best preserved in the original context that produced them rather than abstracted away into a methodology entry that lost the specifics. A diligence pattern that recurred across three closed deals is more credible -- and more actionable -- than the same pattern stated as principle with no examples to back it.

Deletion is rarely correct. The case for deletion is usually "the entity is sensitive and we don't want it referenceable," and the right answer there is access control on the repository, not destruction of useful history.

## Anti-pattern: the 2000-line dump

The failure mode that swallows company wikis: a single client (or target, or product) accumulates everything in one giant file because the contributor "didn't have time" to split it. The file grows, becomes unreadable, gets ignored, and the next contributor starts a parallel file. Now the entity has two sources of truth and neither is complete.

The fix is upstream. The per-entity structure has to be enforced from day one of the entity's relationship with the wiki. Once the dump exists, splitting it after the fact is a chore no one volunteers for.
