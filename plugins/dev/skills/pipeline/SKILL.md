---
name: pipeline
description: >-
    The shared rules behind the dev pipeline entry points (/dev:fix, /dev:task, /dev:feature,
    /dev:build, /dev:deliver): who does the work and which fresh agents judge it, how agents are
    dispatched and their reports read, the spec gate, decisions versus corrections, escalation, the
    account and landing, and the project contracts (`verify`, `git-workflow`) it relies on. Load it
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

- A review the user asks for on a finished PR → `/dev:review`. Inside a run, review is a judge that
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
`verify`, `/git:setup` writes `git-workflow`. Whoever does the work loads them.

Project rules the pipeline defers to live in the project's `CLAUDE.md`: what counts as shared code,
which obligations (privacy, compliance, …) are non-negotiable, where ADRs go, how prose is written.

## Who does what

|Entry point|Does the work|Fresh judges|
|-|-|-|
|`/dev:fix`|the session: diagnose, fix, prune, verify, account, finalize|reviewer, challenger on the diff|
|`/dev:task`|the session: plan, implement, prune, check the plan against the diff, verify, account, finalize|plan reviewer, reviewer, challenger on the diff|
|`/dev:feature`|the session writes the spec; one worker agent plans, implements, prunes, verifies, writes the account and finalizes|plan reviewer and challenger on the plan, reviewer, spec checker|
|`/dev:build`|a conductor dispatching one phase agent per phase (`build/SKILL.md`)|as `/dev:feature`, plus the auditor|

Each agent's brief is `${CLAUDE_PLUGIN_ROOT}/skills/pipeline/references/agents/<role>.md`. Where the
session does a phase itself, it follows the same brief as its method — the steps and formats, not
the "You get / You return" lines.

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
what it produced, a status, its role's fields, and questions for the user in the fork format.

|Status|Action|
|-|-|
|**DONE**|Take it at face value.|
|**DONE_WITH_CONCERNS**|Read the concerns. Correctness or scope → address now. Pure observations → note for the account and proceed.|
|**NEEDS_CONTEXT**|Provide the missing information — from what you hold, or the user's answer — and continue the same agent.|
|**BLOCKED**|Context problem → provide it and continue. Needs more reasoning → re-dispatch with a more capable model. Task too large → split it. Plan is wrong → a fork for the user.|

Never force a retry without changing something — an unchanged retry reproduces the same failure.

Keep what the account will need: decisions taken inside the boundary, what prune removed, what
verify and review fixed, the open questions.

## Decisions surface when they arise

The user must never learn what was decided by reading a document. A decision reaches him **when it
arises**: one or two sentences, the fork named, an option recommended — the register of an ordinary
conversation. The split that matters is **correction versus fork**, not severity:

- A **correction** — a missing step, the wrong pattern, a claim that does not hold — is applied by
  whoever found it or whoever does the work. Reporting it costs attention and changes nothing. A
  reviewer's fix nobody would argue with is a correction too: apply it, never ask him.
- A **fork** — two workable approaches whose consequences differ — is asked at once, never batched
  into a document read afterwards.

Always a fork, however well measured the reason:

- **dropping or changing a requirement of an approved spec** — the spec is what he approved; a
  requirement leaves it only with his answer;
- **a challenger's simpler version that removes something nobody asked for** — a new package,
  infrastructure resource, mechanism or helper, or a requirement with no source. Ask it as the built
  version against the simpler one and what the simpler one gives up. It is an open decision until he
  answers, never a note.

What this conserves is not the number of questions. Questions are cheap and welcome; discovering a
decision buried in a finished artifact is what is expensive. Ask per
`${CLAUDE_PLUGIN_ROOT}/skills/pipeline/references/socratic-protocol.md`, in his language. His answer
becomes part of the boundary.

### The spec gate (`/dev:feature`, `/dev:build`)

Ask the spec's genuine questions, fold in the answers. Then present the FULL spec and ask for
explicit approval, classifying the reply exactly as written in
`${CLAUDE_PLUGIN_ROOT}/skills/pipeline/references/approval-gate.md` — answered questions and feedback
are never approval. Revise on feedback and re-present. Only a whitelist match moves on. Building
before the scope is agreed produces thrown-away code.

### Plan review

There is no plan approval gate. The plan reviewer reads the written plan, **one round**; a second
round only when the first found something that changes the plan materially. `/dev:build` loops until
a round is clean. In `/dev:feature` and
`/dev:build` the challenger reads the plan alongside it — the run's one challenge. Corrections go
into the plan; a disagreement nobody can settle, or a decision the spec or request did not settle,
is a fork.

### The challenge

The challenger runs `rightsize` and decides nothing. **You weigh what it returns**: what removes
something nobody asked for is a fork (above); everything else you drop, or note in the account. A
simpler version he chooses once the code exists is built, pruned and verified before the run ends.

## Verify last

Review and the challenge work on code that is green on the scoped checks; the full verify comes after
them, so it covers exactly the code that lands. Anything that changes code after it — a review fix,
a spec checker FAIL — runs it again. Fix every failure; never suppress one to get green.

## The account and landing

The account is the end of every run, written per
`${CLAUDE_PLUGIN_ROOT}/skills/pipeline/references/agents/account-writer.md` → "Shape": what was done
and why, where the changes that matter are, risks, and the open decisions. **The file is in the
repository language** — it is posted to the tracker. Only what you say in chat is in the owner's
language: show him the account there, translated; he reads it instead of the code.

Finalizing follows `${CLAUDE_PLUGIN_ROOT}/skills/pipeline/references/agents/finalizer.md`: commit
what is left, one PR or a chain, push, ready, changeset, the account as the tracker comment. It lands
the change only where the project's `git-workflow` grants landing for this entry point **and** the
account holds no open decision; otherwise the run ends at ready for review. Then offer the
completion options: **Create PR** (no PR yet), **Keep working**, or **Discard** (confirm before
acting).

Save to project memory what this run surfaced that a fresh session could not rediscover — pitfalls,
undocumented patterns, debugging approaches that worked, domain knowledge learned from the user — not
what `CLAUDE.md`, a skill or the code already says. Add follow-ups in a line each where they apply:
a skill or doc to update for a new pattern, a new env variable for deployment, a migration to run, a
security review for a new dependency.

## Execution autonomy

The settled plan (for `/dev:fix`, the diagnosis) is the **decision boundary**. Inside it the run goes
to completion without stopping: no in-boundary progress reports, no asking the user to bless work the
plan anticipated.

The **only** legal mid-work stop is a *novel, material* problem the plan did not settle — ask it per
`${CLAUDE_PLUGIN_ROOT}/skills/pipeline/references/escalation-protocol.md`, which also classifies
discoveries into in- and out-of-boundary and lists when to offer a different entry point. Never
invent an answer to a material decision, and never stop for in-boundary trivia.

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
- Asking the user to approve the plan or the diagnosis — only a fork reaches him.
- Noting a fork in the account instead of asking it — a dropped spec requirement, a simpler version
  that removes something nobody asked for.
- Writing the account file in the owner's language.
- Landing without the project's grant for this entry point, or with an open decision in the account.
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
|`${CLAUDE_PLUGIN_ROOT}/skills/pipeline/references/escalation-protocol.md`|A fork that arrives mid-work; whether a discovery is in-boundary|
|`${CLAUDE_PLUGIN_ROOT}/skills/pipeline/references/test-requirements.md`|What a change must protect and what may discharge it|
|`${CLAUDE_PLUGIN_ROOT}/skills/pipeline/references/stacked-prs.md`|Finalizing, where `git-workflow` uses stacks|
