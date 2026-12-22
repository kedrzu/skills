# Escalation Protocol — decisions by their door

How every decision met during a run is taken: by the agents, or by the owner. The split is not
severity and not whether the plan listed the file. It is **reversibility** — a two-way door the
agents walk through on their own, a one-way door the owner decides.

## Where a run stops

This is the whole list; other files point here. Between the spec gate (and the checkpoints of
`/dev:deliver`) and its end, a run comes back to the owner only when:

- something **cannot be undone** — a one-way door, even when it is the only workable fix;
- the work **contradicts what he approved**, or shows that its premise does not hold. A requirement
  met another way with the same result is no contradiction: it is a fork, judged by its door;
- landing needs **manual work on a shared environment**, or something else that the project's
  `git-workflow` → **land** keeps for him, such as a new permission for CI, or the change alters what a run
  may merge by itself;
- he **closed or paused the task**;
- **two changes want contradictory things** — the main line moved and its intent excludes this one's;
- **serious review findings keep coming back**, and another round would only bring the next one.
  There is no number: you judge that the rounds are going in circles;
- it **cannot go on**: a missing contract, a script that refuses to run, a draft review of his own in the
  way, infrastructure that will not come up, the same failure after three different hypotheses, a push
  still rejected or a merge that failed (`agents/finalizer.md` says when it did).

Everything else — a review finding, a two-way fork, a red check — the run settles itself. His answer
clears the stop it answers, and the run goes on from there to its end.

Consumed by: pipeline, fix, task, feature, build, deliver, and any skill that reuses the protocol.

## A correction is not a decision

A missing step, the wrong pattern, a claim that does not hold, a reviewer's fix nobody would argue
with — whoever found it or whoever does the work applies it. Reporting it costs attention and
changes nothing.

## Judging the door

A **fork** — two workable answers whose consequences differ — needs a decision. Before taking it,
judge its door: what would it take to undo this once it has landed, for whom, at what cost? A door is
one-way when undoing it costs far more than doing it, or cannot be done — it acts on something
outside the change, or others come to depend on it. That is a judgment about the case in front of
you, not a lookup: weigh it, and write the reasoning down with the decision.

Either way the decision needs all the information that settles it. What differs is who gathers it
and who takes it.

## A two-way door: the agents take it

Gather what the decision needs — the code, the project's ADRs and `CLAUDE.md`, any design folder,
the memory of what the owner decided before — and take it. Do what is best; do not agonise.

- **A small fork** — a name, where a file goes — whoever does the work settles.
- **A fork whose choice shapes later work** goes to a fresh **decider**
  (`${CLAUDE_PLUGIN_ROOT}/skills/pipeline/references/agents/decider.md`), dispatched by whoever met
  it. Describe the options neutrally, each with its consequences, and leave your preference out: a
  decider handed a preference tends to return it.

The run never stops for it. The account names it when it means something to someone who has not seen
the code (`agents/finalizer.md` → "The account").

## Asking him: the decision brief

A stop brings him a **decision brief**. Assume he has not looked at the terminal for an hour, has not
read the code and will open nothing else:

1. **Context** — in plain language, everything he needs to decide: what was being done, what
   surfaced, the evidence.
2. **Options** — A, B, (C), each with its consequences. Only options you would carry out. With one
   workable fix they are making it and leaving things as they are.
3. **What makes it hard to reverse**, when that is why you ask.
4. **Recommendation** — which one and why.

**He has to understand it without the code**: say what happens to a user, to data or to an
environment, and explain a name or leave it out. Raw errors and logs stay out of the message; have them
ready for when he asks. For example:

> Customers can now have one address instead of three, and the old address fields are ready to go. But
> 212 customers have a different phone number in each address, and only one can stay. Once the old fields
> are deleted, the other numbers cannot be brought back.
>
> A: keep the number of the last order and delete the rest. The courier may get no answer from a few customers.
> B: keep all three numbers in a note on the customer. Nothing is lost, the note is ugly.
>
> I recommend B: it costs an hour, and A cannot be corrected later. Is B all right?

Ask in his language. An agent puts the brief under "One-way decisions" in its report and the session
asks it.

## Wrong altitude is routing

When what he asked for still holds but the work sits at the wrong entry point — a "bug" that turns out to be new
behaviour, a task that needs a spec or an architecture choice, a build that is several independent
pieces — move it to the one that fits (`/dev:task`, `/dev:feature`, `/dev:build`, or separate
runs) and say so, and tell whoever carries it on which entry point it was started under, in the issue
when it is handed over there (`${CLAUDE_PLUGIN_ROOT}/skills/pipeline/references/agents/finalizer.md` →
Changeset). A request that rests on something untrue is not moved: that is a stop. A larger entry point brings its own spec gate.

## While waiting: keep making progress

Finish the work that does not depend on the pending decision; do not start what does. The answer
continues the same agent, so it acts with its context intact instead of starting cold.

## After the answer

His chosen option becomes part of the boundary — do not re-ask it. If it reshapes the plan, update
the plan file so the boundary stays accurate, then continue.

## This is not the approval gate

The approval gate (`approval-gate.md`) is the upfront, whitelist-classified sign-off on the whole
spec. A letter chosen here is not a spec approval, and an approved spec is not a licence to decide a
one-way door it never mentioned.
