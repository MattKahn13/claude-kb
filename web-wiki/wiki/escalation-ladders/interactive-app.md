# Escalation Ladder -- Interactive App

For driving a web app (Lovable, multi-step UI, form submission with state). The goal is to *make the app do work*, not to extract data.

## Rungs

### 1. HTTP API
- If the app has an internal API and it accepts auth tokens from headers, skip the UI entirely.
- Check the network tab -- most modern apps post JSON to `/api/...` endpoints.

### 2. Selenium / undetected-chromedriver with cookie persistence
- For apps where the API is gated, behind reactive state, or requires multi-step flow.
- Cookie persistence makes login a one-time cost.
- See [[../primitives/cookie-persistence]] and [[../primitives/shared-browser-session]].

### 3. Selenium with `set_controlled_value` for React/Vue
- When `send_keys` doesn't trigger the framework's `onChange`.
- See pattern in [[../../skills/web-agent/SKILL]] and `scripts/web_app_interact.py`.

### 4. Manual-handoff loop
- For per-action captchas, novel auth flows, or one-off interactions where the cost of full automation isn't justified.
- See [[../primitives/captcha-handoff]].

## Critical principles

- **Don't click visible buttons that wrap file inputs.** Find the hidden `<input type="file">` and `send_keys` directly. See [[../site-profiles/lovable]].
- **Don't sleep, wait for signals.** Fixed sleeps are fragile. Use `wait_for_completion` with URL-change or selector-appearance. See [[../anti-patterns/polling-without-jitter]].
- **Verify, don't assume.** A 200 response and a URL change is not proof the work landed -- read back the result page.

## Decision triggers

| Symptom | Rung |
|---|---|
| API exists and accepts headers | 1 |
| API gated behind UI state | 2 |
| Form input ignores `send_keys` | 3 |
| Per-action human verification | 4 |

## Related

- [[../../skills/web-agent/SKILL]] -- owns the interactive-app pattern broadly.
- [[../site-profiles/lovable]] -- concrete example.
