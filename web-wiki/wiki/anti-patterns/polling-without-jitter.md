# Anti-Pattern -- Polling Without Jitter

**The trap:** `time.sleep(5)` between requests. A perfect bot signature.

## Why it's tempting

- Simple.
- "5 seconds is plenty of rate-limit headroom."

## Why it fails

- **Uniform timing is fingerprintable.** Anti-bot systems sample inter-request intervals. A series of 5.00s gaps is bot. A series of 3.2s, 7.1s, 4.6s, 6.8s, 5.4s gaps is human.
- **Anti-bot vendors specifically check timing variance.** PerimeterX and DataDome both fingerprint timing distributions.
- **You miss the actual signal.** If you're waiting for "page loaded," sleeping is a guess. Waiting for an actual event is correct.

## What to do instead

- **Jitter every delay.** `time.sleep(base + random.uniform(0, base))` -- multiplicative jitter, not just additive.
- **Wait for events, not time.** `WebDriverWait(driver, 30).until(EC.presence_of_element_located(...))` -- completes as soon as the page is ready, regardless of fixed time.
- **Backoff with jitter on retries.** `sleep(2 ** attempt * (0.5 + random.random() * 0.5))` (see [[infinite-retry]]).

## Pseudocode

```python
import random, time

def jittered_sleep(base_seconds, factor=1.0):
    """Sleep base ± factor*base, uniformly distributed."""
    time.sleep(base_seconds * (1 + random.uniform(-factor, factor)))

# Between requests
jittered_sleep(5.0, factor=0.6)  # 2s to 8s
```

## Related

- [[../anti-bot/perimeterx]] -- explicitly fingerprints timing.
- [[infinite-retry]] -- retry backoff also needs jitter.
- [[headless-default]] -- same family: any "uniform / default" behavior is a tell.
