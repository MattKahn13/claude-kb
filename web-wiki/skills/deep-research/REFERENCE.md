# Deep Research Reference

## Record Schema Design

Define schema based on research goals:

```python
RECORD_FIELDS = [
    "entity_name",       # Required - canonical name
    "description",       # 1-2 sentence summary
    "url",               # Proof URL
    "founders",          # Founder names (or "Unknown")
    "industry",          # Sector/vertical
    "status",            # Active/Acquired/Closed/Unknown
    "affiliation_type",  # Faculty/Alumni/Student/Incubator/Unknown
    "affiliation_evidence",  # 1-sentence proof of connection
    "source_url",        # Where found
    "source_credibility", # 1-5 rating
    "verified",          # Cross-referenced from 2+ sources
    "all_sources",       # List of all source URLs
    "notes",             # Free-text
]
```

## Source Credibility Tiers

| Tier | Score | Sources |
|------|-------|---------|
| 5 | Highest | .edu, .gov, Crunchbase, PitchBook |
| 4 | High | .org, TechCrunch, Reuters, Bloomberg |
| 3 | Medium | LinkedIn, Forbes, Wikipedia |
| 2 | Low | Medium, Reddit |
| 1 | Minimal | Quora |

## Name Normalization

```python
import re

def normalize_name(name):
    n = name.strip().lower()
    n = re.sub(r",?\s*(inc\.?|llc\.?|ltd\.?|corp\.?|co\.?|plc\.?)$", "", n)
    n = re.sub(r"[^\w\s]", "", n)
    n = re.sub(r"\s+", " ", n).strip()
    return n
```

## Blocklist Pattern

```python
BLOCKLIST = {
    "google", "facebook", "meta", "amazon", "apple", "microsoft",
    "uber", "airbnb", "salesforce", "oracle", "ibm", "intel",
    # Add known non-qualifying entities
}
```

Also add organizational signals:
```python
ORG_SIGNALS = [
    "venture fund", "ventures fund", "angel", "capital fund",
    "incubator", "accelerator program", "i-corps",
    "hackathon", "startup alliance"
]
```

## Gap Analysis Queries

Target missing fields with specific searches:

| Missing | Query Template |
|---------|---------------|
| Founders | `"<company> founder"`, `"<company> CEO"` |
| URLs | `"<company> site:crunchbase.com"` |
| Verification | `"<company> <institution> startup"` |
| Status | `"<company> acquired closed funding"` |
| LinkedIn | `"<company> site:linkedin.com"` |
| Patents | `"<company> site:patents.google.com"` |

## 8-Phase Pipeline Details

### Phase 1: SCOPE
```python
scope_document = {
    "core_components": ["..."],
    "stakeholder_perspectives": ["..."],
    "success_criteria": ["..."],
    "boundaries": ["..."],
    "depth_mode": "standard"  # quick/standard/deep
}
```

### Phase 2: PLAN
```python
research_plan = {
    "primary_sources": ["..."],
    "secondary_sources": ["..."],
    "query_variants": ["..."],
    "triangulation_approach": "...",
    "time_estimate": "...",
    "quality_gates": ["..."]
}
```

### Phase 3: RETRIEVE
Use parallel execution for maximum speed:
```python
async def parallel_retrieve(queries):
    tasks = [search_and_scrape(q) for q in queries]
    results = await asyncio.gather(*tasks)
    return flatten(results)
```

### Phase 4: TRIANGULATE
```python
def cross_reference(claims):
    verified = []
    for claim in claims:
        sources = find_sources(claim)
        if len(sources) >= 3:
            verified.append(claim)
    return verified
```

## Multi-Round Strategy

```
Round 1:  Broad discovery (general queries)
Round 2:  Source-specific (site:.edu, site:crunchbase.com)
Round 3:  Gap-filling (missing fields for known entities)
Round 4:  Creative angles (LinkedIn, patents, press releases)
Round 5+: Re-checking sources, recent updates
```

## Perpetual Mode Cooldown

When running perpetually, implement exponential backoff:

```python
COOLDOWN_BASE = 300   # 5 min
COOLDOWN_MAX = 3600   # 1 hour
BACKOFF = 1.5

def calculate_cooldown(dry_rounds):
    return min(COOLDOWN_BASE * (BACKOFF ** dry_rounds), COOLDOWN_MAX)
```

## Extraction Prompt Template

```
You are extracting [entity type] records from a web page.

RESEARCH GOAL: [goal description]
SOURCE URL: [url]
SEARCH STRATEGY: [strategy name]

═══════════════════════════════════════════════════════
CRITICAL RULES:
═══════════════════════════════════════════════════════
Only extract entities that [qualifying criteria]
Do NOT extract [exclusion criteria]
Quality > quantity -- when in doubt, omit

INSTRUCTIONS:
1. Extract [entity] that match the criteria
2. For each, capture: [field list]
3. If info missing, use "Unknown"
4. If URL available, capture as proof_url

Return ONLY valid JSON array:
[
    {"field1": "value", "field2": "value"},
    ...
]

If NO relevant entities found, return []
```

## Strategy Generation Prompt

For gap-filling, ask LLM to generate creative strategies:

```
Think creatively about these angles:
A) TARGETED LOOKUPS: "<company> founder", "<company> site:crunchbase.com"
B) DISCOVERY: New sources, recent companies, press releases
C) CROSS-REFERENCING: Take known founder → find other companies
D) TEMPORAL: Coverage from specific years?

ALWAYS generate 5-15 actions with 2-4 queries each.
Never return empty actions.
```

## Checkpoint Structure

```json
{
    "query": "original research query",
    "records": {"normalized_name": {...}},
    "queries_used": ["query1", "query2"],
    "urls_visited": ["url1", "url2"],
    "round": 5,
    "dry_rounds": 0,
    "cooldown": 300,
    "_meta": {
        "saved_at": "ISO timestamp",
        "version": "1.0"
    }
}
```

## CSV Output Format

```python
CSV_COLUMNS = [
    "Name",
    "Founders",
    "Description",
    "URL",
    "Affiliation Type",
    "Industry",
    "Status",
    "Source",
    "Credibility",
    "Verified",
    "Notes"
]
```

## Evaluation Criteria (RACE)

For assessing research quality:
- **Comprehensiveness**: Coverage of all relevant entities
- **Accuracy**: Correct information from verified sources
- **Citations**: Proper attribution to sources
- **Timeliness**: Recent and up-to-date information
