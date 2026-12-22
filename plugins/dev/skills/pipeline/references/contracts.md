# Project contracts — what the pipeline expects the project to provide

The pipeline decides *what* to do: which phase runs, what a test must protect, what goes into a PR
description, where a chain of PRs is cut. Two things it cannot know, because they differ in every
repository: how this project proves a change works, and how a change travels from a branch to the
main line. Each project answers those in two skills with fixed names, in its own `.claude/skills/`.
Besides the pipeline's entry points, `/dev:review-and-fix` consumes them too.

|Skill|Answers|
|-|-|
|`verify`|How a change is proven to work here — the scoped check and the full protocol|
|`git-workflow`|How a change moves here — branch, commit, push, review, stack, land, tracker|

**A missing contract stops the run.** At the first moment a run needs one, check that the
skill exists in the skill list. If it does not, or it lacks the operation you need and does not
say the operation is unsupported, stop and tell the user which skill or operation is missing and
which command writes it: `/dev:setup` for `verify`, `/git:setup` for `git-workflow`. Do not
improvise a substitute: a guessed test command or a guessed push is exactly the project knowledge
the contract exists to hold, and a wrong guess fails silently.

## `verify`

Two modes. A project whose whole check is cheap may say both are the same thing.

- **Scoped** — fast, covers what the current change touched. Run after each implementation step,
  and again after `prune`. Green here is not a green codebase; it exists so errors are fixed where they
  were introduced instead of being misattributed later.
- **Full** — the protocol a run must pass before it may finish. What it holds is the project's
  answer: only the tests a change affects, where the project can tell, and less for a kind of change that
  cannot break what the full protocol checks. It runs once, after the review loop, on the code that will land, and
  again only if code changes after it. The skill owns the step list; the pipeline never
  second-guesses or shortens it.

## `git-workflow`

One skill, one section per operation. A section may say the project does not support the operation —
then the pipeline skips what depends on it (no stack is cut where `stack` is unsupported).

- **start** — put the work on a branch for its task and, if the project does so, open a draft PR
  and link the tracker issue. It also says whether every change must sit on a task, how to tell
  that the work is not on one yet, and how a task is opened — the pipeline knows nothing of the
  tracker. When it runs is the pipeline's: `SKILL.md` → "The task the work sits on".
- **checkpoint** — commit with a real message in the project's convention (prefix, language,
  format) and push; includes anything that must be published separately first (submodules, other
  repositories) and how to confirm the push landed. Besides committing everything, it says how to:
  - **commit only a given set of files** — selective staging, nothing else staged, so several
    groups land as one commit each (`/dev:review-and-fix`, answering);
  - **push what is already committed** without making a new commit (`/dev:review-and-fix`, before a review).
- **publish** — open the PR if the branch has none, take it out of draft (the work is reviewed and verified), write the PR
  description, post the comment on the tracker issue and correct it later, and how the tracker issue is identified. The
  pipeline supplies the text (`agents/finalizer.md`); this section says where it goes and how.
  It also says where a change records the steps it takes beyond the merge (a deploy nothing runs by
  itself, a script, a secret to write), for before and for after the merge — the PR description, a tracker
  issue — each with its exact command and how to check it.
- **stack** — turning one change into an ordered chain of dependent PRs: how to add a node on top
  of the current one, how to propagate an edit to a lower node upward without force-pushing (review
  comments on the upper nodes keep their anchors), how to check out the chain's tip and how to check
  out a given node `k`, which paths must stay in the bottom node, and how the chain is landed. The
  pipeline decides *whether* and *where* to cut (`stacked-prs.md`); this section is the commands.
- **land** — how a finished change is merged (a chain: `stacked-prs.md` → "Land the chain"). A run ends at
  a ready PR with green checks unless this section says it may merge by itself, for which entry points and
  into which base. The agent never infers that permission: silence means no. It reads the section from the
  remote branch the change lands on, freshly fetched, and a change to what it allows is the owner's to
  land. The section also says **which checks to wait for**, whether or not a run may merge: any that stay
  red by design, and why one may never appear. It says who carries out the steps **publish** recorded, and
  which of them somebody has to accept before the merge. Where a run may merge, it also says where that
  acceptance is recorded, which changes are kept for a person, and which commits the project's own tooling
  makes on a branch.
- **defer** — how a review finding put off for later is filed. Absent, a finding is fixed or
  declined.
