---
name: fix
description: >-
    Use when fixing a specific bug, small tweak, lint error, or compilation error.
    Also use when the user says "fix this", "fix that bug", "make it work",
    or any variation of wanting a specific issue resolved quickly.
    Do NOT use for: a full green-the-repo verification sweep (the project's verify skill);
    a well-scoped implementation task that needs a plan (task skill);
    a multi-file feature that needs a spec (feature skill);
    or a large/architectural change (build skill).
---

# Fix

Quick bug-fix pipeline: a diagnoser proves the root cause and fixes it, then the change is pruned,
verified, reviewed, challenged, explained and landed. No spec, no plan, and no approval gate: the
run comes back to the user only when the diagnosis holds a decision that is his. You conduct it per
`${CLAUDE_PLUGIN_ROOT}/skills/pipeline/SKILL.md` — dispatch, read reports, ask what they return; the
work itself happens in the phase agents.

**Announce:** "Using /dev:fix to resolve this issue. I'll find the root cause, fix it and verify it — and come back to you only if the fix needs your decision."

Verifying and landing the fix go through the project's `verify` and `git-workflow` skills
(`${CLAUDE_PLUGIN_ROOT}/skills/pipeline/references/contracts.md`). If either is missing, say so
before you start — `/dev:setup` writes `verify`, `/git:setup` writes `git-workflow` — rather than
diagnosing a bug you cannot then land.

## When NOT to use — route by structure, first match wins

Check these in order against the work in front of you:

|The change…|Use instead|
|-|-|
|touches **3+ packages** (excluding test files), OR changes a **public contract** (an exported signature, endpoint shape, or DB schema), OR diagnosis reveals a **design flaw** (the bug is the design, not a slip)|`/dev:task` — or `/dev:feature` if it also needs a spec (unclear requirements / multiple valid approaches)|
|is a clearly-scoped **implementation** unit (add an endpoint, create a component, refactor a module) with no bug to diagnose|`/dev:task`|
|is a new **subsystem / architectural** change spanning 8+ files with design trade-offs|`/dev:build`|
|is "make the whole repo green" / run all checks, with no single bug identified|the project's `verify` skill|

Everything else — one identified defect, small tweak, lint or compile error — stays here.

WHY this boundary is structural, not size-in-hours: a model cannot estimate "how long" reliably, but it CAN count packages, spot a changed export, and recognize when the fix is really a redesign. Escalating there keeps a fix from silently becoming an unplanned architecture change — the same test applies when the blast radius only shows during diagnosis or the fix.

## The run

1. **Diagnose** — dispatch the diagnoser
   (`${CLAUDE_PLUGIN_ROOT}/skills/pipeline/references/agents/diagnoser.md`) with the user's report of
   the bug, and tell it to run `git-workflow` → **start** first: the bug is the scope, and diagnosis
   already edits (logging, the red-first test). Say which task it opened.
2. **Decide whether he is needed.** Read the root cause sentence, the classification and the proposed
   fix. The diagnosis holds a decision for him when the behaviour is intentional, the fix changes what
   a user sees, or an escalation trigger from the table above fires — then ask it, with the upgrade to
   `/dev:task` among the options where a trigger fired. Otherwise go on without asking.
3. **Fix** — continue the same diagnoser to the fix (with his answer, if there was one): it already
   holds the context. It runs the scoped check itself.
4. **Prune** — the pruner over the files the fix changed, as an implementation run.
5. **Review and challenge** — the reviewer's two unattended passes, then the challenger on the diff
   (you weigh it).
6. **Verify, account, finalize** — the verifier (the project's full protocol, the last check), the
   account writer, the finalizer, as the pipeline says. The WHY for the
   changeset and the account is the diagnosis: the bug and its root cause. A fix is always one PR.

An escalation that surfaces during the fix comes back as a fork from the diagnoser; ask it per
`${CLAUDE_PLUGIN_ROOT}/skills/pipeline/references/escalation-protocol.md`. Three failed hypotheses come
back as BLOCKED with the evidence — bring them to the user with its best guess at the real cause.

## References

- `${CLAUDE_PLUGIN_ROOT}/skills/pipeline/SKILL.md` — the conductor's rules: dispatch, reports, the challenge, the account, landing.
- `${CLAUDE_PLUGIN_ROOT}/skills/pipeline/references/agents/diagnoser.md` — the diagnoser's brief: the four diagnosis phases, the red-first decision, the fix, the 3-strike rule.
- `${CLAUDE_PLUGIN_ROOT}/skills/pipeline/references/socratic-protocol.md` — asking the user a question the diagnoser returned.
- `${CLAUDE_PLUGIN_ROOT}/skills/pipeline/references/escalation-protocol.md` — a fork that arrives during the fix.
