---
name: fix
description: Use when fixing a specific bug, small tweak, lint or compilation error, or whenever the user says "fix this", "make it work" or similar. Larger work goes to /dev:task, /dev:feature or /dev:build.
---

# Fix

Quick bug-fix pipeline: you prove the root cause and fix it yourself, in this session; fresh reviewers
read the fix, you answer them, and the run finishes it. No spec, no plan and no approval gate: a
well-defined bug is fixed without stopping, and the run comes back to the user only for a stop.
Shared rules: `${CLAUDE_PLUGIN_ROOT}/skills/pipeline/SKILL.md`.

**Announce:** "Using /dev:fix to resolve this issue. I'll find the root cause, fix it, have it reviewed and finish it — coming back to you only when something needs your decision."

Verifying and publishing the fix go through the project's `verify` and `git-workflow` skills
(`${CLAUDE_PLUGIN_ROOT}/skills/pipeline/references/contracts.md`). If either is missing, say so
before you start — `/dev:setup` writes `verify`, `/git:setup` writes `git-workflow` — rather than
diagnosing a bug you cannot then publish.

## When NOT to use — route by structure, first match wins

Check these in order against the work in front of you:

|The change…|Use instead|
|-|-|
|is **new behaviour**, not a defect — what correct looks like is not clear from the code, the request or the docs|`/dev:task` — or `/dev:feature` if it also needs a spec (unclear requirements / multiple valid approaches)|
|is a clearly-scoped **implementation** unit (add an endpoint, create a component, refactor a module) with no bug to diagnose|`/dev:task`|
|is a new **subsystem / architectural** change spanning 8+ files with design trade-offs|`/dev:build`|
|is "make the whole repo green" / run all checks, with no single bug identified|the project's `verify` skill|

Everything else — one identified defect, small tweak, lint or compile error — stays here, however
many packages the fix touches. When the "bug" only shows itself as new behaviour during diagnosis,
the same routing applies then: say so and move it.

## The run

1. **Start** — load `git-workflow` and run **start**: the bug is the scope, and diagnosis already
   edits (logging, the red-first test). Say which task it opened.
2. **Diagnose** per `${CLAUDE_PLUGIN_ROOT}/skills/fix/references/diagnosis.md` — reproduce, isolate,
   understand, classify, the red-first decision.
3. **Judge the decisions the fix holds** by their door
   (`${CLAUDE_PLUGIN_ROOT}/skills/pipeline/references/escalation-protocol.md`). Two-way ones you
   take; only an open one-way door stops the run and goes to him as a decision brief.
4. **Fix** the root cause, then **prune** inline (`prune`, an implementation run) and run the
   scoped check.
5. **Publish, review, finish** — as the pipeline says; you answer the findings yourself. The diagnosis is
   the WHY for the changeset and opens the account. A fix is always one PR.

A decision that surfaces during the fix is judged the same way. Three failed hypotheses: bring the
evidence and your best guess at the real cause to the user.

## References

- `${CLAUDE_PLUGIN_ROOT}/skills/pipeline/SKILL.md` — the shared rules: review, verify, finish.
- `${CLAUDE_PLUGIN_ROOT}/skills/fix/references/diagnosis.md` — the four diagnosis phases, the red-first decision, the fix, the 3-strike rule.
- `${CLAUDE_PLUGIN_ROOT}/skills/pipeline/references/socratic-protocol.md` — asking the user a question.
- `${CLAUDE_PLUGIN_ROOT}/skills/pipeline/references/escalation-protocol.md` — judging a decision's door; where a run stops; the decision brief.
