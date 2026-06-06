---
name: placeholder-tbd
description: TBD and TODO stubs in KB entries are dead weight -- write or delete, never park
---

# Placeholder TBDs

## The trap

An entry gets created with structure but no content. Headings like "Approach: TBD," "Examples: TODO," "Edge cases: to be filled in later." The entry exists in the index, takes up a slot, and contributes nothing when retrieved.

## Why it's tempting

Writing the scaffold feels like progress. It captures intent, claims a name, marks the topic as "covered." The actual content can come later, when the example arises, when you have more time. It rarely does.

## The cost

Two failure modes, both bad. The first: a future session retrieves the entry expecting guidance, finds "TBD," wastes the retrieval, and falls back to defaults. The second, worse: the entry is treated as authoritative because it's in the KB, and the empty scaffolding leaks into responses as vague non-answers. Either way, the KB's credibility erodes -- once a reader hits two or three TBDs, they stop trusting any retrieval.

## The fix

Write the entry now, with whatever you actually know, or delete the file. If you can't write three concrete sentences about the topic, you don't have a KB entry yet -- you have an unanswered question. Put the unanswered question in a backlog, not in the KB.

The threshold for "written" is the deletion test: would removing this entry change a reader's behavior? If yes, ship it. If no, the scaffold isn't doing the work the scaffold pretends to do.

## A recognizable example

```markdown
# Handling rate limits

## Strategy
TBD -- need to investigate.

## Examples
TODO: add real ones after the next incident.

## Anti-patterns
(to be filled in)
```

This entry promises content it doesn't deliver. Better: delete the file and open an issue titled "research: rate-limit strategy." The KB stays trustworthy; the open question stays visible in the right place.
