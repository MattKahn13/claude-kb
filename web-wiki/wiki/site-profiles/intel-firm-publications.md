# Intel-Firm Publications -- Layout & Typography Reference

Targets: **McKinsey & Company**, **Bain & Company**, **Boston Consulting Group (BCG)**, **Deloitte Insights**, **Forrester**, **Gartner**, **Kearney**, **EY**, **Nielsen**, **NRF**. Use this when authoring or rendering a deliverable that needs to read as a published intelligence-firm report -- not as an LLM-rendered tech doc.

## Scope

Two distinct layout vocabularies live under "intel firm":

1. **Insight article (HTML)** -- the long-form web article (mckinsey.com/.../state-of-consumer, bain.com/insights/..., bcg.com/publications/...). Single column, hero image, sans-serif H1, body in serif or sans depending on firm, in-line callouts and exhibits. Useful for *web* typography signal but NOT for PDF layout reference.
2. **Published PDF report** -- the downloadable artifact (BCG MIC 2025, McKinsey Global Institute quarterlies, Bain reports). Cover + Contents page + section openers + chart pages with exhibits. This is the canonical reference for an intel-firm-style report PDF.

## Reference artifact

- **BCG, "Most Innovative Companies 2025: In Disruptive Times, the Resilient Win"** (19 pages, June 2025). PDF: `media-publications.bcg.com/In-Disruptive-Times-the-Resilient-Win.pdf`. Local copy: `C:/Users/matth/Documents/_recon/intel_formats_v2/bcg-mic-2025.pdf`. Rendered page PNGs: `C:/Users/matth/Documents/_recon/intel_formats_v2/bcg_pages/p01.png` through `p12.png`.
- This is the highest-fidelity reference for *layout* because (a) it's a published PDF you can render page-by-page, (b) it's recent, (c) BCG's brand discipline is unusually tight.

## Layout pattern (PDF)

### Cover (p01)
- Full-bleed photo OR (if no photo) full-bleed brand-color ground.
- ALL-CAPS supertitle, tracked, tiny, e.g. "MOST INNOVATIVE COMPANIES 2025".
- Massive bold sans H1 (~44pt, weight 700-800), white-on-color, 2-line max, tight negative letter-spacing.
- Tiny byline + date below in lighter weight.
- Small logo bottom-right (or bottom-left if symmetry is awkward).
- ZERO chrome: no rules, no boxes, no callouts, no other decoration.

### Contents (p02)
- One word: "Contents" (or "Key takeaways this quarter"). 30-44pt brand-color bold sans.
- Page numbers in big brand-color bold sans on the left.
- Section titles in mixed-weight sans/serif dark.
- Massive whitespace; one column.

### Section opener (p03, p10 in the BCG ref)
- Section title in BRAND COLOR bold sans on white, ~24pt.
- Sometimes a hero image right or full-bleed.
- Body begins immediately under title, two columns OR full-width single column.
- Subhead in BRAND COLOR bold sans (e.g. "Innovation Is Essential--and Challenging").

### Chart / exhibit pages (p05, p07, p09 in the BCG ref)
- "EXHIBIT N" tiny bold ALL-CAPS in BRAND COLOR above each chart. **Not** "Figure N.M".
- Chart title is a sentence-case **finding statement**, not a label. ~14-16pt sans dark.
- The chart itself uses a restrained 2-3-color palette (brand color + grayscale bars + one accent).
- Below chart: "Sources: ..." in tiny gray sans, *not italic*. Then optionally "Notes: ..." same tiny gray sans.
- Body wraps around (or under) in 1-2 cols, serif or sans per firm.

### Page footer (every body page)
- Tiny brand text or report name left, page number right.
- Optional thin hairline above the footer.

## Typography (PDF)

| Role | Family | Weight | Size | Color |
|---|---|---|---|---|
| Cover H1 | Bold humanist sans (Bower/Bahnschrift/Open Sans/Source Sans) | 700-800 | 40-48pt | White on brand |
| Cover supertitle | Same sans | 700 | 9-11pt ALL-CAPS, +0.20em tracking | White on brand 75% |
| Cover byline | Same sans | 400-500 | 9-11pt | White on brand 70% |
| Contents header | Same sans | 700-800 | 30-44pt | Brand color |
| Section H1 (chapter) | Same sans | 700-800 | 22-26pt | Brand color, no border-rule |
| H2 (in-section) | Same sans | 600-700 | 15-18pt | Brand color |
| H3 / subhead | Same sans | 700, ALL-CAPS optional | 9-12pt, +0.15em tracking if caps | Brand color |
| Body | Humanist serif (Tiempos/Bower Serif/Source Serif/Charter) OR same sans | 400 | 10-11pt | Charcoal #11-1A |
| Exhibit label | Same sans | 700 ALL-CAPS | 8-9pt, +0.15em tracking | Brand color |
| Exhibit title | Same sans | 600-700 | 14-16pt | Charcoal |
| Sources / notes | Same sans | 400 | 8-9pt, NOT italic | Gray #5A-66 |
| Inline emphasis | Body family bold or italic | -- | inherit | Inherit |

**Inline code spans don't exist.** Real intel-firm reports never render variable names, API endpoints, or identifiers in monospace pill-boxes. If a technical term must appear, it's italicized in the body family or set with quotation marks.

## Color discipline

- **One primary brand color.** BCG green ≈ #0E7A50. McKinsey navy ≈ #051C2C. Bain red ≈ #CC0000. Choose one and use it for H1, H2, exhibit labels, contents numerals, accents.
- **Black/charcoal for body** (~#11161D).
- **Gray for sources / notes** (~#5A6068).
- **One optional accent** (small dose) -- BCG uses a brass strip; McKinsey uses a teal; Bain uses gray. Use sparingly.
- **No tinted callout boxes** (cream / beige / pale-color backdrops with italic labels). These are a tech-doc tell. Real intel-firm reports use whitespace + a single colored left rule (2-3pt) to mark callouts.

## Anti-patterns (what AI-rendered reports do wrong)

- Italicizing source attributions. Real reports use un-italic small gray sans, left-aligned, "Sources: ..." prefix.
- Centering figure captions. Real reports left-align everything in the body grid.
- Inline `code`-styled pill-boxes for technical identifiers. Real reports just italicize or quote.
- Heavy serif H1 at light weight (a McKinsey Quarterly cover *can* do this; but section H1s inside the body of any published intel-firm report are sans-bold-in-brand-color -- not light serif).
- Cream / beige callout boxes. Use a single left-rule instead.
- Two accent colors. One brand color + black + gray is the standard.
- All-caps body text. Caps belong only on supertitles + exhibit labels + a single tracked subhead.

## v10 implementation lessons (June 2026 -- McKinsey-clone iteration)

Six iterations brought a renderer from a v6 BCG-derived single-color cover to a full v10 McKinsey State of Organizations 2026 clone. Lessons that generalize:

### Format decision
- **Portrait Letter** (8.5×11) fits a 14-section quarterly with tables and charts that read at desk distance. **Landscape Letter** (11×8.5) fits the McKinsey-style multi-column body + side-by-side stat cards + image-left/text-right openers. Pick landscape when your sections benefit from 2-column body and side-by-side charts; pick portrait when chapters are short and tables are wide.
- McKinsey publishes landscape (13.33×7.5 -- closer to 16:9 screen) for screen-reading. Print rarely. Their landscape choice is screen-first design.

### The piling failure mode
- The v6→v7 cycle layered a green hero band + brass accent strip + teal subheads + cream callout boxes + italic-kicker-in-white-opacity + brass eyebrow ALL-CAPS labels. Each move defensible in isolation; the combination read as AI-generated.
- Real intel-firm design discipline: **one primary brand color + one functional accent + black/white/gray**. Three colors total. Magenta-on-navy with cyan for hilites (McKinsey). Green with brass strip (BCG). Red with gray (Bain). Pick the structure, not specific colors.

### The restraint trap
- v8 over-corrected to Stripe-pure-paper-white with deep-ink type. Looked bland for an analytical quarterly. Stripe restraint is right for *annual letters* (tonal), wrong for *intelligence reports* that need to land hard data.
- McKinsey discipline = the middle path: confidence through restraint AND identity through one disciplined accent color + editorial devices (sweeps, chips, numbered circles, drop caps, pull-quote panels).

(The original implementation lessons below were captured while iterating on a real renderer; references to the renderer's home repo and the project's structural docs have been generalized.)

### Devices that ported (use these)
- **Cover asymmetric** -- illustration LEFT, serif title block RIGHT. Geometric pattern works when no photography is available; CSS concentric circles + a small accent dot read as editorial illustration.
- **Contents page** -- giant serif "Contents" lower-left + 2-column TOC right with **alternating accent-color hairline underlines** per entry (coral / green alternating, OR cyan / magenta alternating per McKinsey).
- **Section divider** -- full-bleed brand-color panel + curved white sweep + small accent dot + white serif section title. McKinsey uses this between every chapter group; a similar treatment works before frontmatter sections.
- **Eyebrow ALL-CAPS** above H1 -- small accent-color tracked ALL-CAPS that names the section number or category; sits 2-3 lines above the serif H1.
- **Drop cap on first body paragraph after every H2** -- brand-color serif, 52pt, 4-line tall. Floated left so body wraps.
- **Multi-column body** -- 2-column in landscape only. Tables, images, blockquotes span all columns via CSS column-span. Drop cap sits inside the first column only.
- **Pull-quote panels** -- markdown `>` blockquote auto-tagged and rendered as full-width brand-color panel with big white serif quote.
- **Stat callout row** -- 3-up grid of big serif numbers in brand color with small sans labels below. Anchored by single hairlines top and bottom.
- **Numbered circles** -- coral filled circles with white digits as bullet markers on frontmatter takeaways.
- **Inline word hilite** -- last word of cover title and key emphasis words inside H1/H2 set in italic accent color via `<span class="hilite">`.

### Devices that did NOT port
- **Photo + title section opener** -- when no photography surface is available, substitute a section-themed chart hero.
- **Three-column body** -- too narrow at portrait widths; works in landscape but 2-column reads cleaner.
- **Sidebar pull-stat** -- McKinsey's "Survey highlights" 3-bullet sidebar requires page layout that competes with the 2-column body. Future work.
- **Magenta / illustration-only third color** -- a 2-color palette (e.g. green + coral) is safer. Adding a third decorative color reintroduces piling.

### Anti-patterns that re-emerged
- `page-break-before: always` on every H2 created bottom-half-empty pages when a section ends short. McKinsey accepts this for chapter-per-page rhythm; for a 14-section quarterly that creates 14 pages where some are 30% full. Acceptable trade-off.
- Width-baked CSS (`width: 8.5in`) breaks landscape transposition. Use `min-height` + percentage widths.
- Brass + teal palette tokens carried over into Appendix + Glossary + Back cover stylesheets when v8/v9/v10 redesigned cover + frontmatter + body. **Sweep ALL page styles in lockstep when changing the palette.**
- pdfplumber's overlap detector flags drop-caps as false positives because it extracts the floated initial letter merged into the first wrapped body line. Whitelist by signature (single uppercase + 2+ spaces + body text).
- **"How to read this report" navigation block on frontmatter.** Added in early cycles as a navigation crutch; became redundant once the Contents page landed. Kept overflowing to a near-empty spillover page because it competed with takeaways for fixed vertical space. Removed in FORMATTING-009. Real intel-firm convention: the Contents page does the navigation job. **Single purpose per page.**
- **Multi-purpose pages cause recurring overflow bugs.** When a page tries to serve colophon + stats + takeaways + howto + copyright simultaneously, *any* variable-length element creates layout fragility. The fix is structural (remove a purpose), not cosmetic (shrink fonts). McKinsey, BCG, Stripe all use single-purpose pages: Cover, Contents, Section divider, Body opener, Body, Pull-quote spread. Each page is dedicated to one editorial job.
- **Variable-length content + fixed-size pages = layout-fragility.** Best practice is to enforce a content budget at render time (raise a warning if exceeded so the synthesis pass can trim) AND to remove low-priority blocks rather than shrink them indefinitely.

## How to use this profile

- When designing a PDF renderer, use this as the visual brief.
- When auditing a rendered report, compare cover/contents/section-opener/exhibit-page against the BCG MIC 2025 PNGs and McKinsey SoO 2026 PNGs you collect locally.
- When picking a brand color for a new client deliverable, choose ONE color and apply the discipline above; don't mix.
- If a sibling KB owns the controlling design system, renderer changes must keep that design system in sync.

## Related primitives

- `wiki/primitives/shared-browser-session.md` -- for refreshing the screenshot corpus.
- `wiki/anti-patterns/` -- general agentic-output failure modes.

## Data captured

Live UC screenshots from real article URLs (verified 2026-06-01):
- McKinsey: state-of-consumer, consumer-sentiment, state-of-fashion-2026
- Bain: ai-search-research, customer-success
- BCG: most-innovative-2025 (article page) + published PDF
- Deloitte: state-of-consumer Sep 2025

Published PDFs analyzed page-by-page (the high-fidelity references):
- **BCG MIC 2025** -- 19 pages portrait, deep green primary, brass strip accent. Local: `_recon/intel_formats_v2/bcg-mic-2025.pdf`. Renders: `bcg_pages/p01-p12.png`. Used for v6 brand-color cover.
- **McKinsey SoO 2026** -- 74 pages landscape, deep cobalt primary, cyan-teal accent, magenta illustration-only. Local: `reference/the-state-of-organizations-2026.pdf`. Renders: `_recon/editorial_refs/mckinsey_soo_pages/p001-p074.png`. Used for v10 full clone.
- **Stripe Annual Letter 2024 + 2025** -- paper-white tonal restraint reference. Local: `_recon/editorial_refs/stripe-2024.pdf`, `stripe-2025.pdf`. Used for v8 restraint floor.

Path: `C:/Users/matth/Documents/_recon/intel_formats_v2/`. Re-run `intel_format_v2.py` to refresh.

## Companion docs

- A sibling design-system doc (palette, type system, per-page anatomy, devices catalog, gates, process) often lives alongside the renderer.
- A sibling systematic-issues tracker is the natural home for the FORMATTING-001..N history of every formatting iteration with root cause + fix + verification cycle.
