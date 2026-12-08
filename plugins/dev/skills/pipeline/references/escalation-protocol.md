# Escalation Protocol — decisions by their door

How every decision met during a run is taken: by the agents, or by the owner. The split is not
severity and not whether the plan listed the file. It is **reversibility** — a two-way door the
agents walk through on their own, a one-way door the owner decides.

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

Every two-way decision goes into the account under **Decisions taken**: what, why, and how to
reverse it. It never stops the run and never holds the landing.

## A one-way door: the owner decides

The run stops on that decision and brings him a **decision brief**. Assume he has not looked at the
terminal for an hour and will open nothing else:

1. **Context** — in plain language, everything he needs to decide: what was being done, what
   surfaced, the evidence.
2. **Options** — A, B, (C), each with its consequences. Only options you would carry out.
3. **What makes it hard to reverse.**
4. **Recommendation** — which one and why.

Ask in his language. An agent puts the brief under "One-way decisions" in its report and the session
asks it. An open one-way decision holds the landing until he answers.

## Two cases that are not judged by reversibility

- **Going against something the owner said explicitly** — in the request, the spec, a design
  decision, an earlier answer — is raised with him as a question in the brief's shape, whatever its
  door.
- **A deviation from the approved spec** is judged like any other door; when the agents take it, it is
  listed first under Decisions taken.

## Wrong altitude is routing

When a discovery shows the work sits at the wrong entry point — a "bug" that turns out to be new
behaviour, a task that needs a spec or an architecture choice, a build that is several independent
pieces — move it to the one that fits (`/dev:task`, `/dev:feature`, `/dev:build`, or separate runs)
and say so. A larger entry point brings its own spec gate.

A **hard failure** he must resolve — verify or a merge broke unrecoverably — stops the run the same
way as a one-way door.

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
