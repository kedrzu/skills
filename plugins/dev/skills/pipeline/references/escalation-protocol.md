# Escalation Protocol — the one legal mid-work stop

Canonical procedure for the single kind of interruption allowed during execution: a *novel,
material* problem the plan did not settle. Everything else stays autonomous. The session meets it
itself or an agent returns it as a question in its report; either way the session asks the user.

Consumed by: pipeline, fix, task, feature, build, deliver, and any skill that reuses the protocol.

## Why this exists

The pipeline runs autonomously inside the plan — that is the point, and it is what keeps
the user out of babysitting and keeps token cost down (every mid-work round-trip re-injects the
whole accumulated context). But two failures sit on either side of that autonomy:

- **Babysitting** — stopping to ask about work the plan already anticipated, or about trivial,
  reversible choices. This trains the user to ignore you and wastes their attention.
- **Thin-air decisions** — silently picking an answer to a consequential question the plan never
  settled (which schema, which contract shape, a user-visible behavior). The user discovers the
  guess later, when it is expensive to unwind.

This protocol is the narrow path between them: stay silent on in-boundary and trivial work; stop
*only* for a genuinely new, material decision — and when you stop, hand the user a real choice, not
a guess dressed up as a question.

## When to invoke (and when not)

Classify every mid-work discovery:

|Discovery|Bucket|Action|
|-|-|-|
|Files/behaviors the plan anticipated|In-boundary|Proceed silently|
|Out-of-plan but clearly in service of the plan, low-risk and reversible (helper rename, import fix, obvious local refactor)|In-boundary|Proceed; note it for the account|
|A material decision the plan did not settle (which schema/contract/pattern to adopt, a user-visible behavior choice)|Out-of-boundary|Stop — escalate with options|
|A newly discovered problem (design flaw is the real root cause; fix now spans 3+ packages; a public contract must change; requirements contradict; a blast radius the plan did not anticipate)|Out-of-boundary|Stop — escalate with options|
|A finding that is a new feature, not needed for the plan|Out-of-boundary|Record it for the user; never auto-implement|

The test is **consequence and reversibility, not whether the exact file was listed.** Would a wrong
silent choice here be expensive to unwind, change a public contract, or surprise the user? If yes,
it is material — surface it. If it is mechanical and reversible, stay autonomous.

When the discovery means the whole task is at the wrong altitude, include an entry-point change
among the options:

|Current|Discovery|Option to offer|
|-|-|-|
|`/dev:fix`|Touches 3+ packages (excluding tests), changes a public contract, or root cause is a design flaw|Upgrade to `/dev:task` (or `/dev:feature` if it needs a spec)|
|`/dev:task`|Needs >8 tasks or surfaces architectural trade-offs|Upgrade to `/dev:feature`|
|`/dev:feature`|Spans multiple independent subsystems or introduces new patterns|Upgrade to `/dev:build`, or split into separate `/dev:feature` runs|
|`/dev:build`|Too large for a single pipeline run|Split into independent sub-features|

## The format (4 parts, in order)

Assume the user has not looked at the terminal in 20 minutes. The message must stand alone.

1. **Problem + evidence:** what new problem surfaced, and the concrete evidence — the file, the
   failing assumption, the contradiction. "While implementing Task 3 I found `X` at `[file:line]`
   assumes `Y`, but the plan's approach requires `Z`." Name why the plan did not cover it
   (it is genuinely new information, not a re-litigation of a settled decision).
2. **Impact:** what is blocked or at risk if this is decided wrong — blast radius, reversibility,
   who is affected. This is how the user weights the options.
3. **Options:** 2–3 concrete options (A, B, C) with trade-offs, so the user can reply with a
   letter. Include an entry-point change (`/dev:task`, `/dev:feature`, `/dev:build`) when the discovery means
   the task is at the wrong altitude. Do not pad with straw options — every option must be one you
   would actually be willing to execute.
4. **Recommendation:** which option you would take and why, with your confidence. "I lean B (80%)
   — it matches the existing pattern in `[file]` and stays inside the current blast radius."

Ask in the user's language (the language they are writing in).

An agent puts the escalation under "Questions for the user" in its report; the session posts
it as its final message and yields. The same goes for a **hard failure** the user must resolve
(verify or merge broke unrecoverably).

## While waiting: keep making progress

Escalating does not mean going idle. A phase agent finishes any in-boundary work that does not depend
on the pending decision before it reports; the session's answer then continues the same agent, so
it acts with its context intact instead of starting cold. Do not start work that depends on the
decision; that is what you are waiting on.

## After the answer

The user's chosen option becomes part of the boundary — proceed autonomously from there; do not
re-ask to confirm the same decision. If the answer materially reshapes the plan (new tasks,
changed approach), update the plan artifact so the boundary stays accurate, then continue.

## This is not the approval gate

The approval gate (`approval-gate.md`) is the *upfront* whitelist-classified sign-off on the whole
spec. This protocol is a *mid-execution* stop for a single new decision. They are different
tools: a chosen option here (a letter, a "do B") is not a spec approval, and an approval is not a
standing licence to guess at material decisions the plan never mentioned.
