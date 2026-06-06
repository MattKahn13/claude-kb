# Primitives -- Index

Reusable patterns with reference implementations. Each entry:

- What problem it solves.
- When to use / when not to use.
- Reference script path.
- Failure modes seen in production.

## Entries

- [[cookie-persistence]] -- save sessions across runs; load before navigation
- [[resume-checkpoint]] -- survive interruption mid-scrape without re-fetching
- [[shared-browser-session]] -- one driver across pipeline stages
- [[gap-finding-loop]] -- self-directed research: inspect own DB, generate targeted searches for holes
- [[contact-form-autosubmit]] -- when an email isn't visible, fill and submit the contact form
- [[captcha-handoff]] -- pause for human, resume when solved
- [[llm-deep-research-loop]] -- drive Gemini/ChatGPT/Claude *web* Deep Research as an in-loop pipeline step
- [[polite-jitter]] -- randomized inter-request sleep; cheapest anti-rate-limit primitive

## Convention

A primitive earns a wiki entry when it has been used in 2+ production scrapers. One-off code stays inline.
