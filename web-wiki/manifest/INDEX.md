---
name: web-agent-skills-manifest
description: One-screen routing table for the web-agent skill ecosystem. Read first when starting any project that touches the web.
---

# Manifest

## Skill router

| Task signal | Skill | When |
|---|---|---|
| Project spans extract + interact + research + compose | `web-agent` | Always start here for multi-stage work |
| Onboard a new e-commerce target (shop scrape -> site dissect -> research -> Lovable brief) | `shop-onboarding-pipeline` | Full 6-step onboarding |
| Interact with a web app (Lovable, forms, file upload, multi-step UI) | `web-agent` | Web-app interaction lives in the umbrella |
| Scrape a known URL set | `webscraping` | Single-mode extraction |
| Scrape is failing (403, empty, drift, JS, WAF) | `scraper-doctor` | Diagnose before patching |
| Automate Gemini / ChatGPT / Claude web | `pseudo-api` | Browser-driven AI calls |
| Open-ended "find everything about X" | `deep-research` | Goal-shaped, not URL-shaped |

If multiple rows match -> use `web-agent`. The umbrella's job is to compose.

## Quality checks before writing code

- Does a `wiki/site-profiles/<site>.md` exist for the target? Read it first.
- Does the failure mode match an entry in `wiki/anti-bot/`? Pick that entry's bypass ladder, not a generic one.
- Does the task fit a `wiki/primitives/` pattern? Use the named primitive's reference script instead of re-implementing.
- Is the output a canonical shape from `wiki/output-schemas/`? Match it.
- Are you about to commit one of the `wiki/anti-patterns/`? Stop.

## Escalation ladders (entry points)

- Static fetch failing: `wiki/escalation-ladders/static-fetch.md`
- JS-rendered page failing: `wiki/escalation-ladders/js-render.md`
- Need to drive a web app: `wiki/escalation-ladders/interactive-app.md`
- Need an LLM in the loop: `wiki/escalation-ladders/llm-as-tool.md`

## Repo conventions

- Scripts live in `skills/*/scripts/`, not in `.md`.
- Wiki entries use `[[]]` links; the graph is navigable.
- No placeholders, no TODOs, no generic best-practice restated. See `CLAUDE.md` editorial bar.
