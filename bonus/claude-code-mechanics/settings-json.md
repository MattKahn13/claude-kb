---
name: settings-json
description: The settings.json file -- where it lives, the four sections, and a concrete snippet for each
---

# settings.json

`settings.json` is where you configure the Claude Code harness. Two locations are read and merged: `~/.claude/settings.json` (global, applies to every project) and `.claude/settings.json` (per-project, overrides global on conflicts). A third file, `.claude/settings.local.json`, is conventionally gitignored and holds machine-specific overrides you don't want to commit.

Four sections do real work: `permissions`, `hooks`, `env`, and `mcpServers`.

## permissions

Controls which tool calls require a prompt to the user. Two lists: `allow` (auto-approve) and `deny` (auto-reject). Each entry is a tool name with optional argument matching. The harness checks `deny` first, then `allow`, then falls back to prompting.

```json
{
  "permissions": {
    "allow": [
      "Bash(git status)",
      "Bash(git diff:*)",
      "Bash(git log:*)",
      "Read",
      "Grep",
      "Glob"
    ],
    "deny": [
      "Bash(rm -rf:*)",
      "Bash(git push --force:*)"
    ]
  }
}
```

Patterns use `:*` to match any arguments after a prefix. The model the harness uses for prompts is opt-in for write operations by default -- you'll be prompted on first use of unfamiliar commands. Move the common ones to `allow` once you've seen them and trust them; this is the single highest-leverage tuning for reducing interruptions.

## hooks

Lifecycle hooks that run shell commands at SessionStart, UserPromptSubmit, Stop, PreToolUse, and a few others. See `hooks.md` for the full pattern.

```json
{
  "hooks": {
    "SessionStart": [
      { "matcher": "*", "hooks": [{ "type": "command", "command": "python ~/.claude/hooks/session_start.py" }] }
    ]
  }
}
```

## env

Environment variables exported into every tool call the harness runs. Use this for API keys, model overrides, or feature flags the hooks and MCP servers depend on.

```json
{
  "env": {
    "ANTHROPIC_MODEL": "claude-opus-4-7",
    "EDITOR": "code --wait"
  }
}
```

Secrets in `env` end up in the file on disk -- prefer `~/.claude/settings.local.json` for anything sensitive, and gitignore it. For project-shared secrets, reference an env var that's set in the user's shell (`${MY_API_KEY}`) rather than hardcoding the value.

## mcpServers

MCP server wiring -- stdio or HTTP. See `mcp.md` for transport details and gotchas.

```json
{
  "mcpServers": {
    "gmail": {
      "type": "stdio",
      "command": "node",
      "args": ["/path/to/gmail-mcp/dist/index.js"]
    }
  }
}
```

## Merge behavior

Global and project settings are merged section-by-section. Within a section, project values override global on key conflicts. Arrays (like `permissions.allow`) are concatenated, not replaced -- so a project can extend the allowlist without restating the global rules. If you need to remove a global allowlist entry for a specific project, the cleanest move is to demote it to global-prompt and re-add it project-by-project rather than fighting the merge.
