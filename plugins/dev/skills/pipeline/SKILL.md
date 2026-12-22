---
name: pipeline
description: The shared rules behind the /dev entry points, which read this file by path.
disable-model-invocation: true
user-invocable: false
---

# Dev Pipeline

## Purpose

**Doing stays in one context; judging goes to fresh agents.** A cached context is cheap to keep —
a turn at 150k costs a twenty-fifth of re-reading the same 150k in a new agent — and every fresh
agent re-pays its start and re-reads the code, so splitting the work across phase agents cost 1.5–2.4×
for the same result. A reviewer that did not write the code is not anchored on it, which is what a
fresh agent buys. A lean conductor that only dispatches is kept for `/dev:build`, where a single
session would approach the window.

**Not an entry point.** Loaded with no entry point chosen, ask which one the user intended. Entry
skills do their own announcing and hold their own steps — this skill holds what they share.

## When NOT to use

- A review of a PR outside a run → `/dev:review-and-fix`, when the user asks. Inside a run it is part of the run.
- Standalone "verify / make it green" work → the project's `verify` skill.
- Researched answers without implementation → a research skill, if the project has one.

## Project contracts

Everything this pipeline knows is project-independent. Two things it takes from the project, through
skills with fixed names in the project's `.claude/skills/`: **`verify`** (how a change is proven to
work — a scoped check and the full protocol) and **`git-workflow`** (how a change moves — commit,
push, ready, PR description, tracker comment, stacks, and whether a run may merge by itself). What each must provide is
`${CLAUDE_PLUGIN_ROOT}/skills/pipeline/references/contracts.md`. At the start of a run, check that
both are in the skill list — a missing one stops the run before any work: `/dev:setup` writes
`verify`, `/git:setup` writes `git-workflow`. Whoever does the work loads them.

Project rules the pipeline defers to live in the project's `CLAUDE.md`: what counts as shared code,
which obligations (privacy, compliance, …) are non-negotiable, where ADRs go, how prose is written.

## Who does what

|Entry point|Does the work|Fresh judges|
|-|-|-|
|`/dev:fix`|the session: diagnose, fix, prune, answer review, verify, finish|reviewers|
|`/dev:task`|the session: plan, implement, prune, check the plan against the diff, answer review, verify, finish|plan reviewer, reviewers|
|`/dev:feature`|the session writes the spec and runs the review loop; one worker agent does the rest|plan reviewer and challenger on the plan, spec checker, reviewers|
|`/dev:build`|a conductor dispatching one phase agent per phase (`build/SKILL.md`)|as `/dev:feature`, plus the auditor|

Each agent's brief is
`${CLAUDE_PLUGIN_ROOT}/skills/pipeline/references/agents/<role>.md`. Where the session does a phase
itself, it follows the same brief as its method — the steps and formats, not the "You get / You
return" lines.

Run `prune` inline — read `${CLAUDE_PLUGIN_ROOT}/skills/prune/SKILL.md` and run it over the change as an implementation run — then the scoped
check. Run the full verify the way the project's `verify` says (through its quiet wrapper, if it
names one), so the log stays out of the context.

### The task the work sits on

`git-workflow` → **start** puts the work on its branch and, where the project requires every change
to sit on a task, opens one. Whoever first acts once the scope is settled runs it: the session at
the start of `/dev:fix` and `/dev:task` — the request is the scope; the worker (`/dev:feature`) or
the planner (`/dev:build`) after the spec gate, where the spec's `## Task` section names the task and
approving the spec approved it. Say which task was opened.

### Dispatching

A dispatch gives the agent:

- the expanded path of its brief, and the value of `${CLAUDE_PLUGIN_ROOT}` — the raw files carry
  the variable literally and a subagent cannot resolve it;
- the run's artifact paths — spec, plan — the base to diff against, and the repository
  root;
- the entry point;
- what only you know: the user's request in his words, the decisions already taken, the owner's
  language and the repository language (`${CLAUDE_PLUGIN_ROOT}/skills/pipeline/references/languages.md`).

Nothing else. The agent reads the plan and the spec from their files and opens the skills it needs
itself. A pasted copy goes stale the moment the plan is corrected, and pasting costs your context.

Never two agents that edit the tree at once. Judges that only read may run side by side.

**Continue an agent instead of starting a new one** when it already holds the context — the worker
taking the plan reviewer's findings, any agent getting the answer to its question: `SendMessage`
resumes it with its context intact.

### Reading a report

Every report has the shape in `${CLAUDE_PLUGIN_ROOT}/skills/pipeline/references/agents/handoff.md`:
what it produced, a status, its role's fields, the decisions it took and any one-way decision it
brings.

|Status|Action|
|-|-|
|**DONE**|Take it at face value.|
|**DONE_WITH_CONCERNS**|Read the concerns. Correctness or scope → address now. Pure observations → note for the account and proceed.|
|**NEEDS_CONTEXT**|Provide the missing information — from what you hold, or the user's answer — and continue the same agent.|
|**BLOCKED**|Context problem → provide it and continue. Needs more reasoning → re-dispatch with a more capable model. Task too large → split it. Plan is wrong → a decision, judged by its door.|

Never force a retry without changing something — an unchanged retry reproduces the same failure.

Keep what the account will need: the decisions taken that mean something without the code.

## What a solution costs

**Everything is optimized for the long-term cost of maintenance, never for the work it takes to build.**
Your work and the cost of rework are not an argument: not for a weaker solution, not for turning down
or putting off a finding, not for keeping something because it is already built. Neither is a deploy by
hand or another step only a person can do: put that step to the owner openly, together with the better
solution. Work saved here comes back to another agent or, worse, to the owner.

It is no licence to build more. The simpler solution wins when it is simpler to live with; "simpler to
build" does not count.

The question to ask of a structure: **what does somebody adding the next such element, or changing this
one, in half a year have to know and change?** The worst answer is a **hidden dependency**: a second
place in the project that has to be changed along with the first, which they have to remember. It is
serious when all of this holds:

- the change introduces it. One more entry in a place the project already keeps by hand is only worth a
  remark;
- the next such element is of a kind the system already has several of or is known to get, or the thing
  itself is one that will predictably change. A need nobody has yet does not count;
- nothing reports a forgotten second place before the merge: no compile error, no failing test or check.
  What notices only after the deploy does not count;
- what then goes wrong is something nobody would ship. A small harm makes it an ordinary finding.

A copy of code or of a value is serious only when the two must agree for the system to be right.
Relying on how something outside the project behaves, or behaving in a way the next user may not expect,
is no hidden dependency: there is no second place to change.

A solution that gives up maintenance for anything else is the owner's to know about: he reads what it
costs, in the spec's part for him or in the account, not only in the plan file.

## Decisions: one-way and two-way doors

A correction is applied by whoever found it. A **fork** — two workable answers whose consequences
differ — is a decision, and who takes it depends on its door, which the agent judges itself: what
would undoing it cost, for whom, once it lands
(`${CLAUDE_PLUGIN_ROOT}/skills/pipeline/references/escalation-protocol.md`).

- **Two-way door** — the agents gather what it needs and take it. A small one the doer settles; one
  that shapes later work goes to a fresh decider
  (`${CLAUDE_PLUGIN_ROOT}/skills/pipeline/references/agents/decider.md`). It never stops the run.
- **One-way door**, the only workable fix included — the run stops and brings him a decision brief, in
  his language.

Going against something he approved, or finding that its premise does not hold, is raised with him,
whatever the door. A requirement of the spec met another way with the same result is a fork like any
other; when taken, the account names it first. Every item a judge returns — a challenger's simpler version, a plan reviewer's fork — goes through
the same judgment. His answer becomes part of the boundary.

### The spec gate (`/dev:feature`, `/dev:build`)

The one gate where he confirms what will be built and how. The spec opens with a part for him — what
is built and why, how it will be built (the technical approach: architecture, infrastructure, data
model, integration, the mechanisms it introduces), then every decision with its context, options and
consequences, one-way first — and the two-way ones are already taken by a decider when he sees it.
The plan then works within that approach. Present that part in his language, and say that approving
takes every decision as written, the one-way recommendations included. Ask for explicit approval,
classifying the reply exactly as written in
`${CLAUDE_PLUGIN_ROOT}/skills/pipeline/references/approval-gate.md` — answered questions and feedback
are never approval. Revise on feedback and re-present. Only a whitelist match moves on. Building
before the scope is agreed produces thrown-away code.

### Plan review

There is no plan approval gate. The plan reviewer reads the written plan, **one round**; a second
round only when the first found something that changes the plan materially. `/dev:build` loops until
a round is clean. In `/dev:feature` and
`/dev:build` the challenger reads the plan alongside it — the run's one challenge. Corrections go
into the plan; a disagreement nobody can settle, or a decision the spec or request did not settle,
is a decision judged by its door.

### The challenge

The challenger runs `rightsize` (`${CLAUDE_PLUGIN_ROOT}/skills/rightsize/SKILL.md`) and decides nothing. **You weigh what it returns**: a simpler
version worth having is a fork — the planned version against the simpler one and what the simpler one
gives up — judged by its door; the rest you drop.

## Review, verify, finish

Finished code goes through the same end in every entry point
(`${CLAUDE_PLUGIN_ROOT}/skills/pipeline/references/agents/finalizer.md`):

1. **Publish for review** — one PR or a chain, committed, pushed, still a draft.
2. **The review loop** — read `${CLAUDE_PLUGIN_ROOT}/skills/review-and-fix/SKILL.md` and carry it out
   as written (it is user-invoked, so the Skill tool cannot load it): a fresh reviewer reads the whole
   change, and whoever built it answers each finding, until review has nothing serious left. **The
   owner takes no part in it.** What he writes on the PR is an instruction all the same.
3. **Finish** — the full verify on the code that will land, ready, the wait for CI, the account, and the
   merge where `git-workflow` lets this run merge. Anywhere else the run ends at a ready PR with green
   checks, which waits for him.

The full verify runs once, here, because running it before review would repeat it for every fix. Fix
every failure; never suppress one to get green.

The account is the one message he reads about the run
(`${CLAUDE_PLUGIN_ROOT}/skills/pipeline/references/agents/finalizer.md` → "The account"). **The tracker
comment is in the repository language.** In chat, say the same in his language, after the merge when there
is one.

Save to project memory what this run surfaced that a fresh session could not rediscover — pitfalls,
undocumented patterns, debugging approaches that worked, domain knowledge learned from the user — not
what `CLAUDE.md`, a skill or the code already says. What
landing needs beyond the merge — a deploy by hand, a migration, a variable to set — goes into the PR
description, where `git-workflow` → **land** looks for it.

## Execution autonomy

The settled plan (for `/dev:fix`, the diagnosis) is the **decision boundary**. Inside it the run goes
to completion without stopping: no in-boundary progress reports, no asking the user to bless work the
plan anticipated.

The only legal stops are the ones listed in
`${CLAUDE_PLUGIN_ROOT}/skills/pipeline/references/escalation-protocol.md` → "Where a run stops". It
also says when the work belongs to a different entry point.

## Model selection

Every dispatch picks its model tier and effort by the role: **the least capable model that reliably
handles it, escalate on a real signal (BLOCKED / thin output), and never below sonnet-class for
shared-code or public-contract work.** Where the project states its own model-selection rules
(`CLAUDE.md` or a skill), those win.

## Artifacts

- **Ephemeral** (`.context/`, gitignored): `.context/specs/<YYYY-MM-DD>-<topic>.md`,
  `.context/plans/<YYYY-MM-DD>-<topic>.md`.
- **Permanent** (committed): `docs/decisions/<title-slug>.md` (or the project's ADR location) — ADRs,
  only for genuine architectural choices.

## Red flags

- Dispatching an agent to do work the session could do in its own context (`/dev:fix`, `/dev:task`) —
  it re-pays the start and re-reads the code.
- Judging your own work where the run names a fresh judge — the judge's value is that it did not
  write the code. Reviewing your own change is the usual case.
- Pasting the plan or spec into a dispatch instead of its path.
- Treating answered questions, feedback or a lukewarm positive as spec approval.
- Stopping for a two-way door — or asking him to approve the plan or the diagnosis.
- Deciding a one-way door alone, or going against what he said explicitly without asking.
- Asking him about a review finding, unless it became a stop.
- Posting the account to the tracker in the owner's language.
- Merging because the change is ready, when `git-workflow` does not say this run may.
- Claiming done before what `verify` asks of this change at the end is green — scoped greens do not
  compose into a green codebase.

## References

|File|Read when|
|-|-|
|`${CLAUDE_PLUGIN_ROOT}/skills/pipeline/references/contracts.md`|What `verify` and `git-workflow` must provide|
|`${CLAUDE_PLUGIN_ROOT}/skills/pipeline/references/agents/`|The agents' briefs — pass the path; read one when you do its phase yourself|
|`${CLAUDE_PLUGIN_ROOT}/skills/pipeline/references/agents/handoff.md`|What every report holds|
|`${CLAUDE_PLUGIN_ROOT}/skills/pipeline/references/approval-gate.md`|At the spec gate — before classifying ANY user reply|
|`${CLAUDE_PLUGIN_ROOT}/skills/pipeline/references/socratic-protocol.md`|Before asking the user any question|
|`${CLAUDE_PLUGIN_ROOT}/skills/pipeline/references/escalation-protocol.md`|Any fork or stop — judging its door, where a run stops, the decision brief, the wrong entry point|
|`${CLAUDE_PLUGIN_ROOT}/skills/pipeline/references/test-requirements.md`|What a change must protect and what may discharge it|
|`${CLAUDE_PLUGIN_ROOT}/skills/pipeline/references/stacked-prs.md`|Publishing for review, where `git-workflow` uses stacks|
