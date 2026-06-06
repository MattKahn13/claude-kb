---
name: skills-system
description: What a skill is, how Claude Code selects one, and when to write a skill vs a plain prompt
---

# The Skills System

A skill is a markdown file with YAML frontmatter that gets loaded into Claude's context by the `Skill` tool. The frontmatter carries two fields the harness actually uses: `name` (the slug Claude invokes) and `description` (the one-liner the model reads when deciding whether the skill applies). The body is freeform markdown -- workflow steps, code patterns, decision rules, anti-patterns. Whatever you put in the body becomes instructions Claude follows when the skill fires.

## How Claude picks a skill

At conversation start the harness shows Claude a list of available skills with their `name` and `description`. Claude does not read the body unless it invokes the skill. So the description is the entire selection signal -- if it's vague or generic, Claude either misses the skill on tasks it should fire on, or fires it on tasks it shouldn't. The description should name the trigger conditions concretely: "Use when X. Do NOT use when Y." A description like "helps with code" gets ignored; a description like "Use when the user asks to refactor a React component or extract shared logic from JSX files" gets selected reliably.

## Autoload vs invoke

Two loading modes coexist. Autoload happens at session start via a SessionStart hook -- the harness reads a file (usually a manifest) and injects it directly into the system prompt. This is the right pattern for always-on rules and routing tables. Invoke happens at runtime: Claude reads the skill list, calls the `Skill` tool with a name, and the body becomes part of the conversation. Autoload is for floor-level context every session needs; invoke is for the long tail of task-specific knowledge that would bloat the system prompt if loaded eagerly.

## Priority order

When instructions conflict, the order is: explicit user instructions in the current message > skill body > system defaults. A skill cannot override a direct user instruction in the turn it fires on. This matters when designing skills -- write them as defaults the user can override, not as immutable rules.

## Where skills live

Three locations. Built-in skills ship with the harness or a plugin and appear automatically. Plugin skills come from installed plugins and are namespaced (`plugin:skill-name`). User-defined skills live in `~/.claude/skills/<name>/SKILL.md` (global) or `.claude/skills/<name>/SKILL.md` (per-project). Per-project skills override global ones with the same name.

## When to write a skill vs just a prompt

Write a skill when the same instructions need to fire on more than one task and you want Claude to discover them without your reminding. Write a prompt (or a slash command) when the instructions are for a one-off or when you'll always invoke them explicitly. A skill earns its keep when (a) the pattern recurs, (b) the trigger conditions can be described in a clean one-liner, and (c) the body is dense enough that re-typing it as a prompt would be tedious. If the trigger condition is fuzzy, prefer a slash command -- the user signals intent by typing the slash, and you don't pay the selector-noise cost of another fuzzy description in the catalog.
