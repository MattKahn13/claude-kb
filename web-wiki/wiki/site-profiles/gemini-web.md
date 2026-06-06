# Gemini (Web)

`gemini.google.com` -- Google's chat UI. Used as a free-tier LLM via browser automation when you don't want to burn API quota.

Anti-bot: minimal, because Google expects users here. The risk is login session rot, not detection.

## Working approach

- `undetected-chromedriver` with persistent cookies at `~/.gemini_cookies.json` (mode `0o600`).
- First run: open browser, wait for user login, save cookies. Subsequent runs: load cookies, skip login.
- Auto-fallback: if cookies are rejected (stale), delete them and re-prompt login.

Full impl: [[../../skills/pseudo-api/SKILL]] + `scripts/gemini_session.py`.

## Init failure modes (Chrome silently doesn't pop up)

If `gemini_session.py` reports an error before the browser visibly opens, the session never initialized. Two recurring causes that look identical from the outside (no browser window appears, downstream LLM fall back to naive backends, you assume "Gemini isn't being invoked"):

**1. `ValueError: argument can not be null` from Selenium.**
Caused by `options.add_argument("--headless=new" if headless else "")` -- Selenium 4.x rejects empty-string arguments. Branch explicitly so the non-headless path adds NO argument instead of an empty one. **Fixed 2026-06-04 in `scripts/gemini_session.py`** -- don't reintroduce.

**2. `SessionNotCreatedException: session not created: cannot connect to chrome at 127.0.0.1:XXXXX`.**
Chrome auto-updated past the chromedriver bundled with the installed `undetected-chromedriver`. The fix is environmental, not code:
```
pip install --upgrade undetected-chromedriver selenium
```
Sometimes uc also needs the explicit `version_main=N` argument matching your installed Chrome major (run `chrome --version` to check). If pip-upgrade doesn't resolve, force the major:
```python
driver = uc.Chrome(options=options, version_main=<your-chrome-major>)
```
Both failure modes manifest the same way to callers (no browser, naive-backend fallback fires silently), so a callable that depends on Gemini should LOG which failure mode occurred rather than swallowing the exception.

## Critical primitives

- **Streaming response.** Gemini streams tokens. Grabbing `innerText` mid-stream gives a partial answer. Wait for the streaming indicator to disappear OR poll until the response text is stable for N seconds. See [[../primitives/cookie-persistence]] (related: response capture pattern is in the script).
- **`/new` chat command.** When batching prompts, reset between prompts so context doesn't bleed. Use the "New chat" button or programmatic equivalent.
- **Login-required-after-quota.** Free tier hits soft limits; the symptom is the UI prompting for re-login or an upgrade modal. Detect the modal, log it, raise -- don't silently continue.
- **Input strategy ladder.** In order of speed: (1) OS clipboard paste (Ctrl+V via `pyperclip` + send_keys) -- fastest for everything that fits; (2) JS `execCommand insertText` -- fallback when clipboard isn't available; (3) chunked `send_keys` line-by-line -- last resort. The primary script (`gemini_tool.py`) uses clipboard by default.

## Performance cliff: prompts above ~50KB

**Verified in production**: prompts that exceed ~50KB fall back from clipboard paste to chunked `send_keys`, which takes **~38 seconds per prompt** instead of sub-second. For loops doing many large LLM calls (gap-finding research, big-context extraction), this dominates wall time and is invisible until you measure.

Symptoms:
- Wall-clock time scales linearly with prompt size, not just response size.
- Profile shows minutes spent in `send_keys`, not in waiting on Gemini's response.

Fix priorities:
1. **Trim the prompt.** Often the prompt is a 40KB `record_summary[:40000]` truncation -- chunk the data, run multiple smaller prompts, aggregate. Cheaper end-to-end.
2. **Switch to the API for that step.** Free tier ends when wall time matters. The Gemini API has none of this -- at the budget cost of API tokens.
3. **Cache the preamble.** If most of every prompt is the same context, cache it server-side (where supported) or restructure the workflow so context is set once.

Evidence: a startup-researcher implementation's strategy-prompt rebalancing -- record_summary truncation and queries_used windowing were tuned specifically to stay under the 50KB threshold.

## Modes

1. **Single prompt** (CLI) -- one prompt, capture, exit. Browser closes.
2. **Interactive** -- keep browser alive, read prompts from stdin.
3. **Batch** -- read prompts from file, write results to JSON. Checkpoint after each prompt.
4. **Diagnostic** -- verbose logging of every page-state transition for debugging.

## Known traps

- **`innerText` mid-stream.** As above; wait for stable text.
- **Cookie file at wrong permissions.** Anything other than `0o600` will silently work but leak the session token on shared machines.
- **Two prompts in fast succession.** The second is sent before the first finishes. Always wait for completion of prompt N before sending N+1.
- **"Upgrade to Pro" modal.** Soft quota. Don't dismiss-and-retry -- escalate to user.

## Reference

- `reference/gemini_tool.py` -- full implementation.

Last verified: 2026-05-30.

## Lesson -- 2026-06-03

**Symptom:** Every prompt sent through `gemini_tool.py send_prompt` reaches Gemini with its last character silently truncated. Visible in the input box for ~1 frame as `<content>` then `<content[:-1]>`. Affects clipboard-paste and execCommand paths equally because the truncation happens *after* the paste.

**Root cause:** Inside `send_prompt`, right before submitting, there's a "wake up the send button" sequence:

```python
input_el.send_keys(Keys.SPACE)
input_el.send_keys(Keys.BACKSPACE)
```

The intent is "type a space then erase it" -- net zero -- to trigger an `input` event so Gemini enables the send button. But Quill.js (Gemini's contenteditable engine) processes the two keys out of order on Windows + uc-chromedriver: the BACKSPACE deletes the *last character of the pasted prompt*, and the SPACE either lands at the cursor and stays, or never registers as content. Net effect: every prompt loses its trailing character. Silent -- no error, no log. Visible only if you compare what you pasted against what Gemini received.

**Fix:** Replace the keystroke trick with a JS-dispatched `input` event. Same effect (Quill re-evaluates input state, send button enables), no destructive keypress.

```python
# Wake up the frontend state manager.
# (Old SPACE+BACKSPACE trick deleted the last char of pasted content.)
try:
    driver.execute_script(
        "arguments[0].dispatchEvent(new Event('input', {bubbles: true}));",
        input_el,
    )
except Exception:
    pass
time.sleep(0.5)
```

Patched across all known copies of `gemini_tool.py`. Older `startup_research_agent` variants are not affected.

**Related:** [[../primitives/cookie-persistence]] (paste pattern). Also see [[../anti-patterns/silent-failure]] -- losing one char per prompt is silent in exactly the way that anti-pattern warns about.

## Lesson -- 2026-06-03 (anonymous mode confirmed)

**Symptom:** Need to drive Gemini unattended for an LLM extraction pipeline, but the operator's Pro session expired and they don't want to re-auth.

**Root cause:** The wiki's `gemini-web` profile and `gemini_session.py` both assume login is required. Documentation says "open browser, wait for user login, save cookies." This led to a multi-step pivot (login bootstrap → AAD app registration ladder → Selenium token extraction) when none of it was needed.

**Fix:** **`gemini.google.com` supports anonymous chat for text-only prompts.** `gemini_tool.py` already knows this -- comments at lines 1251, 1267, 1835, 1999 describe the "you're signed out" detection (`_looks_like_signed_out_deflection`) and the warning banner Gemini prints. The path is: skip `gemini_login()` entirely, navigate to `GEMINI_URL`, send prompts as usual. Most extraction-style prompts return real answers. Some get deflected with a templated "you're signed out" reply -- detect via the existing helper, skip those clusters, log them. No image attachments or image generation in anonymous mode; text-in/text-out is fine.

```python
# Bypass gemini_login() -- anonymous mode works for text prompts
from gemini_tool import init_driver, send_prompt, _looks_like_signed_out_deflection, GEMINI_URL
driver = init_driver(chrome_major=148)
driver.get(GEMINI_URL)
time.sleep(4)
response = send_prompt(driver, prompt)
if _looks_like_signed_out_deflection(response):
    # skip / retry later
    ...
```

Verified at ~30-60 s per prompt for ~45 KB extraction prompts. No rate-limiting observed across the first 100 clusters of a real run.

**Update the "Known traps" section above** to note that anonymous mode is a real fallback -- not just a degraded state to warn about.
