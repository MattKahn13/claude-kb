# Captcha Handoff

Pause execution, let a human solve the captcha in the open browser, resume when solved.

## When to use

- First-run cookie/consent banners.
- Per-session reCAPTCHA challenges where a paid solver isn't justified.
- Anything where the captcha is rare enough that 30 seconds of human attention is cheaper than building a solver.

## When NOT to use

- High-volume bulk scraping (cost doesn't scale).
- Headless / unattended runs.
- Solutions that need 24/7 uptime.

## Pattern

```python
def wait_for_captcha_clear(driver, marker_selector, timeout=300):
    """Block until a known logged-in marker appears in DOM."""
    print(">>> Solve any captcha or cookie banner in the browser window, then press Enter <<<")
    input()  # human gates the resume
    WebDriverWait(driver, timeout).until(
        EC.presence_of_element_located((By.CSS_SELECTOR, marker_selector))
    )
```

The `input()` gate is the key: it lets the human work at human pace without a polling-based race.

## Marker selection

`marker_selector` should be something only present when the captcha is cleared / login is complete. Examples:
- Logged-in user avatar.
- Dashboard URL element.
- Specific feature element (search bar that's only there post-login).

A bad marker -- present both before and after -- produces silent false-positives. Test by running the gate twice without solving.

## After the handoff

Save cookies immediately (see [[cookie-persistence]]). The whole point is that subsequent runs skip the handoff.

## Reference

- `reference/etsy_shop_scraper.py` -- "press Enter when ready" pattern at start of run.
- `reference/gemini_tool.py` -- first-run login + cookie save.

## Related

- [[cookie-persistence]] -- what to do immediately after the handoff succeeds.
- [[../anti-bot/recaptcha]] -- most common captcha being handed off.
