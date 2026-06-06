# Anti-Pattern -- Visual Selectors Over Data Attributes

**The trap:** Selecting elements by class (`.product-title`, `.btn-primary`) or by visual position (`div > div:nth-child(3)`). Breaks on every site redesign -- often weekly.

## Why it's tempting

- Quickest to write.
- DevTools generates them by default ("Copy Selector").
- Works on the first try.

## Why it fails

- **Class names are visual.** A redesign that changes layout but not data renames every class. Your scraper breaks; the data is still there.
- **Position-based selectors are fragile.** Inserting one new section bumps `:nth-child(3)` to `:nth-child(4)`.
- **CSS-in-JS / tailwind churn.** Modern frontends generate hash-suffixed class names (`product-title-xK91j`) that change every build.

## What to do instead

- **Prefer `data-*` attributes.** `[data-product-id]`, `[data-testid="product-card"]`. These are explicitly meant to be selector targets and don't change for visual reasons.
- **Prefer semantic HTML.** `<article>`, `<h1>`, `<a href>` with patterns in the href.
- **Prefer structural patterns.** "Find every `<a>` whose `href` matches `/listing/\d+`" is more durable than "find every `.listing-link`."
- **Use ARIA roles.** `[role="article"]`, `[role="button"]` -- accessibility hints are usually stable.
- **Multi-method extraction.** Try data attrs first, fall back to JSON-LD, fall back to regex. Worth the few extra lines.

## Specific tactic

When the only available signal is a class name, take the *prefix*:

```python
soup.select('[class^="ProductTitle"]')  # tolerates ProductTitle-xK91j
```

Better than nothing, but escalate to `data-*` or `aria-*` when possible.

## Related

- [[../../skills/scraper-doctor/SKILL]] -- selector drift is one of the most common failure modes diagnosed.
- [[../escalation-ladders/static-fetch]] -- JSON-LD is the cleanest selector-free extraction.
