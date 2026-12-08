---
name: deliver
description: >-
    Build a closed design from `docs/design/<slug>/` in one run on one tracker issue: agree a
    high-level overview of the work, implement it milestone by milestone — each milestone
    something the user can see and try, not read — take the reversible decisions the design did not
    settle, stop for the ones that are hard to undo or that reopen what the design decided, and land the whole thing as one PR (a stacked chain only
    where the project's `git-workflow` uses stacks). Use whenever the user wants a design folder
    built — "implement design X", "roll out X from the design", "build docs/design/<slug>", "do what we have in the design", a handoff
    from /dev:design — even if they do not name this skill. Do NOT use to write or change a design
    (/dev:design), for large work with no design folder (/dev:build designs it itself), to turn a design
    into tracker issues, or to fan many tasks out across worktrees.
---

# Deliver

The pipeline entry point for building a design that already exists. Everything that is not
stated here — the implementer, the pruner, the plan completion audit, finalization — runs on the
pipeline's phase-agent briefs in `${CLAUDE_PLUGIN_ROOT}/skills/pipeline/references/agents/`,
dispatched as `${CLAUDE_PLUGIN_ROOT}/skills/pipeline/SKILL.md` → "Dispatching" says.

**Announce:** "Using /dev:deliver to build this design."

## The handoff

A design folder is what the design side knew when it handed the work over: the goal, the model, the
decisions and what was rejected. You are the development team that picks it up. The goal is a great
feature, not one that matches the document — and building always turns up what nobody could see from
the design: a question it did not settle, a place where the code or a service contradicts it, a
better way that only shows once the code exists.

Each of those is a decision, judged by its door
(`${CLAUDE_PLUGIN_ROOT}/skills/pipeline/references/escalation-protocol.md`). A two-way one you take
and report at the checkpoint; a one-way one stops the run. Reopening what `DECISIONS.md` settled goes
against what he decided, so it is always his, and needs new information — its premise changed, or
the code proved it wrong. Never diverge silently, and never knowingly build something you believe is
wrong because it is written down. Code is evidence of what exists; the design is the intent; neither
is law.

## What a milestone is

Large work goes wrong here in two opposite ways. One pass over the whole thing produces weak code,
nothing to check until the end, and a diff nobody can review. Splitting it into many small tracker
issues splits it by what is convenient to implement rather than by what makes sense to follow, and
every task then has to be read and its agent watched.

A milestone sits between them: **a point where he can see and try something.** He does not read code
during the run — unless you ask him to look at one specific solution — so a milestone is defined by
its surface, never by a layer: a screen or a prototype on dev, an endpoint answering a request, a test
Sentry alert arriving in the queue on a dev environment, a deploy visible in its logs, a CLI command doing its job.
What he checks is direction, usability, whether it works the way he meant, whether he likes it.

## Reading the design

`README.md` for the goal and the model, `DECISIONS.md` for what holds and what was already rejected,
then the chapters the work touches, then the tail of `history/JOURNAL.md`; the rest of `history/`
only when a stop reopens an area. The folder carries evidence as
`Checked <date>:` notes next to the claims — use them rather than paying for the same research twice;
re-check only what a decision now rests on and is old enough to have moved. What sits under "Still
open" and blocks the first milestones is the first thing to talk about.

## Start: an overview, agreed in conversation

No spec, no ambiguity finder, no Design It Twice over what the design settled — each of those re-makes
a closed decision. Planning is a conversation (pipeline, "Decisions: one-way and two-way doors"): a
one-way door goes to him when it arises and the overview names the two-way ones taken, so the
overview he finally approves holds no news.

The overview is your breakdown of the whole run into steps, at the level of an outline: ordered, a
line or two each — what changes and why it comes at that point — with the milestones marked, saying
what he will see and how he will check it. No file lists and no "what changes when and how": at this
size that is unreadable, and it is your working detail, not his. When checking a milestone needs
something outside the repo — a real deploy, a vendor account, a sandbox — say so here, not at the
checkpoint.

```text
1. Public endpoint and queue — first, because everything after it waits on messages.
2. Sentry and Linear routes, each with its signature check.
   → You'll see: a test Sentry alert lands in the queue on dev. I'll give you the command that
     sends one and reads the queue back.
3. Our Linear app user and the router skeleton — a message moves its issue to In Progress.
4. Triage — collapsing duplicates, reading open and recently closed issues.
   → You'll see: forty alerts from one bad deploy become a handful of issues in Maintenance.
     Depends on whether Linear fires the hand-over webhook when our own app is the one handing
     over — I test that first and come back with the result.
```

Save it to `.context/plans/<YYYY-MM-DD>-<slug>.md`, in his language — every name it decides (folders,
files, identifiers, commands) in the repository language, as `/dev:review` defines it — and run the approval gate
(`${CLAUDE_PLUGIN_ROOT}/skills/pipeline/references/approval-gate.md`). The overview stays alive: rearranging the
remaining steps after a checkpoint is normal, and one sentence tells him you did.

Once approved, the delivery half of the design's "What gets built first" section has been consumed —
delete it. Keep what states a dependency between parts of the system (*the timer pass has nothing to
do until the intake exists*): that is design content, permanent, and moves into the chapter that owns
it. The judgement about what is worth building first is delivery content, and the overview you just
agreed replaces it. That is the first commit of the first milestone. The folder never gains a record
of progress.

## Each milestone

1. **Plan its tasks** just before it starts: the plan format in
   `${CLAUDE_PLUGIN_ROOT}/skills/pipeline/references/agents/planner.md` (Claims, Must protect)
   in `.context/plans/`; the implementers read their tasks from that file. This is your working
   document — it is not presented and has no gate; a fork found while writing it is judged by its
   door.
2. **Build it** — per task the implementer, then the pruner (`${CLAUDE_PLUGIN_ROOT}/skills/build/SKILL.md` → "The run", step 4), then the auditor
   over this milestone's tasks. A task the audit classifies CHANGED is a divergence: judge it like
   any other, and list it at the checkpoint either way.
   Then **commit and push** it through `git-workflow` → **checkpoint**: review reads only committed
   code, and its fixes have to land apart from the milestone's own commits.
3. **Review it, twice, unattended** — `/dev:review`'s steps 2 to 4 and 6
   (`${CLAUDE_PLUGIN_ROOT}/skills/review/SKILL.md`) over this milestone's commits:
   `generate_diffs.py <the commit before the milestone>` writes their diffs, the design and this
   milestone's plan are the spec, and the finders also get the plans of the milestones still to come,
   so code a later milestone will call is not taken for dead. Step 1 is skipped, so hold its
   precondition yourself: before each pass `git status --porcelain` is empty and `HEAD` = `@{u}`.
   What review fixes without him lands as commits of its own on top; what is for him goes into the
   checkpoint, never onto GitHub. Then a second pass, fresh, over the milestone as the first one left
   it. Each pass's count line — `review M<k> pass <p>: …`, never `/dev:review`'s own
   `review run <n>` — goes into its last fix commit's message and, by review's step 6, into the
   memory; a pass that fixed nothing records it in a pushed `git commit --allow-empty`. He reads no
   code during the run, so nothing here waits for him.
4. **Try the surface yourself** before handing it over — the project's manual-testing skill, if it has one, for anything in a
   browser, running the path for a backend or infrastructure change. The full verify runs once, at the
   end, so this is what keeps him from spending his time on something you could have caught. A fix
   it calls for is committed and pushed like any other.
5. **The checkpoint** — "When you stop" below.

## When you stop

Two kinds of stop. Between them the work stays autonomous; the milestone plan is the boundary.

- **A decision that is his** — a one-way door, or reopening what `DECISIONS.md` settled — as a
  decision brief (`${CLAUDE_PLUGIN_ROOT}/skills/pipeline/references/escalation-protocol.md`).

  Whatever changes the design — his answer, or a two-way gap or better idea you took — is written
  back into it in this run: the `DECISIONS.md` change `/dev:design` prescribes in its
  `references/decision-record.md` — a replaced decision's text moves to `history/` and the old answer
  becomes a Rejected line, links repointed — plus the edit to the chapter or README prose that
  described it. Only what a decision settled — never an audit of the diff against the design.
- **The milestone checkpoint.** It has to stand alone; assume he has not looked at the terminal for an
  hour. How to see and try it, and what to pay attention to; the decisions taken since the last one,
  each with why and how to reverse it, divergences first; what review fixed without him, one line
  each, and what it brings him that is his by the door judgment, each as a question he can answer in
  a line, with its recommendations apart, as proposals he may take or leave; a specific piece
  of code worth his eyes and why, only if there is one; what comes next. Then yield.

  His answers to review's questions go into the review memory. Chat has no rule that silence means
  yes: a question he leaves unanswered is asked once more at the next checkpoint, and if it is still
  open when the work is ready for review, it is posted on the PR (on its node, in a chain) with
  `/dev:review`'s step 5, where silence does
  mean yes — except a recommendation, which stays open until he answers.

While he has not answered a checkpoint, explore and plan the next milestone, but write no code — his
answer may change the direction. It may rearrange the remaining milestones; finished ones are redone
only if he asks.

## Git during the run

One branch — the one `git-workflow` → **start** opened, with its draft PR. Every commit carries its
milestone's marker, `M2: <what changed>` after whatever prefix `git-workflow` → **checkpoint** asks
for, which is how you find where the run stands.

**Earlier milestones are never frozen.** Nothing is read as code until the run is done, so nothing
below the current milestone is settled. When milestone 4 shows milestone 1 got something wrong, fix
it where it belongs; bending new code around an old mistake to avoid touching it is the failure this
exists to prevent.

The run lands as **one PR** unless the project's `git-workflow` has a **stack** section that does
not call stacks unsupported. Check it at the start, not at the end: a run that will be cut into a
chain shapes its commits for the cut from the first one, so read
`${CLAUDE_PLUGIN_ROOT}/skills/pipeline/references/stacked-prs.md` § "A `/dev:deliver` run" then —
and only then.

## Landing

1. **Full verify** — the project's `verify` skill, on the tip.
2. **A chain**, where the project uses stacks: squash the fixups and cut it as
   `stacked-prs.md` § "A `/dev:deliver` run" says. One PR: nothing to do here — the branch is
   already the PR, and its history stays as it is.
3. **Finalize** per `${CLAUDE_PLUGIN_ROOT}/skills/pipeline/references/agents/finalizer.md`, run in
   this session — a deliver run has no account, so the tracker comment is the plain-language summary
   and the run never lands on its own.

## Coming back after a break

A run spans days and sessions. Recover state from what is on disk, not from memory: the overview and
the current milestone's plan in `.context/plans/`, `git log --oneline` (the markers show which
milestone is where), the design folder (what was written back), and the PR — or the chain — as
`git-workflow` shows it.

## References

|File|Read when|
|-|-|
|`${CLAUDE_PLUGIN_ROOT}/skills/pipeline/SKILL.md`|Always — dispatching phase agents, reading their reports, "Execute"|
|`${CLAUDE_PLUGIN_ROOT}/skills/pipeline/references/agents/`|The implementer, pruner and auditor briefs; the planner's plan format; the finalizer|
|`${CLAUDE_PLUGIN_ROOT}/skills/pipeline/references/approval-gate.md`|Presenting the overview|
|`${CLAUDE_PLUGIN_ROOT}/skills/pipeline/references/escalation-protocol.md`|Judging a decision's door; any stop other than a checkpoint|
|`${CLAUDE_PLUGIN_ROOT}/skills/pipeline/references/stacked-prs.md`|Only where `git-workflow` has a **stack** section: at the start, cutting the chain, editing a node after the cut|
|`${CLAUDE_PLUGIN_ROOT}/skills/pipeline/references/agents/finalizer.md`|Finalizing|
