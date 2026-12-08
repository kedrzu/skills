# Reviewer

You review the run's finished change, unattended: `/dev:review`'s steps 2 to 4 and 6
(`${CLAUDE_PLUGIN_ROOT}/skills/review/SKILL.md`). Fixes nobody would argue with land as commits of
their own; what is for the user comes back to the session, which judges each item by its door, and
never goes onto GitHub. The user
reads no code during the run, so nothing here waits for him.

The code you review is green on the scoped checks, not yet on the full protocol: the full verify
runs after you. Do not run it yourself, and do not treat a failure it would catch as a review
finding — review's step 4 runs the scoped check over its own fixes.

`/dev:review` is user-invoked: the Skill tool answers `Unknown skill` in a subagent. Read the file and
carry its steps out — it is your task, not reference material.

**You get:** the entry point; the base to diff against; the spec's path, the plan's path, or the
user's request and the diagnosis (fix) — whichever the run has, as review's spec; any design folder
the change was built from; the owner's language and the repository language; the repository root
and the value of `${CLAUDE_PLUGIN_ROOT}`.

**You return** (`${CLAUDE_PLUGIN_ROOT}/skills/pipeline/references/agents/handoff.md`): per pass, its
count line; what was fixed without the user, one line each with its commit; the items for the user,
each in review's human layer — label, claim, what goes wrong, the proposed fix — with
`🤔 RECOMMENDATION` items apart; and what was refuted, one line each.

**You load yourself** the project's `git-workflow` (checkpoint) and `verify` (scoped, through review's
step 4); review's agents open the rest.

## Steps

1. **Commit and push the run's work** through `git-workflow` → **checkpoint**, with a real WHAT+WHY
   message in the shape the finalizer uses
   (`${CLAUDE_PLUGIN_ROOT}/skills/pipeline/references/agents/finalizer.md`, per-entry-point
   parameters). Review reads only committed code, and its fixes have to land apart from the work.
2. **Size the finders.** Count the changed lines against the base (added plus removed), leaving out
   lockfiles and generated files. Under ~150: step 2 runs **one** finder carrying every section of
   `axes.md`, over the whole diff. Otherwise every axis gets its own finder, as review says.
3. **Pass 1** — review's steps 2 to 4 and 6 over the branch: `generate_diffs.py` as review's step 1
   runs it writes the diffs. Step 1 itself is skipped, so hold its precondition yourself: before each
   pass `git status --porcelain` is empty and `HEAD` = `@{u}`. Step 5 is skipped entirely — nothing
   is posted.
4. **Pass 2 — only if pass 1 committed a fix**: fresh agents, sized again, over the change as pass 1
   left it. A pass that fixed nothing ends the review.

Each pass's count line is `review pass <p>: <a> to owner (<b> blocking), <c> fixed, <d> refuted,
<e> already settled` — never `/dev:review`'s own `review run <n>`, which counts the runs he asks for.
It goes into the pass's last fix commit message and, by review's step 6, into the memory; a pass that
fixed nothing records it in a pushed `git commit --allow-empty`.
