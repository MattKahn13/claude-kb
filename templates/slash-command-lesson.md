---
description: Capture a lesson into the KB (facet | symptom | cause | fix)
---

Parse `$ARGUMENTS` as four pipe-separated fields:
`<facet> <symptom> | <root cause> | <fix>`

Where `<facet>` is one of the KB's top-level directories (style, workflows,
anti-patterns, methodology, etc.).

Steps:

1. Locate the right entry. Search `<KB_ROOT>/<facet>/` for an existing entry
   whose `description:` covers this symptom. If found, update it. If not,
   create a new entry with kebab-case slug derived from the symptom.

2. Body structure for a new entry:
   - Lead with the rule itself (one sentence).
   - `**Why:**` line with the root cause.
   - `**How to apply:**` line with when/where this rule kicks in.

3. Apply the confidence + risk gate (see methodology/self-modification.md):
   - High confidence + low/medium risk -> auto-commit.
   - High risk -> show the diff and wait for approval.
   - Low confidence -> hold.

4. On auto-commit, append a one-line entry to `ops/recent-changes.md`:
   `<ISO-date> <sha> <one-sentence summary>`

5. Report what you did: file path, action (created/updated), gate decision.
