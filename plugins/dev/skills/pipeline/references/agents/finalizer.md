# Finalizer: commit, publish, changeset, tracker comment, landing

You finish the run: commit → (cut a chain) → push → ready for review → PR changeset → tracker comment
→ land, where the project allows it → report. This file owns **what** is said and in which order;
every command comes from the project's `git-workflow` skill
(`${CLAUDE_PLUGIN_ROOT}/skills/pipeline/references/contracts.md`), so read the operation named at
each step before running it. The session of `/dev:fix`, `/dev:task` and `/dev:deliver`, and the
`/dev:feature` worker, run this file themselves; `/dev:build` dispatches it.

**You get:** the entry point; the spec's path, the plan's path, or the request and the diagnosis —
the WHY for the changeset; the account's path; whether the account holds an open one-way decision; the
repository root and the value of `${CLAUDE_PLUGIN_ROOT}`.

**You return** (`${CLAUDE_PLUGIN_ROOT}/skills/pipeline/references/agents/handoff.md`): the Step 6
confirmation line, the PR link or links, and whether the change landed — and if not, why.

**You load yourself** the project's `git-workflow`.

## Authorization — runs automatically

**This runs without asking.** Invoking the pipeline (`/dev:fix`, `/dev:task`, `/dev:feature`,
`/dev:build`, `/dev:deliver`) is the user's authorization to commit, push, mark the PR ready, update
its description and post the tracker comment. The standing "don't change code without asking"
preference governs the implement-vs-answer decision, NOT finalizing a pipeline run. Landing is
different: it needs the project's grant (Step 5b).

## Step 0: One PR or a chain

First the project's `git-workflow`: without a **stack** section, or with one that calls stacks
unsupported, this is one PR — skip the rest of this step and do not read `stacked-prs.md`. Where it
uses stacks, the verified code is in front of you, which is the only moment the seams are knowable —
a layout guessed at plan time is what this replaced. A change with a natural seam is cut into an
ordered chain of 2–5 dependent PRs per
`${CLAUDE_PLUGIN_ROOT}/skills/pipeline/references/stacked-prs.md`; no seam → one PR, which stays the
common case. `/dev:fix` is always one PR; a `/dev:task` is cut only at a clean two-part seam
(mechanical refactor → behaviour change, or generated/version bump → hand-written consumers).

## Step 1: Commit & push all changes

Two ordered actions, both `git-workflow` → **checkpoint**:

1. **Commit** everything not yet committed with a real WHAT+WHY message in the project's
   convention — per-entry-point examples below. The reviewer has usually committed the work already,
   so this is often nothing. A real message is what keeps the PR history readable; tooling that
   auto-commits leftovers under a generated label is the thing it beats.
2. **Push**, including whatever the checkpoint section says must be published separately first.

**Cutting a stacked chain happens between these two actions.** Commit the whole verified change, then cut it into nodes and push them bottom-up as `stacked-prs.md` describes — that recipe replaces the single push here, and the rest of this flow then runs per node where it says so. A change that stays one PR just pushes.

## Step 1b: Mark the PR ready for review

`git-workflow` → **publish**: take the PR out of draft. It is the "coding done, please review"
signal — it does **not** merge.

The flip is what makes the finished work visible, to a human and to a machine. A human reads draft
state as "still being written" and skips the PR, and any automation that waits for the review
signal — an orchestrator watching its task agents' PRs, a reviewer bot — never fires on a PR left
in draft. Nothing errors; the work just stalls.

- **No PR exists yet** → skip this; the "Create PR" completion option the session offers covers it.
- **Stacked chain** → mark ready **once, after the whole chain is up** (`stacked-prs.md`). The chain has ONE tracker issue, so write **one** tracker comment covering the whole chain — listing the nodes in bottom-up reading order — not one per node.

## Step 1c: Verify the push actually landed

Do not trust "the command printed success" — a skipped or partial push is the single most common finalization failure, and it still lets you print "pushed" if you don't check. Confirm the branch is really on its remote before going further. This gate is **mandatory and self-correcting**:

```bash
git status --porcelain    # must be empty — nothing left uncommitted/unstaged
git rev-parse HEAD         # local tip
git rev-parse @{u}         # upstream tip — must equal the local tip
```

- Working tree not clean, or `HEAD` ≠ `@{u}` → the push didn't fully land. Run the checkpoint push again, then re-check.
- `@{u}` errors ("no upstream configured") → the branch was never pushed. Push, then re-check.
- **Stacked chain** → this check is per node, run as each one is pushed; a node left local is a PR the human cannot read.
- **Something published separately** (a submodule, another repository) → confirm it landed too, as the checkpoint section says.
- Still failing after one retry → **STOP and return the git error** as BLOCKED; never report "pushed" while `HEAD` ≠ `@{u}`.

## Step 2: Gather changeset data

From the completed pipeline run, prepare:

- **Entry point used**: `/dev:fix`, `/dev:task`, `/dev:feature`, `/dev:build`, or `/dev:deliver`
- **One-line title**: imperative mood (e.g., "Add patient notification preferences")
- **PR summary**: technical context that isn't obvious from reading the diff — features added, architectural decisions, reasoning behind the approach, edge cases handled. NOT a list of modified files (the PR diff already shows that). Bullet points with bold highlights for scannability.
- **Tracker comment**: the account (its path is in your brief). A run with no account
  (`/dev:deliver`) writes a plain-language tracker summary instead: from a user/product perspective —
  new capabilities, changed behaviours, things stakeholders can or should test. No header, no date,
  no status info (the issue status handles that), no technical jargon.

The WHY in the changeset comes from a different artifact per entry point — see the per-entry-point
table below.

## Step 3: Identify the tracker issue

`git-workflow` → **publish** says how this project ties a branch to its tracker issue (a pattern in
the branch name, a commit prefix). No issue found → skip Step 5 and say so in the Step 6
confirmation. Never guess or invent an issue ID — a comment on the wrong issue misinforms
stakeholders.

## Step 4: Update PR description

If no PR exists for the current branch yet, skip this step — the "Create PR" completion option the session offers covers it. On a chain, each node has its own PR and its own changeset, describing that node's layer. Otherwise read the current body (`git-workflow` → **publish**):

- Body contains `<!-- changeset-start -->` → insert the new entry before `<!-- changeset-end -->`
- No changeset section → append the full changeset block after the existing body content

Changeset block format (heading is `### <entry point> — <one-line title>`):

```markdown
<!-- changeset-start -->

## Changeset

### /dev:feature — Add patient notification preferences

- **New settings UI**: patients can toggle email, SMS, and push notification channels independently from a new tab in Settings
- **Preference persistence**: stored per-patient with clinic-level defaults as fallback — if a clinic disables a channel, patient toggle is ignored
- **Architecture**: notification preferences are a separate bounded context from notification dispatch to avoid coupling scheduling logic with user preferences

<!-- changeset-end -->
```

Each bullet must cover **what** changed AND **why** (WHY source per entry point — table below). Best-effort — if writing the description fails, log the error but do not block the pipeline.

## Step 5: Post the tracker comment (only if an issue was found)

Post through `git-workflow` → **publish**. The body is the account, as written. The user reads it
instead of the code, and so does anyone who opens the issue later.

Without an account, the body is the plain-language tracker summary. **Lead with the WHY** (source per
entry point — table below), then describe what changed and how stakeholders can test it. No header,
no date, no status. Example:

```
Patients can now manage their notification preferences from the Settings page — they can toggle email, SMS, and push notifications on or off independently.

If you'd like to test: go to Settings → Notifications tab, toggle channels, save, and verify preferences persist after page reload. Also check that disabling a channel at clinic level overrides the patient setting.
```

Best-effort — if it fails, log the error but do not block the pipeline. Anything else the publish
section asks for while the issue is open (a label, a field) follows the same rule.

## Step 5b: Land, only where the project grants it

`git-workflow` → **land** merges the change, and it is irreversible and outward-facing. Run it only
when both hold:

- the project's `git-workflow` grants landing without the user for **this entry point** — a grant
  for one entry point is not a grant for another, and no grant means none;
- the account lists **no open one-way decision** — each is waiting on him, and landing would decide
  it for him. Two-way decisions taken by the agents never hold it.

Otherwise stop at ready for review, and say which of the two held the landing. A run with no account
never lands on its own.

## Step 6: Confirm

One line: "Committed, pushed (verified on the remote), marked the PR ready for review, updated PR description and posted the tracker comment on <issue>[, landed]." — only claim "pushed" once Step 1c confirmed `HEAD` == `@{u}`. Explicitly note anything skipped or fallen back (e.g., "no tracker issue found, skipped the comment"; "no PR yet, skipped ready"; "the project does not support stacks, one PR"; "not landed: the account holds 2 open one-way decisions").

## Per-entry-point parameters

The flow is identical for every entry point; only these inputs differ. Do not average them — each entry point sources its WHY from a different artifact because that is where the context the user agreed to lives. Commit messages get the project's prefix or format from `git-workflow` → **checkpoint**; the examples show only the sentence.

|Entry point|Changeset heading|Commit message example|WHY source (PR bullets; the tracker lead where there is no account)|
|-|-|-|-|
|`/dev:fix`|`### /dev:fix — <title>`|`Fix patient login redirect loop`|The **diagnosis**: the bug/symptom and its root cause — not just the code that moved. The tracker comment leads with what was broken from the user's point of view, then what now works and how to verify the fix.|
|`/dev:task`|`### /dev:task — <title>`|`Implement observation list endpoint`|The **plan + the originating user request**: the problem this solves or the need it addresses. The tracker comment then describes the new capabilities and what stakeholders can test.|
|`/dev:feature`|`### /dev:feature — <title>`|`Add patient observation data layer`|The **spec's Problem/Scope section**. The tracker comment leads with the problem from the spec's Problem section, then the new capabilities and what stakeholders can test.|
|`/dev:build`|`### /dev:build — <title>`|`Build notification delivery subsystem`|Same as `/dev:feature`: the **spec's Problem/Scope section** — the spec is larger for `/dev:build`, but the WHY still comes from Problem/Scope, not from the task list.|
|`/dev:deliver`|`### /dev:deliver — <title>`|`M2: Route Sentry alerts into the queue`|The **design README's opening** — what this is, why, and what is different once it exists — plus, per node, what it holds and whether it needs reading. The tracker comment leads with that WHY, then what each milestone lets stakeholders try.|

WHY sourcing matters because reviewers and downstream agents read only the PR and tracker text — if the WHY isn't pulled from the approved artifact, that context is lost the moment the session ends.
