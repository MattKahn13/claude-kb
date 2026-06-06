# Anti-Pattern -- Infinite Retry

**The trap:** `while True: try: do(); break; except: continue`. Looks robust; actually burns your IP and your time.

## Why it's tempting

- "Failures are transient; just retry."
- One line of code; feels safe.

## Why it fails

- **Burns IP reputation.** A failing request followed by N identical retries is a perfect bot signature. The WAF moves you from "suspicious" to "blocked."
- **Hides root cause.** You never notice the underlying issue (selector drift, schema change, auth expiry) because the loop keeps going.
- **Wastes time and API budget.** A loop hitting a paid API on a permanent error burns money fast.
- **Hard to interrupt cleanly.** Ctrl+C may land mid-retry, leaving the system in a half-state.

## What to do instead

- **Bounded retries with exponential backoff + jitter.** 3 attempts, delays of 2s, 4s, 8s with ±50% jitter.
- **Classify errors.** Retry on `5xx`, network errors. Don't retry on `4xx`, `403`, `429` -- those are signals that mean something. `429` deserves a long backoff, not a quick retry.
- **Circuit breaker.** After N consecutive failures across runs, stop the whole job and surface the error.
- **Log every retry.** Silent retries hide drift; logged retries surface it.

## Pseudocode

```python
for attempt in range(3):
    try:
        return do()
    except Retryable as e:
        if attempt == 2:
            raise
        sleep(2 ** attempt * (0.5 + random.random() * 0.5))
    except FatalError as e:
        raise  # don't retry; surface
```

## Related

- [[../anti-bot/ip-reputation]] -- what infinite retries destroy.
- [[silent-failure]] -- what hides behind a swallowed retry.
- [[polling-without-jitter]] -- same family of "uniform timing is a fingerprint."
