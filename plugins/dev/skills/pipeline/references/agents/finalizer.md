# Finalizer: publish for review, then finish

You carry the finished code to its end, in two parts with the review loop between them: commit → (cut
a chain) → push → changeset, then full verify → ready → tracker comment → merge, where the project
lets this run merge. This file owns **what** is said and in which order; every command comes from the
project's `git-workflow` skill (`${CLAUDE_PLUGIN_ROOT}/skills/pipeline/references/contracts.md`), so
read the operation named at each step before running it. The session of `/dev:fix`, `/dev:task` and
`/dev:deliver`, and the `/dev:feature` worker, run this file themselves; `/dev:build` dispatches it.

**You get:** which part to run; the entry point; the spec's path, the plan's path, or the request and
the diagnosis — the WHY for the changeset; for the second part the decisions the account may have to
name; the repository root and the value of `${CLAUDE_PLUGIN_ROOT}`.

**You return** (`${CLAUDE_PLUGIN_ROOT}/skills/pipeline/references/agents/handoff.md`): the PR link or
links, how the part ended, the account after the second one, and anything skipped or fallen back.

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

On a chain, per node; with something published separately, there too. Not landed → resolve what `git-workflow` can resolve, a conflict included, push again and
re-check; still refused → stop, and never report "pushed".

### 3. Changeset

The description of each PR of the task, one published separately included, says what the change is. On a
chain each node describes its own layer. Read the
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

The heading is `### <entry point> — <one-line title, imperative>`. Work carried out for a run of another
entry point, a piece of a split build or a request moved here, names that one too:
`### /dev:task, for /dev:build — …`. Each bullet covers **what** changed
AND **why** — what the diff does not show, never a list of files. A failed write is reported and does
not hold up the review.

## Finish

After the review loop has ended. **Has the owner said anything since?** This list asks it at several
moments, and it is the same look each time, on every PR of the task:

- **The task is closed or paused** in the tracker, or a PR was put back into draft or closed unmerged after
  this run made it ready → he stopped the work: publish and merge nothing more, say so and end. A task
  closed because every PR of this task has merged is not a stop: the merge happened, so go on after it, in
  step 8.
- **What he wrote**: `python3 ${CLAUDE_PLUGIN_ROOT}/skills/review-and-fix/scripts/fetch_pr_comments.py --open`
  returns every item somebody still has to act on, a reply under a resolved thread and a top-level comment
  included. Use only the script: it drops what people without write access wrote. An item → settle it per
  `${CLAUDE_PLUGIN_ROOT}/skills/review-and-fix/references/fix.md`, as a round inside a run, then step 1 again. A
  `declined` thread is a review's to settle → another review round.

1. **Look** before publishing anything, because a push or a ready PR can itself change the status.
2. **Full verify** (`verify`), at the chain's tip, with the main line merged in; note the main line's commit
   it ran on. Fix every failure, and
   never suppress an error, skip a test or disable a lint rule to get there. A change of behaviour written
   by hand after the last quiet review for another reason (a red check, a conflict resolved by more than
   keeping both sides, a late request of the owner's) goes through another review round. The fixes of that
   review's small findings do not, and a mechanical change needs only the checks.
3. **Ready** — look again right before it: the full verify can take an hour. Then `git-workflow` →
   **publish**, once for a whole chain, with the changeset current. Check again that the push landed; one
   that brought in new commits of the main line or moved a pointer → step 2.
4. **Wait for the checks** on every PR of the task, as `git-workflow` → **land** says; where it names none,
   every check a PR lists. **Every run does this, also one that may not merge**: CI may not have built a
   draft, and once the run ends nobody is left to fix what turns red. A red one is fixed like a red verify
   → step 2. One that never appears, once the reasons **land** gives are ruled out, is infrastructure that
   will not come up: a stop.
5. **May this run merge?** Only when `git-workflow` → **land** says so for every entry point the work came
   through, the one the owner started included (each changeset heading names them), and this base, **as that
   section stands on the remote branch the whole chain lands on**, fetched now (`git fetch origin
   <branch>`, then `git show origin/<branch>:<path>`). A local copy may be old, and what this run wrote, a
   lower node included, cannot grant the permission it lands under. One that alters what the section allows
   is a stop. **Everything on the PR must also be this run's own work**, or a fix made on a branch with an
   unfinished feature lands the feature: read the commits and the diff from the base to the head of every
   PR of the task. What was on the branch before the run started, a commit by anybody else, and one you
   cannot trace to what this run was asked are not its own. A merge of the main line, a commit **land**
   names as the project's own tooling, and an earlier session of the same run do not count against it. If
   either does not hold → look once more, post the tracker comment and end: the PR waits for the owner, with
   its checks green. **Does landing need more than the merge?** `git-workflow` → **land** says what to look
   for. Found → stop.
6. **Tracker comment** — the account (below) through `git-workflow` → **publish**, once for a whole chain,
   before the merge, which can close the issue and end the session that works on it. That section also says
   how the issue is identified; none found → skip it and say so, and never guess an ID: a comment on the
   wrong issue misinforms real people. Best-effort, like anything else that section asks for while the issue
   is open. When the merge then does not happen, edit that comment to say so, and when a later step sends
   you back through this one, update it instead of posting another.
7. **Look once more**, right before the merge: it is the last moment to notice. A run that resumes after a
   stop looks again. Check too that the PRs still hold only this run's work, as in step 5, and that the main
   line is still at the commit the full verify ran on; moved → step 2.
8. **Merge** as `git-workflow` → **land** says, and see it through to the end. Of the steps the owner accepted at
   step 5, carry out only those **land** leaves to this session; the rest belong to whoever it names. The ones
   that come before the merge are carried out here, not earlier, because nothing takes them back if a
   check fails; then look once more. Mark each accepted and each done where **land** records them, so a
   resumed run neither skips nor repeats one. While the merge command waits, and after it, look on each poll
   with `--pr <path>=<owner/repo>#<n>` for every PR step 7 read, since one merged already is no longer reached
   from the checkout: anything before the main PR has landed → end the command, read what did land and stop.
   A check that turns red or a
   main line that moves meanwhile is step 2 of this list again, and every step after it, not a failed merge.
   A merge that fails for any other reason stops the run: read what did land, since something published
   separately may have, and say that. After the merge, carry out this session's steps due then, look once
   more, and name in the account what came too late.

A stop here is one of those in `${CLAUDE_PLUGIN_ROOT}/skills/pipeline/references/escalation-protocol.md`,
and the owner's answer continues the run from the step it stopped at.

## The account

The one message about the run the owner reads, **instead of the code**. The tracker comment carries it in
the repository language; in chat it ends the run in the owner's language, after the merge when there is
one. One short message with no headings, for someone who asked for the work and has not seen the code:

- **What changed** for the people who will notice it, and why. For a bug: what went wrong and that it
  no longer does.
- **The decisions that mean something without the code**, a sentence each, a deviation from the
  approved spec first. An internal choice is not one: leave it out, unless it gives up maintenance for
  something else; then say what that will cost. When a mechanism stayed although review proposed a
  simpler version, name it if he would care that it exists.
- **What to try or do**, when there is something.

How the run went — rounds, checks, removals, files, risks nobody will meet — stays out: the pull
request holds it. For example:

> A discount code now works once per customer. Until now somebody could use the same code on every order,
> and 40 orders last month did. Customers without an account are recognised by email, so a second email
> still gets a second discount: closing that would mean making everybody sign up.

In chat the message closes with where the change is: merged, or a PR waiting for him, with the link, and
why it waits when this kind of run may merge. On a chain, list the PRs from the bottom up, one line each:
what it holds and whether it needs reading.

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
