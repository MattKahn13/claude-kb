# Cookie Persistence

Save and reload browser cookies across runs so each project doesn't re-clear captchas, re-authenticate, or re-burn IP reputation.

## When to use

Any scraper that involves login, accepts cookie banners, or runs more than once against the same target.

## When NOT to use

- Single-shot scripts you'll never run again.
- Sites where the cookie itself rotates every request (rare).

## Pattern

Stored at `~/.web_agent/cookies/<service>.json`, mode `0o600`. Per-service, not per-pipeline -- a Gemini login you did once benefits every future Gemini job.

```python
# Save (after login or any successful authenticated action)
cookies = driver.get_cookies()
path.write_text(json.dumps(cookies))
os.chmod(path, 0o600)

# Load (after navigating to the target domain, before any auth-required action)
for c in json.loads(path.read_text()):
    if "expiry" in c and isinstance(c["expiry"], float):
        c["expiry"] = int(c["expiry"])  # uc emits float; Selenium objects
    try:
        driver.add_cookie(c)
    except Exception:
        continue  # individual cookie failures shouldn't kill the load
```

## Critical ordering

`driver.add_cookie()` rejects cookies whose domain doesn't match the currently-loaded page. Order matters:

1. `driver.get(target_url)` -- load the domain first.
2. `load_cookies()` -- now the domain is set, cookies are accepted.
3. `driver.get(target_url)` again -- reload with cookies applied.

Skipping step 1 produces silent failures (no error, no auth).

## Failure mode -- stale cookies

If the saved session was invalidated server-side (logout, expiry, security), `add_cookie` succeeds but the next action behaves as logged-out. Detect this by checking for a logged-in marker (avatar, email, dashboard URL). On miss: delete the cookie file and prompt re-login.

## Reference impl

`skills/web-agent/scripts/shared_session.py` (`SharedSession.save_cookies` / `load_cookies` / `reset_cookies`).

## Reference (production)

`reference/gemini_tool.py` -- full pattern with auto-fallback to re-login.

## Related

- [[shared-browser-session]] -- uses this primitive.
- [[../anti-patterns/silent-failure]] -- stale cookie symptom.
