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

Quick bug-fix pipeline: you prove the root cause and fix it yourself, in this session, then fresh
judges review and challenge the change, and you verify, explain and land it. No spec, no plan, and no
approval gate: the run comes back to the user only when the diagnosis holds a decision that is his.
Shared rules: `${CLAUDE_PLUGIN_ROOT}/skills/pipeline/SKILL.md`.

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

1. **Start** — load `git-workflow` and run **start**: the bug is the scope, and diagnosis already
   edits (logging, the red-first test). Say which task it opened.
2. **Diagnose** per `${CLAUDE_PLUGIN_ROOT}/skills/fix/references/diagnosis.md` — reproduce, isolate,
   understand, classify, the red-first decision.
3. **Decide whether he is needed.** The diagnosis holds a decision for him when the behaviour is
   intentional, the fix changes what a user sees, or an escalation trigger from the table above fires
   — then ask it, with the upgrade to `/dev:task` among the options where a trigger fired. Otherwise
   go on without asking.
4. **Fix** the root cause, then **prune** inline (`prune`, an implementation run) and run the
   scoped check.
5. **Judge** — the reviewer
   (`${CLAUDE_PLUGIN_ROOT}/skills/pipeline/references/agents/reviewer.md`), then the challenger on
   the diff (`${CLAUDE_PLUGIN_ROOT}/skills/pipeline/references/agents/challenger.md`); you weigh it. Give both the diagnosis as their spec.
6. **Verify** — the project's full `verify` protocol, the last check; fix every failure.
7. **Account, finalize** — write the account and finalize yourself, as the pipeline says. The WHY
   for the changeset and the account is the diagnosis: the bug and its root cause. A fix is always
   one PR.

An escalation that surfaces during the fix is a fork; ask it per
`${CLAUDE_PLUGIN_ROOT}/skills/pipeline/references/escalation-protocol.md`. Three failed hypotheses:
bring the evidence and your best guess at the real cause to the user.

## References

- `${CLAUDE_PLUGIN_ROOT}/skills/pipeline/SKILL.md` — the shared rules: judges, the challenge, the account, landing.
- `${CLAUDE_PLUGIN_ROOT}/skills/fix/references/diagnosis.md` — the four diagnosis phases, the red-first decision, the fix, the 3-strike rule.
- `${CLAUDE_PLUGIN_ROOT}/skills/pipeline/references/socratic-protocol.md` — asking the user a question.
- `${CLAUDE_PLUGIN_ROOT}/skills/pipeline/references/escalation-protocol.md` — a fork that arrives during the fix.
