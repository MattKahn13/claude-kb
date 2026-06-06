# Site Profiles -- Index

One file per site/service actually scraped or interacted with. Each entry:

- One-paragraph what-it-is.
- Anti-bot stack present (link to `wiki/anti-bot/`).
- Working approach (with exact technique that works today).
- Known traps.
- Output schema produced (link to `wiki/output-schemas/`).
- Last verified date.

## Seed entries (from production reference files)

- [[etsy]] -- marketplace listings + shop pages + contact forms
- [[lovable]] -- web-app interaction pattern; file upload via hidden input
- [[google-search]] -- search result harvesting; the "search -> click first non-marketplace result" pattern
- [[gemini-web]] -- browser-driven Gemini for free-tier LLM calls
- [[mockup-generator]] -- internal Lovable app; combined-catalog JSON upload
- [[amazon]] -- product pages by ASIN; curl_cffi Chrome impersonation at static-fetch rung 4
- [[shopify]] -- Partner dev store -> client transfer model; CLI theme dev; GraphQL bulk import; Shopify Payments setup
- [[intel-firm-publications]] -- McKinsey / Bain / BCG / Deloitte / Forrester PDF + insight-article layout & typography. Reference for designing or auditing an editorial-feel deliverable PDF.

Add a new profile when you scrape or interact with a site for the second time. The second time means you have enough signal to write something a future you can rely on.
