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
work in the plan**. You conduct the `/dev:build` row of `${CLAUDE_PLUGIN_ROOT}/skills/pipeline/SKILL.md`
→ "The run" exactly as `/dev:feature` does (`${CLAUDE_PLUGIN_ROOT}/skills/feature/SKILL.md` → "The
run"); this skill holds only what `/dev:build` does differently.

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

## What differs from /dev:feature

- **The spec writer explores broadly** — tell it the entry point; large scope hides more edge cases,
  and the ambiguity finder will surface more gaps.
- **Design It Twice, divergent.** For every significant architectural decision the planner runs
  three Plan subagents in parallel, each locked to an incompatible constraint (its brief says how),
  and returns the comparison and its recommendation as a fork. **The user chooses the
  architecture** — present the comparison, offer any full design on request, never pick silently.
  When the three converge, the planner says so: convergence means the problem constrains the design,
  not wasted work.
- **The build-level plan review.** Tell the plan reviewer the level is `build`, so it also checks
  that architectural decisions are surfaced with their trade-offs, that no task goes beyond the spec,
  and which tasks depend on something outside our control. Use an opus-class model for it:
  architecture validation needs the deeper read.
- **ADRs** — the planner writes one per genuine architectural decision.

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
|`${CLAUDE_PLUGIN_ROOT}/skills/pipeline/SKILL.md`|Always — the conductor's rules|
|`${CLAUDE_PLUGIN_ROOT}/skills/feature/SKILL.md`|The run's steps, shared with `/dev:feature`|
|`${CLAUDE_PLUGIN_ROOT}/skills/pipeline/references/approval-gate.md`|At the spec gate — before classifying ANY user reply|
|`${CLAUDE_PLUGIN_ROOT}/skills/pipeline/references/escalation-protocol.md`|A fork that arrives mid-work|
