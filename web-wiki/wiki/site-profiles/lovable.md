# Lovable

Lovable.dev hosts generated React apps at `*.lovable.app`. Apps generated for the onboarding pipeline often expose an internal upload endpoint (e.g., `https://<your-app>.lovable.app/internal`) that accepts a JSON file and processes it server-side.

Anti-bot: none observed on `*.lovable.app` apps as of 2026-Q2. The hosting layer is permissive.

## Working approach -- file upload to internal page

Pattern (full impl in `skills/web-agent/scripts/web_app_interact.py`):

1. Navigate to the internal URL.
2. Wait for any `<input>` to appear in DOM.
3. `find_element(By.CSS_SELECTOR, 'input[type="file"]').send_keys(abs_path)`.
4. Wait for completion: URL change OR success selector. Not a fixed sleep.

## Critical traps

- **Hidden file input.** The visible button is a wrapper; the actual `<input type="file">` is hidden but in the DOM. Don't click the button -- it opens a native dialog Selenium can't drive.
- **Path must be absolute.** Relative paths silently fail.
- **No completion signal by default.** App-specific. For the mockup generator: success = URL changes off `/internal`. Read the app's behavior and pick the right signal.
- **Chrome major drift breaks `undetected-chromedriver`.** Surface `--chrome-major` as a CLI flag. See [[../../skills/scraper-doctor/SKILL]].

## Controlled-input forms (React)

If you need to fill an input that doesn't accept `send_keys` (controlled React component), use `set_controlled_value` from `web_app_interact.py`. It sets `.value` via the native setter AND fires `input` + `change` events so React's state updates.

## Generating a new site -- scaffold-then-fill-in pattern

**Verified pattern from production Lovable builds** (Altena, others). Don't send one giant prompt and hope Lovable executes everything. Structure as:

1. **Scaffold prompt (Phase 1)** -- paste only the structural sections: brand overview, info architecture, page list, navigation, design tokens, footer. Lovable generates the skeleton site.
2. **Fill-in prompts (Phase 2+)** -- separate prompts per content-heavy section: hero copy, product detail copy, story page, contact page. Each prompt is short, targeted, and modular.
3. **Update prompts (delta files)** -- when iterating on a live site, write deltas: "this section overrides v1, when conflict this file wins, do not re-scaffold; edit in place." Lovable handles deltas better than re-prompted full briefs.

Why this works:
- **Lovable times out / drifts on huge prompts.** A 20KB initial brief with everything causes worse output than a 4KB scaffold + targeted follow-ups.
- **Sections become reusable briefs.** A well-written "Section 2 -- Image Direction" doubles as an image-gen brief outside Lovable. A "Section 5 -- Voice and Copy" is also a copywriting LLM prompt.
- **Iteration cycles are cheaper.** When the client wants a hero edit, you don't re-send the whole site brief; you send the delta for that section.

Convention (from Altena workflow):
- `<project>_lovable_prompt.md` -- Phase 1 scaffold.
- `<project>_lovable_updates.md`, `_updates_v2.md`, etc. -- incremental deltas.
- Each section explicitly marked as scaffold-vs-fill-in-vs-delta so Lovable knows whether to re-render or edit in place.

## Reference

- `reference/mockup_uploader.py` -- full upload primitive.
- `reference/main.py` -- pipeline that ends in a Lovable upload.

Last verified: 2026-05-30.
