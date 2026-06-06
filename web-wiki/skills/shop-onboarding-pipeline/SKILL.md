---
name: shop-onboarding-pipeline
description: End-to-end pipeline for onboarding an Etsy storefront into a Lovable-built website. Scrapes the shop (products + photos + email), dissects the existing site, drives Gemini/Claude web for ethos + research + schematic, assembles a Lovable build brief, and optionally fires a mockup generator. Use when a new client needs a website built from an Etsy presence.
---

# shop-onboarding-pipeline

A canonical end-to-end pipeline for onboarding an e-commerce shop into a freshly-built marketing site. Six steps, six artifacts, one Lovable brief.

> **Source repos:** technical code lives here. Per-client artifacts, intake templates, and the agency-facing playbook live in a sibling agency KB under `playbooks/scrape-to-site.md` and `clients/_template/`.

## When to use

- A new client has an Etsy shop and you need to build them a standalone site.
- You're rebuilding an existing client's site from scratch (re-run from step 2).
- You're testing the pipeline on a candidate Etsy shop before outreach.

## When NOT to use

- Client has no Etsy presence -- use the generic intake (`<agency-kb>/playbooks/intake.md`) and skip steps 1-2.
- You're scraping for outreach lead generation only -- use just `scripts/etsy_email_scraper.py` standalone.
- You're driving an already-built Lovable site -- see [[wiki/site-profiles/lovable]] directly.

## The six steps (one artifact each)

| Step | Input | Tool | Output artifact | Where it goes |
|---|---|---|---|---|
| 1. Client ethos | Founder intake call notes | Claude (chat) | `client_ethos.md` -- values, audience, voice, pillars | `clients/<slug>/intake/` |
| 2. Website dissection | Live URL (or `etsy.com/shop/<name>`) | `site_dissector.py` | `brand_report.md` + `brand_data.json` + extracted images | `clients/<slug>/intake/dissection/` |
| 3. Competitor research | Vertical + positioning | Gemini Deep Research (web) via [[wiki/primitives/llm-deep-research-loop]] | `competitor-research.md` | `clients/<slug>/intake/` |
| 4. Technical schematic | All of the above | Claude (chat) | `technical-schematic.md` -- data model, integrations, modules | `clients/<slug>/intake/` |
| 5. Lovable build brief | All four prior artifacts + scraped product catalog | Claude (synthesizing) | `<date>-build-v1.md` | `clients/<slug>/lovable/briefs/` |
| 6. Lovable run | The brief + `combined.json` | `mockup_uploader.py` -> mockup generator -> Lovable | Generated site URL | `clients/<slug>/ops.md` |

Step 0 (data collection) runs in parallel with steps 1-4 -- see `scripts/main.py`.

## Scripts

| Script | What it does | Standalone OK? |
|---|---|---|
| `scripts/etsy_email_scraper.py` | Google search -> website -> email extraction. Falls back to contact-form autosubmit. | Yes |
| `scripts/etsy_shop_scraper.py` | Discovers all listings on a shop, scrapes each product (title, price, description, photos), downloads images. Resumable via checkpoint. | Yes |
| `scripts/combine_json.py` | Combines per-product JSONs in `products/` into one `<shop>.json`. | Yes |
| `scripts/mockup_uploader.py` | Uploads combined JSON to a Lovable-hosted mockup generator. See [[wiki/site-profiles/mockup-generator]]. | Yes |
| `scripts/site_dissector.py` | Crawls a website tree, extracts text, images (logos/hero/icons/photos), color palette, typography. Produces `brand_report.md` + `brand_data.json`. | Yes |
| `scripts/main.py` | Original 4-step orchestrator: email -> scrape -> combine -> upload to mockup gen. Single Etsy shop, shared browser session. | Yes -- `python main.py <shop_name>` |
| `scripts/onboard.py` | **Full 6-step onboarding orchestrator with `--interactive`.** Wraps `main.py` (data collection) + drives LLM-in-loop steps via [[wiki/primitives/llm-deep-research-loop]]. Writes artifacts directly into a `clients/<slug>/` tree. | Yes -- `python onboard.py <shop_name> --client-dir <agency-kb>/clients/<slug>` |

## Run modes

### Data-only (just scrape, no LLM steps)
```bash
cd scripts
python main.py <EtsyShopName>
# -> email + products/ + product_photos/ + <shop>.json + upload to mockup gen
```

### Full onboarding (interactive -- pause between LLM steps)
```bash
cd scripts
python onboard.py <EtsyShopName> --client-dir <agency-kb>/clients/<slug> --interactive
```
Interactive mode pauses after each artifact lands so the human can review/edit before the next step consumes it.

### Full onboarding (autonomous -- no pauses, LLM steps run end-to-end)
```bash
python onboard.py <EtsyShopName> --client-dir <agency-kb>/clients/<slug>
```
Use when you trust the inputs and want a ~30min hands-off run. Review at the end.

### Resume from any step
```bash
python onboard.py <EtsyShopName> --client-dir <...> --resume-from 3
```
Steps 1-6 indexed; resume-from picks up at that step using prior artifacts on disk.

## Conventions

- **Per-client working dir** = `<agency-kb>/clients/<slug>/`. The orchestrator writes there directly.
- **Slug** = kebab-case of the Etsy shop name (e.g. `AlianaByDesign` -> `aliana-by-design`).
- **Templates** for every artifact live in `<agency-kb>/clients/_template/intake/` and `.../lovable/briefs/`. The orchestrator copies these into the client dir, then the LLM step fills them in.
- **Browser session is shared** across all browser-driven steps via [[wiki/primitives/shared-browser-session]] and [[wiki/primitives/cookie-persistence]]. One captcha solve at start, none after.
- **Checkpoints** for resumability -- each scraping step writes `<shop>_*_checkpoint.json`. Never re-scrape a listing.

## Anti-patterns

- **Don't generate the Lovable brief from scratch each run.** Always start from the template in `clients/_template/lovable/briefs/build-brief.template.md` and fill slots from the four intake artifacts. Templates encode hard-won learnings.
- **Don't skip site dissection for Etsy-only shops.** Dissect the Etsy shop page itself -- color palette, photography style, voice in product descriptions. That's the brand identity for now.
- **Don't run the LLM steps via the API for visual research.** Gemini's *web* Deep Research surfaces visual competitor analysis that the API can't. Use [[wiki/site-profiles/gemini-web]] via [[wiki/primitives/llm-deep-research-loop]].
- **Don't commit `cookies.pkl`, `*_checkpoint.json`, `product_photos/`, or `products/` to the agency KB.** These are working files. `.gitignore` them at the client dir level.

## Output schemas

- Combined product catalog: [[wiki/output-schemas/etsy-product-catalog]]
- Site dissection report: see `site_dissector.py` docstring header (`brand_data.json` shape).

## Dependencies

```bash
pip install undetected-chromedriver selenium requests beautifulsoup4 Pillow webcolors
```

Chrome must be installed locally. Pin major version via `--chrome-major` if `undetected-chromedriver` auto-detect fails.

## See also

- Site profiles: [[wiki/site-profiles/etsy]], [[wiki/site-profiles/lovable]], [[wiki/site-profiles/mockup-generator]], [[wiki/site-profiles/gemini-web]]
- Primitives: [[wiki/primitives/shared-browser-session]], [[wiki/primitives/cookie-persistence]], [[wiki/primitives/resume-checkpoint]], [[wiki/primitives/llm-deep-research-loop]]
- Agency playbook (sibling KB): `playbooks/scrape-to-site.md`
