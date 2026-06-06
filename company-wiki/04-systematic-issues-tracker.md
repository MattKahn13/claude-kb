---
name: systematic-issues-tracker
description: The engine that converts one-off issues into pattern recognition, with explicit promotion criteria.
---

# The Systematic Issues Tracker

The systematic-issues tracker is the single file (or small directory) in the wiki where every observation that *might* be a pattern gets logged. It sits between raw observation and methodology. Its job is to force explicit pattern recognition: an issue that recurs gets noticed, an issue that does not recur stays isolated, and the promotion of a pattern to methodology happens with evidence rather than vibes.

## Schema for each issue

Each entry carries the same fields. The fields exist to make the lifecycle auditable, not to be exhaustive.

- `id`: a short stable slug used to reference the issue from other entries.
- `first_observed`: the date the issue was first logged.
- `occurrences`: a count, and ideally a list of dates the issue recurred.
- `last_observed`: the most recent recurrence.
- `hypothesis`: the current best guess at the root cause. Revisable. The first version is usually wrong and that is fine.
- `status`: one of `open`, `promoted`, `resolved`, `abandoned`.
- `promoted_to`: when status is `promoted`, the path to the methodology or playbook entry that absorbed the lesson.

## Lifecycle

A new observation gets logged as `open` with a count of 1 and a tentative hypothesis. If the same pattern recurs, the entry gets its occurrence count incremented and its hypothesis refined. When the entry hits three occurrences (or one occurrence severe enough to warrant immediate action), it is promoted: a methodology or playbook entry is created or edited to absorb the lesson, and the tracker entry status flips to `promoted` with a link to the destination. When the underlying cause is removed -- a process change, a tooling fix, a contract clause -- the entry moves to `resolved`. When a hypothesis turns out to be wrong and the pattern dissolves on further evidence, the entry moves to `abandoned` with a brief note on why.

## Concrete shape

```yaml
issues:
  - id: scope-creep-in-quotes
    first_observed: 2026-01-15
    occurrences: 5
    last_observed: 2026-04-22
    hypothesis: >
      Quotes written before discovery is complete tend to absorb 20-40%
      additional scope mid-engagement.
    status: promoted
    promoted_to: methodology/quoting-after-discovery.md

  - id: onboarding-form-skipped
    first_observed: 2026-03-02
    occurrences: 2
    last_observed: 2026-04-30
    hypothesis: >
      Clients who book before completing the intake form arrive at kickoff
      missing context the team relies on.
    status: open
```

## Why this beats one big methodology doc

The alternative -- jamming every observation directly into methodology -- fails three ways. It conflates isolated incidents with real patterns, because everything that gets logged feels load-bearing. It makes the methodology file unrevisable, because every edit looks like challenging a principle. It hides the evidence trail: by the time something is in methodology there is no record of how often the underlying pattern was actually observed.

The tracker fixes each of those. Isolated incidents stay isolated until they prove they recur. Recurring ones get promoted with a visible occurrence count attached to the change. The full history of an issue -- from first observation to promotion to eventual resolution -- is auditable in one place. A reviewer looking at a methodology entry six months later can trace it back to the observations that produced it.

## Anti-patterns

The tracker becomes a complaint log when entries get added without a hypothesis and never get revisited. The tracker becomes irrelevant when promotion never happens -- entries pile up at high occurrence counts but no one promotes them, and the team keeps re-deriving the same lessons. Both failures share a root cause: no one owns the tracker. Assign an owner and a review cadence (monthly is usually enough) and both failures disappear.
