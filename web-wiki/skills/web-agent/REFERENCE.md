# web-agent -- Reference

Deep-context for [[SKILL]]. Patterns drawn from production reference files; sanitized for reuse.

## Pipeline composition -- worked example

Three-stage pipeline: find email for an Etsy shop → scrape products → upload combined JSON to a Lovable web app.

```
[ Stage A: find email ] ─┐
                          ├─► shared cookies (one Google login)
[ Stage B: scrape shop ] ─┤
                          ├─► shared cookies (one Etsy session)
[ Stage C: upload JSON ] ─┘
                          └─► shared cookies (one Lovable session)
```

Naive approach: three scripts, three browsers, three logins, three captcha clears. Loses cookies on every run.

Correct approach (`scripts/pipeline_runner.py`):

1. One `undetected-chromedriver` instance, started once.
2. Cookies persisted per service in `~/.web_agent/cookies/<service>.json`.
3. Each stage is a function that takes `(driver, state)` and returns `(state, artifact)`.
4. `artifact` is written to a stage-output directory before the next stage starts. A failure mid-pipeline lets `--resume` skip completed stages.
5. Final stage cleanup tears down the driver.

This is distilled from `reference/main.py`.

## Web-app interaction -- Lovable upload (worked example)

A Lovable-hosted mockup generator (example URL: `https://<your-mockup-app>.lovable.app/internal`) accepts a JSON file upload. The visible UI is a button; the actual input is a hidden `<input type="file">`.

Working pattern (`scripts/web_app_interact.py`):

```python
driver.get(url)
WebDriverWait(driver, 20).until(EC.presence_of_element_located((By.TAG_NAME, "input")))
file_input = driver.find_element(By.CSS_SELECTOR, 'input[type="file"]')
file_input.send_keys(os.path.abspath(json_path))

# Wait for the completion signal -- the app redirects or shows a specific element
WebDriverWait(driver, 60).until(
    lambda d: d.current_url != url or d.find_elements(By.CSS_SELECTOR, ".success-marker")
)
```

Failure modes seen in production:

- **Hidden file input not in DOM yet.** Wait for it explicitly; don't assume immediate availability.
- **Native file dialog opens instead.** You clicked the visible button. Find the underlying `<input>` and `send_keys` to it directly.
- **No completion signal.** A timeout-based "wait 10 seconds and hope" is fragile. Read what the app *does* on success (URL change, specific element appearance, network call completing) and wait on that.
- **Chrome version drift breaks `undetected-chromedriver`.** Surface `--chrome-major` as a CLI flag. See [[../scraper-doctor/SKILL]].

## Shared session -- handoff between stages

When Stage A logged into Google and Stage B needs a Google session, the cookies should be reused -- but they must be **saved at the right moment**.

Wrong: save cookies at process exit. If the process crashes, cookies are lost.

Right (`scripts/shared_session.py`):

1. After successful login or first successful authenticated request, save cookies immediately.
2. Save cookies again after each successful stage.
3. On startup, load cookies before any navigation. Some sites only honor cookies if set before the first request.
4. Use `0o600` file permissions. These cookies are session tokens.

## When to use the umbrella vs. focused skills

| If the project is... | Use |
|---|---|
| One scraper for one site | [[../webscraping/SKILL]] |
| One scraper that's failing | [[../scraper-doctor/SKILL]] |
| One Gemini batch job | [[../pseudo-api/SKILL]] |
| One open-ended research goal | [[../deep-research/SKILL]] |
| Multi-stage pipeline | This skill |
| Drive a web app | This skill |
| Anything with "and then upload to..." | This skill |

## Anti-patterns specific to umbrella work

- **Spawning fresh browsers per stage.** See above -- kills cookie continuity, looks bot-like, slow.
- **Treating the umbrella as the place to put everything.** If a pattern belongs in a focused skill or the wiki, put it there. The umbrella stays small.
- **Hardcoding pipeline shape.** A pipeline runner that only handles 3 stages is broken. Use a list of stage functions.
- **No checkpoint between stages.** If stage 3 fails after stage 1 + 2 succeeded, those succeeded results must be on disk. See [[../../wiki/primitives/resume-checkpoint]].
