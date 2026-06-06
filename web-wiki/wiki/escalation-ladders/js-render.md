# Escalation Ladder -- JS Render

For pages where data only appears after JS executes. Top-to-bottom; stop at the first rung that returns the data.

## Rungs

### 1. Confirm JS is actually required
- Run [[static-fetch]] first. If `curl_cffi` returns the data, no JS is needed and you don't belong here.
- View page source (not inspect element) -- if your data is in the HTML response, it's not JS-rendered.

### 2. Find the underlying API call
- Open dev tools → Network → XHR/Fetch.
- Replay the JSON API call directly. Faster, less detection exposure than running a browser.
- See [[static-fetch]] rung 2.

### 3. Playwright (default config)
- `pip install playwright; playwright install chromium`
- Headed (NOT headless -- see [[../anti-patterns/headless-default]]).
- Good for sites with weak bot detection.

### 4. `playwright-stealth` or `nodriver`
- When Playwright is detected. `nodriver` is CDP-based and bypasses most webdriver-detection.

### 5. `undetected-chromedriver`
- Most resilient to behavioral and fingerprint checks.
- Slowest. Real Chrome major version must match local install.
- Use when [[../anti-bot/perimeterx]], hard [[../anti-bot/cloudflare]], or login walls require full-session simulation.

### 6. Residential proxy + 5
- When IP reputation dominates regardless of fingerprint quality.
- See [[../anti-bot/ip-reputation]].

## Decision triggers

| Symptom | Rung |
|---|---|
| HTML has the data | Use [[static-fetch]] |
| Network tab has JSON API | 2 |
| 200 but empty DOM | 3 |
| 403 on browser too | 5 (with residential proxy if needed) |
| "Just a moment..." Cloudflare challenge | 4 or 5 |
| Need to login | 5 + [[../primitives/cookie-persistence]] |

## Universal rules at this layer

- Headed > headless. Detection is much cheaper than rendering. See [[../anti-patterns/headless-default]].
- Jitter your delays. Uniform timing is fingerprintable. See [[../anti-patterns/polling-without-jitter]].
- One browser per process. See [[../anti-patterns/parallel-uc-instances]].
