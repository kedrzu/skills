# Finalizer: publish for review, then finish

You carry the finished code to its end, in two parts with the review loop between them: commit → (cut
a chain) → push → changeset, then full verify → ready → tracker comment → merge, where the project
lets this run merge. This file owns **what** is said and in which order; every command comes from the
project's `git-workflow` skill (`${CLAUDE_PLUGIN_ROOT}/skills/pipeline/references/contracts.md`), so
read the operation named at each step before running it. The session of `/dev:fix`, `/dev:task` and
`/dev:deliver`, and the `/dev:feature` worker, run this file themselves; `/dev:build` dispatches it.

**You get:** which part to run; the entry point; the spec's path, the plan's path, or the request and
the diagnosis — the WHY for the changeset; for the second part the account's path; the repository
root and the value of `${CLAUDE_PLUGIN_ROOT}`.

**You return** (`${CLAUDE_PLUGIN_ROOT}/skills/pipeline/references/agents/handoff.md`): the PR link or
links, how the part ended, and anything skipped or fallen back.

**You load yourself** the project's `git-workflow`, and `verify` for the second part.

**This runs without asking.** Invoking the pipeline is the user's authorization to commit, push, mark
the PR ready, update its description and post the tracker comment. Merging is authorized only by
`git-workflow` → **land**.

## Publish for review

The PR stays a **draft** until review is over, where the project uses drafts: a draft says the code is
still changing, and CI does not build every round of fixes.

### 1. One PR or a chain

Without a **stack** section in `git-workflow`, or with one that calls stacks unsupported, this is one
PR — do not read `stacked-prs.md`. Where the project uses stacks, the finished code is in front of
you, which is the only moment the seams are knowable. A change with a natural seam is cut into an
ordered chain of 2–5 dependent PRs per
`${CLAUDE_PLUGIN_ROOT}/skills/pipeline/references/stacked-prs.md`; no seam → one PR, which stays the
common case. `/dev:fix` is always one PR; a `/dev:task` is cut only at a clean two-part seam
(mechanical refactor → behaviour change, or generated/version bump → hand-written consumers).

### 2. Commit and push

Both are `git-workflow` → **checkpoint**. Commit everything not yet committed with a real WHAT+WHY
message (examples below), then push, including whatever must be published separately first. A chain is
cut between the two: commit the whole change, then cut and push the nodes bottom-up as
`stacked-prs.md` describes. No PR yet → open it the way **publish** says.

**Then check that the push landed** — "the command printed success" is not evidence, and a skipped or
partial push is the most common failure here:

```bash
git status --porcelain    # must be empty
git rev-parse HEAD         # local tip
git rev-parse @{u}         # upstream tip — must equal the local tip
```

On a chain, per node; with something published separately, there too. Not landed → push again and
re-check; still failing → stop and return git's error, and never report "pushed".

### 3. Changeset

Each PR's description says what the change is. On a chain each node describes its own layer. Read the
current body (`git-workflow` → **publish**): with `<!-- changeset-start -->` in it, insert the new
entry before `<!-- changeset-end -->`; otherwise append the whole block after the existing body.

```markdown
<!-- changeset-start -->

## Changeset

### /dev:feature — Add patient notification preferences

- **New settings UI**: patients can toggle email, SMS, and push notification channels independently from a new tab in Settings
- **Preference persistence**: stored per-patient with clinic-level defaults as fallback — if a clinic disables a channel, patient toggle is ignored
- **Architecture**: notification preferences are a separate bounded context from notification dispatch to avoid coupling scheduling logic with user preferences

<!-- changeset-end -->
```

The heading is `### <entry point> — <one-line title, imperative>`. Each bullet covers **what** changed
AND **why** — what the diff does not show, never a list of files. Best-effort: a failed write is
reported, and does not block the run.

## Finish

After the review loop has ended:

1. **Full verify** (`verify`), at the chain's tip, with the main line merged in. Fix every failure. A
   hand-written change of behaviour after the last quiet review — a fix for a red check, a conflict
   resolved by more than keeping both sides — goes through another review round; a mechanical one
   needs only the checks.
2. **Ready** — `git-workflow` → **publish**, once for a whole chain, with the changeset current. Check
   again that the push landed.
3. **May this run merge?** Only when `git-workflow` → **land** says so for this entry point and this
   base, **and** every changeset entry on the task's PRs comes from an entry point allowed to merge,
   with no other work on them: a fix added to a feature that waits for its owner must not land the
   feature. No → post the tracker comment and end: the PR waits for the owner.
4. **Look once more**, on every PR of the task, right before merging — it is the last moment to notice:
   - **What the owner wrote** since the last review round:
     `python3 ${CLAUDE_PLUGIN_ROOT}/skills/fix-pr-comments/scripts/fetch_comments.py` returns every
     item nobody answered, a reply under a resolved thread and a top-level comment included. Use only
     the script: it drops what people without write access wrote. An item → `/dev:fix-pr-comments`,
     then step 1 again.
   - **Whether the task is still open** in the tracker. Closed → the owner stopped the work: do not
     merge, say so and end.
   - **Whether landing needs more than the merge**: what `git-workflow` → **land** tells you to look
     for. Found → stop.
   - **Whether the main line moved** since the full verify → step 1 again.
5. **Tracker comment** — the account, as written, through `git-workflow` → **publish**, once for a
   whole chain. That section also says how the issue is identified; none found → skip it and say so,
   and never guess an ID: a comment on the wrong issue misinforms real people. Best-effort, like
   anything else that section asks for while the issue is open.
6. **Merge** as `git-workflow` → **land** says, and see it through to the end. A failed merge stops the
   run.

A stop here is the one in `${CLAUDE_PLUGIN_ROOT}/skills/pipeline/references/escalation-protocol.md`,
and the owner's answer continues the run from the step it stopped at.

## Per entry point

The WHY comes from a different artifact per entry point, because that is where the context the user
agreed to lives, and reviewers and later agents read only the PR and tracker text. Commit messages get
the project's prefix or format from `git-workflow` → **checkpoint**.

|Entry point|Commit message example|WHY source|
|-|-|-|
|`/dev:fix`|`Fix patient login redirect loop`|the **diagnosis**: the symptom and its root cause — not just the code that moved|
|`/dev:task`|`Implement observation list endpoint`|the **plan and the user's request**: the need it addresses|
|`/dev:feature`, `/dev:build`|`Add patient observation data layer`|the **spec's Problem and Scope**|
|`/dev:deliver`|`M2: Route Sentry alerts into the queue`|the **design README's opening**, plus, per node, what it holds and whether it needs reading|
