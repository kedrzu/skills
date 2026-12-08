---
name: build
description: >-
    Use for large features, new subsystems, architectural changes, or cross-cutting work
    that introduces new patterns or requires significant design decisions. Examples:
    adding a new actor system, redesigning the auth layer, building a new app module
    from scratch, or any work spanning 8+ files with architectural trade-offs.
    Do NOT use for: bug fixes or one-file tweaks (/dev:fix), a well-scoped single unit of
    work with no spec needed (/dev:task), a medium multi-file feature that fits one
    spec+plan without architecture-level design (/dev:feature), or building a closed design
    from docs/design/<slug>/ (/dev:deliver). When unsure between
    /dev:feature and /dev:build, the deciding signal is architectural design work, not file count.
---

# Build

The `/dev:build` entry point of the dev pipeline: spec → plan → execute → verify, with **deep design
work in the plan**. Here the session is a **conductor**: it talks with the user, holds the decisions,
dispatches one phase agent per phase, reads their short reports and brings him only what needs a
person. A build's session would otherwise grow toward the context window (median main-context peak
478k), where every turn's re-read costs more than an agent's start. The shared rules are
`${CLAUDE_PLUGIN_ROOT}/skills/pipeline/SKILL.md`.

**Announce:** "Using /dev:build for this major feature."

## When NOT to use

`/dev:build` is the heaviest entry point. Route down when the work is smaller — carrying a small change through spec + Design-It-Twice + deep plan review wastes the user's time and yours.

|The work is…|Use|
|-|-|
|A bug, lint/type error, or a one-file tweak|`/dev:fix`|
|One clearly-scoped unit of work (endpoint, component, refactor) — no spec, no architecture decisions|`/dev:task`|
|A multi-file feature that fits ONE spec + plan, following patterns that already exist|`/dev:feature`|
|A new subsystem / new pattern / architectural trade-off / cross-cutting change|`/dev:build` (here)|
|Building a closed design from `docs/design/<slug>/` — the decisions are already made|`/dev:deliver`|

Decider between `/dev:feature` and `/dev:build`: does the plan require **choosing between viable architectures** (Design It Twice below), or does it just apply patterns the codebase already dictates? Design work → `/dev:build`. Applying known patterns → `/dev:feature`, even across many files. File count alone never decides — 8+ files is a symptom, architectural trade-offs are the cause.

Also not `/dev:build`:

- Standalone "verify / make it green" (no feature to build) → the project's `verify` skill.
- A review of a finished PR → `/dev:review`, when the user asks. The run's own review happens inside it, unattended.

## What the conductor does, and does not

You may: talk with the user; dispatch phase agents and continue them; read their reports and the
run's artifacts (the spec, the plan, the account); ask the questions the reports return; run the spec
gate; weigh the challenge; keep the task list; save learnings to memory.

You do not explore code broadly, edit files, run verification or git, or load the project skills a
phase agent needs. Each costs its full output in your context for the rest of the run. When something
needs doing that no role covers, dispatch an agent with a narrow brief.

## The run

1. **Spec** — dispatch the spec writer with the request and the entry point: it explores broadly
   (large scope hides more edge cases), runs the ambiguity finder, and returns the genuine questions.
   Ask them, continue it with the answers.
2. **Spec gate** — per the pipeline; feedback goes back to the spec writer.
3. **Plan** — dispatch the planner with the spec's path, and tell it to run `git-workflow` → **start**
   first. The plan reviewer, told the level is `build` (opus-class: architecture validation needs the
   deeper read), and the challenger on the plan read it; findings go back to the same planner. When
   the plan is settled, create the task list (TaskCreate) from its task lines.
   - **Design It Twice, divergent.** For every significant architectural decision the planner runs
     three Plan subagents, each locked to an incompatible constraint (its brief says how), and returns
     the comparison as a fork. **The user chooses the architecture** — present the comparison, offer
     any full design on request, never pick silently. Converging designs mean the problem constrains
     the design; say so.
   - **ADRs** — the planner writes one per genuine architectural decision.
4. **Execute** — per task, strictly in order, the implementer (it runs the scoped check itself), then
   the pruner over the files it changed, as an implementation run. After the last task, the auditor
   over the plan and the change: an unfinished task or undischarged protection is a correction it
   finishes; only a decision the plan did not settle comes back. Whether each `**Must protect:**`
   entry is really discharged is the auditor's question — do not ask it again of a DONE report.
5. **Review** — the reviewer.
6. **Verify** — the verifier (the project's full protocol), then the spec checker: one row per
   acceptance criterion. Any FAIL goes back to an implementer, then the verifier and the spec checker
   again.
7. **Account, finalize** — the account writer, then the finalizer. The WHY is the spec's Problem and
   Scope.

## Splitting a large build

A build whose work splits into **independently verifiable increments** — pieces that each leave the
codebase green on their own, cut along subsystem seams, not file count — comes back from the planner
as a fork. Ask it with the concrete split:

> "This is large enough to split into N independently shippable pieces: (1) …, (2) …, (3) …. Each leaves the codebase green on its own. Run them as separate pipeline passes (`/dev:feature` or `/dev:task` each), then a final integration verification across all of them? Or keep it as one `/dev:build`?"

If he agrees, run each piece through `/dev:feature` or `/dev:task` in dependency order, then a final
verification across all of them. Otherwise proceed as one `/dev:build`.

**Splitting the run is not splitting the PR.** Whether one run lands as one PR or a stacked chain is
decided after the full verify, on the finished code, by the finalizer
(`${CLAUDE_PLUGIN_ROOT}/skills/pipeline/references/stacked-prs.md`) — and a `/dev:build` that stayed
one run is the likeliest thing in this pipeline to have a real seam.

## Red flags — STOP

- **Picking a design silently.** The user chooses the architecture; you present the comparison and a
  recommendation.
- **Manufacturing fake disagreement when the designs converge.** Present the consensus and say so.
- **Splitting a large build without asking.** He may have a different seam in mind.
- **Starting the planner before the spec is approved.** The spec gate loops until a whitelist phrase.

## References

|File|Read when|
|-|-|
|`${CLAUDE_PLUGIN_ROOT}/skills/pipeline/SKILL.md`|Always — the shared rules|
|`${CLAUDE_PLUGIN_ROOT}/skills/pipeline/references/agents/`|The phase agents' briefs — pass the path|
|`${CLAUDE_PLUGIN_ROOT}/skills/pipeline/references/approval-gate.md`|At the spec gate — before classifying ANY user reply|
|`${CLAUDE_PLUGIN_ROOT}/skills/pipeline/references/escalation-protocol.md`|A fork that arrives mid-work|
