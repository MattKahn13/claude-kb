---
name: pseudo-api
description: Control browser-based AI services (Gemini, ChatGPT, Claude web) programmatically via Selenium/undetected-chromedriver. Use when you need free-tier AI access without API keys, want persistent browser sessions with cookie management, or need to automate AI web interfaces.
---

# Pseudo-API (Browser-Automation AI Calls)

## Read first

- [[../../wiki/site-profiles/gemini-web]] -- concrete profile, traps, modes.
- [[../../wiki/primitives/cookie-persistence]] -- the underlying session pattern.
- [[../../wiki/escalation-ladders/llm-as-tool]] -- when to use this skill vs. official API.

## When NOT to use

- You have API credit for the model. Official APIs are faster, more reliable, and have SLAs.
- High-volume production workload. Browser pseudo-APIs rot (UI changes, session limits).
- Anything that needs to run unattended for weeks. Sessions need periodic re-auth.

## Augmented patterns

- **Cookie persistence with auto-fallback to login.** First run: open browser, wait for user login, save cookies. Subsequent runs: load cookies, attempt action; if cookies rejected (stale), delete and re-prompt. See [[../../wiki/primitives/cookie-persistence]] and [[../../wiki/primitives/captcha-handoff]]. Full impl: `reference/gemini_tool.py`.
- **Streaming response capture.** Gemini/ChatGPT stream tokens. Grabbing `innerText` mid-stream returns a partial answer. Wait for the streaming indicator to disappear OR poll until response text is stable for N consecutive samples.
- **`/new` chat reset between batch prompts.** Context bleeds across prompts in a single chat -- answers to prompt N+1 reference the topic of prompt N. Reset between batched prompts to keep them independent.
- **Detect upgrade modals.** Free tier hits soft quota. The symptom is a "Upgrade to Pro" or re-auth modal. Detect explicitly and raise -- don't silently retry.
- **Cookie file at `0o600`.** Anything looser leaks session tokens on shared machines.

## The four canonical modes

1. **Single prompt** -- one prompt → captured answer → exit. Browser closes. CLI-friendly.
2. **Interactive** -- keep browser alive, read prompts from stdin loop. For human iteration.
3. **Batch** -- read N prompts from a file, write results to JSON, checkpoint after each prompt for resume.
4. **Diagnostic** -- verbose logging of every page-state transition. For debugging failed sessions.

## When to Use vs. When Not To

| Use pseudo-api | Use official API instead |
|----------------|--------------------------|
| No API key available | Have Anthropic/OpenAI/Google API key |
| Free tier access needed | Production workload |
| Testing AI responses manually first | Need reliability/SLAs |
| Persistent conversation context via browser | Stateless batch prompts |

## Quick Start

```bash
# Interactive mode - keeps browser open
python scripts/gemini_session.py --interactive

# Single prompt from CLI
python scripts/gemini_session.py "What is 2+2?"

# Batch mode
python scripts/gemini_session.py --batch prompts.txt --output results.json
```

## Workflows

### Single Prompt
1. Launch browser with ephemeral profile
2. Login (cookies saved automatically on first run)
3. Navigate to Gemini, enter prompt
4. Wait for response completion
5. Return text, close browser

### Batch Processing
1. Load saved cookies (skip login)
2. For each prompt: navigate → send → extract → delay
3. Checkpoint after each prompt (resume on crash)
4. Save results to JSON

### Persistent Session
1. Use persistent profile directory
2. Load cookies once at start
3. Keep browser open across prompts
4. Manual login only if cookies invalid

## Examples

Python API usage:
```python
from scripts.gemini_session import GeminiSession

with GeminiSession() as g:
    print(g.prompt("Hello"))
    print(g.prompt("Follow-up question"))  # Same session
```

Batch processing with resume:
```bash
python scripts/gemini_session.py --batch queries.txt --output results.json
# If interrupted, re-run same command -- resumes automatically
```

First-time login (opens browser, waits for manual login):
```bash
python scripts/gemini_session.py --interactive
```

## Architecture

**Dynamic Element Discovery** -- No hardcoded selectors:
- Input: ARIA hints → role="textbox" → largest contenteditable
- Send button: proximity + SVG icon + text matching
- Response: model-response web component → markdown blocks

**Input strategies** (in order of reliability):
1. OS clipboard (pyperclip + Ctrl+V)
2. JavaScript execCommand insertText
3. send_keys line-by-line (last resort)

**Session persistence**: Cookies saved to `~/.gemini_cookies.json`

See [REFERENCE.md](REFERENCE.md) for detailed JS patterns and ChromeOptions configuration.
