# Mockup Generator (Lovable-hosted)

An internal Lovable-hosted app (example URL: `https://<your-mockup-app>.lovable.app/internal`). Accepts a combined product-catalog JSON and renders a mockup site from it -- the final step of the [[../../skills/shop-onboarding-pipeline/SKILL]] data flow.

## Upload flow

Same hidden-input pattern as the parent [[lovable]] profile, with one app-specific completion signal.

1. Navigate to `/internal`.
2. Wait for `input[type="file"]` to attach to the DOM (it is hidden behind a styled button).
3. `find_element(...).send_keys(<absolute path to combined.json>)`.
4. **Completion signal: URL changes off `/internal`.** Wait up to ~120s. No spinner, no toast -- only the URL transition is reliable.

Full impl: `skills/shop-onboarding-pipeline/scripts/mockup_uploader.py`.

## Input shape

The JSON must match [[../output-schemas/etsy-product-catalog]]. The app is permissive about extra fields but will silently drop products missing `title`, `price`, or `photos`.

## Critical traps

- **Don't click the visible button.** It triggers the native OS file dialog, which Selenium cannot drive. Always inject the path into the hidden input.
- **Absolute paths only.** Relative paths produce a silent no-op.
- **One upload per session.** The app navigates away on success; if you need to re-upload, navigate back to `/internal` first.
- **Cookies don't help.** The app is stateless from the user's perspective. Don't expect session continuity to gate access.

## When the app changes

The mockup generator is itself a Lovable app. If the selector or completion signal drifts, update this profile and `mockup_uploader.py` in lockstep. Capture the change via `/lesson`.

## Related

- [[lovable]] -- general Lovable hosting patterns
- [[../output-schemas/etsy-product-catalog]]
- [[../primitives/cookie-persistence]]
