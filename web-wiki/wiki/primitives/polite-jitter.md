# Polite Jitter

Randomized sleep between sequential requests to one host. The cheapest anti-rate-limit primitive.

## When to use

- Sequential scrape of >10 pages from one host.
- After getting one `200` and wanting the next request to look human.
- Pairs with [[resume-checkpoint]] for long runs.

## When NOT to use

- Single-page reads. Waste of clock.
- Parallel scraping across many hosts. Per-host rate is what matters; cross-host parallelism is fine.
- High-throughput scraping behind paid proxies -- proxies amortize the rate budget, jitter just slows you down.

## The pattern

```python
import random, time
for url in urls:
    fetch(url)
    time.sleep(random.uniform(MIN, MAX))
```

| Host class | MIN, MAX (seconds) | Why |
|---|---|---|
| Aggressive (Amazon, Walmart, Target) | 3–6 | TLS + IP-rep stack; one-shot 503 after 200+ requests typical |
| Moderate (Etsy, Shopify storefronts) | 1.5–3 | Lighter stack; primary risk is checkout-fraud detection on too-fast browsing |
| Permissive (Lovable apps, marketing sites) | 0–1 | No anti-bot; jitter is purely courtesy |

## Why randomized, not fixed

A fixed 5s sleep produces a clean periodic signature in server logs. Jitter from a uniform distribution makes the timing harmonic-free. The variance also matters more than the mean -- `random.uniform(3, 6)` (mean 4.5s, range 3s) is more human-shaped than `random.uniform(4.4, 4.6)`.

## What it does NOT solve

- TLS fingerprinting -- see [[../anti-bot/tls-fingerprinting]].
- IP-reputation blocks -- see [[../anti-bot/ip-reputation]]. Jitter slows accumulation but does not reset reputation.
- CAPTCHA after triggering -- see [[captcha-handoff]].

## Reference

In production scrapers:
- `skills/shop-onboarding-pipeline/scripts/etsy_shop_scraper.py` -- 4–8s jitter
- `skills/shop-onboarding-pipeline/scripts/main.py` -- `BETWEEN_PAGES_MIN/MAX`

## Related

- [[resume-checkpoint]]
- [[../site-profiles/amazon]]
- [[../site-profiles/etsy]]
