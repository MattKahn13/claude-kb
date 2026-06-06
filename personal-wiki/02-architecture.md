---
name: architecture
description: Directory layout, frontmatter conventions, and cross-linking for a personal operating KB.
---

# Architecture

A personal operating KB is a directory of markdown files plus a small YAML trigger registry. The directory names matter because they encode routing: when Claude (or a hook) decides what to load, it loads by directory role, not by guessing.

## Top-level layout

```
your-kb/
  manifest/
    INDEX.md           # routing floor, always loaded
  anti-patterns/       # behavioral floor, always loaded
    INDEX.md
    *.md
  style/               # writing voice, audience-specific tone
    INDEX.md
    email/
    code-comments/
  workflows/           # ask-vs-act, brief-vs-comprehensive calibration
    INDEX.md
    *.md
  vocabulary/          # term and entity disambiguation
    INDEX.md
    *.md
  context/             # user's projects, employers, ventures
    INDEX.md
    *.md
  people/              # recurring third parties (collaborators, clients)
    INDEX.md
    *.md
  methodology/         # how the KB itself works
    INDEX.md
    self-modification.md
    auto-commit-policy.md
  ops/                 # mutable state
    recent-changes.md
    open-questions.md
  triggers/
    registry.yaml      # keyword/regex -> entries to surface
```

## What each directory is for

`manifest/` holds the routing floor. Its `INDEX.md` is a compact one-liner-per-entry table that Claude reads at session start to know what exists and where. The manifest is small on purpose; it answers "where do I look?", not "what is the answer?".

`anti-patterns/` is the behavioral floor. Rules Claude should always respect, regardless of task: things like "never restate the request before answering" or "do not propose architectural rewrites in a bug-fix conversation." Every file here is loaded at session start. The directory is small by design; if it bloats, the always-on cost goes up.

`style/` captures writing voice: how the operator addresses different audiences. A `style/email/` subdir might have one entry per recipient class (clients, collaborators, cold outreach).

`workflows/` captures process preferences: when to ask before acting, when to write a plan first, how comprehensive a code review should be by default, whether to run tests before committing.

`vocabulary/` disambiguates terms and entities. "When the user says X, they mean Y." Includes person-name merges (two names for the same person), project codename to repo mapping, and so on.

`context/` describes the user's projects, employers, ventures. One entry per thing. This is the layer that's most often loaded by trigger rather than by default.

`people/` describes recurring third parties: collaborators the user drafts comms with, clients whose preferences differ from the default, friends with whom Claude often helps with messages.

`methodology/` is meta: how the KB itself works. The self-modification gate, the auto-commit policy, the lesson-capture protocol all live here. New operators read this first.

`ops/` is mutable state. `recent-changes.md` is the auto-commit log; `open-questions.md` is the queue of unresolved items.

`triggers/registry.yaml` is the keyword/regex registry that surfaces deeper entries on demand. See `04-triggers-and-routing.md`.

## Frontmatter convention

Every `.md` entry opens with:

```markdown
---
name: <kebab-case-slug>
description: <one-line, <=120 chars>
---
```

The `name` matches the filename minus `.md`. The `description` is what shows up in the manifest's routing table. Keep it scannable.

## Cross-references

Use Obsidian-style `[[link]]` syntax for KB-internal references: `[[anti-patterns/verbose-confirmations]]`. This survives renames better than full paths and is grep-friendly. Every subdirectory has its own `INDEX.md` listing its entries with one-liners, so a reader can drill from `manifest/INDEX.md` into any subdir without having to `ls` the filesystem.
