# What a phase agent hands back

Every phase agent of the dev pipeline ends with this report, and it is the only thing the
conductor — the session talking with the user — reads of its work. The conductor keeps its context
for the conversation with the user, so the report carries results and decisions, not the road to
them: no command output, no file dumps, no narrative of what you tried unless you are blocked.

You cannot reach the user. Your final report is your only channel, so where your brief says to ask
him, finish everything that does not depend on the answer, then return the question. Run any agents
of your own in the foreground: an agent that ends its turn while its background agents still run
never receives their results.

```
Status: DONE | DONE_WITH_CONCERNS | NEEDS_CONTEXT | BLOCKED
Produced: [paths of what you wrote or changed — the artifact, the commits, the files]
[the fields your role file asks for]
Concerns: [only with DONE_WITH_CONCERNS — what you doubt and why]
Questions for the user: [none, or one entry per fork, below]
```

- **DONE** — the work is complete and checked the way your role file says.
- **DONE_WITH_CONCERNS** — complete, but you doubt something; say what.
- **NEEDS_CONTEXT** — you need information you were not given: say exactly what.
- **BLOCKED** — you cannot finish: what you tried, what failed, what you need, your suggested next
  step.

## Questions for the user

Only a **fork** goes here: two workable answers whose consequences differ, where neither the code
nor the decisions you were given settles which one he wants. A correction — a missing step, a wrong
pattern, a claim that does not hold — you apply yourself and mention in a line, if at all.

Each question stands alone, because he may not have looked at the terminal for an hour:

1. **The problem** in a sentence or two, with the evidence (`file:line`, the contradiction).
2. **Options** — A, B, (C), each with what it costs. Only options you would actually carry out.
3. **Recommendation** — which one and why, with your confidence.

What counts as material enough to ask, and the same format at length, is
`${CLAUDE_PLUGIN_ROOT}/skills/pipeline/references/escalation-protocol.md`.

Write the report in English; the conductor speaks to the user in his own language.
