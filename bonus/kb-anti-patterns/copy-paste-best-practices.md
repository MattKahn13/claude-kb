---
name: copy-paste-best-practices
description: Generic advice lifted from blog posts -- fails the deletion test, dilutes the KB
---

# Copy-Paste Best Practices

## The trap

An entry on testing reads: "Write small, focused tests. Test one thing at a time. Use descriptive names. Avoid flakiness." An entry on code review reads: "Be kind. Focus on the code, not the author. Ask questions instead of making demands." Every line is true. None of it would change behavior. It's the top result of a Google search, transcribed.

## Why it's tempting

Generic advice is easy to write, sounds authoritative, and feels like it covers the topic. The entry exists; the box is checked. And there's a real instinct behind it -- foundational principles do matter, and capturing them seems valuable.

## The cost

The deletion test catches this. If a reader already knows "write small tests" -- and any practitioner does -- the entry contributes nothing on retrieval. If they don't know it, a blog post or book serves them better than a thin restatement. Either way, the KB slot is wasted.

Worse, generic entries dilute the KB's signal. A reader retrieving on "testing" gets the generic entry plus the project-specific entry on "how we mock the payment gateway in integration tests." The first wastes attention; the second carries the real load. Too many of the first and readers stop trusting the second.

## The fix

Write only what's local, specific, or hard-won. The local: "in this codebase, tests live alongside the file under test as `*_test.py`, not in a parallel `tests/` tree -- the reason is import paths in the build system." The specific: "the payment-gateway mock has a known issue where it doesn't simulate the 402 response; tests that need 402 use the fixture in `fixtures/payment_402.json`." The hard-won: "we learned the hard way that any test touching the redis client needs a per-test flushdb, because state leaks across tests in the same module."

None of those entries exist on the open web. All of them change behavior on retrieval. That's the bar.

## A recognizable example

An entry titled "Code review best practices" containing five bullets that any senior engineer would name from memory. Delete it. If the project has actual code-review norms -- "PRs over 400 lines get split before review," "infra changes require a second reviewer from ops" -- write those instead. If there are none, don't write the entry.
