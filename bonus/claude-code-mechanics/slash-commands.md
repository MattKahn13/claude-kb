---
name: slash-commands
description: What slash commands are, when to write one, and the $ARGUMENTS pattern
---

# Slash Commands

A slash command is a markdown file at `.claude/commands/<name>.md` (project) or `~/.claude/commands/<name>.md` (global). It becomes invokable in the chat as `/<name>`. When the user types the slash, the harness reads the file body and submits it to Claude as the user's prompt for that turn. The body is plain markdown -- Claude reads it as instructions exactly the way it would read a typed prompt.

## When to write one

Three signals justify a slash command. First, you keep typing the same prompt -- "summarize this PR by section," "load the diligence checklist for a new target," "draft a release note from the last 10 commits." Second, you want structured capture -- a command like `/lesson` that walks Claude through a fixed template ensures the output goes into the right file with the right shape every time. Third, you want to trigger a KB load explicitly rather than rely on the keyword router -- `/load-deal-target projectatlas` is more reliable than hoping a hook fires.

Slash commands are lower ceremony than skills. A skill needs a description good enough for the selector to pick it up on the right tasks; a slash command needs no selector signal because the user types the slash. If a task has a clear name and you'll always invoke it explicitly, a slash command is the right shape. If a task should fire automatically based on context, a skill is the right shape.

## The $ARGUMENTS pattern

Slash commands can take arguments. Everything the user types after the slash and command name gets substituted into the command body wherever `$ARGUMENTS` appears. For example, `.claude/commands/review.md`:

```markdown
Review the pull request at $ARGUMENTS. Focus on correctness bugs and stale comments. Post findings as a single summary -- do not open inline PR comments unless I ask.
```

The user types `/review https://github.com/org/repo/pull/123` and Claude receives the full body with the URL substituted in. If no arguments are passed, `$ARGUMENTS` becomes the empty string -- write the command body to degrade gracefully (e.g., "if no PR URL was passed, ask me for one").

## How Claude reads the body

The command body is treated as the user's turn. Anything that would work as a prompt works in a command: tool-call instructions, references to files, multi-step plans, "do X then Y then Z." Claude does not see metadata distinguishing a slash-command prompt from a typed prompt, so write the body the way you'd write the prompt to a coworker. Avoid telling Claude "this is a slash command" -- it doesn't matter and it wastes tokens.

A useful pattern: have the command body reference a longer instruction file rather than inline the instructions. The command stays small and editable; the heavy logic lives in a skill or a checked-in markdown file the command tells Claude to read.
