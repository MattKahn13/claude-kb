# Anti-Patterns -- Index

Explicit "don't do this." Each entry:

- The trap.
- Why it's tempting.
- Why it fails.
- What to do instead.

## Entries

- [[headless-default]] -- defaulting to headless mode; modern WAFs detect it instantly
- [[unkeyed-deduplication]] -- dedup by text hash; misses near-duplicates with whitespace drift
- [[infinite-retry]] -- retry-forever loops; you'll burn your IP reputation before noticing
- [[parallel-uc-instances]] -- spawning multiple `undetected-chromedriver` processes; they fight over Chrome profiles
- [[selector-over-data-attribute]] -- selecting by visual class instead of `data-*`; breaks on every redesign
- [[silent-failure]] -- try/except that swallows; you don't notice until the dataset is wrong
- [[polling-without-jitter]] -- fixed-interval polling; produces a perfect bot signature
- [[duplicate-log-handlers]] -- composing scripts that each call `logging.basicConfig` produces doubled log output
