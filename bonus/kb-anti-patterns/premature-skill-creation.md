---
name: premature-skill-creation
description: Writing a skill for a non-recurring task dilutes the skill selector -- wait for 3+ recurrences
---

# Premature Skill Creation

## The trap

A task comes up that feels skill-shaped -- structured enough to formalize, with a clear workflow. A skill gets written. It's used once, maybe twice, then sits in the skill catalog forever, eligible for selection on every future prompt.

## Why it's tempting

The act of doing the task surfaces the structure, and capturing the structure feels like leverage -- "now Claude will know how to do this next time." The skill-creator workflow is itself easy to invoke, so the friction to create is low. The cost of creation feels lower than the future benefit.

## The cost

The skill selector is a finite-attention mechanism. Every skill in the catalog competes for matches against incoming task descriptions, and the selector's accuracy degrades as the catalog grows -- especially when many skills have thin or overlapping descriptions. A single-use skill that pattern-matches loosely will start showing up as a candidate for tasks it doesn't actually serve, displacing the real skill that would have been selected.

This is the dilution problem. A KB with 20 sharp skills outperforms a KB with 60 skills of which 20 are sharp. The other 40 don't hurt because they're bad; they hurt because they take selector budget away from the good ones.

## The fix

Wait for the pattern to recur. The threshold is three -- if you've done the task three times across different contexts, the workflow is real and the skill is worth writing. Once or twice, it might be one-off; the structure you saw might have been local to that case.

When the pattern does recur, write the skill with a tight description that names the specific signal it should trigger on, not the general topic. "Use when X file type is present and Y operation is requested" beats "use for data tasks."

Before writing, search the existing catalog. If an existing skill could absorb the new pattern with a small extension to its description, extend it instead of creating a new one.

## A recognizable example

You write a one-off script to clean a quirky CSV from a vendor. The script works. Tempting move: create `clean-vendor-csv` skill. Better move: keep the script in the project, note the gotcha in the project's notes. If two more vendors send equally quirky CSVs in the next quarter, then write a skill -- and write it for the general pattern (vendor CSV normalization), not for the first vendor.
