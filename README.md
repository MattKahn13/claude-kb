# claude-kb

Techniques for power-using Claude and building knowledge bases it can grow.

## What this is

A knowledge base meant to be read by Claude, not by you. It teaches a casual Claude Code user how to build wikis that Claude can grow alongside them, and it ships a working web-agent wiki you can use as-is for scraping, browser automation, and LLM-in-loop research. Entries are written for LLM density first: short, structured, frontmatter-tagged, cross-linked. The primary consumer is your Claude. You skim; it reads.

## What's inside

```
claude-kb/
├── use-cases/        -- read first: PE-flavored worked examples
├── personal-wiki/    -- how to build a personal operating KB for Claude
├── company-wiki/     -- how to build a product/team/business KB
├── web-wiki/         -- a working web-agent skills library (scraping, browser automation, LLM-in-loop research)
├── bonus/
│   ├── claude-code-mechanics/   -- skills, hooks, MCP, slash commands, settings.json
│   ├── transferable-patterns/   -- workflow patterns that travel
│   └── kb-anti-patterns/        -- traps to avoid
├── templates/        -- copy-paste artifacts (hooks, slash commands, snippets)
├── manifest/INDEX.md -- routing table
└── glossary.md
```

## Start here: use cases

Open `use-cases/` first. These are worked examples (PE-flavored) showing what a Claude that has a real KB actually does for you. They are motivation, not instructions -- read them so you know what you're building toward, then come back here.

## Read these next

The five foundation entries, in order:

1. `personal-wiki/01-what-it-is.md`
2. `personal-wiki/02-architecture.md`
3. `personal-wiki/03-tier-loading.md`
4. `personal-wiki/04-triggers-and-routing.md`
5. `personal-wiki/05-improvement-loop.md`

After those you'll understand the model: tiered loading, keyword routing, the improvement loop that lets Claude amend its own KB under a confidence gate. Everything else in the repo is either an application of that model (`company-wiki/`, `web-wiki/`) or scaffolding for it (`templates/`, `bonus/`).

## How to use it day-to-day

Three tiers of commitment. Pick the lowest one that gets you what you want.

**Zero-setup.** Clone the repo somewhere. At the start of a Claude Code session, tell Claude: "The KB lives at `<absolute path>`. Read `manifest/INDEX.md` first, then load whatever entries the task needs." That's it. No hooks, no settings changes. Works in any Claude surface that can read local files.

**Manual-load slash command.** Install `/kb-load` from `templates/slash-command-kb-load.md` into `~/.claude/commands/`. Now any session, you type `/kb-load` and Claude pulls the manifest and the right entries. One file, no hooks, no global config changes. Good middle ground.

**Auto-load (advanced).** Wire `templates/SessionStart-loader.py` into your `settings.json` as a SessionStart hook. See `templates/settings.json.snippet` for the exact block. Every new session, Claude auto-reads the manifest plus any always-on entries you flag (Tier 1 floor). Costs roughly 500 tokens per session for the manifest itself. Add `UserPromptSubmit-router.py` for keyword-triggered deeper loads. This is how the system is meant to run once you trust it.

All three tiers are reversible. Start zero-setup. Move up when you find yourself repeating the same KB instruction every session.

## How to grow your own KB

`personal-wiki/` and `company-wiki/` are starter skeletons. Copy one, rename, and start adding entries. Use `templates/entry.md.template` for the frontmatter shape. Install `/lesson` from `templates/slash-command-lesson.md` -- when something useful happens in a session (a debugged anti-pattern, a workflow that worked, a fact about your business that should survive past this context window), run `/lesson <facet> <observation>` and Claude files it into the right place. The KB grows the way you actually work, not the way you planned to work.

For the improvement loop (Claude proposing its own KB edits under a confidence + risk gate), see `personal-wiki/05-improvement-loop.md` and the auto-commit policy referenced there.

## License + provenance

MIT. Distilled and shared by a friend; the web-wiki was transplanted from a personal working repo and sanitized.
