---
name: methodology-vs-playbooks
description: Methodology is the why and the principles; playbooks are the how and the order.
---

# Methodology vs Playbooks

The two most important directories in a company wiki are `methodology/` and `playbooks/`. They look similar at a glance -- both are markdown files describing how the team does its work -- and they get confused constantly. Conflating them is the single most common failure mode in a company wiki, because it collapses two very different lifecycles into one folder and makes both harder to revise.

## Methodology is the why

Methodology entries capture principles that shape decisions. They explain the reasoning behind a recurring choice so that a contributor (or a Claude session) facing a novel variant of the same situation can apply the principle rather than mechanically copy a previous case.

A methodology entry sounds like: "we always validate the customer's stated problem against three independent data points before scoping the technical work, because stated problems are usually symptoms and scoping against symptoms produces solutions the customer rejects." The entry exists so that the next time someone is tempted to scope directly off a customer's intake form, the principle is on the page and the reasoning is auditable.

Methodology changes rarely, and when it changes the stakes are high. A change to methodology usually implies that something the team believed about its domain has turned out to be wrong.

## Playbooks are the how

Playbook entries capture the step-by-step order of a repeated mechanical process. They exist because the *sequence* matters: skipping a step, doing them in the wrong order, or forgetting an artifact causes downstream pain.

A playbook entry sounds like: "intake call -> discovery doc -> rough quote -> internal review -> contract -> kickoff -> weekly status." Each step links to the template or checklist that produces its artifact. The entry exists so that a new contributor running the process for the first time, or a Claude session asked to draft the next artifact, knows what comes next.

Playbooks evolve continuously. Every engagement reveals a small refinement: a step that should be split, an artifact that should be added, a handoff that needs a checklist. That continuous evolution is healthy and should not require ceremony.

## Why they live in separate directories

Different lifecycles. Methodology is reviewed deliberately and changes rarely. Playbooks accumulate small edits constantly. Mixing them means every playbook tweak feels like it might be touching a principle, and every methodology revision gets buried in a folder full of step-lists.

Different audiences when read by Claude, too. A methodology entry is loaded when a decision is being made. A playbook entry is loaded when a process is being executed. The trigger registry routes them differently.

## Anti-pattern: playbook bloat masquerading as methodology

The most common failure: a step-by-step procedure gets written into the methodology folder because the author felt it was "important." Now the procedure can't be revised without ceremony, every minor refinement feels like challenging a principle, and the methodology folder fills up with mechanical detail that drowns the actual principles. Test before filing: if the entry answers "why do we do it this way," it is methodology. If it answers "what do we do next," it is a playbook.
