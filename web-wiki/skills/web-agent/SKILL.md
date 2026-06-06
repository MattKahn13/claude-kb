---
name: web-agent
description: Umbrella skill for any project that needs to extract data from the web, interact with a web app, automate an LLM, or compose those into a pipeline. Use when a project spans more than one of those modes, when composing them into a pipeline, or when driving a web app (Lovable, multi-step UIs, file upload).
---

# Web Agent

The entry point for non-trivial web-interaction projects. Routes between focused skills, owns pipeline composition, owns web-app interaction.

## When to use this skill

Use `web-agent` when ANY of the following is true:

- The task spans more than one mode (extract + interact, research + extract, etc.).
- You need to drive a web app -- Lovable, multi-step UIs, file upload, form submission with state. No focused skill owns this.
- You're composing multiple stages into a pipeline that shares a browser, shares state, or needs end-to-end checkpointing.

Skip this skill for narrow tasks:

- "Scrape one URL" → [[../webscraping/SKILL]]
- "Diagnose this 403" → [[../scraper-doctor/SKILL]]
- "Automate Gemini" → [[../pseudo-api/SKILL]]
- "Research X with no fixed URLs" → [[../deep-research/SKILL]]

## The four interaction modes

Every web-agent project is one or more of:

| Mode | Hand off to | What it means |
|---|---|---|
| **Extract** | [[../webscraping/SKILL]] | Read data from a known set of URLs |
| **Interact** | This skill (web-app pattern below) or [[../pseudo-api/SKILL]] | Drive a web app: forms, uploads, multi-step state |
| **Investigate** | [[../deep-research/SKILL]] | Open-ended goal, no fixed URL set |
| **Compose** | This skill (pipeline composition below) | Chain stages into an end-to-end run |

## Pipeline composition principles

The umbrella owns these because no focused skill should.

### Single shared browser across stages
When stages touch related domains, share one `undetected-chromedriver` or Playwright instance across the whole pipeline. Two reasons: (1) cookies and human-verification only need to be cleared once; (2) anti-bot stacks track session continuity -- fresh browsers per stage look more bot-like, not less. See [[../../wiki/primitives/shared-browser-session]] and the reference impl in `scripts/shared_session.py`.

### Checkpoint at stage boundaries, not just within stages
If extract → upload, persist the extract output to disk before starting upload. A failed upload should never lose extract work. The boundary checkpoint is separate from any within-stage resume state. See `scripts/pipeline_runner.py`.

### One driver per process
Don't spawn parallel `undetected-chromedriver` instances unless explicitly needed. They fight over Chrome user-data directories and produce confusing failures. If you need parallelism, run separate processes with separate `user-data-dir` paths.

### Cookies persist per service, not per pipeline
Save to `~/.web_agent/cookies/<service>.json` with mode `0o600`. A future unrelated project benefits from a login you did months ago. See [[../../wiki/primitives/cookie-persistence]].

## Interactive web-app pattern (Lovable and similar)

The pattern none of the focused skills cleanly owns. Documented here.

A web app like Lovable is not a content site -- it's a UI that does work on submit. Scraping it for data is meaningless; the goal is to *drive it*. Key principles:

1. **Identify the trigger element first.** Often the visible button is a wrapper; the actual input is a hidden `<input type="file">` or a controlled component. Inspect the DOM before automating.
2. **Use `send_keys(path)` for file inputs, not click flows.** Selenium's `send_keys` on a file input uploads directly; clicking the visible button opens a native dialog you can't interact with.
3. **Set values via JS when the element is a controlled React/Vue component.** Native `send_keys` on a controlled input doesn't fire the framework's onChange. Use `element.dispatchEvent(new Event('input', {bubbles: true}))` after setting `.value`.
4. **Wait for the completion signal, not a fixed timeout.** Web apps return work via URL change, a specific DOM element appearing, or network idle. Pick the right signal for the app. See `scripts/web_app_interact.py`.
5. **Verify before declaring success.** Read back the result page -- a 200 response and a URL change is not proof the work landed.

Site-specific notes: [[../../wiki/site-profiles/lovable]].

## First-prompt checklist

Before writing code for a web-agent task, confirm:

1. **Target shape** -- known URL set, site behind login, web app, or open-ended?
2. **Output shape** -- which [[../../wiki/output-schemas]] entry, or a new one (and what's the schema)?
3. **Run mode** -- one-off, resumable batch, long-running with checkpoints?
4. **LLM-in-loop** -- is there a gap-finding, extraction, or dedup step that needs an LLM? If yes, API key available or do we need [[../pseudo-api/SKILL]]?
5. **Anti-bot expectations** -- do we already have a [[../../wiki/site-profiles]] entry for the target? If yes, use it. If no, expect to add one.

If any of those are unclear, ask before writing code.

## What this skill does NOT do

- Site-specific scraping logic. That's [[../webscraping/SKILL]] + [[../../wiki/site-profiles]].
- Diagnosing failures. That's [[../scraper-doctor/SKILL]].
- LLM-as-tool patterns. That's [[../pseudo-api/SKILL]].
- Goal-shaped research. That's [[../deep-research/SKILL]].

The umbrella is small on purpose. Route into the focused skills and back into the wiki.
