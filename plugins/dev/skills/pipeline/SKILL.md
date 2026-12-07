---
name: pipeline
description: >-
    The conductor behind the dev pipeline entry points (/dev:fix, /dev:task, /dev:feature,
    /dev:build, /dev:deliver): which phase agents each one runs, how they are dispatched and their
    reports read, the spec gate, decisions versus corrections, escalation, the account and landing,
    and the project contracts (`verify`, `git-workflow`) it relies on. Load it when an entry point
    tells you to, or when another skill reuses one of its protocols — a phase agent's brief, the
    approval gate, the Socratic protocol, the escalation protocol, the test requirements, stacked
    PRs. Not an entry point: with work to do and no entry point chosen, ask which one. Do NOT use
    for standalone verification (the project's verify skill) or a review the user asks for on a PR
    (`/dev:review`).
user-invocable: false
---

# Dev Pipeline Conductor

## Purpose

The session that runs `/dev:fix`, `/dev:task`, `/dev:feature` or `/dev:build` is a **conductor**. It
talks with the user, holds the decisions, dispatches one phase agent at a time, reads their short
reports, and brings the user only what a phase agent returned as needing a person. The work itself
— exploring, writing the spec and the plan, implementing, pruning, verifying, reviewing, committing —
happens in phase agents.

The reason is the conductor's context. A session that explores, edits and verifies itself grows to
hundreds of thousands of tokens before the run ends, most of it shell output and skill text the
conversation with the user never needs again, and every later turn re-reads all of it. A phase
agent's report costs a few hundred tokens, and the agent throws its working context away when it is
done.

**Not an entry point.** Loaded with no entry point chosen, ask which one the user intended. Entry
skills do their own announcing — this skill adds none. `/dev:deliver` is not a conductor: its own
skill says how it reuses the implementer, pruner, auditor and review.

## When NOT to use

- A review the user asks for on a finished PR → `/dev:review`. Inside a run, review is a phase that
  runs unattended and posts nothing.
- Standalone "verify / make it green" work → the project's `verify` skill.
- Researched answers without implementation → a research skill, if the project has one.

## Project contracts

Everything this pipeline knows is project-independent. Two things it takes from the project, through
skills with fixed names in the project's `.claude/skills/`: **`verify`** (how a change is proven to
work — a scoped check and the full protocol) and **`git-workflow`** (how a change moves — commit,
push, ready for review, PR description, tracker comment, stacks, landing). What each must provide is
`${CLAUDE_PLUGIN_ROOT}/skills/pipeline/references/contracts.md`. At the start of a run, check that
both are in the skill list — a missing one stops the run before any work: `/dev:setup` writes
`verify`, `/git:setup` writes `git-workflow`. The phase agents load them; you do not.

Project rules the pipeline defers to live in the project's `CLAUDE.md`: what counts as shared code,
which obligations (privacy, compliance, …) are non-negotiable, where ADRs go, how prose is written.

## What the conductor does, and does not

You may: talk with the user; dispatch phase agents and continue them; read their reports and the
run's artifacts (the spec, the plan, the account — short, and yours to know); ask the user the
questions the reports return; run the spec gate; weigh the challenge; keep the task list; save
learnings to memory.

You do not explore code broadly, edit files, run verification or git, or load the project skills a
phase agent needs (`verify`, `git-workflow`, the testing skill, domain skills). Each of those costs
its full output in your context for the rest of the run. When something needs doing that no role
covers, dispatch an agent with a narrow brief rather than doing it yourself.

## The run

|Entry point|Phase agents, in order|
|-|-|
|`/dev:fix`|diagnoser → (its decision, if any, to the user) → the same diagnoser fixes → pruner → reviewer → challenger on the diff → verifier → account writer → finalizer|
|`/dev:task`|planner ⇄ plan reviewer → per task: implementer → pruner → auditor → reviewer → challenger on the diff → verifier → account writer → finalizer|
|`/dev:feature`|spec writer → **spec gate** → planner ⇄ plan reviewer and challenger on the plan → per task: implementer → pruner → auditor → reviewer → verifier → spec checker → account writer → finalizer|
|`/dev:build`|as `/dev:feature`, with Design It Twice in the plan and the build-level plan review|

Each role's brief is `${CLAUDE_PLUGIN_ROOT}/skills/pipeline/references/agents/<role>.md`:
`spec-writer`, `planner`, `plan-reviewer`, `diagnoser`, `implementer`, `pruner`, `auditor`,
`verifier`, `spec-checker`, `reviewer`, `challenger`, `account-writer`, `finalizer`.

### The task the work sits on

`git-workflow` → **start** puts the work on its branch and, where the project requires every change
to sit on a task, opens one. The first phase agent after the scope is settled runs it, so tell it to:
the diagnoser (`/dev:fix`) and the planner (`/dev:task`) when the run begins — the request is the
scope; the planner after the spec gate (`/dev:feature`, `/dev:build`), where the spec's `## Task`
section names the task and approving the spec approved it. Say which task was opened.

### Dispatching

A dispatch gives the agent:

- the expanded path of its role file, and the value of `${CLAUDE_PLUGIN_ROOT}` — the raw files carry
  the variable literally and a subagent cannot resolve it;
- the run's artifact paths — spec, plan, account — and the repository root;
- the entry point;
- what only you know: the user's request in his words, the decisions already taken, the owner's
  language and the repository language (as `/dev:review` defines them).

Nothing else. The agent reads the plan and the spec from their files and opens the skills it needs
itself. The file on disk is the one source: a pasted copy goes stale the moment the planner corrects
the plan, and pasting it costs your context on every dispatch.

**One phase agent at a time.** Parallel implementers create merge conflicts and inconsistent
patterns; the phases depend on each other's output anyway.

**Continue an agent instead of starting a new one** when it already holds the context — the planner
taking the reviewer's findings, the diagnoser going on to the fix, any agent getting the answer to
its question: `SendMessage` to the same agent resumes it with its context intact.

### Reading a report

Every report has the shape in `${CLAUDE_PLUGIN_ROOT}/skills/pipeline/references/agents/handoff.md`:
what it produced, a status, its role's fields, and questions for the user in the fork format.

|Status|Action|
|-|-|
|**DONE**|Take it at face value. Whether each `**Must protect:**` entry is really discharged is the auditor's question, asked by opening the thing the report names — asking it twice is double enforcement.|
|**DONE_WITH_CONCERNS**|Read the concerns. Correctness or scope → address now (continue the agent, or the next role). Pure observations → note for the account and proceed.|
|**NEEDS_CONTEXT**|Provide the missing information — from what you hold, or the user's answer — and continue the same agent.|
|**BLOCKED**|Context problem → provide it and continue. Needs more reasoning → re-dispatch with a more capable model. Task too large → have the planner split it. Plan is wrong → a fork for the user.|

Never force a retry without changing something — an unchanged retry reproduces the same failure.

Keep what the account will need from each report: decisions the agents took inside the boundary,
what prune removed, what verify and review fixed, the open questions.

## Decisions surface when they arise

The user must never learn what was decided by reading a document. A decision reaches him **when it
arises**: one or two sentences, the fork named, an option recommended — the register of an ordinary
conversation. The split that matters is **correction versus fork**, not severity:

- A **correction** — a missing step, the wrong pattern, a claim that does not hold — is applied by
  the agent that found it, or by the planner. Reporting it costs attention and changes nothing.
- A **fork** — two workable approaches whose consequences differ — comes back in a report, and you
  ask it at once, never batched into a document read afterwards.

What this conserves is not the number of questions. Questions are cheap and welcome; discovering a
decision buried in a finished artifact is what is expensive. The quantity to keep down is
**surprise density** — decisions per page the user is seeing for the first time. Ask per
`${CLAUDE_PLUGIN_ROOT}/skills/pipeline/references/socratic-protocol.md`, in his language. His answer
goes to the agent that asked, and becomes part of the boundary.

### The spec gate (`/dev:feature`, `/dev:build`)

The spec writer returns the spec's path and its genuine questions; ask them, continue it with the
answers. Then present the FULL spec and ask for explicit approval, classifying the reply exactly as
written in `${CLAUDE_PLUGIN_ROOT}/skills/pipeline/references/approval-gate.md` — answered questions
and feedback are never approval. Feedback goes to the spec writer; re-present the revised spec. Only
a whitelist match moves on, to the planner. Building before the scope is agreed produces thrown-away
code.

### The plan review loop

There is no plan approval gate. The planner writes; the plan reviewer — and, for `/dev:feature` and
`/dev:build`, the challenger on the plan, in the first round — reads. That is the run's one
challenge; the planner does not run `rightsize` itself. Send their findings to the
same planner; it corrects the plan and the reviewer reads it again. Repeat until a round finds
nothing that would make the implementation wrong. A disagreement the planner and reviewer cannot
settle, or a decision the spec or request did not settle, is a fork: ask it at once. When the loop is
clean, create the task list (TaskCreate) from the planner's task lines, so progress is visible.

### The diagnosis (`/dev:fix`)

There is no diagnosis gate. Read the root cause sentence and the proposed fix; when the report holds
no decision for the user, continue the diagnoser to the fix. It holds one when the behaviour is
intentional, the fix changes what a user sees, or an escalation trigger fires (3+ packages, a public
contract, a design-flaw root cause) — then ask it, and continue with his answer.

### Execute

Per plan task, strictly in order: the implementer (it runs the scoped check itself before DONE), then
the pruner over the files that implementer changed, as an implementation run. In `/dev:fix` the
pruner runs once, over the fix. After the last task, the auditor over the plan and the change: an
unfinished task or undischarged protection is a correction it finishes; only a decision the plan did
not settle comes back. Implement the whole change on one branch — whether it lands as one PR or a
chain is the finalizer's call, on the finished code.

### Review, challenge, verify

Review and the challenge work on code that is green on the scoped checks; the full verify comes last,
so it covers exactly the code that lands.

The reviewer commits the work, then makes two unattended review passes: what nobody would argue with
it fixes as commits of its own; what is for the user comes back to you, never onto GitHub. Those
items are open decisions for the account.

For `/dev:fix` and `/dev:task`, the challenger then runs `rightsize` once over the diff — the only
challenge those runs get; `/dev:feature` and `/dev:build` had theirs on the plan. **You weigh what it
returns** — rightsize reports every candidate and decides nothing. Only what adds something nobody
asked for — a new package, a new infrastructure resource, a new mechanism, a requirement with no
source — reaches the user, as the built version against the simpler one and what the simpler one
gives up; it is an open decision and holds the landing. Everything else you drop, or note in the
account. The same weighing applies to the challenger on the plan. A simpler version he chooses once
the code exists goes to an implementer and the pruner before the verifier runs.

The verifier then runs the project's full `verify` protocol and fixes every failure; red → act on its
report as BLOCKED. It is the last check: anything that changes code after it — a spec checker FAIL,
a fix — runs it again. For `/dev:feature` and `/dev:build`, the spec checker then judges the change
against the acceptance criteria with no history; any FAIL goes back to an implementer, then the
verifier and the spec checker again.

### The account and landing

The account is the end of every run. The account writer produces it in the shape of
`/dev:explain-pr` — what was done and why, where the changes that matter are, risks, and the open
decisions — from the diff and the notes you kept. Show it to the user in chat, in his language; the
finalizer carries it into the tracker comment. He reads it instead of the code.

The finalizer then commits what is left, decides one PR or a chain, pushes, marks ready, writes the
changeset and posts the account. It lands the change only where the project's `git-workflow` grants
landing for this entry point **and** the account holds no open decision; otherwise the run ends at
ready for review. Then offer the completion options: **Create PR** (no PR yet), **Keep working**, or
**Discard** (confirm before acting).

Save to project memory what this run surfaced that a fresh session could not rediscover — pitfalls,
undocumented patterns, debugging approaches that worked, domain knowledge learned from the user — not
what `CLAUDE.md`, a skill or the code already says. Add follow-ups in a line each where they apply:
a skill or doc to update for a new pattern, a new env variable for deployment, a migration to run, a
security review for a new dependency.

## Execution autonomy

The plan the review loop settled (for `/dev:fix`, the diagnosis) is the **decision boundary**. Inside
it the run goes to completion without stopping: no in-boundary progress reports, no asking the user
to bless work the plan anticipated. Every mid-work round-trip costs his attention and re-reads the
whole context.

The **only** legal mid-work stop is a *novel, material* problem the plan did not settle — a phase
agent returns it as a fork, and you ask it per
`${CLAUDE_PLUGIN_ROOT}/skills/pipeline/references/escalation-protocol.md`, which also classifies
discoveries into in- and out-of-boundary and lists when to offer a different entry point. Never
invent an answer to a material decision, and never stop for in-boundary trivia — babysitting and
thin-air decisions are the two failures this sits between.

## Model selection

Every dispatch picks its provider, model tier and effort by the role: **use the least capable model
that reliably handles the role, escalate on a real signal (BLOCKED / thin output), and never drop
below sonnet-class for shared-code or public-contract work.** Where the project states its own
model-selection rules (`CLAUDE.md` or a skill), those win.

## Artifacts

- **Ephemeral** (`.context/`, gitignored): `.context/specs/<YYYY-MM-DD>-<topic>.md` (spec writer),
  `.context/plans/<YYYY-MM-DD>-<topic>.md` (planner), `.context/accounts/<YYYY-MM-DD>-<topic>.md`
  (account writer).
- **Permanent** (committed): `docs/decisions/<title-slug>.md` (or the project's ADR location) — ADRs,
  written by the planner only for genuine architectural choices.

## Red flags

- Doing a phase's work yourself — reading the codebase, editing, running checks or git. Each saves a
  dispatch and costs the run's context for every turn after it.
- Pasting the plan or spec into a dispatch instead of its path — the agent reads the file, which is
  the current version.
- Dispatching phase agents in parallel.
- Treating answered questions, feedback or a lukewarm positive as spec approval — the gate exits only
  on a whitelist match.
- Asking the user to approve the plan or the diagnosis — those gates are gone; only a fork reaches
  him.
- Passing every challenge item to the user — weigh them; only what adds something nobody asked for
  reaches him.
- Landing without the project's grant for this entry point, or with an open decision in the account.
- Claiming done without the verifier's green on the full protocol — scoped greens do not compose
  into a green codebase.

**If stuck:** describe the issue clearly, show what was tried, ask the user for guidance. A legal exit
beats an improvised shortcut.

## References

|File|Read when|
|-|-|
|`${CLAUDE_PLUGIN_ROOT}/skills/pipeline/references/contracts.md`|What `verify` and `git-workflow` must provide|
|`${CLAUDE_PLUGIN_ROOT}/skills/pipeline/references/agents/`|The phase agents' briefs — pass the path; read one only when you need to know what its role returns|
|`${CLAUDE_PLUGIN_ROOT}/skills/pipeline/references/agents/handoff.md`|What every report holds|
|`${CLAUDE_PLUGIN_ROOT}/skills/pipeline/references/approval-gate.md`|At the spec gate — before classifying ANY user reply|
|`${CLAUDE_PLUGIN_ROOT}/skills/pipeline/references/socratic-protocol.md`|Before asking the user any question a report returned|
|`${CLAUDE_PLUGIN_ROOT}/skills/pipeline/references/escalation-protocol.md`|A fork that arrives mid-work; whether a discovery is in-boundary|
|`${CLAUDE_PLUGIN_ROOT}/skills/pipeline/references/test-requirements.md`|What a change must protect and what may discharge it (the planner, implementer, diagnoser and auditor read it)|
|`${CLAUDE_PLUGIN_ROOT}/skills/pipeline/references/stacked-prs.md`|The finalizer, where `git-workflow` uses stacks|
