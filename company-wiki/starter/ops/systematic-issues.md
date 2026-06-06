---
name: systematic-issues
description: The pattern tracker. Log observations here; promote to methodology or playbooks when patterns recur.
---

# Systematic Issues

This file is the holding pen for observations that *might* be patterns. New observations land here with status `open` and a tentative root-cause hypothesis. Recurrences increment the count and refine the hypothesis. When an entry hits three occurrences (or one severe), it gets promoted to a methodology or playbook update and the status flips to `promoted`.

Schema and lifecycle: see `[[company-wiki/04-systematic-issues-tracker]]`.

Review cadence: monthly is usually enough. The editorial owner walks the list, decides what to promote, what to keep open, and what to abandon.

## Template

Copy this shape for new entries:

```yaml
- id: <short-stable-slug>
  first_observed: <YYYY-MM-DD>
  occurrences: 1
  last_observed: <YYYY-MM-DD>
  hypothesis: >
    <Current best guess at the root cause. Revisable. First version is
    usually wrong and that is fine.>
  status: open   # open | promoted | resolved | abandoned
  # promoted_to: <path/to/methodology-or-playbook-entry.md>   # when status == promoted
```

## Illustrative example (synthetic -- replace or delete)

The entry below is an example to show the shape. It does not refer to any real engagement and should be removed or replaced when you start logging real observations.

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
```

## Active issues

(Empty -- add entries as you observe them.)
