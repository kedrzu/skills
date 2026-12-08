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

Spec → plan → execute → verify for a medium feature. You write the spec with the user; then **one
worker agent** (`${CLAUDE_PLUGIN_ROOT}/skills/pipeline/references/agents/worker.md`) does the rest in
one context, and you dispatch fresh judges between its stages and carry their findings back to it.
The spec — what is built and how — is the one artifact the user approves; after it he hears only the
one-way doors, until the review loop over the PR. Shared rules:
`${CLAUDE_PLUGIN_ROOT}/skills/pipeline/SKILL.md`.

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

Route mid-run when a discovery moves the work across a boundary (`${CLAUDE_PLUGIN_ROOT}/skills/pipeline/references/escalation-protocol.md` → "Wrong altitude"): spec turns out trivial → `/dev:task`; spec covers multiple independent subsystems or introduces new architectural patterns → `/dev:build` (or separate `/dev:feature` runs).

## The run

1. **Spec** — write it yourself, per
   `${CLAUDE_PLUGIN_ROOT}/skills/pipeline/references/agents/spec-writer.md` (its steps and format):
   explore until the technical approach is settled, write it, dispatch the ambiguity finder, resolve
   what the code answers, have a decider take the two-way decisions and recommend the one-way ones,
   and add the `## Task` section where `git-workflow` → **start** requires a task. Each acceptance criterion must be auditable by a named,
   repeatable check.
2. **Spec gate** — present the spec's part for the owner, in his language, and loop per
   `${CLAUDE_PLUGIN_ROOT}/skills/pipeline/references/approval-gate.md` until a whitelist phrase.
   Answering the questions is not approval.
3. **Plan** — dispatch the worker with the spec's path. It runs `git-workflow` → **start** and
   returns the plan; say which task it opened.
4. **Judge the plan** — the plan reviewer and the challenger on the plan, side by side, one round
   each. Weigh the challenger's items (pipeline → "The challenge") and judge each fork by its door;
   Design It Twice comparisons too. Continue the worker with the corrections and the decisions. A
   second plan review only when the worker says the plan changed materially. Then create the task
   list (TaskCreate) from the plan's task lines.
5. **Build** — continue the worker: it implements, prunes, checks its plan against the diff and runs
   the full verify.
6. **Check the spec** — the spec checker, one row per acceptance criterion.
7. **Finish** — continue the worker with the FAILs: it fixes, re-verifies what changed, writes the
   account and finalizes. Show him the account in chat. The WHY for the changeset and the account is
   the spec's Problem and Scope.
8. **Review** — the owner's review loop, as the pipeline says; you run it, not the worker.

The worker finalizes, not you: it already holds `git-workflow` and the commits, and you would load
them only for this step.

## Failure handling

|Situation|Action|
|-|-|
|Requirements still unclear after the spec round|Do not dispatch the worker — keep working the spec with the user until it is concrete, then run the gate again.|
|The worker returns BLOCKED / NEEDS_CONTEXT|Per the pipeline's "Reading a report" — provide context and continue, upgrade the model, or ask the user. Never retry unchanged.|
|The worker drops or changes a spec requirement|Judged like any door; when taken, listed first under Decisions taken.|
|A one-way door the plan didn't settle|Ask it as a decision brief per `escalation-protocol.md`. Two-way ones are taken and the run goes on.|

## Red Flags

The pipeline's red flags apply in full. The ones most often violated at `/dev:feature` scope:

- Treating an answered question, feedback, or a lukewarm positive ("ok sure") as spec approval — the
  gate exits ONLY on a whitelist match, because a model under revision pressure rationalizes "ok"
  into a green light.
- Dispatching the worker before the spec is approved — building before agreement produces thrown-away
  code.
- Claiming done before the spec checker passes — "the tasks are implemented" is not "the spec's
  acceptance criteria are met".

## References

|File|Read when|
|-|-|
|`${CLAUDE_PLUGIN_ROOT}/skills/pipeline/SKILL.md`|Always — the shared rules|
|`${CLAUDE_PLUGIN_ROOT}/skills/pipeline/references/agents/spec-writer.md`|Writing the spec|
|`${CLAUDE_PLUGIN_ROOT}/skills/pipeline/references/agents/worker.md`|The worker's brief — pass the path|
|`${CLAUDE_PLUGIN_ROOT}/skills/pipeline/references/approval-gate.md`|At the spec gate — before classifying ANY user reply|
|`${CLAUDE_PLUGIN_ROOT}/skills/pipeline/references/socratic-protocol.md`|Asking the user a question a report returned|
|`${CLAUDE_PLUGIN_ROOT}/skills/pipeline/references/escalation-protocol.md`|Any fork — judging its door, the decision brief|
