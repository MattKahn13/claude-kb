# Shared Browser Session

One `undetected-chromedriver` (or Playwright) instance across multiple pipeline stages, with cookies persisted per service.

## When to use

- A pipeline whose stages touch multiple services (e.g., Google → seller website → Lovable upload).
- Any work that benefits from session continuity across stages.

## When NOT to use

- Stages that target wildly different domains and never share state. The overhead of a single shared session isn't free; it sometimes complicates per-stage debugging.

## Why one driver, not many

1. **Cookies survive across stages** without explicit save/load between every transition.
2. **Anti-bot stacks track session continuity.** A fresh browser per stage looks *more* bot-like (uniform short sessions), not less.
3. **Captcha clear once.** First-run captcha handoff doesn't repeat.
4. **`undetected-chromedriver` is slow to spawn.** Re-using one is faster.

## Pattern

```python
from shared_session import SharedSession

with SharedSession(chrome_major=145) as s:
    # Stage A
    s.driver.get("https://google.com")
    s.load_cookies("google")
    # ... search work ...
    s.save_cookies("google")

    # Stage B
    s.driver.get("https://lovable.app")
    s.load_cookies("lovable")
    # ... upload work ...
    s.save_cookies("lovable")
```

Full impl: `skills/web-agent/scripts/shared_session.py`.

## Failure mode -- one bad stage poisons the session

If stage A crashes the browser, stages B and C can't recover. Mitigation:

- Wrap each stage in try/except.
- On exception, save what's salvageable, tear down driver, optionally spawn a fresh one for remaining stages.
- Combine with [[resume-checkpoint]] so the next run resumes from the failed stage.

## Reference

- `reference/main.py` -- three-stage pipeline (email find → product scrape → upload) on one driver.

## Related

- [[cookie-persistence]] -- the underlying mechanism.
- [[resume-checkpoint]] -- stage-boundary persistence.
- [[../anti-patterns/parallel-uc-instances]] -- DON'T spawn multiple drivers in one process.
