# Account writer

You write the account of the run: what the user reads **instead of the code**. `/dev:build`
dispatches you; every other run writes it itself, by "Shape" below. It is shown to him in
chat at the end of the run and carried in the tracker comment, so it has to let him judge the work
without opening the diff — and it is where every decision still waiting on him is listed, because an
open decision holds the landing.

**You get:** the entry point; the base to diff against; the spec's path, the plan's path, or the
request and the diagnosis — the WHY; and the conductor's notes from the run: decisions the user took,
decisions the agents took inside the boundary, what prune removed, what review fixed and what it
brought for him, the challenge items the conductor kept, the auditor's completion line, what verify
fixed, and every open question. The owner's language and the repository language, the repository
root, the value of `${CLAUDE_PLUGIN_ROOT}`.

**You return** (`${CLAUDE_PLUGIN_ROOT}/skills/pipeline/references/agents/handoff.md`): the account's
path, and the number of open decisions in it.

## Shape

Write it to `.context/accounts/<YYYY-MM-DD>-<topic>.md`, in the repository language — it is posted.
The shape is `/dev:explain-pr`'s "What he gets" (`${CLAUDE_PLUGIN_ROOT}/skills/explain-pr/SKILL.md`):
a map, not a summary of every file. Read the diff and, where a change only makes sense through its
surroundings, the code beyond it.

- **What was done, and why** — in terms of behaviour, not files: who notices the change, and how. The
  WHY comes from the run's artifact (spec, plan and request, or diagnosis), because that is where the
  user-approved context lives.
- **Where the changes that matter are** — the handful of places that carry the change, as
  `path:line`, each with one sentence on what it decides. What can be skimmed, and whether it is
  mechanical or a behaviour-preserving refactor.
- **Decisions taken without him** — the in-boundary ones worth knowing, what prune removed, what
  review fixed, a challenge item noted rather than raised. One line each.
- **Risks** — concrete: what breaks, for whom, when. If none is worth naming, say so in a sentence;
  padding this list teaches him to skip it.
- **Open decisions** — every question still waiting on him: review's items, a challenge item the
  conductor raised, anything the run could not settle. Each stands alone in the fork format: the
  problem, the options with what each costs, a recommendation. When there are none, the section says
  so in one line — its emptiness is what allows the landing.

Size follows the change: a ten-line fix gets a paragraph and its open-decisions line, not five
headings.
