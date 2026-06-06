# Shopify

Shopify is the e-commerce platform our agency builds on at handoff time. Engagements work via the **Partner dev store → client transfer** model: build the store on a free Partner dev store, transfer ownership to the client's Shopify account at go-live. The client then pays Shopify's subscription from the transfer date forward.

Three sub-systems matter for agency work:
1. **Theme code** (Liquid + CSS + JS) -- managed locally via Shopify CLI, syncs to the store
2. **Catalog data** (products, variants, collections) -- imported via CSV or GraphQL Admin API
3. **Storefront services** (Shopify Payments, shipping, tax) -- configured in admin

Each section below carries the working-knowledge facts that aren't obvious from skimming the marketing site.

## Partner dev store → client transfer

The agency workflow:

1. Create a "client transfer store" from the Partner dashboard. Free during build.
2. Build on it (theme, products, settings) under your Partner account.
3. At handoff: click `Transfer ownership` on the store's page, enter client's email.
4. Client receives an email, has **7 days** to accept; pending transfers expire after that.
5. On acceptance, the client provides billing info and activates a paid plan (Basic = $39/mo).
6. **The Partner retains collaborator access by default** after transfer -- no need to manually re-add yourself. You lose owner privileges and financial visibility, but you can still edit theme, products, and settings.

### Critical traps

- **Test data blocks transfer.** If the dev store has developer-preview features active or auto-generated test data (from `shopify dev:populate` or similar), Shopify will refuse to transfer. Clear via `shopify dev:reset` before initiating transfer. Building with real client data from Day 1 avoids this.
- **Transfer is one-way and irreversible.** Don't fire it until the client is genuinely ready (billing info in hand, Shopify Payments KYC complete).
- **One account owner only.** Up to 15 staff accounts can be added on each store; only one Partner-team-member can be the account owner pre-transfer.
- **Activation triggers first subscription charge.** Set client expectation in writing that handoff day = first Shopify subscription invoice.

## Theme development via Shopify CLI

A Shopify theme is a folder of Liquid templates + assets. The CLI is the official toolchain for working on them locally.

### Core commands

| Command | What it does |
|---|---|
| `shopify theme init` | Scaffold a new theme from a remote source (defaults to Dawn -- Shopify's free reference theme) |
| `shopify theme dev --store=<store>.myshopify.com` | Local hot-reload preview server. Edits to local files reflect in the browser in seconds. |
| `shopify theme push --unpublished` | Upload theme to the store as an unpublished theme (safe staging) |
| `shopify theme push --live` | Publish theme as the live customer-facing theme. **Never run without explicit user approval.** |
| `shopify theme pull` | Download theme files from the store to local |
| `shopify theme check` | Run the official Liquid linter; auto-fixes most style issues |
| `shopify theme list` | List themes on the store |

Dev themes don't count toward the store's theme limit and are auto-deleted after 7 days of inactivity.

### Claude-driven theme development

Confirmed working pattern as of 2026-Q2 ([source](https://www.letstalkshop.com/blog/claude-code-shopify-cli-integration)):

1. **Fork Dawn** as the base. `shopify theme init` produces a ~80-file Liquid project.
2. **Local Git** -- commit the initial Dawn fork. This becomes the repo that transfers to the client at handoff.
3. **`shopify theme dev`** runs in one terminal pane, watching files.
4. **Claude edits Liquid sections** directly via Edit/Write. Hot reload picks up changes.
5. **`shopify theme check`** catches Liquid errors before they hit the dev server.
6. **Shopify Dev MCP** (optional but recommended) gives Claude live GraphQL schema introspection + versioned Shopify docs. Eliminates the "Claude wrote a Liquid filter that doesn't exist" failure mode.

Per-section work cadence: ~30-45 min per substantive section translation (e.g. Lovable mockup → Liquid section). A typical 7-section homepage is ~5 hrs of Claude+human iteration.

### Repo handoff

The Liquid theme folder is what gets transferred via GitHub at agency-engagement close:

1. During build, the repo lives in the agency's GitHub org.
2. At handoff, GitHub `Transfer ownership` moves the repo to the client's GitHub account or org.
3. Client must accept the transfer (instant, but they need a GitHub account).
4. Agency can be added back as a Collaborator with push access for defect-window fixes.

Connect the repo to the Shopify store via Shopify's "Connect to GitHub" feature -- this gives the client an admin-level UI to deploy theme branches without touching the CLI.

## Catalog import

Two paths for getting products into a Shopify store. Choose by scale.

### Path A -- Product CSV (small-to-medium catalogs)

- File limit: **15 MB** per CSV. Split across multiple files if larger.
- Variants per product: 100 standard (Shopify rolling out 2,048 across all plans).
- Image URLs: must be **publicly accessible HTTPS**. Amazon's `m.media-amazon.com` URLs qualify.
- 250 images max per product. 20 MB per image.
- Encoding: **UTF-8 with LF linefeeds**. Header casing must match Shopify exactly (`Option1 Name` ≠ `option1 Name`).
- Trap: if SKU column is present without Option1, the variant gets deleted on import.

### Path B -- GraphQL Admin API bulk operations (1,000+ products)

Recommended for any non-trivial migration. Faster, more flexible, and not subject to rate limits.

- Use `bulkOperationRunMutation` with `productCreate` (nested variants) or `productVariantsBulkCreate` (variants on existing products).
- Input is a **JSONL file** uploaded to Shopify's staged upload endpoint.
- Up to 5 concurrent bulk mutations per shop (API version 2026-01+).
- Must complete within 24 hours or marked failed.
- Errors reported per-line in the output file alongside successes.
- **Not subject to standard GraphQL rate limits.**

### The 1,000-variants-per-day throttle

Applies only **after** a store crosses 50,000 total variants. New stores (a fresh Partner dev store transferring to a client) start at 0. A small engraving-vertical catalog (~1,700 estimated variants) won't hit this. Plus plan stores are exempt.

## Storefront services

### Shopify Payments

The native customer-checkout processor. No separate Stripe / merchant account required -- Shopify Payments is Stripe under the hood, but the client doesn't see that and doesn't need a separate Stripe relationship.

**US merchant requirements:**
- Legal business name matching state filings exactly + EIN
- US residential address
- **Full SSN/ITIN of the responsible party** (required even when EIN is on file)
- US bank routing + account numbers; account name must match the LLC name
- Phone number with US area code

**Documents Shopify may request:** Articles of Organization, EIN confirmation letter (CP575), bank statement showing LLC name, government photo ID.

**Timeline:** review typically 3 business days. 21-day grace period from first sale; if not activated within 21 days, sales auto-refund to customers.

**Fees (Basic plan):** 2.9% + 30¢ per online card transaction. Lower on higher tiers.

### Tax

Shopify Tax handles US state-level calculation but does not register the merchant in each state -- that's still the client's responsibility. Coordination during the build = ~30 min.

### Shipping

Shipping zones, rates, and label printing are admin-config tasks. ~1 hr for a single-region small business.

## Pricing for agency budgeting

- Dev store: **free** during build
- Basic plan post-transfer: **$39/mo** ([Shopify pricing](https://www.shopify.com/pricing))
- Themes: Dawn (default fork-target) is **free**. Premium themes from the Shopify Theme Store run $150-$350 one-time.
- Easify Custom Product Options: **free** tier for our typical engraving-style use case ([Easify on App Store](https://apps.shopify.com/easify-product-options))

## Recommended Shopify apps (engraving / personalization)

### Easify Custom Product Options

The agency default for any client needing customer-facing text-input + font-picker personalization (engraving, monogramming, custom messages). Free tier covers the typical use case.

**Font picker capabilities** ([docs](https://easifyapps.com/docs/font-picker/)):

- **Curated Google Fonts** -- admin picks a specific subset of Google's library to expose on a product. Best when the client wants a controlled, branded look without proprietary fonts.
- **Full Google Fonts library** -- expose the entire Google Fonts catalog. Maximum customer choice but more visual chaos.
- **Custom font upload** -- admin uploads their own font files (TTF/OTF). Use this when the client has a proprietary engraving / branding font and wants the on-page preview to match the physical output *exactly*.

The custom-upload path eliminates the "preview is an approximation" expectation-setting problem -- what the customer sees on the page IS what gets engraved, because the font on the page came from the same file the engraving machine uses.

**Per-product option-set assignment.** Create an option set (e.g., "Ring Fonts" with 6 selected fonts), then apply it to a specific product or group of products. Different option sets per product category is the standard pattern (Ring Fonts vs Lighter Fonts vs Memorial Fonts).

**Order capture.** Both the customer's typed text and the font name they picked land as line-item properties on the order, visible in the Shopify order dashboard without any extra configuration.

**Limits on free tier.** 15 option types total (text input + font picker uses 2 of them, plenty of headroom). Unlimited products and orders. Live preview personalizer is a Pro-tier feature ($9.99/mo) -- not needed for the standard font-picker workflow.

**Setup workflow during a build:**
1. Install Easify on the dev store from the Shopify App Store.
2. For each product category, create one option set: Text input field (engraving text) + Font picker (curated/full Google Fonts OR uploaded font files).
3. Assign each option set to the relevant products by ID or by tag.
4. Test on one product per category before bulk-assigning.

Verified workflow as of 2026-06-01 (engraving-vertical client build prep).

## Anti-bot

Shopify storefronts (`*.myshopify.com` and merchant custom domains) are permissive -- no observable anti-bot on standard product pages. Scrape-friendly for catalog migration *in reverse* (e.g., migrating from one Shopify to another).

The admin (`*.myshopify.com/admin`) requires OAuth -- not directly scrapeable. Use the official Admin API (REST or GraphQL) instead.

## Reference

- Partner dashboard: <https://partners.shopify.com>
- Shopify CLI install: `npm install -g @shopify/cli @shopify/theme`
- Dawn theme repo: <https://github.com/Shopify/dawn>
- Shopify Dev MCP install: see <https://shopify.dev/docs/api/mcp> (versioned docs + schema introspection)
- Liquid reference: <https://shopify.dev/docs/api/liquid>
- GraphQL Admin API reference: <https://shopify.dev/docs/api/admin-graphql>

## Last verified

2026-06-01 -- engraving-vertical client build prep. Partner-store transfer mechanics, CLI workflow, GraphQL bulk-import paths, and US Shopify Payments requirements all verified against current Shopify Help Center + dev docs.

## Related

- [[../primitives/llm-deep-research-loop]] -- pattern for using me to write Liquid sections from a Lovable mockup
- [[lovable]] -- the mockup tool we build from; Lovable → Shopify is *translation*, not export
- [[amazon]] -- common upstream source for catalog migration into Shopify
- [[../output-schemas/etsy-product-catalog]] -- structurally compatible with Shopify product schema
