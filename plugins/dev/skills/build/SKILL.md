---
name: build
description: Build large or architectural work — a new subsystem, a new pattern, a cross-cutting change that needs a choice between architectures before any code.
---

# Build

The `/dev:build` entry point of the dev pipeline: spec → plan → execute → review → finish, with **deep design
work**: the spec settles the architecture, the plan designs within it. Here the session is a **conductor**: it talks with the user, holds the decisions,
dispatches one phase agent per phase, reads their short reports and brings him only the one-way
doors. A build's session would otherwise grow toward the context window (median main-context peak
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

Decider between `/dev:feature` and `/dev:build`: does the work require **choosing between viable architectures** (Design It Twice below), or does it just apply patterns the codebase already dictates? Design work → `/dev:build`. Applying known patterns → `/dev:feature`, even across many files. File count alone never decides — 8+ files is a symptom, architectural trade-offs are the cause.

Also not `/dev:build`:

- Standalone "verify / make it green" (no feature to build) → the project's `verify` skill.
- A review of a PR outside a run → `/dev:review-and-fix`, when the user asks. The run's own review is
  part of the run.

## What the conductor does, and does not

You may: talk with the user; dispatch phase agents, deciders among them, and continue them; read their
reports and the run's artifacts (the spec, the plan); judge the forks they return and ask
the one-way ones; run the spec gate; weigh the challenge; keep the task list; run the review loop;
save learnings to memory.

You do not explore code broadly, edit files, run verification or git, or load the project skills a
phase agent needs. Each costs its full output in your context for the rest of the run. When something
needs doing that no role covers, dispatch an agent with a narrow brief.

## The run

1. **Spec** — dispatch the spec writer with the request and the entry point: it explores broadly
   (large scope hides more edge cases), settles the architecture through the architecture decision
   gate, runs the ambiguity finder, takes the two-way decisions through a decider and writes them into
   the spec with the one-way ones it recommends.
2. **Spec gate** — per the pipeline; feedback goes back to the spec writer.
3. **Plan** — dispatch the planner with the spec's path, and tell it to run `git-workflow` → **start**
   first. The plan reviewer, told the level is `build` (opus-class: architecture validation needs the
   deeper read), and the challenger on the plan read it; findings go back to the same planner. When
   the plan is settled, create the task list (TaskCreate) from its task lines.
   - **Design It Twice, divergent.** For every significant design decision within the spec's
     approach the planner runs three Plan subagents, each locked to an incompatible constraint (its
     brief says how), and returns the comparison as a decision judged by its door: a decider takes a
     two-way one; a one-way one he chooses from the comparison, any full design on request. Converging designs mean the problem
     constrains the design; say so.
   - **ADRs** — the planner writes one per genuine architectural decision.
4. **Execute** — per task, strictly in order, the implementer (it runs the scoped check itself), then
   the pruner over the files it changed, as an implementation run. After the last task, the auditor
   over the plan and the change: an unfinished task or undischarged protection is a correction it
   finishes; only a decision the plan did not settle comes back. Whether each `**Must protect:**`
   entry is really discharged is the auditor's question — do not ask it again of a DONE report.
5. **Check the spec** — the spec checker: one row per acceptance criterion. Any FAIL goes back to an
   implementer, then the spec checker again.
6. **Publish for review** — the finalizer, first part. The WHY is the spec's Problem and Scope.
7. **Review** — you run the loop, as the pipeline says. An implementer you dispatch answers each round
   per `${CLAUDE_PLUGIN_ROOT}/skills/review-and-fix/references/fix.md`; continue the same one in later rounds.
8. **Finish** — the finalizer, second part, with the decisions the account may have to name. The full
   verify is its step 2, so nobody runs it before. A review round it asks for is step 7 again, and then you
   continue it. Say the account it returns in chat.

## Splitting a large build

A build whose work splits into **independently verifiable increments** — pieces that each leave the
codebase green on their own, cut along subsystem seams, not file count — comes back from the planner
with the concrete split, as a decision judged by its door. Split, each piece runs through
`/dev:feature` or `/dev:task` on a task of its own (**start**), one that builds on another once that one
has merged, then a final
verification across all of them; otherwise it proceeds as one `/dev:build`. Each piece is still this
build's work and waits for the owner like it: tell it so, and its changeset heading says it
(`${CLAUDE_PLUGIN_ROOT}/skills/pipeline/references/agents/finalizer.md` → Changeset).

**Splitting the run is not splitting the PR.** Whether one run lands as one PR or a stacked chain is
decided on the finished code, before review, by the finalizer
(`${CLAUDE_PLUGIN_ROOT}/skills/pipeline/references/stacked-prs.md`) — and a `/dev:build` that stayed
one run is the likeliest thing in this pipeline to have a real seam.

## Red flags — STOP

- **Picking a design without a decider, or deciding a one-way one without him.** The comparison goes
  to whoever its door names.
- **Manufacturing fake disagreement when the designs converge.** Present the consensus and say so.
- **Starting the planner before the spec is approved.** The spec gate loops until a whitelist phrase.

## References

|File|Read when|
|-|-|
|`${CLAUDE_PLUGIN_ROOT}/skills/pipeline/SKILL.md`|Always — the shared rules|
|`${CLAUDE_PLUGIN_ROOT}/skills/pipeline/references/agents/`|The phase agents' briefs — pass the path|
|`${CLAUDE_PLUGIN_ROOT}/skills/pipeline/references/approval-gate.md`|At the spec gate — before classifying ANY user reply|
|`${CLAUDE_PLUGIN_ROOT}/skills/pipeline/references/escalation-protocol.md`|Any fork — judging its door, the decision brief|
