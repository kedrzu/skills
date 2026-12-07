---
name: task
description: >-
    Use for a well-scoped implementation task: adding an endpoint, creating a component,
    refactoring a module, wiring up a new service, or any clearly-defined unit of work
    that benefits from a lightweight plan but doesn't need a full spec.
    Do NOT use for bug fixes (/dev:fix), medium features needing a spec (/dev:feature),
    or large/architectural work (/dev:build).
---

# Task

Plan → execute → verify for well-understood work with clear scope, and no spec. You conduct the
`/dev:task` row of `${CLAUDE_PLUGIN_ROOT}/skills/pipeline/SKILL.md` → "The run": dispatch the phase
agents, read their reports, ask the user what they return. There is no plan approval gate — a plan
reviewer reads the plan instead, and the user hears only the forks.

**Announce:** "Using /dev:task to implement this."

## When NOT to use

Route by structural signal — not by estimated hours (a model can't verify hours). Check in order, first match wins:

|Signal|Skill|
|-|-|
|A specific bug, tweak, lint/compile error to resolve|`/dev:fix`|
|Work needs a written spec first — requirements unclear, or multiple valid approaches to weigh|`/dev:feature`|
|Introduces a new pattern/subsystem, or needs an architectural trade-off decision|`/dev:build`|
|Otherwise (clear scope, existing patterns, just needs a plan)|stay here|

Mid-run, the same triggers escalate: if planning surfaces >8 tasks or a design trade-off, or a task turns out to need a new pattern, a phase agent returns it as a fork — ask it per `${CLAUDE_PLUGIN_ROOT}/skills/pipeline/references/escalation-protocol.md`, with `/dev:feature` or `/dev:build` among the options. WHY: a task that silently grows into a redesign ships unreviewed architecture — but equally, nothing stops for in-boundary work the plan already covers.

## The run

1. **Plan** — dispatch the planner with the user's request, and tell it to run `git-workflow` →
   **start** first: the request is the scope. Say which task it opened. Then the plan review loop:
   the plan reviewer reads, its findings go back to the same planner, repeat until a round is clean.
   Ask each fork as it comes back.
2. **Execute** — per task, the implementer then the pruner; after the last task, the auditor.
3. **Review and challenge** — the reviewer's two unattended passes, then the challenger on the diff
   (you weigh it). It is the run's one challenge: nothing runs `rightsize` at plan time.
4. **Verify, account, finalize** — the verifier (the project's full protocol, the last check), the
   account writer, the finalizer. The WHY for the changeset and the
   account is the plan and the originating request. A `/dev:task` is normally one PR; the finalizer
   cuts a two-node chain only at a clean two-part seam.

## References

|File|Read when|
|-|-|
|`${CLAUDE_PLUGIN_ROOT}/skills/pipeline/SKILL.md`|Always — the conductor's rules|
|`${CLAUDE_PLUGIN_ROOT}/skills/pipeline/references/socratic-protocol.md`|Asking the user a question a report returned|
|`${CLAUDE_PLUGIN_ROOT}/skills/pipeline/references/escalation-protocol.md`|A fork that arrives mid-work|
