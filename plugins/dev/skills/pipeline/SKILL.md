---
name: pipeline
description: >-
    The shared rules behind the dev pipeline entry points (/dev:fix, /dev:task, /dev:feature,
    /dev:build, /dev:deliver): who does the work and which fresh agents judge it, how agents are
    dispatched and their reports read, the spec gate, decisions by reversibility (one-way and two-way
    doors), escalation, the account and the owner's review loop, and the project contracts (`verify`, `git-workflow`) it relies on. Load it
    when an entry point tells you to, or when another skill reuses one of its protocols — an agent's
    brief, the approval gate, the Socratic protocol, the escalation protocol, the test requirements,
    stacked PRs. Not an entry point: with work to do and no entry point chosen, ask which one. Do
    NOT use for standalone verification (the project's verify skill) or a review the user asks for on
    a PR (`/dev:review`).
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

- A review the user asks for on a PR outside a run → `/dev:review`. Inside a run, review is the
  owner's loop after finalizing ("The account, finalizing and review").
- Standalone "verify / make it green" work → the project's `verify` skill.
- Researched answers without implementation → a research skill, if the project has one.

## Project contracts

Everything this pipeline knows is project-independent. Two things it takes from the project, through
skills with fixed names in the project's `.claude/skills/`: **`verify`** (how a change is proven to
work — a scoped check and the full protocol) and **`git-workflow`** (how a change moves — commit,
push, ready for review, PR description, tracker comment, stacks). What each must provide is
`${CLAUDE_PLUGIN_ROOT}/skills/pipeline/references/contracts.md`. At the start of a run, check that
both are in the skill list — a missing one stops the run before any work: `/dev:setup` writes
`verify`, `/git:setup` writes `git-workflow`. Whoever does the work loads them.

Project rules the pipeline defers to live in the project's `CLAUDE.md`: what counts as shared code,
which obligations (privacy, compliance, …) are non-negotiable, where ADRs go, how prose is written.

## Who does what

|Entry point|Does the work|Fresh judges|
|-|-|-|
|`/dev:fix`|the session: diagnose, fix, prune, verify, account, finalize|—|
|`/dev:task`|the session: plan, implement, prune, check the plan against the diff, verify, account, finalize|plan reviewer|
|`/dev:feature`|the session writes the spec; one worker agent plans, implements, prunes, verifies, writes the account and finalizes|plan reviewer and challenger on the plan, spec checker|
|`/dev:build`|a conductor dispatching one phase agent per phase (`build/SKILL.md`)|as `/dev:feature`, plus the auditor|

After finalizing, each runs the owner's review loop over the PR. Each agent's brief is
`${CLAUDE_PLUGIN_ROOT}/skills/pipeline/references/agents/<role>.md`. Where the session does a phase
itself, it follows the same brief as its method — the steps and formats, not the "You get / You
return" lines.

Run `prune` inline — load it and run it over the change as an implementation run — then the scoped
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
- the run's artifact paths — spec, plan, account — the base to diff against, and the repository
  root;
- the entry point;
- what only you know: the user's request in his words, the decisions already taken, the owner's
  language and the repository language (as `/dev:review` defines them).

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

Keep what the account will need: the decisions taken, what prune removed, what verify fixed, the
open one-way decisions.

## Decisions: one-way and two-way doors

A correction is applied by whoever found it. A **fork** — two workable answers whose consequences
differ — is a decision, and who takes it depends on its door, which the agent judges itself: what
would undoing it cost, for whom, once it lands
(`${CLAUDE_PLUGIN_ROOT}/skills/pipeline/references/escalation-protocol.md`).

- **Two-way door** — the agents gather what it needs and take it. A small one the doer settles; one
  that shapes later work goes to a fresh decider
  (`${CLAUDE_PLUGIN_ROOT}/skills/pipeline/references/agents/decider.md`). It goes into the account
  under Decisions taken, with how to reverse it, and never stops the run.
- **One-way door** — the run stops and brings him a decision brief, in his language.

Going against something he said explicitly is raised with him, whatever the door. A deviation from
the approved spec is judged like any other door and, when taken, listed first under Decisions taken.
Every item a judge returns — a challenger's simpler version, a plan reviewer's fork — goes through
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

The challenger runs `rightsize` and decides nothing. **You weigh what it returns**: a simpler
version worth having is a fork — the planned version against the simpler one and what the simpler one
gives up — judged by its door; the rest you drop.

## Verify last

The full verify is the last check before the PR goes up for review, so it covers exactly the code he
reviews. Anything that changes code after it — a spec checker FAIL — runs it again; the review
loop verifies its own fixes at its end. Fix every failure; never suppress one to get green.

## The account, finalizing and review

The account is the end of every run, written per
`${CLAUDE_PLUGIN_ROOT}/skills/pipeline/references/agents/account-writer.md` → "Shape": what was done,
the decisions taken, the open one-way decisions, risks, and where the changes are. **The file is in the
repository language** — it is posted to the tracker. Only what you say in chat is in the owner's
language: show him the account there, translated; he reads it instead of the code.

Finalizing follows `${CLAUDE_PLUGIN_ROOT}/skills/pipeline/references/agents/finalizer.md`: commit
what is left, one PR or a chain, push, ready, changeset, the account as the tracker comment. The run
never merges; he does. Review reads the PR, so the finalizer makes sure one exists (`git-workflow` →
**publish**); you never offer to create it.

**Then the review loop** — read `${CLAUDE_PLUGIN_ROOT}/skills/review-and-fix/SKILL.md` and carry it
out as written (it is user-invoked, so the Skill tool cannot load it): rounds of `/dev:review` and
`/dev:fix-pr-comments`, each in a subagent, stopping at every round for his triage. When it ends,
append what its end tells him — per round its `review run <n>` line, what is still open, the
verification result — to the account file under **Review**; the PR's fix summary already carries
the rounds, so nothing more is posted. The run ends there.

Save to project memory what this run surfaced that a fresh session could not rediscover — pitfalls,
undocumented patterns, debugging approaches that worked, domain knowledge learned from the user — not
what `CLAUDE.md`, a skill or the code already says. Add follow-ups in a line each where they apply:
a skill or doc to update for a new pattern, a new env variable for deployment, a migration to run, a
security review for a new dependency.

## Execution autonomy

The settled plan (for `/dev:fix`, the diagnosis) is the **decision boundary**. Inside it the run goes
to completion without stopping: no in-boundary progress reports, no asking the user to bless work the
plan anticipated.

The **only** legal mid-work stop is a one-way door the plan did not settle, or a hard failure — per
`${CLAUDE_PLUGIN_ROOT}/skills/pipeline/references/escalation-protocol.md`, which also says when the
work belongs to a different entry point. A two-way door is taken and the run goes on.

## Model selection

Every dispatch picks its model tier and effort by the role: **the least capable model that reliably
handles it, escalate on a real signal (BLOCKED / thin output), and never below sonnet-class for
shared-code or public-contract work.** Where the project states its own model-selection rules
(`CLAUDE.md` or a skill), those win.

## Artifacts

- **Ephemeral** (`.context/`, gitignored): `.context/specs/<YYYY-MM-DD>-<topic>.md`,
  `.context/plans/<YYYY-MM-DD>-<topic>.md`, `.context/accounts/<YYYY-MM-DD>-<topic>.md`.
- **Permanent** (committed): `docs/decisions/<title-slug>.md` (or the project's ADR location) — ADRs,
  only for genuine architectural choices.

## Red flags

- Dispatching an agent to do work the session could do in its own context (`/dev:fix`, `/dev:task`) —
  it re-pays the start and re-reads the code.
- Judging your own work where the run names a fresh judge — the judge's value is that it did not
  write the code.
- Pasting the plan or spec into a dispatch instead of its path.
- Treating answered questions, feedback or a lukewarm positive as spec approval.
- Stopping for a two-way door — or asking him to approve the plan or the diagnosis.
- Deciding a one-way door alone, or going against what he said explicitly without asking.
- A two-way decision missing from the account, or listed without how to reverse it.
- Writing the account file in the owner's language.
- Merging the change, or starting a review round without his triage of the last one.
- Claiming done without the full verify green — scoped greens do not compose into a green codebase.

**If stuck:** describe the issue clearly, show what was tried, ask the user for guidance. A legal exit
beats an improvised shortcut.

## References

|File|Read when|
|-|-|
|`${CLAUDE_PLUGIN_ROOT}/skills/pipeline/references/contracts.md`|What `verify` and `git-workflow` must provide|
|`${CLAUDE_PLUGIN_ROOT}/skills/pipeline/references/agents/`|The agents' briefs — pass the path; read one when you do its phase yourself|
|`${CLAUDE_PLUGIN_ROOT}/skills/pipeline/references/agents/handoff.md`|What every report holds|
|`${CLAUDE_PLUGIN_ROOT}/skills/pipeline/references/approval-gate.md`|At the spec gate — before classifying ANY user reply|
|`${CLAUDE_PLUGIN_ROOT}/skills/pipeline/references/socratic-protocol.md`|Before asking the user any question|
|`${CLAUDE_PLUGIN_ROOT}/skills/pipeline/references/escalation-protocol.md`|Any fork — judging its door, the decision brief, the wrong entry point|
|`${CLAUDE_PLUGIN_ROOT}/skills/pipeline/references/test-requirements.md`|What a change must protect and what may discharge it|
|`${CLAUDE_PLUGIN_ROOT}/skills/pipeline/references/stacked-prs.md`|Finalizing, where `git-workflow` uses stacks|
