---
name: claude-code-mechanics-index
description: "Explainers for Claude Code building blocks: skills, hooks, MCP, slash commands, settings.json"
---

# Claude Code Mechanics -- Index

Deeper features of the Claude Code harness that casual users tend to miss. Each entry stands alone; read in any order.

- [skills-system.md](skills-system.md) -- what a skill is, how Claude selects one, autoload vs invoke, when to write a skill vs a plain prompt
- [hooks.md](hooks.md) -- SessionStart, UserPromptSubmit, Stop, PreToolUse; copy-pasteable settings.json wiring
- [slash-commands.md](slash-commands.md) -- markdown files in `.claude/commands/`, the `$ARGUMENTS` pattern, when to use one instead of a skill
- [mcp.md](mcp.md) -- Model Context Protocol servers, stdio vs HTTP transports, common auth and restart gotchas
- [settings-json.md](settings-json.md) -- the four sections (permissions, hooks, env, mcpServers), global vs project merge behavior
