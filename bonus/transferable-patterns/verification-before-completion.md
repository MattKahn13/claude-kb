---
name: verification-before-completion
description: Evidence before assertions -- never claim done or fixed without running the check
---

# Verification Before Completion

## The pattern

Don't claim a task is done, fixed, or working without producing evidence. Run the test, view the artifact, hit the endpoint, open the file, take the screenshot -- something concrete that confirms the behavior matches the claim. The evidence goes in the response, not just in the implementer's head.

## Why it exists

The cheapest place to catch a wrong claim is in the same turn it was made. One layer up -- the user trying the change and finding it broken -- the cost is a context-switch for both sides plus the lost trust of "I thought you said it was done." Two layers up -- the change merged and shipped -- the cost compounds further. Verification in the loop is a single test command; verification out of the loop is a bug report and a revert.

The model failure mode here is specific. Generation is fluent. "I've added X and it should work now" reads exactly like "I've added X and confirmed it works" -- but the second one required a tool call and the first one didn't. The default toward fluency makes the unverified claim feel as complete as the verified one. Only the discipline to run the check before writing the claim closes that gap.

## What counts as verification

It depends on what was claimed. For a bug fix: reproduce the original failure, apply the fix, re-run, confirm the failure is gone. For a new feature: exercise the code path end-to-end and show the output. For a refactor: run the tests and show them passing. For a config or doc change: re-read the file as written and confirm it says what was intended.

Type-checks and lint passes are evidence of one thing only -- the code compiles and is well-formed. They are not evidence the feature works. A passing `tsc` and a working button are independent claims; verifying one is not verifying the other.

## When to apply

Every time the response includes a completion claim. "Done," "fixed," "added," "works now" -- each one is an assertion that wants evidence behind it.

## When not to

When the task is genuinely unverifiable in-session -- e.g., a change that needs production data, a UI change in an environment the model can't open, a deploy-and-watch task. In those cases, the right move is not to claim completion. Say what was done, say what verification step remains, and hand it off. "I made the change; you'll need to confirm against the staging environment because I can't reach it from here" is honest and useful. "It should work" is neither.

## The smell

A long response, lots of code or edits, no tool call at the end, and a closing sentence in the conditional ("this should now," "this ought to," "should be fixed"). Every one of those is a model hedging because it didn't check. The fix is one more tool call before the final sentence.
