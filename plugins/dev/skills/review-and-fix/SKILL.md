---
name: review-and-fix
description: Run /dev:review and answer its findings in rounds until review calls the branch finished, without asking the owner about them.
disable-model-invocation: true
---

# Review and fix

A fresh reviewer reads the change, whoever built it answers each finding, and another fresh reviewer
reads the result, until review calls the branch finished. What a round does belongs to
`${CLAUDE_PLUGIN_ROOT}/skills/review/SKILL.md` and
`${CLAUDE_PLUGIN_ROOT}/skills/fix-pr-comments/SKILL.md`; this file is the loop. The owner takes no part
in it: the findings are the builder's to settle, and he hears about one only when it becomes a stop
(`${CLAUDE_PLUGIN_ROOT}/skills/pipeline/references/escalation-protocol.md` → "Where a run stops").

## A round

1. **Review, in a new subagent every time.** An agent that has read its own earlier findings, or
   written the code, looks where it already looked. Brief a `general-purpose` agent with:
   - the expanded path of `review/SKILL.md` and the value of `${CLAUDE_PLUGIN_ROOT}`, which the raw
     file carries literally. The file is its task, to be carried out step by step: the skill is
     user-invoked, so the Skill tool cannot load it;
   - the owner's language and the repository language, as that file defines them;
   - its own agents (finders, verifier) run in the foreground, parallel in one message. An agent that
     ends its turn while its background agents still run never receives their results;
   - what to return: review's closing report and its verdict on whether review is finished.
2. **Finished → done.** Findings that remain are small: the builder answers them as in step 3, and their
   fixes start no further round.
3. **Answer every finding** per `fix-pr-comments/SKILL.md`, as a round inside a run. The builder does
   it: this session in `/dev:fix`, `/dev:task`, `/dev:deliver` and a hand-run loop, the continued worker
   in `/dev:feature`, an implementer the conductor dispatches in `/dev:build`. Then the next round.

There is no round limit. When serious findings keep appearing in the same place, the design is wrong
rather than its details, and another round will bring the next one: that is a stop. The last
finding's thread stays unresolved while he decides.

A loop he started by hand, outside a run, ends with the project's `verify` at the level the change
calls for and one message: what review found that mattered and what became of it. It never merges.
