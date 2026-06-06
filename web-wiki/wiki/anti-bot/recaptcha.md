# reCAPTCHA

Google's bot detection. Two flavors:

- **v2 (clickable)** -- "I'm not a robot" checkbox + image challenge. Triggered when score is low.
- **v3 (invisible scoring)** -- runs in background, returns a score 0.0–1.0. The site decides what to do with low scores.

## Tells

- `<script src="https://www.google.com/recaptcha/api.js">` in page source.
- `g-recaptcha-response` form field.
- v3: `grecaptcha.execute()` call in JS.

## Bypass ladder

1. **Find the non-captcha path.** Many sites only invoke reCAPTCHA on specific endpoints (login, signup, contact form). Public pages may not require it.
2. **Manual solve + cookie persistence.** Solve once interactively, persist cookies, run automated work after. See [[../primitives/captcha-handoff]] and [[../primitives/cookie-persistence]].
3. **Paid solver service (2Captcha, anti-captcha).** Use only with explicit user authorization.

## What does NOT work

- Image-recognition solvers in-process. Recognition accuracy is poor; rate-limited by IP if used heavily.
- "Click the checkbox via Selenium." If your fingerprint is bad, v2 will fail open to the image challenge. v3 will just give you a 0.1 score and the site will block.

## v3-specific

You can't "solve" v3 the way you solve v2. The score is computed from behavior, fingerprint, and IP. The only way through is to look enough like a human that the score is acceptable to the site.

## Related

- [[../primitives/captcha-handoff]] -- pause-for-human, resume-when-solved pattern.
- [[../anti-patterns/headless-default]] -- instant low v3 score.
