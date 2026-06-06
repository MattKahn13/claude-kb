---
name: manifest-index
description: Routing floor. Top-level map of the KB; loaded every session.
---

# Manifest

This is the routing floor Claude reads at SessionStart. Keep it compact: one line per area, no deep content. The point is to know where to look, not to answer the question here.

## Areas

| Area | What lives here | Index |
|------|-----------------|-------|
| `anti-patterns/` | Behaviors Claude should always avoid. Loaded in full at SessionStart. | `[[anti-patterns/INDEX]]` |
| `style/` | Writing voice per audience (email tone, code comments, docs). | `[[style/INDEX]]` |
| `workflows/` | How to operate (ask vs act, terse vs comprehensive, when to plan). | `[[workflows/INDEX]]` |
| `vocabulary/` | Term and entity disambiguation. | `[[vocabulary/INDEX]]` |
| `context/` | Your projects, employers, ventures. | `[[context/INDEX]]` |
| `people/` | Recurring third parties (collaborators, clients). | `[[people/INDEX]]` |
| `methodology/` | How the KB itself works. | `[[methodology/INDEX]]` |
| `ops/` | Mutable state: change log, open questions. | -- |

## Triggers

See `triggers/registry.yaml` for the keyword/regex registry that surfaces entries on demand.

## Example rows to add

Replace these with rows that name the actual entries you care about. The manifest is your at-a-glance index; if you'd want to grep something, it belongs here.

- `style/email/INDEX.md` -- email voice per recipient class.
- `workflows/code-review.md` -- how thorough to be by default.
- `vocabulary/project-names.md` -- internal names -> repo paths.
