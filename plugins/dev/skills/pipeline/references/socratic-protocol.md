# Socratic Protocol

Canonical procedure for resolving ambiguities that surface during any pipeline phase — explore first, resolve everything the codebase answers, take the two-way decisions, then batch the one-way remainder into ONE upfront round.

Consumed by: pipeline, task, feature, build, and any skill that reuses the protocol.

## Gate 1: Codebase-first (explore before asking)

Most "ambiguities" are answered by the code. If the question is about current system behavior, existing conventions, or how similar things are already done — explore and resolve it autonomously. Asking the user something the codebase answers wastes their attention and trains them to ignore your questions.

- Search for existing patterns, conventions, similar implementations in the same domain
- If found: resolve autonomously and note the code reference in the artifact (spec/plan: under "What We Already Know" or equivalent)
- Example: "How should auth work for this endpoint?" → read existing endpoints in the same domain first (e.g. `src/chat/UnreadChatsEndpoint.ts` calls `requireStaff()`)

Only questions the codebase genuinely cannot answer — user intent, product decisions, trade-offs between valid options — pass this gate. Each is a decision.

## Gate 2: Judge the door

Judge each decision's door per `escalation-protocol.md`. A two-way one the agents take — the doer when it is small, a decider when it shapes the work — and record with how to reverse it. Asking the user something the agents could decide and he could later undo is babysitting.

## Gate 3: Batch the one-way remainder into ONE upfront round

What reaches the user — a one-way door, or going against something he said — is asked **together, once**, before work starts, rather than dripped out across the session. Each round-trip re-injects the whole accumulated context, and one round lets him answer in a single sitting and step away.

- Every question is a full decision brief (`escalation-protocol.md`) — context, options with consequences, what makes it hard to reverse, recommendation — so it stands alone and the batch does not anchor him on whatever came first.
- Number them so he can reply per item ("1: B, 2: A").

Once answered, move on — don't re-ask. A short follow-up round is fine only for a genuinely new gap the answers opened.

Ask in the user's language (the language they are writing in) — a question in a foreign language adds friction exactly when you need a considered answer.

## While waiting: background exploration

While the user considers the question, dispatch an exploration subagent in the background to map related code areas, find similar patterns, and identify downstream impacts. When the answer arrives, you already have the context to incorporate it instead of starting cold.

## Answered questions are NOT approval

Ambiguity resolution resolves specific gaps in the spec or plan. The spec gate is where the user reviews the *complete spec* and confirms it is ready. These are separate steps — never skip the gate because ambiguities were resolved, and never treat an ambiguity answer ("A", "yes, use the same pattern") as approval of the artifact.

This file is deliberately separate from the approval gate: conflating "questions answered" with "artifact approved" is the exact failure mode being prevented. Feedback is never approval — run the gate exactly as written in `approval-gate.md`.
