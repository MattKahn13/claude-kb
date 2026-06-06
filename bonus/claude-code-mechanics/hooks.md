---
name: hooks
description: The four Claude Code lifecycle hooks that matter most, with a copy-pasteable settings.json snippet
---

# Hooks

Hooks are shell commands the harness runs at defined points in the conversation lifecycle. They let you inject context, intercept tool calls, and run end-of-session logic without modifying Claude itself. Four events cover almost every real use.

## SessionStart

Fires once when the conversation begins, before Claude sees the first user message. The hook's stdout is injected into the system prompt. Use it to auto-load context that should be present every session -- a manifest, a routing table, always-on rules, the current date and project state. Keep the output small; this cost is paid on every turn for the whole session.

## UserPromptSubmit

Fires on every user message before Claude generates a response. Stdout is appended to the user's prompt. Use it for keyword-triggered loading -- scan the message for trigger words and pull the matching KB entries into context only when relevant. Also useful for light preprocessing (expanding shorthand, attaching git status, surfacing recent file changes).

## Stop

Fires after Claude's final response in a turn. Use it for reflection prompts (a reminder to capture a lesson, a nudge to commit), end-of-session bookkeeping, or notifications to other systems. Stop hooks can't change what Claude already said -- they're for what happens next.

## PreToolUse

Fires before any tool call. Receives the tool name and arguments on stdin. Can validate, modify the arguments, or deny the call entirely (exit nonzero with a message Claude sees). Use it for guardrails -- block writes outside a workspace, require confirmation for destructive shell commands, redact secrets from prompts before they hit an MCP server.

## settings.json wiring

A complete config wiring all four:

```json
{
  "hooks": {
    "SessionStart": [
      {
        "matcher": "*",
        "hooks": [
          { "type": "command", "command": "python ~/.claude/hooks/session_start.py" }
        ]
      }
    ],
    "UserPromptSubmit": [
      {
        "matcher": "*",
        "hooks": [
          { "type": "command", "command": "python ~/.claude/hooks/keyword_router.py" }
        ]
      }
    ],
    "Stop": [
      {
        "matcher": "*",
        "hooks": [
          { "type": "command", "command": "python ~/.claude/hooks/reflect.py" }
        ]
      }
    ],
    "PreToolUse": [
      {
        "matcher": "Bash",
        "hooks": [
          { "type": "command", "command": "python ~/.claude/hooks/bash_guard.py" }
        ]
      }
    ]
  }
}
```

The `matcher` field on PreToolUse is the tool name (or `*` for all). On the other three events `*` is the standard. Each hook script receives JSON on stdin describing the event, and its stdout becomes the injected context. Exit code 0 means proceed; nonzero on PreToolUse blocks the tool call. Hooks share no state between invocations -- if you need persistence, write to a file in `~/.claude/`.
