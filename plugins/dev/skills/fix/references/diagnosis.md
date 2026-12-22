# Diagnosis and fix

How the `/dev:fix` session finds the root cause of one bug and fixes it. There is no stop between the
two, so the diagnosis has to be proved, not guessed: a fix aimed at the wrong cause is worse than no
fix.

## Stage 1: Diagnose — four ordered phases

Prove the cause; do not guess. Run these phases **strictly in order** — you cannot understand a bug
you haven't isolated, and you can't isolate one you can't reproduce. Do not skip ahead to a fix.

### Phase 1 — Reproduce

- Confirm the bug exists with a concrete, repeatable case (exact input/state → observed wrong output).
- If you cannot reproduce it, you cannot fix it. Ask the user, with the reproduction attempts you
  made and what you need from him.

### Phase 2 — Isolate

Narrow to the smallest failing unit: which file, which function, which line.

- **Read the actual error message and stack trace. Then read it again.** Debug what it *literally
  says*, not your paraphrase of it — the paraphrase is where the wrong-direction session starts.
- **Binary-search the logic:** disable/short-circuit half the suspect path; does it still fail? Repeat
  on the failing half.
- **Pattern analysis** (it narrows scope): find a working example of similar functionality and diff
  it against the broken path — the difference is often the bug. Check `git blame` on the failing
  line: was it changed recently, or did a dependency bump land near it?
- **Multi-component debugging** (when the bug crosses packages/services): add diagnostic logging at
  each component boundary and trace the data flow — find the exact boundary where a correct value
  turns incorrect. That boundary's owning component is your isolate target.

### Phase 3 — Understand

- WHY does that line produce the wrong result? State the mechanism, not the symptom.
- What did the author intend (check `git blame` / the surrounding code if unclear)?
- What is the exact gap between expected and actual state at that point?

You do not leave Phase 3 until you can name the root cause in one sentence. That sentence is what
the account carries, and what the test evidence supports.

### Classify the defect

Before Phase 4, classify the defect using
`${CLAUDE_PLUGIN_ROOT}/skills/pipeline/references/defect-classification.md`. Review discovery does not
change the category.

### Phase 4 — Reproduce a production regression before fixing it (no fix yet)

The failing test is your *proof* that Phase 3 is right.

- **Production regression** → write the reproduction before the fix, run it, and confirm it FAILS for
  the diagnosed reason. A test born green proves nothing about the bug. **How** to write it is the
  project's testing skill (or its `CLAUDE.md`).
- **Any other category** → no red-first. Name what the fix must protect
  (`${CLAUDE_PLUGIN_ROOT}/skills/pipeline/references/test-requirements.md`; the mandatory categories
  bind wherever the fix touches them) and what will discharge it, then write that with the fix.
- **Stop after the test decision and any required test.** No production code until the fix's
  decisions are judged (below).

### Decisions in the fix

A **well-defined bug** — what breaks and what correct looks like are both clear — needs no approval of its
diagnosis; the account tells him what broke, why, and how it was fixed. Where correct is not clear, the "bug" is
new behaviour: route it to `/dev:task` or `/dev:feature`. Where the report rests on something untrue, stop and
ask him.

The fix itself, and any fork it holds — two shapes of the fix, a behaviour someone may have meant — is
judged by its door (`${CLAUDE_PLUGIN_ROOT}/skills/pipeline/references/escalation-protocol.md`): take a
two-way one and go on; what "Where a run stops" lists there stops the run.

## Stage 2: Fix

1. Fix the **root cause**, not the symptom.
2. Follow existing codebase patterns (`CLAUDE.md` is the authority on how code is written).
3. When Phase 4 required a red-first test, run it again and confirm it now PASSES; otherwise write and
   run the coverage named by the test decision.
4. Check whether the fix introduces any new issue in related code.
5. Run the `verify` skill's **scoped** check on what you touched and fix every failure. Not the full
   protocol — it runs once, after review.
6. A decision the fix turns up only here is judged the same way; a fix that turns into new behaviour
   is routed, not pushed through.

## The 3-strike rule

An **attempt** = one distinct **hypothesis** about the cause, implemented and tested. Re-editing the
*same* hypothesis (tweaking the same fix that failed) is NOT a new attempt — it's the same strike.

After **3 distinct hypotheses fail**, stop. You are treating a symptom, not the cause — a 4th
variation of the same wrong idea won't help:

1. Re-read the stack trace from scratch (the raw trace, not your interpretation of it).
2. Re-check `git blame` for recent changes in the affected area.
3. Look one layer deeper — the bug may be upstream of where it manifests.
4. Question the core assumption: "What if the bug isn't where I think it is?"
5. **Stop and ask him**, with a decision brief (`escalation-protocol.md`): what still does not work, what
   you ruled out, and your best guess at the real cause. A legal exit prevents a rationalized illegal one.

## Red flags — stop, then recover

|If you catch yourself…|Why it's a trap|Recover by|
|-|-|-|
|Editing production code before the diagnosis is done|You may be fixing the wrong cause|Revert the edit, finish the diagnosis|
|Applying a fix before you can state the root cause in one sentence|A fix without a cause is a guess; it hides the real bug|Go back to Phase 3; do not fix until the sentence exists|
|Fixing a symptom while the real bug is elsewhere|The symptom returns via another path; you've added noise|Re-run Phase 2 (Isolate) at the boundary one layer up|
|Making the same class of change a 3rd time ("maybe THIS will work")|You're out of hypotheses on this theory — variations won't converge|The 3-strike rule: stop, reset assumptions, bring the evidence|
|Thinking "this is probably fine" without running the scoped check|"Probably" is not evidence; green is|Run the scoped check|
