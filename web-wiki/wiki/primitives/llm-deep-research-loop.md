# LLM Deep-Research Loop

Pattern for driving Gemini / ChatGPT / Claude *web* (not API) Deep Research as an LLM-in-loop step inside a larger pipeline. Used in [[../../skills/shop-onboarding-pipeline/SKILL]] step 3 (competitor research).

## When to use

- You need *visual* and *current* web context the API can't surface (image-grounded competitor analysis, design trend snapshots, product photography style).
- The research task is open-ended and benefits from the chat product's iterative refinement UX.
- You're willing to accept a human-in-loop pause for the 5–15 minute deep-research run.

## When NOT to use

- The query is closed-form and the API can answer it cheaper. Use [[../site-profiles/gemini-web]] only when web context is the whole point.
- You need throughput. This primitive is per-client, not per-thousand.

## The loop

```
seed prompt
   │
   ▼
[run deep research]  ←─────────┐
   │                           │
   ▼                           │
draft report                   │
   │                           │
   ▼                           │
gap check (Claude/grep)        │
   │                           │
   ├─ gaps found? ─── yes ─────┘  (refine prompt → re-run)
   │
   no
   ▼
final report → next pipeline stage
```

## Seed prompt template

Every deep-research run starts from a structured seed, not free-text:

```
Subject: <client/brand name + vertical>
Context: <2-3 lines from client_ethos.md -- values, audience, USP>
Known competitors: <3-5 named competitors with URLs>
Geographic scope: <city/region/national/global>
Objectives:
  1. Visual identity audit of each named competitor (color, typography, imagery style).
  2. Positioning gaps the client could occupy.
  3. "Copyable" elements -- what's working that we should reference.
  4. Recent (≤12 mo) trends in this vertical.
Deliverable: a 3-5 page markdown report, structured by objective, with image references.
```

## Gap-check pass

After the first run, before accepting:

1. Grep the report for the named competitors -- did the model actually cover each one?
2. Are visual citations present (image URLs / screenshots), or only text descriptions?
3. Does the report propose ≥3 actionable positioning gaps, or just summarize?
4. Is anything contradicted by `client_ethos.md`?

If any answer is no → refine the seed (add specificity), re-run. ≤2 refinement passes is typical; if you're on pass 3, the underlying question is wrong, not the prompt.

## Anti-patterns

- **Don't feed it the whole intake folder.** The chat product truncates context silently. Feed it the 2-3 most load-bearing facts from `client_ethos.md`.
- **Don't run it without named competitors.** "Who are competitors of X" produces tourist-pamphlet output. Seed the list yourself first.
- **Don't trust prose-only reports.** If the model didn't surface images, it didn't really do visual research -- make that explicit in the seed.
- **Don't loop forever.** Cap at 2 refinement passes. Beyond that, the bottleneck is your seed, not the model.

## Related

- [[../site-profiles/gemini-web]] -- driving Gemini chat (the recommended tool for Deep Research)
- [[gap-finding-loop]] -- the more general gap-then-refine pattern
- [[../../skills/pseudo-api/SKILL]] -- if you want to automate this end-to-end instead of human-in-loop
