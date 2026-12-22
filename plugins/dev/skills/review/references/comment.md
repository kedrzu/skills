# The comment contract

Read by `/dev:review`, which writes these comments, and by `/dev:fix-pr-comments`, which reads them.

## Every finding is inline

Anchored on the PR to a line of code, or to a file when no single line holds it. The top-level comments are the runs' summaries —
`## 🤖 Review summary` after a review, `## 🤖 Fix summary` after a fix run: the history of what each
round found and fixed, which outlives the worktree. There is no verdict comment, no guide comment.

## Two layers

The top layer is for a person, the collapsed block for the agent that answers the finding. The owner is
not expected to read any of it, but whoever does should understand the finding without ever opening the
block.

**The human layer is in the repository language (as `review/SKILL.md` defines it); the `<details>`
block is English.** The block is read by an agent, so it stays English. Technical terms stay English in both.

```markdown
## 🚨 BLOCKING — data-integrity
_Correctness · fix adds ~6 lines_

**Two tabs submitting the consent form create two consent rows.**

The existence check and the insert are not in one transaction and nothing ties the pair together,
so a patient who clicks Save twice ends up with two consent records. A later read takes whichever
comes back first.

**Proposed fix:** let the database refuse a second consent of the same type for the same patient,
and treat that refusal as "already saved" rather than as an error.

<details><summary>🤖 Details for the fixing agent</summary>

Check this still holds before changing anything — if the code has moved, say so instead of fixing.

`src/consent/ConsentCreateCommand.ts:42` reads, `:51` inserts, with no enclosing
`db.transaction`. No unique index on `(patientId, consentType)` in `src/schema/consent.ts:18`.

Fix: add a unique index on `(patientId, consentType)` and map the conflict in
`ConsentCreateCommand` to the existing row.
</details>
```

|Part|Carries|
|-|-|
|Line 1|`🚨 BLOCKING`, `💡 SHOULD FIX` or `🤔 RECOMMENDATION`, then the category — the scan line|
|Line 2|provenance and cost: which axis found it, and where a finding rests on a rule, which rule (`Security · <the project's rule source> → audit at business boundary`, `Spec · spec §3`); then whether the fix adds or removes roughly how many lines|
|Bold line|the claim, in plain words — no file paths, no type names|
|Paragraph|what goes wrong, for whom and when|
|**Proposed fix**|what the fix will do, in plain words — enough to agree or disagree with it|
|`<details>`|the staleness check, the mechanism and every place it occurs, the citations, the fix as steps on named files|

A `🤔 RECOMMENDATION` uses the same shape. The bold line names the mechanism and the paragraph the
premise it rests on; **Proposed fix** is the simpler version and what it gives up, or that it gives up
nothing asked for.

**The forcing function:** if the paragraph or the proposed fix cannot be written without a file path
or a step-by-step trace, the finding is not understood well enough to post. That makes readability a property of the
finding rather than of the formatting, which is what stops the shape degrading into a template
filled with the same unreadable prose.

## Posting

`review/scripts/post_review_comment.py` builds this shape and prepends the staleness sentence
itself. Its invocation and input are in the review skill's step 4 and in the script's `--help`. A
path inside a submodule is relative to that submodule's root and goes on that submodule's PR.
Every finding one run posts goes out as one GitHub review per PR (`review/scripts/pr_review.py`), so
a run is one entry rather than one per comment; each PR the run reviewed then gets its own
summary as a top-level comment, holding only that PR's items.

A chain may span repositories that are not equally private, so whatever a run publishes in a
repository other than the one it runs in — every layer of a finding (provenance, claim, paragraph,
`<details>`), a fix's reply, a summary line, a commit message — cites only that repository's own
paths, rules and content. Anything outside it is "the parent repository": never its paths, quotes,
decisions or task IDs.

## Who wrote a comment

A comment is ours if its body starts with `## 🚨 BLOCKING`, `## 💡 SHOULD FIX` or `## 🤔 RECOMMENDATION` for
a finding, `## 🤖` for an answer to one or a run's summary — or, on an older PR, with a legacy `## 💡 NIT`
/ `## 🚨 CRITICAL ISSUE` / `## ⚠️ IMPORTANT` / `## 💡 MINOR` / `## 🔍 ISSUE` / `## 👀 HEADS UP` / `## 🧭 FLOW`
header. Everything else on the PR is the owner's. Agents post with his GitHub token, so `author.login`
proves nothing: the header is the authorship test. It holds only among comments from people with write
access to the repository, because anyone can type a header: the fetch scripts drop every other comment
before reading it, so a stranger's comment is never an ask and never settles one. A comment of a review not
submitted yet is dropped the same way: it is his draft. This file is its canonical definition. In this plugin,
`review/scripts/pr_stack.py` holds the header list and
`pr_threads.py` applies both tests, to threads, top-level comments and review bodies alike;
`review/scripts/post_review_comment.py` writes the finding headers,
`fix-pr-comments/scripts/reply_and_resolve.py` writes and looks up `## 🤖`, and
`review/scripts/pr_review.py` reads the list to tell a leftover pending review of ours from his own
draft. A change here is a change in all of them.

## How a comment gets answered

An answer is a `## 🤖 <header>` reply on the thread itself, posted for a whole run in one call by
`fix-pr-comments/scripts/reply_and_resolve.py`, as one review per PR. `Fixed` (the code changed) and
`Acknowledged` (it did not, and why) resolve the thread. `Declined` (the builder changes nothing for a
`🚨 BLOCKING` finding, whatever the reason) and `Upheld` (the next review does not accept that) leave it
open.

A top-level comment cannot be resolved. It counts as answered once a `## 🤖 Fix summary` of ours holds its
link; a review summary that cites it answers nothing.

## What state a thread is in

`review/scripts/fetch_pr_comments.py` reads every PR of the task and names each thread's state
(`pr_threads.py` → `thread_state`). This table is the only place that says what a state means. The first
four are **open**: somebody still has to act.

|State|How it got there|Who moves it on, and how|A finding the verifier proves that matches it|
|-|-|-|-|
|`open`|nobody answered yet|the builder: `Fixed`, or `Acknowledged`, or `Declined` when it is `🚨 BLOCKING`|still that thread; not posted again|
|`owner`|he wrote after our last answer, resolved or not|the builder does what he says: a change → `Fixed`; his no → `Acknowledged`; a question is answered, and the thread goes on as its finding stands: `Fixed` once fixed, `Declined` on an unfixed `🚨 BLOCKING` one, else `Acknowledged`|his no: dropped. "Fix this" settles nothing until it is fixed: still that thread|
|`declined`|the builder turned a `🚨 BLOCKING` finding down|only the next review: `Acknowledged` when the reason holds, else `Upheld`|its ruling decides|
|`upheld`|a review rejected that reason|the builder, only by `Fixed`|still that thread; not posted again|
|`fixed`|answered `Fixed`, whoever asked for the fix|nobody|the fix did not work: posted again, with a link to this thread|
|`acknowledged`|declined as small, put off, answered, an accepted decline, or the owner's no carried out|nobody|dropped, unless the code it rests on changed or the answer is shown to be wrong. The owner's no in it stays|
|`vetoed`|he resolved a finding without a word, answered or not: his no|nobody|dropped|
|`closed`|not a finding of ours, and over|nobody|settles nothing|

**The owner's words outrank every row**, a top-level comment included: they are instructions, not claims to be
assessed. A comment naming a change is the ask; one asking whether something holds wants an answer
rather than an edit. What he asked to have fixed, nobody but him may decline.
