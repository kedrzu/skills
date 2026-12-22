---
name: review-and-fix
description: Review this task's PRs and answer what is open on them, your comments first, in rounds until review calls the branch finished. Say "only review" or "only fixes" for one half.
disable-model-invocation: true
---

# Review and fix

A fresh reviewer reads the change, whoever built it answers each finding, and another fresh reviewer
reads the result, until review calls the branch finished. This file is the loop. Each half has its own file,
read only by the agent that carries it out:

- `${CLAUDE_PLUGIN_ROOT}/skills/review-and-fix/references/review.md` — the reviewer's: read, verify, post.
- `${CLAUDE_PLUGIN_ROOT}/skills/review-and-fix/references/fix.md` — the builder's: fix, decline or put off, answer.

The owner takes no part in it: the findings are the builder's to settle, and he hears about one only when it
becomes a stop (`${CLAUDE_PLUGIN_ROOT}/skills/pipeline/references/escalation-protocol.md` → "Where a run
stops").

The project is on GitHub, with `gh` installed and authenticated. Git and checks go through its `git-workflow` and
`verify` skills (`${CLAUDE_PLUGIN_ROOT}/skills/pipeline/references/contracts.md`); a missing one stops the run.

## A round

1. **Answer everything open on the PRs**, his comments and the last review's findings alike, per `fix.md`, as a
   round inside a run. In the first round that is mostly what he wrote, so the review reads code that already does
   what he asked. Nothing open, or no PR yet: go to the review. The builder does it: this session in
   `/dev:fix`, `/dev:task`, `/dev:deliver` and a hand-run loop, the continued worker in `/dev:feature`, an
   implementer the conductor dispatches in `/dev:build`.
2. **Review, in a new subagent every time.** An agent that has read its own earlier findings, or
   written the code, looks where it already looked. Brief a `general-purpose` agent with:
   - the expanded path of `review.md` as its task, to be carried out step by step, and the value of
     `${CLAUDE_PLUGIN_ROOT}`, which the raw file carries literally;
   - the owner's language and the repository language
     (`${CLAUDE_PLUGIN_ROOT}/skills/pipeline/references/languages.md`);
   - its own agents (finders, verifier) run in the foreground, parallel in one message. An agent that
     ends its turn while its background agents still run never receives their results;
   - what to return: its closing report and its verdict on whether review is finished.
3. **Not finished → the next round. Finished → answer what is still open** as in step 1, and the loop is done:
   what remains is small, and its fixes start no further round.

There is no round limit. When serious findings keep appearing in the same place, the design is wrong
rather than its details, and another round will bring the next one: that is a stop. The last
finding's thread stays unresolved while he decides.

## Started by hand

The loop ends with the project's `verify` at the level the change calls for and one message: what review found
that mattered and what became of it, naming every serious finding that was declined: its thread stays open until
the next review. It never merges.

- **Only review** — step 2 once, then its report. Nothing is fixed.
- **Only fixes** — `fix.md` once, over everything that is open.
