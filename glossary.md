---
name: glossary
description: Short definitions of the core terms used throughout claude-kb.
---

# Glossary

**Skill.** A self-contained markdown file (usually `SKILL.md`) that teaches Claude how to do one kind of task. A skill has frontmatter (name, description) and a body of instructions, examples, and references. Claude loads skills on demand based on the task at hand. Think of a skill as a focused playbook Claude can pick up and follow.

**Hook.** A small script the Claude Code harness runs automatically at specific lifecycle moments. Hooks live alongside your settings and let you inject context, log activity, or block actions without Claude having to ask. The four hooks used most in this KB:

- *SessionStart.* Fires once when a new conversation begins. Common use: load the manifest INDEX and any always-on knowledge so Claude has its bearings before the first message.
- *UserPromptSubmit.* Fires every time the user sends a message, before Claude sees it. Common use: keyword-trigger extra context (if the prompt mentions topic X, inject file Y).
- *Stop.* Fires when Claude finishes its turn. Common use: nudge Claude to capture a lesson, or run a verification script.
- *PreToolUse.* Fires before a specific tool call runs. Common use: guardrails (block writes to protected paths, warn before destructive commands).

**Manifest.** The top-level routing file (`manifest/INDEX.md`) Claude reads first. It maps task signals to the right subdirectory so Claude doesn't have to grep blindly. Good manifests fit on one screen.

**Trigger (registry).** A `triggers/registry.yaml` file listing keyword-to-file mappings. The UserPromptSubmit hook consults it and loads the matching entry when the user's prompt contains the keyword. This is how a KB stays small at session start but deep on demand.

**Lesson.** A captured observation -- usually "symptom, root cause, fix" -- written to the KB so the next session benefits. Lessons are the unit of growth: the KB improves one lesson at a time. Typically added via a slash command.

**Gate (confidence + risk).** A policy that decides whether the KB can self-modify (auto-commit a lesson) or must surface the change for human approval. High confidence + low risk passes the gate. Low confidence or high risk surfaces. The gate is what makes auto-update safe.

**Tier (always-on vs on-demand).** Knowledge loading has tiers. *Always-on* content (the manifest, anti-patterns, certain core rules) loads at every SessionStart. *On-demand* content loads only when a trigger fires or Claude follows a link. Tiering keeps the context window lean.

**Slash command.** A user-typed shortcut (e.g. `/lesson`) that invokes a skill or script. Slash commands are how you give Claude a verb that maps to a structured action -- capturing a lesson, loading a path, running verify.

**MCP (Model Context Protocol).** A standard for giving Claude tools and data sources beyond the built-ins. An MCP server exposes capabilities (read a database, call an API, drive a browser) and Claude talks to it through a uniform protocol. Most users encounter MCP as the thing that lets Claude touch a specific external system.

**Frontmatter.** The YAML block at the top of a markdown file between `---` fences. For skills it carries `name` and `description`; these are what Claude scans when deciding which skill to invoke. Treat frontmatter as the file's elevator pitch.

**Lifecycle events.** The named moments in a Claude Code session that hooks attach to: SessionStart, UserPromptSubmit, PreToolUse, PostToolUse, Stop, and a few others. Knowing the lifecycle is how you decide where a piece of automation belongs.
