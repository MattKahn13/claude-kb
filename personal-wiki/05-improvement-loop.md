---
name: improvement-loop
description: Observe, distill, write, wire, reuse -- the five-step cycle that keeps the KB compounding.
---

# The Improvement Loop

A personal KB only earns its cost if it improves with use. The improvement loop is the discipline that makes that happen. It is five steps, kept deliberately short so the per-capture friction stays below the temptation to skip.

## 1. Observe

Claude or the user notices something: a missed routing, a correction, a preference that came up for the third time, an anti-pattern Claude tripped over. The signal is usually "we just had this conversation before." Observation is cheap, but most observations are lost because there is no capture path. The loop starts the moment you decide to write the observation down.

## 2. Distill

Strip the observation to three parts: one symptom, one root cause, one fix. Everything else is noise. The symptom is what went wrong (or what was missed). The root cause is why -- the missing entry, the wrong trigger, the unstated preference. The fix is the concrete change to the KB. If the distillation runs longer than three sentences, you are probably trying to capture two lessons at once; split them.

## 3. Write entry

Open (or create) the right file in the right subdirectory, semantically. A new email convention goes in `style/email/`, not in a chronological log. The frontmatter (`name`, `description`) is mandatory because the manifest reads it. Link to related entries with `[[link]]` so the next reader can find their way around. If the right home does not exist yet and the topic is recurring, create the subdirectory; if it is a one-off, slot it into the nearest fit and split later if it grows.

## 4. Wire trigger

The entry only earns its keep if it surfaces when needed. Open `triggers/registry.yaml` and either add a new trigger pointing at the entry or add a keyword to an existing trigger. If you skip this step, the entry becomes write-only -- it sits in the KB unread, and the next session repeats the same mistake.

## 5. Reuse

Next time the same situation comes up, the rediscovery is gone. Claude defaults to the captured behavior. The operator does not have to re-explain. This is the payoff that justifies the four steps above.

## Where the loop breaks

Three failure modes recur. Per-capture overhead too high -- if writing an entry takes five minutes, the operator stops writing entries within a week. The fix is the slash-command capture pattern in `06-lesson-capture.md`. No trigger wiring -- entries accumulate but never surface; the KB grows but does not improve. The fix is making step 4 mandatory, not optional. Chronological dumping -- entries get appended to a daily log instead of slotted semantically, so future lookups fail. The fix is the directory taxonomy in `02-architecture.md`: there is always a right home; find it.

The loop is the engine. Without it, the KB is a snapshot that ages. With it, the KB compounds.
