# Contact Form Auto-Submit

When a target's email isn't visible on their site, the fallback is to fill and submit their contact form.

## When to use

Outreach/lead-finding pipelines where a missing email shouldn't kill the lead. Use after exhausting cheaper paths (page scan, `/contact`, `/contact-us`).

## When NOT to use

- When you don't have user-authorized contact details to put in the form.
- Anywhere the target has a "do not contact via form" notice.
- Bulk cold outreach without explicit authorization -- this is the same as spamming.

## Pattern

```python
def find_form(driver):
    # Prefer forms with action containing "contact"; fall back to any <form> with email + message fields
    ...

def fill_form(driver, form, contact_info):
    # Field detection: look at name/id/placeholder for hints -- "name", "email", "message", "subject", "phone"
    # Use set_controlled_value for React; native send_keys for plain
    ...

def submit_form(driver, form):
    # Find the submit button: button[type=submit], input[type=submit], or button containing "send"
    ...
    # Then wait_for_completion (URL change or "thanks" element)
```

## Field detection priority

1. `name` attribute (most stable).
2. `id` attribute.
3. `placeholder` text (case-insensitive, partial match).
4. Adjacent `<label>` text.

If multiple inputs match a category (e.g., two "name" fields for first + last), match by ordering or by additional hint ("first", "last", "full").

## Contact info source

Hard-code in a `contact_info.json` or read from a config -- never inline in code. Schema: `name`, `email`, `phone`, `company`, `subject_template`, `message_template`. Use Jinja-style `{{var}}` substitution for personalization.

## Failure modes

- **CAPTCHA on submit.** [[../anti-bot/recaptcha]]. Manual handoff or skip.
- **Form has hidden honeypot field.** Filling it flags you as a bot. Skip any input with `display: none` or `visibility: hidden`.
- **Multi-page form.** Some forms have multiple steps. Detect and walk through, or skip -- depends on cost/value.
- **No confirmation page.** Some forms succeed but show no confirmation. Wait for navigation OR a network call to /submit/ endpoint.

## Reference

- `reference/etsy_email_scraper.py` -- full pattern including field detection and honeypot avoidance.

## Related

- [[../site-profiles/etsy]] -- primary use case.
- [[../output-schemas/contact]] -- output records emitted by this primitive.
