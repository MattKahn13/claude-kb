# Gap-Finding Loop

Self-directed research: instead of running a fixed query list, inspect the current dataset after each round, identify holes (missing fields per record), and generate targeted queries for those specific holes.

## When to use

Open-ended research tasks where the target is a structured dataset, not a known URL set. "Find every MIT-affiliated startup with founders + URL + stage." You don't know in advance which queries will surface which startups.

## When NOT to use

- Known URL list. Just iterate.
- Single-record lookup. Just search.

## Pattern

```
loop:
  for each known record:
    list missing fields  (per the target schema)
  group records by missing-field profile
  for each group:
    generate targeted queries:
      - field-specific ("X founders linkedin")
      - source-specific ("X site:crunchbase.com")
      - lateral ("X press release", "X team page")
  execute queries (parallelizable)
  extract structured records via LLM
  dedupe by normalized key
  merge into dataset
  if no new records and no new fields in N rounds:
    stop
```

## Critical design decisions

- **Atomic unit is a STRUCTURED RECORD, not a fact.** Free-text fact accumulation never converges; structured records dedupe and complete cleanly.
- **Dedupe by normalized key** (lowercased + stripped + canonical company-name), not text hash. "Acme Inc." and "Acme, Inc" must merge.
- **Lateral strategy engine.** After obvious searches run dry, prompt the LLM for creative angles (LinkedIn lookups, press-release mining, Crunchbase cross-refs). Drawn from `startup_researcher.py`'s lateral engine.
- **Per-record gap report.** A record with all-fields-filled is done. The loop terminates when every record is done or stuck.

## Failure mode -- converging on garbage

If the LLM hallucinates a record in round 1, the gap-finder will spend rounds trying to "fill" it. Defense: provenance binding (every field has a source URL); records without provenance get pruned at end of run.

## Reference

- `reference/startup_researcher.py` -- full implementation including gap inspector, query generator, lateral strategy engine.

## Related

- [[../../skills/deep-research/SKILL]] -- uses this primitive.
- [[../output-schemas/company-profile]] -- typical schema this loop produces.
