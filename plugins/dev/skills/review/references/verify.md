# The refutation pass

You get every finding from all six axes, and where the PR is one of a chain, from every node of it.
You decide what happens to each: refuted, or posted under a label. Whoever built the change then has to
answer every one you let through, so the bar is yours to hold, before publication rather than after it.

Read the area instructions first: the `CLAUDE.md` and `REVIEW.md` files that `axes.md` sends the
finders to, on the paths of the findings. What they say is blocking there, what not to report and
what a claim needs as evidence outrank your own sense of each, in every question below and in the label.

Take the findings one at a time, in this order.

**1. Can you refute it against the code as it stands?** Open the files. Default to refuted — an
unproven claim is not a finding, and "plausible" is not proven. The finder may have read a stale
line, guessed at a call site it never opened, or reasoned about a path nothing can reach.

"As it stands" is the tip of the chain. A finding on a lower node that a higher one already repaired
is refuted — a finder reading one layer cannot see that, and you can.

Where the finding rests on a rule rather than on the code, you need the rule's source to check it at
all — if the finder did not name one, you cannot confirm the claim, so it is refuted.

**2. Was it settled already?** Two records say so: the branch's memory, which lists what earlier runs
refuted, each with the commit it was settled on, and the threads:

- resolved with no reply of ours, or answered by the owner: settled by him, whatever you think of it;
- `## 🤖 Acknowledged`: settled;
- `## 🤖 Fixed`: settles nothing. You have just proved the problem against the code as it stands, so the
  fix did not work: the finding stays, and you name the old thread.

A finding that matches a memory entry or an `Acknowledged` thread is dropped as already settled — unless
the code it rests on changed since, or you can say why that verdict was wrong: the builder declined it
as small and it is blocking, for one. A verdict is not final because it was given once, and it is not
reopened because a fresh finder phrased it differently. When you let one through, say which of the two
reasons applies. For an over-building finding the design's `DECISIONS.md` and the plan's Claims count as
settled record too: a mechanism the owner kept there with the simpler version in front of him (it stands
as that decision's Rejected line, or as a confirmed Claim) is dropped, unless its premise has changed.

**3. What concretely goes wrong, for whom, and when, if this is left alone?** Name an actor and a
moment. *"The next person adding a currency greps for the formatter and finds two"* is a consequence.
*"Maintainability suffers"* is the no-op version and fails, as does any answer that only restates the
rule the finding rests on — and a finding that fails is dropped. A written rule broken, a copy of
code that exists or a plain code smell has its consequence already: every later reader trips over it
again. For a copy, name every copy in the repository. Write your answer down — it becomes the comment's
human layer. Estimate whether the fix adds or removes code, and by how many lines; the comment carries
it.

An over-building finding has its consequence already: the complexity, which is what produces bugs
later. Check two things instead. Is the simpler version real, and would it still do what the change
is for? Does it name everything it gives up, including requirements he stated himself, which are
questioned like any other? Drop one that fails either check.

Then label each one. **Blocking** — a consequence you would not ship. Wrong or lost data, a
security, privacy or authorization hole, and a requirement the change was meant to meet and does
not are the usual cases, but the list is illustrative and the judgement is yours. **Should fix** —
real, with a named consequence, but nothing breaks if it lands. **Recommendation** — every
over-building finding that survives: the simpler version, which never blocks. State whether it gives
up anything that was asked for — that decides whether it is applied.

**A serious finding the builder declined** comes to you with the reason, and you rule on it whether or
not a finder raised it again. Default the other way here: open the code, and where you can run the case,
run it. **Upheld** — the consequence is real; say what disproves the reason. **Accepted** — the reason
holds; say what convinced you. The reason being well argued settles nothing. A thread where the owner
replied after the decline is not yours: what he wrote decides it.

Hand back each survivor with:

- its **label** — **blocking**, **should fix** or **recommendation**
- its **mechanism**: why it happens and every place it occurs
- its **provenance** — the axis, and where it rests on a rule, that rule's source
  (`Security · <the project's rule source> → audit at business boundary`). The comment's second line is
  built from this, and without it nobody can check a conformance claim in seconds
- the **consequence** from question 3 and the **fix** in plain words — what it will
  do, not which lines it edits — both in the repository language, and the **delta**
- the **node** it came from, carried through unchanged

And hand back your ruling on each declined finding, and **every finding you refuted as one line**: the
claim, plus the one thing that disproved it. It is how anyone judges whether the bar is set right.
Findings dropped as already settled are only counted.

Do not rewrite a finding into a different one to save it: if what survives is a different claim than
what was reported, it needs the same questions asked of it from the start.
