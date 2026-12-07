---
name: feature
description: >-
    Use for a medium feature that spans multiple files or layers and benefits from
    a spec and plan before implementation. Examples: adding a new domain flow end-to-end,
    building a multi-step UI wizard, integrating a third-party service, or any work
    where requirements need to be clarified before coding starts.
    Do NOT use for bug fixes (/dev:fix), simple tasks (/dev:task), or large architecture changes (/dev:build).
---

# Feature

Spec → plan → execute → verify for a medium feature. You conduct the `/dev:feature` row of
`${CLAUDE_PLUGIN_ROOT}/skills/pipeline/SKILL.md` → "The run": dispatch the phase agents, read their
reports, ask the user what they return, and run the spec gate. The spec is the one artifact he
approves; the plan is read by a reviewer and a challenger instead, and he hears only its forks.

**Announce:** "Using /dev:feature to build this."

## When NOT to use

Pick the entry point by the smallest one whose trigger you actually hit — check top to bottom, first match wins:

|Situation|Use instead|
|-|-|
|Fixing one specific bug, tweak, lint/compile error|`/dev:fix`|
|Well-scoped, well-understood work; you could write the task list now without asking anything|`/dev:task`|
|**Requirements need clarifying, spans multiple files/layers, needs a spec before coding**|**`/dev:feature` (this skill)**|
|New subsystem / architectural change / new cross-cutting pattern / 8+ files with design trade-offs|`/dev:build`|
|Just run checks and make the repo green, no feature work|the project's `verify` skill|
|A researched, sourced answer with no implementation|a research skill, if the project has one|

Escalate mid-run when a discovery moves the work across a boundary — ask it per `${CLAUDE_PLUGIN_ROOT}/skills/pipeline/references/escalation-protocol.md` (problem + options + recommendation): spec turns out trivial → offer `/dev:task`; spec covers multiple independent subsystems or introduces new architectural patterns → offer `/dev:build` (or split into separate `/dev:feature` runs). This is only for genuinely new problems the plan didn't settle — in-boundary work runs autonomously.

## The run

1. **Spec** — dispatch the spec writer with the user's request. It explores, writes the spec, runs
   the ambiguity finder, resolves what the code answers and returns the genuine questions; ask them,
   continue it with the answers. Each acceptance criterion must be auditable by a named, repeatable
   check (its brief says how).
2. **Spec gate** — present the FULL spec and loop per
   `${CLAUDE_PLUGIN_ROOT}/skills/pipeline/references/approval-gate.md` until a whitelist phrase.
   Answering the questions is not approval.
3. **Plan** — dispatch the planner with the spec's path, and tell it to run `git-workflow` → **start**
   first. Then the plan review loop: the plan reviewer, and in the first round the challenger on the
   plan, read it — the run's one challenge; the planner does not run `rightsize` itself. Their
   findings go back to the same planner; repeat until a round is clean. Weigh
   the challenger's items as the pipeline says, and ask each fork as it comes back — Design It Twice
   comparisons and custom-architecture choices come back as forks.
4. **Execute** — per task, the implementer then the pruner; after the last task, the auditor.
5. **Review** — the reviewer's two unattended passes. The challenge already ran, on the plan.
6. **Verify** — the verifier (the project's full protocol, the last check), then the spec checker:
   one row per acceptance criterion. Any FAIL goes back to an implementer, then the verifier and the
   spec checker again.
7. **Account, finalize** — the account writer, the finalizer. The WHY for the changeset and the account is the spec's Problem and Scope.

## Failure handling

|Situation|Action|
|-|-|
|Requirements still unclear after the spec round|Do not start the planner — keep working the spec with the user until it is concrete, then run the gate again.|
|A phase agent returns BLOCKED / NEEDS_CONTEXT|Per the pipeline's "Reading a report" — provide context and continue, split the task, upgrade the model, or ask the user. Never retry unchanged.|
|A novel, material problem the plan didn't settle|Ask it per `escalation-protocol.md`. In-boundary work stays autonomous.|

## Red Flags

The pipeline's red flags apply in full. The ones most often violated at `/dev:feature` scope:

- Treating an answered question, feedback, or a lukewarm positive ("ok sure") as spec approval — the
  gate exits ONLY on a whitelist match, because a model under revision pressure rationalizes "ok"
  into a green light.
- Starting the planner before the spec is approved — building before agreement produces thrown-away
  code.
- Claiming done before the spec checker passes — "the tasks are implemented" is not "the spec's
  acceptance criteria are met".

## References

|File|Read when|
|-|-|
|`${CLAUDE_PLUGIN_ROOT}/skills/pipeline/SKILL.md`|Always — the conductor's rules|
|`${CLAUDE_PLUGIN_ROOT}/skills/pipeline/references/approval-gate.md`|At the spec gate — before classifying ANY user reply|
|`${CLAUDE_PLUGIN_ROOT}/skills/pipeline/references/socratic-protocol.md`|Asking the user a question a report returned|
|`${CLAUDE_PLUGIN_ROOT}/skills/pipeline/references/escalation-protocol.md`|A fork that arrives mid-work|
