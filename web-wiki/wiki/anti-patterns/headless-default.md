# Anti-Pattern -- Headless by Default

**The trap:** "Headless is faster and cleaner, so use it by default." Fine for tests against your own infra; lethal for real scraping.

## Why it's tempting

- Faster startup.
- No window stealing focus.
- Works fine in CI.
- "Same Chrome, just no UI."

## Why it fails

- **WAFs fingerprint headless mode.** Cloudflare, PerimeterX, DataDome -- all detect headless within milliseconds. Specific tells: `navigator.webdriver` is true by default, `chrome.runtime` is missing, certain WebGL/canvas outputs differ.
- **No human signals.** Mouse movement, scroll position, focus events -- all absent in headless. Behavioral checks score you instantly as a bot.
- **You can't see what went wrong.** When a scrape fails silently, the headless run gives you a screenshot at best. Headed gives you the actual browser to poke at.

## What to do instead

- **Default to headed.** Window can be minimized (`--window-size=1,1` + `--window-position=-10000,-10000`) but the process runs as a real Chrome session.
- **Use `undetected-chromedriver` or `nodriver`.** They flip the right flags to look human-headed even in CI environments.
- **Only go headless when** you've confirmed the target site doesn't fingerprint it AND you don't care about screenshots for debugging. Rare.

## Specific to `undetected-chromedriver`

It has a `--headless=new` mode that's better than legacy headless, but still detectable on aggressive sites. If you need headless, test against the target first.

## Related

- [[../anti-bot/perimeterx]] -- instant detection of headless.
- [[../anti-bot/recaptcha]] -- v3 score crashes when headless.
- [[../escalation-ladders/js-render]] -- universal rule at this layer.
