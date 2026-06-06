# Escalation Ladder -- LLM as Tool

For pipelines with an LLM in the loop (extraction, gap-finding, classification, dedup). Top-to-bottom; stop at the first rung that's cost-and-quality acceptable.

## Rungs

### 1. Anthropic / OpenAI / Google API
- Default. Reliable, fast, has SLA.
- Cost is per-token; for large jobs, profile prompt size and switch to cheaper models for cheap subtasks.

### 2. Browser pseudo-API (Gemini, ChatGPT, Claude web)
- For free-tier access when you don't have API credit, or when you specifically want web-UI parity (rendered tables, image upload).
- See [[../../skills/pseudo-api/SKILL]].
- Slower than API. Less reliable (UI changes, rate limits, session rot).

### 3. Human-in-loop
- For high-stakes judgments where LLM accuracy is insufficient.
- Pause execution, surface the question, resume on answer.

## When to mix

A pipeline can use multiple rungs at different stages:

- API for extraction (high volume, structured).
- Browser pseudo-API for occasional quality-check spot-prompts (low volume, free-tier).
- Human for ambiguous dedup decisions (low volume, high stakes).

## Cost discipline

- **Profile prompt size before scaling.** A 4k-token prompt sent 10k times is $X; the same data at 1k tokens is $X/4.
- **Cache repeated context.** If every prompt has a 3k-token preamble, use prompt caching (Anthropic) or vector-retrieve only the relevant chunk (OpenAI).
- **Smallest model that passes.** Don't default to the flagship; benchmark cheaper models on your task first.

## Reference

- `reference/gemini_tool.py` -- browser pseudo-API for Gemini.
- `reference/startup_researcher.py` -- LLM-in-loop research with structured extraction.

## Related

- [[../primitives/gap-finding-loop]] -- pattern that depends on this ladder.
- [[../../skills/pseudo-api/SKILL]] -- rung 2 implementation.
- [[../../skills/deep-research/SKILL]] -- typical consumer.
