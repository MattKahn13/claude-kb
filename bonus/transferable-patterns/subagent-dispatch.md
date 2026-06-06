---
name: subagent-dispatch
description: When to fan out subagents -- independent work, context protection, breadth -- and when to stay sequential
---

# Subagent Dispatch

## The pattern

Spawn subagents for work that is independent, context-heavy, or benefits from breadth. Keep work in the controller when it's tightly coupled, when it needs the controller's accumulated session state, or when a direct tool call would do the job faster. Subagent dispatch is a tool with overhead -- a fresh context, a re-statement of the goal, a handoff at the end. It pays back when the work it enables couldn't have happened in one stream, and it doesn't pay back when it could have.

## Why it exists

Two real constraints drive the pattern. First, context window: a broad search across a large codebase reads thousands of lines that the controller doesn't need to remember once the answer is extracted. Dispatching the search to a subagent keeps that scan out of the controller's window. Second, parallelism: independent tasks complete faster when run at once. A controller running sequentially through five lookups takes five times as long as five subagents running at once.

## When to dispatch

Three conditions, any one sufficient.

Independent work -- the tasks share no state and have no order dependency. Search five different repos for the same pattern. Fact-check five different claims. Audit five different files for the same anti-pattern. The subagents don't need to know about each other, and their results compose cleanly at the end.

Context-window protection -- the work involves reading a lot to extract a little. A broad codebase scan that returns one filepath. A large doc swept for one fact. A long log file searched for a specific event. The subagent reads the bulk, the controller receives the extract.

Breadth -- the question wants multiple perspectives or multiple search angles. "What are the options for X" is well served by three subagents pursuing three different framings; the controller synthesizes. One subagent doing all three sequentially loses the parallelism without gaining synthesis quality.

## When not to dispatch

Tightly coupled tasks -- step two depends on the output of step one. There's no parallelism to harvest, and the handoff overhead is pure cost.

Anything needing the controller's session context -- the user just explained a constraint in the last turn, the controller knows about a file the user edited two messages ago, the work-in-progress lives in the controller's diff buffer. A subagent starts cold; relaying the context defeats the purpose.

Simple lookups -- a Grep, a Read, a Bash command would return the same answer in less time than it takes to write the subagent's prompt. The dispatch overhead is real; for one-shot tool calls it dominates.

## The judgment call

The fuzzy middle is "medium-sized search across familiar territory." Two heuristics: if the controller can predict the answer within a small set, do it directly. If the search would read more than the controller comfortably holds in working context, dispatch. When in doubt, do it directly first -- you can always escalate, and the inverse is more expensive.
