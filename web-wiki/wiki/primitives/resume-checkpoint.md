# Resume / Checkpoint

Persist scrape state to disk after each unit of work so interruption (crash, network, ctrl-C) doesn't lose hours.

## When to use

- Any scrape with >50 units (URLs, queries, listings).
- Any LLM-in-loop pipeline where re-running a step costs API budget.
- Anything you've ever been bitten by losing.

## Pattern

Per-unit JSON file in a `state/` directory, keyed by a stable identifier (listing ID, normalized company name, query hash).

```python
def is_done(unit_id, state_dir):
    return (state_dir / f"{unit_id}.json").exists()

def save_result(unit_id, result, state_dir):
    (state_dir / f"{unit_id}.json").write_text(json.dumps(result, default=str))

# Main loop
for unit_id in all_units:
    if is_done(unit_id, state_dir):
        continue
    result = do_work(unit_id)
    save_result(unit_id, result, state_dir)
```

## Why per-unit files, not one big JSON

- Atomic writes (one file rename = consistent).
- No risk of corrupting the whole dataset on a partial write.
- Easy to inspect: `ls state/ | wc -l` tells you progress.
- Easy to selectively re-run: delete one file, re-run.

## Combining files at the end

`reference/combine_json.py` -- trivial glob + concat for when downstream wants one file. Keep state per-unit during the run; combine on demand.

## Pipeline-level checkpoint

For multi-stage pipelines, checkpoint at stage boundaries too. See [[shared-browser-session]] and `skills/web-agent/scripts/pipeline_runner.py`.

## Failure mode -- "resume" that re-fetches

A common bug: `is_done` returns True but the actual data file is empty or corrupted from a previous partial write. Defense: validate the loaded JSON before counting the unit as done. Cheap, prevents silent skip-on-bad-data.

## Reference

- `reference/etsy_shop_scraper.py` -- per-listing JSON files.
- `reference/startup_researcher.py` -- per-record checkpoint.

## Related

- [[shared-browser-session]] -- stage-level checkpointing.
- [[../anti-patterns/silent-failure]] -- what happens without validation.
