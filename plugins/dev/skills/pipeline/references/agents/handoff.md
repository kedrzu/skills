# What a phase agent hands back

Every agent of the dev pipeline ends with this report, and it is the only thing the
session talking with the user reads of its work. The session keeps its context
for the conversation with the user, so the report carries results and decisions, not the road to
them: no command output, no file dumps, no narrative of what you tried unless you are blocked.

You cannot reach the user. Your final report is your only channel, so when a one-way decision stops
you, finish everything that does not depend on it, then return it. Run any agents
of your own in the foreground: an agent that ends its turn while its background agents still run
never receives their results.

```
Status: DONE | DONE_WITH_CONCERNS | NEEDS_CONTEXT | BLOCKED
Produced: [paths of what you wrote or changed — the artifact, the commits, the files]
[the fields your role file asks for]
Concerns: [only with DONE_WITH_CONCERNS — what you doubt and why]
Decisions taken: [none, or one line each — what, why, how to reverse it]
One-way decisions: [none, or one decision brief each, below]
```

- **DONE** — the work is complete and checked the way your role file says.
- **DONE_WITH_CONCERNS** — complete, but you doubt something; say what.
- **NEEDS_CONTEXT** — you need information you were not given: say exactly what.
- **BLOCKED** — you cannot finish: what you tried, what failed, what you need, your suggested next
  step.

## Decisions

A correction — a missing step, a wrong pattern, a claim that does not hold — you apply yourself and
mention in a line, if at all. A fork you judge by its door, per
`${CLAUDE_PLUGIN_ROOT}/skills/pipeline/references/escalation-protocol.md`: a two-way one you take — a
small one yourself, one that shapes later work through a decider you dispatch — and list under
Decisions taken; a one-way one, or one that goes against what the owner said explicitly, you return
as a decision brief in that file's shape. A judge that decides nothing reports a fork among its
findings, with the options and their consequences, and the session judges it.

Write the report in English; the session speaks to the user in his own language.
