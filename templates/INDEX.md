---
name: templates-index
description: Copy-pastable artifacts for wiring a claude-kb fork into your Claude Code setup.
---

# Templates

Drop-in artifacts. Each file is real, working code or markup -- copy, adjust placeholders, wire in.

## Hooks (Python)

- `SessionStart-loader.py` -- prints `manifest/INDEX.md` + every `anti-patterns/**/*.md` to stdout at session start. Reads `CLAUDE_KB_ROOT`; no-ops if unset.
- `UserPromptSubmit-router.py` -- scans the submitted prompt for keywords from `triggers/registry.yaml` and surfaces matched entries. Requires PyYAML.
- `Stop-reminder.py` -- one-line nudge to capture lessons via `/lesson` before the session ends.

## Slash commands

- `slash-command-lesson.md` -- drop at `.claude/commands/lesson.md` to enable `/lesson <facet> <symptom> | <cause> | <fix>`.
- `slash-command-kb-load.md` -- drop at `.claude/commands/kb-load.md` to enable `/kb-load <path>`.

## Config

- `settings.json.snippet` -- valid JSON showing how to register the three hooks and set `CLAUDE_KB_ROOT`.

## KB scaffolding

- `manifest-INDEX.md.template` -- skeleton routing manifest with task-signal table.
- `entry.md.template` -- single-entry skeleton (frontmatter + rule / **Why:** / **How to apply:** body).
- `triggers-registry.yaml.template` -- registry schema with two worked examples and inline comments.
- `README.md.template` -- top-level README skeleton for a forked KB.
