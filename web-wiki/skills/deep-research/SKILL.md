---
name: deep-research
description: Self-directed multi-source investigation with structured-record output, gap-finding loop, and lateral-strategy generation. Use when the task is open-ended ("find everything about X" or "build a directory of Y"), not for known-URL scrapes.
---

# Deep Research

## Read first

- [[../../wiki/primitives/gap-finding-loop]] -- the central pattern; the rest of this skill is in service of running this loop well.
- [[../../wiki/output-schemas/company-profile]] -- the canonical structured-record shape this skill produces.
- [[../../wiki/escalation-ladders/llm-as-tool]] -- picking the right LLM rung for extraction.

## When NOT to use this skill

- Known URL set to scrape → [[../webscraping/SKILL]].
- Multi-stage pipeline → [[../web-agent/SKILL]].
- One-off lookup → just search.

## Augmented patterns

- **Atomic unit is a STRUCTURED RECORD, not a free-text fact.** Free-text fact accumulation doesn't converge; structured records dedupe and complete cleanly. Every research run produces records matching a schema; the schema dictates which fields are "missing" and drive the next round.
- **Self-directed gap-finding loop.** After each round, inspect the current dataset: for each record, list missing fields. Group records by missing-field profile. Generate targeted queries for each group. Repeat until no new records and no new fields close in N rounds. See [[../../wiki/primitives/gap-finding-loop]].
- **Lateral-strategy engine.** After obvious queries exhaust, prompt the LLM for creative angles (LinkedIn lookups, press-release mining, Crunchbase cross-refs, conference attendee lists). Surfaces records the direct searches miss.
- **Dedup by normalized key, not text hash.** "Acme Inc." and "Acme, Inc" must merge. Lowercase, strip punctuation, strip legal-entity suffixes, collapse whitespace, then key on the result. See [[../../wiki/anti-patterns/unkeyed-deduplication]].
- **Provenance binding per field.** Each field has a source URL + evidence string. Records without provenance get pruned at end of run -- defense against LLM hallucination.

## Quick Start

```bash
# Basic research
python scripts/research_runner.py --query "university spinout startups"

# Deep research with multiple rounds
python scripts/research_runner.py --query "AI startups" --max-rounds 5

# Resume from checkpoint
python scripts/research_runner.py --resume
```

## Workflows

### Basic Research
1. Define scope and success criteria
2. Generate search query variants (5-10 angles)
3. Execute parallel searches across sources
4. Score and triangulate sources
5. Synthesize findings, identify gaps
6. Generate structured report with citations

### Gap-Driven Research (iterative)
1. Run initial research round
2. Analyze results for missing fields (founders, URLs, unverified claims)
3. Generate targeted follow-up searches
4. Re-triangulate with new sources
5. Repeat until quality gates met

## Examples

Research university spinout startups (sample year) with founder verification:
```bash
python scripts/research_runner.py --query "university spinout startups 2024" --max-rounds 3
```

Resume interrupted research:
```bash
python scripts/research_runner.py --resume
```

Analyze missing fields in existing results:
```python
from scripts.gap_analysis import analyze_gaps
gaps = analyze_gaps("results.json")
for record in gaps.missing_founders():
    print(f"Need founder: {record['name']}")
```

## Quality Gates

Research continues until:
- All sub-topics reach 80%+ confidence
- OR max rounds reached
- OR user interrupts

| Mode | Min Sources | Credibility | Time |
|------|-------------|-------------|------|
| Quick | 10 | >60% | 2 min |
| Standard | 15 | >60% | 5 min |
| Deep | 25 | >70% | 10 min |

## Source Credibility Tiers

| Tier | Domains | Weight |
|------|---------|--------|
| 5 | .edu, .gov, crunchbase.com, pitchbook.com, sec.gov | Highest |
| 4 | .org (major), techcrunch.com, reuters.com, bloomberg.com | High |
| 3 | .org, linkedin.com, wikipedia.org | Medium |
| 2 | medium.com, reddit.com | Low |
| 1 | quora.com | Lowest |

## Scripts

| Script | Purpose |
|--------|---------|
| `research_runner.py` | 8-phase research orchestrator |
| `google_search.py` | Execute real Google searches with Selenium |
| `gap_analysis.py` | Find missing fields in results |
| `checkpoint.py` | Save/resume research state |
| `query_generator.py` | Generate diverse search queries |

## Google Search Integration

The skill now uses `undetected-chromedriver` to perform actual Google searches:

```bash
# Single search
python scripts/google_search.py "AI startups"

# Batch from file
python scripts/google_search.py --batch queries.txt --output results.json

# Integrated with research runner
python scripts/research_runner.py --query "university spinout startups" --max-rounds 3
```

Key features:
- Uses `undetected-chromedriver` to bypass CAPTCHA
- Rate limiting between searches (3-6 seconds)
- Checkpoint resume capability
- Extracts title, URL, and snippet from results

## 5-Phase Research Pipeline

1. **Phase 1 - Research Planning**: Gemini decomposes task into sub-topics with search strategies
2. **Phase 2 - Search & Extract**: Execute queries, scrape pages, extract facts using Gemini
3. **Phase 3 - Deep Analysis**: Reason about gaps, check contradictions, decide continue/complete
4. **Phase 4 - Compile Report**: Output CSV + TXT + HTML formats
5. **Phase 5 - Self-Verification**: Review own output, identify gaps, close with follow-up searches

Output directory structure:
```
<output_dir>/
    rounds/round_NNN_facts.csv     ← per-round progress snapshot
    cache/                         ← raw page text keyed by URL hash
    research_data.json             ← full fact + source database
    .csv
    .txt
    .html
```

## Gemini Integration

Uses `GeminiSession` from `gemini_tool.py` for persistent LLM calls:

```python
from gemini_tool import GeminiSession

session = GeminiSession(verbose=True)
session.start()
response = session.prompt("Your research prompt here")
session.stop()
```

## Confidence Tracking

Sub-topics have confidence scores that update as research progresses:
- 0.0-0.4: Incomplete (needs more searches)
- 0.4-0.8: Partial (some gaps remain)
- 0.8-1.0: Complete (topic thoroughly covered)

Research continues until all sub-topics reach 80%+ confidence.

See [REFERENCE.md](REFERENCE.md) for detailed 8-phase pipeline, source credibility tiers, and query decomposition strategies.
