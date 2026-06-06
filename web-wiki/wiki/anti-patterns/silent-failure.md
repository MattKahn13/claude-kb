# Anti-Pattern -- Silent Failure

**The trap:** `try: do() except: pass`. Your scrape runs to "success"; the dataset is half empty.

## Why it's tempting

- "Don't let one bad page crash the whole run."
- Looks like defensive programming.

## Why it fails

- **You don't notice for hours.** The script reports "10,000 records scraped." Only later do you find 4,000 are empty.
- **Hides drift.** Selector breaks today, every record is empty going forward; you find out in next week's report.
- **Hides anti-bot escalation.** WAF starts returning 403; your `except: pass` swallows it; you keep hammering the site.
- **Hides auth expiry.** Cookies go stale; every request fails auth; nothing logs.

## What to do instead

- **Log every failure at WARN.** With URL, exception type, response code, and a brief excerpt.
- **Count failures.** Maintain a per-error-type counter. Surface at end of run.
- **Fail loudly above a threshold.** If failure rate > 10% in a window, abort.
- **Validate output before declaring success.** If a record has the required-field set populated, count it. Otherwise count it as a failure.

## Pseudocode

```python
class RunStats:
    ok = 0
    fail = collections.Counter()  # error_type -> count

    def record_ok(self): self.ok += 1
    def record_fail(self, error_type, url, exc):
        self.fail[error_type] += 1
        log.warning("fail type=%s url=%s exc=%s", error_type, url, exc)
        if self.fail[error_type] / max(self.ok + sum(self.fail.values()), 1) > 0.1:
            raise SystemExit(f"Failure rate too high: {self.fail}")
```

- **Per-record validation.** A "success" with no data isn't a success.

## Related

- [[infinite-retry]] -- silent retries are silent failures.
- [[unkeyed-deduplication]] -- silent dups are silent failures.
- [[../../skills/scraper-doctor/SKILL]] -- diagnosing what was failing silently.
