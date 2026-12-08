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

Plan → execute → verify for well-understood work with clear scope, and no spec. You do the work
yourself, in this session; fresh judges read the plan and the change. There is no plan approval gate
— the user hears only the forks. Shared rules: `${CLAUDE_PLUGIN_ROOT}/skills/pipeline/SKILL.md`.

**Announce:** "Using /dev:task to implement this."

## When NOT to use

Route by structural signal — not by estimated hours (a model can't verify hours). Check in order, first match wins:

|Signal|Skill|
|-|-|
|A specific bug, tweak, lint/compile error to resolve|`/dev:fix`|
|Work needs a written spec first — requirements unclear, or multiple valid approaches to weigh|`/dev:feature`|
|Introduces a new pattern/subsystem, or needs an architectural trade-off decision|`/dev:build`|
|Otherwise (clear scope, existing patterns, just needs a plan)|stay here|

Mid-run, the same triggers escalate: if planning surfaces >8 tasks or a design trade-off, or a task turns out to need a new pattern, it is a fork — ask it per `${CLAUDE_PLUGIN_ROOT}/skills/pipeline/references/escalation-protocol.md`, with `/dev:feature` or `/dev:build` among the options. WHY: a task that silently grows into a redesign ships unreviewed architecture — but equally, nothing stops for in-boundary work the plan already covers.

## The run

1. **Start** — load `git-workflow` and run **start**: the request is the scope. Say which task it
   opened.
2. **Plan** — explore and write the plan per
   `${CLAUDE_PLUGIN_ROOT}/skills/pipeline/references/agents/planner.md` (its steps, the plan on
   evidence, the plan format) into `.context/plans/`.
3. **Plan review** — the plan reviewer (`${CLAUDE_PLUGIN_ROOT}/skills/pipeline/references/agents/plan-reviewer.md`), one round; a second only when
   the first found something that changes the plan materially. Apply its corrections yourself; ask
   each fork.
4. **Execute** — each task under `${CLAUDE_PLUGIN_ROOT}/skills/pipeline/references/agents/implementer.md`'s Iron Laws (every `**Must protect:**`
   entry discharged by something you can name), then **prune** inline (`prune`, an implementation
   run) and the scoped check.
5. **Check your plan against the diff** — `${CLAUDE_PLUGIN_ROOT}/skills/pipeline/references/agents/auditor.md` steps 2–5: every task done or changed
   with a reason, every protection discharged by something that exists and holds. Finish what is not.
6. **Judge** — the reviewer (`${CLAUDE_PLUGIN_ROOT}/skills/pipeline/references/agents/reviewer.md`, with the plan as its spec), then the challenger on
   the diff (`${CLAUDE_PLUGIN_ROOT}/skills/pipeline/references/agents/challenger.md`); you weigh it. It is the run's one challenge.
7. **Verify** — the project's full `verify` protocol, the last check; fix every failure.
8. **Account, finalize** — write the account and finalize yourself, as the pipeline says. The WHY for
   the changeset and the account is the plan and the originating request. A `/dev:task` is normally
   one PR; cut a two-node chain only at a clean two-part seam.

## References

|File|Read when|
|-|-|
|`${CLAUDE_PLUGIN_ROOT}/skills/pipeline/SKILL.md`|Always — the shared rules|
|`${CLAUDE_PLUGIN_ROOT}/skills/pipeline/references/socratic-protocol.md`|Asking the user a question|
|`${CLAUDE_PLUGIN_ROOT}/skills/pipeline/references/escalation-protocol.md`|A fork that arrives mid-work|
