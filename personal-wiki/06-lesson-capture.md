---
name: lesson-capture
description: A slash-command pattern that distills an observation in seconds and routes it to the right entry.
---

# Lesson Capture

The improvement loop in `05-improvement-loop.md` only works if step 2 (distill) and step 3 (write) are cheap. A slash command makes them cheap.

## The shape

```
/lesson <facet> <symptom> | <root cause> | <fix>
```

`<facet>` is the KB area: `style`, `workflow`, `vocab`, `anti-pattern`, `people`, `context`, etc. It maps one-to-one to a top-level directory. `<symptom>` is what went wrong. `<root cause>` is why. `<fix>` is the concrete change.

Concrete example:

```
/lesson workflow Claude wrote three paragraphs explaining a one-line fix | preference for terse responses on bug fixes not captured | add workflows/response-length.md saying "bug-fix responses: the diff plus one sentence; expand only if asked"
```

That single command, in the time it takes to type it, captures the symptom, the root cause, and the fix. The slash command body parses it, finds or creates the right entry, appends or refines, and (under the gate) auto-commits.

## Why structured capture beats freeform journaling

Freeform "today I learned" entries fail the deletion test in `08-editorial-bar.md`: they describe an event, not a rule, and so they cannot guide future behavior. The symptom/cause/fix shape forces useful distillation. The facet routes the entry to the right directory automatically, which prevents the chronological-dumping failure mode. The fix is the part Claude will act on next session, so writing it concretely is non-negotiable.

## Sample slash-command file

Claude Code slash commands are markdown files in `.claude/commands/`. The body explains to Claude how to interpret the args:

```markdown
---
name: lesson
description: Capture a KB lesson. Usage: /lesson <facet> <symptom> | <root cause> | <fix>
---

# Lesson Capture

Parse the arguments as four parts separated by `|`:

1. `<facet>` (first word): maps to a top-level KB directory.
   Valid: style, workflow, vocab, anti-pattern, people, context, methodology.
2. `<symptom>`: rest of the first segment.
3. `<root cause>`: second segment.
4. `<fix>`: third segment.

Steps:
1. Resolve the facet to a directory under `personal-wiki/` (or the operator's KB root).
2. Search that directory for an existing entry whose `description` overlaps semantically with `<symptom>`. If found, refine it. If not, create a new entry with a kebab-case `name` derived from the symptom.
3. Frontmatter required. Body: one section per part (Symptom, Root Cause, Fix), each one or two sentences.
4. Add or refine a trigger in `triggers/registry.yaml` so the entry surfaces next time.
5. Apply the self-modification gate (see methodology/self-modification):
   - High-confidence + low-risk: auto-commit, append a line to ops/recent-changes.md.
   - High-risk or low-confidence: stage the change and surface for approval.
6. Report what was changed.
```

## The gate decides

The gate (see `07-self-modification.md`) decides between three outcomes for any capture: auto-commit (the change is safe and well-supported), surface-for-approval (the change is risky or the evidence is thin), or hold (the observation is too vague to act on). The operator never has to think about which path -- the gate's rules are explicit and applied uniformly, so capture stays a ten-second operation.
