# Wiki -- Index

The deep knowledge layer. Skills are short because they cite into here.

## Sections

- [[site-profiles/INDEX]] -- what we know about specific sites/services
- [[anti-bot/INDEX]] -- protection systems and bypass ladders
- [[primitives/INDEX]] -- reusable patterns with reference scripts
- [[escalation-ladders/INDEX]] -- decision flows for picking technique by symptom
- [[output-schemas/INDEX]] -- canonical JSON shapes for common artifacts
- [[anti-patterns/INDEX]] -- explicit "don't do this" with reasons

## Editorial conventions

- Every entry contains at least one fact Claude can't trivially derive.
- Every entry cites a verified source (reference file, tested URL, dated observation).
- One paragraph summary at top.
- `[[]]` cross-links throughout -- the wiki is a navigable graph.
- No code blocks longer than ~10 lines. Working code goes in `skills/*/scripts/`.

## How a typical lookup goes

1. Hit a symptom or task → check [[escalation-ladders/INDEX]] for the right ladder.
2. The ladder names a primitive or site profile → follow the link.
3. The primitive references a script → use that script, don't re-implement.
4. About to commit a familiar shortcut → check [[anti-patterns/INDEX]] first.
