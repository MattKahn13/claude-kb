---
name: claude-kb-manifest
description: One-screen routing table for claude-kb. Read first.
---

# claude-kb Manifest

## What this is

A knowledge base teaching a Claude Code user how to build wikis Claude can grow with them, plus a working web-agent wiki to use directly. Written for Claude consumption first; humans secondarily.

## Routing by task signal

| Task signal | Read |
|---|---|
| New here, want to see what this enables | `use-cases/INDEX.md` |
| Want to build a personal wiki | `personal-wiki/INDEX.md` |
| Want to build a company/product/team wiki | `company-wiki/INDEX.md` |
| Need to scrape, automate a browser, drive an AI web UI | `web-wiki/manifest/INDEX.md` |
| Want to understand skills, hooks, MCP, slash commands | `bonus/claude-code-mechanics/INDEX.md` |
| Looking for a transferable workflow pattern | `bonus/transferable-patterns/INDEX.md` |
| About to commit a KB anti-pattern | `bonus/kb-anti-patterns/INDEX.md` |
| Need a hook script / slash command / settings snippet | `templates/INDEX.md` |
| Term unclear | `glossary.md` |

## Cold-start reading order

1. `use-cases/` (skim) -- motivation
2. `personal-wiki/01-what-it-is.md` through `05-improvement-loop.md` -- foundations
3. `personal-wiki/06-08` and `company-wiki/` as needed
4. `web-wiki/` when ready to use directly

## Convention

Entries use frontmatter (name, description). Cross-references are Obsidian-style `[[link]]`. Use `--` not em-dashes.
