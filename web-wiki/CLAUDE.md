# web-agent-skills

Foundational skillset for any Claude project that needs to extract data from the web, interact with a web app, automate an LLM, or compose those into a pipeline.

## How Claude should use this repo

1. **Route via the manifest.** `manifest/INDEX.md` is the one-screen table mapping task signals → skill. Read it first.
2. **Start at the umbrella when in doubt.** `skills/web-agent/SKILL.md` decides between extract / interact / investigate / compose. Use it whenever a project spans more than one mode, needs pipeline composition, or involves interacting with a web app (not just scraping it).
3. **Skip the umbrella for narrow tasks.** "Scrape this one URL" → go straight to `skills/webscraping/`. "Diagnose this 403" → `skills/scraper-doctor/`. "Automate Gemini" → `skills/pseudo-api/`.
4. **Cite the wiki, don't re-derive.** Skills are short on purpose. Deep knowledge lives in `wiki/`. When a SKILL.md says "see `wiki/anti-bot/cloudflare.md`," follow the link rather than guessing.
5. **Code lives in `scripts/`, not in `.md`.** Working primitives are importable Python in `skills/*/scripts/`. The `.md` files describe principles and point at the scripts.

## Editorial bar

Every file in this repo must justify itself:

- Every `wiki/` entry contains at least one fact Claude can't trivially derive from general knowledge, and cites a verified source (reference file, tested URL, dated observation).
- Every `scripts/` file solves something Claude would otherwise rebuild and get wrong.
- Every `SKILL.md` line is a principle Claude can't easily derive from context.
- No "everything you might want to know about X" sections. No restated best-practice. No placeholders.

If a contribution doesn't clear that bar, it doesn't belong here. The point of this repo is that loading any one skill gives Claude enough leverage to produce something close to a perfect first draft.

## How this wiki grows (the only way it stays sharp)

Tactical debugging usually happens at the terminal, not in Claude Code chats -- so transcripts don't surface most failures retroactively. Capture lessons at the moment they happen:

- **When you fix a real bug** (Chrome version, selector drift, anti-bot escalation, Lovable quirk): write the root cause + fix directly into the relevant wiki entry **before closing the session**. Cite the date and the symptom verbatim. If no entry exists, add one.
- **When a new site needs scraping for the second time**: create or update its [[wiki/site-profiles]] entry. Once is an experiment; twice is institutional knowledge.
- **When you escape an anti-bot stack**: update the right [[wiki/anti-bot]] entry with the specific bypass that worked, the date, and what didn't.
- **When you catch yourself rederiving something**: that rederivation is the missing wiki entry.

The wiki is only as good as the rate at which lessons get captured. Retroactive mining of chat transcripts catches a fraction; in-the-moment capture catches the rest.

## Repo structure

```
skills/         -- the four focused skills + the web-agent umbrella
wiki/           -- knowledge that informs every skill (site profiles, anti-bot, primitives, ladders, schemas, anti-patterns)
manifest/       -- routing table; read first
```

## What does NOT live here

- Non-web-agent skills (`coding`, `pdf-processing`, `clarify-input`, `write-a-skill`, etc.) -- they remain in the Google Drive skills directory.
- One-site special-case skills (`plugshare-scraper`) -- they remain in Google Drive.
- Client data -- agency operations live in a sibling KB, not here.
