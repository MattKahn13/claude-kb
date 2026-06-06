---
name: handoff-and-shared-use
description: Balancing LLM-optimized density with human readability, and how shared-use KBs fail.
---

# Handoff and Shared Use

A personal-wiki has one writer and one reader (plus Claude). A company wiki almost always has multiple writers, multiple human readers, and Claude. That changes the editorial problem. The format that works best for an LLM is not the format that works best for a human skimming during onboarding, and the wiki has to make a choice about which audience is primary.

## The tension

LLM-optimized writing favors frontmatter, atomic bullets, terse routing, and a high density of named concepts. Humans skimming for context favor prose, narrative arc, examples in context, and gentler density. A document optimized hard for one audience disserves the other.

## The heuristic

Write for the LLM as the primary consumer. Humans can still skim LLM-optimized prose -- the entries in this very wiki are an existence proof -- but a Claude session cannot fairly extract structure from narrative-only writing. Frontmatter, headings that mean what they say, and atomic claims survive the round-trip through context windows. Long unstructured paragraphs do not.

The exception: when an entry is *primarily* a human-facing artifact. An onboarding doc for new team members. A pitch deck companion. A README for an external collaborator who will read it once and move on. Those get their own home (usually a top-level `OVERVIEW.md` or a `human-docs/` directory) and stay narrative-first.

## When to add a human-only overview

Three triggers. A new contributor is being onboarded and needs a single document that orients them before they touch the structured entries. An external stakeholder needs to read a slice of the KB and the structured form is unfair to ask of them. The KB has grown enough that even a returning contributor needs a refresher on its shape.

The overview document is a wrapper, not a duplicate. It points into the structured entries rather than restating their content, which keeps it cheap to maintain and prevents drift between the narrative and the source.

## Sharing the KB with teammates

Read access versus write access is the first question. Many company wikis benefit from broad read access (everyone in the team can consult the methodology) but narrow write access (a small group owns the editorial bar). The asymmetry is healthy. A wiki that anyone can edit drifts within a quarter.

One person owns the editorial bar, or the bar disappears. That ownership is not glamorous -- it is reviewing pull requests, enforcing the frontmatter convention, kicking back entries that conflate methodology with playbooks, and keeping the trigger registry consistent. It can rotate, but at any given time someone has the responsibility.

## Onboarding a new contributor

Point them at four files in order: `01-what-it-is.md` so they know what kind of artifact they are joining, `02-methodology-vs-playbooks.md` so they file new entries correctly, the manifest so they understand routing, and the editorial-bar entry so they know what will get kicked back in review. That is enough to start contributing usefully. Everything else can be learned through the actual work.

## Why team KBs fail

Almost every team KB that dies, dies for the same reason: too many writers, no editorial discipline. The KB starts as a curated knowledge base, slowly turns into a wiki of half-finished drafts, and ends as a graveyard of stale entries that no one trusts. The first stale entry that survives review is the inflection point. After that, contributors notice that quality is not enforced, stop investing in their own entries, and the slide accelerates.

The defense is small and unglamorous: an owner, a review cadence, and a willingness to reject entries that do not meet the bar. With those three, the KB compounds. Without them, no amount of structure saves it.
