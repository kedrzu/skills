---
name: review
description: Review this branch's diff and post what survives a refutation pass as inline PR comments.
disable-model-invocation: true
---

# Review

Catches what the mechanical checks cannot: a logic bug, a requirement the code does not meet, a
privacy or authorization gap, a rule the change breaks with no neighbour to imitate. Types, lint,
tests and builds belong to the project's `verify` skill and are assumed green — never re-run them,
never report what they catch.

The shape is fixed: the same agents, in the same order, every run. No modes, no skips, no cap that
reroutes control flow. The judgement inside each step belongs to the agent running it.

**Review reads and reports; it changes no code.** Whoever built the change answers each finding
(`/dev:fix-pr-comments`), so a review never judges code it has itself edited. A finding that survives
step 3's attempt to refute it is posted inline on the PR — no report, no verdict, no reading guide —
under one of three labels:

- `🚨 BLOCKING` — serious: a consequence nobody would ship;
- `💡 SHOULD FIX` — real, but nothing breaks if it lands;
- `🤔 RECOMMENDATION` — a mechanism bigger than its problem, with the simpler version.

**Prerequisites.** The project is on GitHub and `gh` is installed and authenticated: the scripts
read the PR, its threads and its chain through the GitHub API, including the Stacks API, which
returns `[]` for an ordinary PR on any repository. Pushing and checking out go through the
project's `git-workflow` skill — what it must provide, and that a missing one stops the run, is
`${CLAUDE_PLUGIN_ROOT}/skills/pipeline/references/contracts.md`.

**The owner's language** is the one the language rule names for the conversation with him — chat,
and plans and specs that stay local — and **the repository language** the one it names for
everything committed or posted: code, identifiers and names, docs, commit messages, PR descriptions,
review comments, thread replies, tracker comments. The rule is in his uncommitted `CLAUDE.local.md`
at the project root, else in the project's `CLAUDE.md`. With no rule the owner's language is the one
he writes to you in, and the repository language is the one the repository is already written in —
English when that is unclear — never the one he chats in. Name both in the brief of every agent that
writes for him — a subagent sees only your prompt.

## 1. Context

Push first, through `git-workflow` → **checkpoint**, pushing only — comments must land on commits
the PR has. Then:

```bash
python3 ${CLAUDE_PLUGIN_ROOT}/skills/review/scripts/generate_diffs.py          # → .context/reviews/<branch>/diffs/
python3 ${CLAUDE_PLUGIN_ROOT}/skills/review/scripts/fetch_pr_description.py    # → {repo, branch, prNumber, title, body, url} + nodes
python3 ${CLAUDE_PLUGIN_ROOT}/skills/review/scripts/fetch_pr_comments.py       # every node's threads, resolved included, and the owner's top-level comments
```

`generate_diffs.py` writes one `.diff` per changed file plus `manifest.txt` (source path → diff
file), `full.diff`, `submodules.json` and `nodes.json`; files marked `linguist-generated` are
filtered out already. If it reports no changed files, there is nothing to review — say so and stop.

A script exiting non-zero stops the run: they refuse to guess what the nodes are, because guessing wrong means
posting the whole chain's findings on one PR. Say what that means in plain words, and keep its output for when
it is asked for. The one exception is a branch with no PR, which has no comments to fetch.

If the push still fails after what **checkpoint** does about it, `git status --porcelain` is non-empty, or
`HEAD` ≠ `@{u}`, stop and report it: a comment anchored to a commit that is not on the PR lands nowhere.

Pick up the spec too, if one is on disk: `.context/specs/<YYYY-MM-DD>-<topic>.md`, with no issue id
in the name, so pick the one whose topic matches this branch. Pass it whole — a summary loses the
acceptance criteria. If nothing matches, say so rather than passing the nearest file. Look the same
way for the plan (`.context/plans/<YYYY-MM-DD>-<topic>.md`) and for a `docs/design/<slug>/` folder
the change was built from: the verifier checks over-building findings against what he chose there.

### The chain, and the node

`nodes.json` next to the diffs says whether this task landed as a chain of stacked PRs. **The node is
where a finding is published** — a comment only anchors inside its own PR's diff — **and the chain is
what gets read**, because a node judged on its own yields findings the node above already fixed. So
each node has its own diff set under `diffs/nodes/<k>/`, generated `base...node` exactly as GitHub
computes that PR's diff, while `diffs/` at the root carries the whole chain. An unstacked branch is
not a mode but the same thing with one node: a single entry whose `diffs` is `.`, read as the chain
and the node at once.

The files a finder opens are the working tree, so the tree has to be the chain's tip. If `nodes.json`
reports `currentNode` below `topNode`, stop and say so; `git-workflow` → **stack** checks out the
chain's tip.

## 2. The finders, in parallel

One agent per axis in `${CLAUDE_PLUGIN_ROOT}/skills/review/references/axes.md` — correctness, spec,
security & compliance, conformance & duplication, over-building, and the narrow testing axis. Each gets that file's path
(expanded — a subagent cannot resolve `${CLAUDE_PLUGIN_ROOT}`) and its own section of it, the diff
files it is reading, the PR description and the spec. Nothing else: finders open the skills they
need themselves.

On a chain the spec axis gets **every** node's description together — `fetch_pr_description.py`
returns them in `nodes`.

The axes split by whether their standard is local or global:

|Axis|Runs|Reads|
|-|-|-|
|Correctness|per node|that node's `diffs/nodes/<k>/`|
|Conformance & duplication|per node|"|
|Testing — deleted coverage|per node|"|
|Spec|once over the chain|`diffs/` at the root|
|Security & compliance|once over the chain|"|
|Over-building|once over the chain|"|

Tell each per-node finder which node it has.

All of them run every time. A skip would change which lenses ran from one review to the next, and
the lenses barely overlap — across 617 locations flagged by four agentic review tools, 93% were
caught by exactly one of them. Keep their results separate to the end: do not rank or merge across
axes, or a pass on one masks a failure on another.

## 3. One verifier: try to refute

Hand every finding, all axes together, to a single agent running
`${CLAUDE_PLUGIN_ROOT}/skills/review/references/verify.md` (pass the expanded path), tell it the
repository language, the spec and any design folder or plan the change was built from (an
over-building finding is checked against what was already chosen there), and hand it two more things:

- **the existing threads**, resolved ones included, so that what was settled is dropped before anybody
  counts it. Name the unresolved `🚨 BLOCKING` ones the builder declined, where our `## 🤖 Declined` reply
  is the last comment: the verifier rules on each, whether or not a finder raised it again, because the
  builder may not close a serious finding alone;
- **the memory** when it exists: `.context/reviews/<bottom>/memory.md`, written by step 5 of earlier
  runs, `<bottom>` being the bottom node's branch from `nodes.json` with `/` replaced by `-`, as
  `generate_diffs.py` names its directory.

**Only the verifier gets these.** A finder that saw them would steer away from ground already covered,
and fresh eyes are what find what earlier runs missed.

It attacks each finding against the code as it stands, and what it cannot prove does not exist.
Survivors come back with what the finder usually did not write down — the mechanism and every place
in the change it occurs, and what concretely goes wrong — and with their label.

One verifier over the whole chain, whatever the node count: splitting it loses the duplicates between
nodes and the ability to kill a finding a higher node already repaired.

## 4. Post

With `prNumber: null` there is nowhere to post: give the findings in chat, say the branch has no PR,
and stop.

Give the poster the survivors and the existing threads, and let it decide what is **genuinely new** —
new against the threads already there and against what it has already posted this run. There is no
matching rule for this. Dedup is chain-wide, over every node in `nodes`: a finding already raised
low in the chain is not new because the same lines also show up in a diff further up. Read the
threads and judge, including what he wrote under them:

|Thread|Means|
|-|-|
|resolved, with our `## 🤖 Fixed` reply|settled only while the fix holds: a finding the verifier proved against the code as it stands is posted again, with a link to the old thread|
|resolved, with our `## 🤖 Acknowledged` reply|declined, put off or answered: not raised again, unless the verifier let it through with a reason|
|resolved, with no reply of ours|the owner's "no", and it stands. Re-deriving it from another call site or another axis, in different words, is the failure to avoid|
|carrying a reply from the owner|settled by what he wrote, on the thread or in a top-level comment|
|unresolved otherwise|still standing; a genuinely new finding may go next to it|

Post them in the shape
`${CLAUDE_PLUGIN_ROOT}/skills/review/references/comment.md` defines. A poster agent needs the
expanded path to that file and the repository language. Each finding goes on the `prNumber` of **the
node it belongs to**. All of them, from every node and every submodule, go into one file and one
call, with one summary file per PR the run reviewed:

```bash
python3 ${CLAUDE_PLUGIN_ROOT}/skills/review/scripts/post_review_comment.py \
  --findings <findings.json> --summary <owner/repo#n>=<summary.md> [<owner/repo#n>=<summary.md> …]
```

```json
[{"repo": "<owner/repo>", "pr": 12, "file": "src/consent/ConsentCreateCommand.ts", "line": 42,
  "severity": "blocking", "category": "data-integrity", "provenance": "Correctness",
  "delta": "adds ~6 lines", "claim": "<repository language, one sentence>",
  "consequence": "<repository language, what goes wrong, for whom, when>",
  "fix": "<repository language, the proposed fix in plain words — no file paths>",
  "details": "<English: the mechanism and every place it occurs, citations, the fix as steps>"}]
```

The script publishes **one GitHub review per PR** that has findings — posted one at a time they
would arrive as a wall of separate entries. Then it posts each PR's summary as
a top-level comment on that PR, findings or not: the record that the run happened, a run that found
nothing included. A PR's summary holds
**only that PR's items**, because a chain may span repositories that are not equally private
(`comment.md` → **Posting** says what anything posted outside this repository may cite): the findings
refuted in its diff, one line each, and its own count line,
`review run <n>: <a> posted (<b> blocking), <c> refuted, <d> already settled, <e> upheld`.
Leave the **posted** list out: the script appends each PR's own, because the links exist only once
it has posted.
`line: 0` posts at file level: that is where a finding goes that no single line holds (the same missing
check across three handlers, a premise the plan rested on that did not hold, a gap between nodes), on the
changed file where its fix would start. The script prepends the staleness sentence itself. If it stops
because he has a draft review of his own open on that PR, ask him to submit or discard it, because
publishing ours would publish his.

**Answer the declined findings the verifier ruled on** through
`${CLAUDE_PLUGIN_ROOT}/skills/fix-pr-comments/scripts/reply_and_resolve.py --answers <answers.json>`
(`[{"repo", "pr", "threadId", "header", "message"}]`): `Upheld` with what disproves the builder's
reason, which leaves the thread open to be fixed, or `Acknowledged` with why the reason holds, which
resolves it.

Which node a finding belongs to is not a judgement: **a finding belongs to the node whose diff holds
its lines** — look the file up in that node's `manifest.txt` and check the line is inside one of its
hunks. Anchored anywhere else GitHub matches nothing, and the poster degrades the comment to file
level or is rejected outright.

A finding whose fix spans several nodes goes on the **lowest node that must change**, once — fixing
a lower node cascades upward anyway, so saying it twice buys nothing but threads.

A finding on a path inside a submodule belongs on the submodule's own PR. `submodules.json` lists
each submodule whose gitlink this chain moved, by path and remote; resolve its PR from inside it:

```bash
python3 ${CLAUDE_PLUGIN_ROOT}/skills/review/scripts/fetch_pr_description.py --cwd <path>    # → its repo, prNumber
python3 ${CLAUDE_PLUGIN_ROOT}/skills/review/scripts/fetch_pr_comments.py    --cwd <path>    # → its threads
```

Post with those values and with `file` relative to the submodule root — the `<path>/` prefix
stripped, or GitHub matches no line in that PR's diff. No PR for the submodule: post those on the main repository's PR, on the
submodule's own path.

Finish with a report in the owner's language — in chat, or back to whoever runs the loop: each posted
finding with its label, its claim and its link, each declined finding with its ruling, and each refuted
one with what disproved it. Those lines show whether the pass was any good; *"5 refuted"* does not.
Findings dropped as already settled are only counted. With more than one node, say which node each
finding landed on.

Then say whether review is **finished**, over the whole chain rather than per PR. A run is **quiet**
when it upheld nothing and brought nothing blocking: posted, given in chat, or matching a thread that is
still open. What was dropped as settled does not count; a serious finding does, even if it is declined
afterwards. One quiet run finishes the review, or two in a row when the change adds about 500 lines or
more, because on a large change one pass misses more. The memory holds each run's `review run <n>` line.
Waiting for a run that brings nothing at all would never end: fresh reviewers always find a few more
small things.

## 5. Record the run

Append to the memory file of step 3, one line each, with the commit it was settled on:
every refuted finding and what refuted it, and the run's count line over
the whole chain. What was posted stays out — the PR's threads are its memory.

## References

- `${CLAUDE_PLUGIN_ROOT}/skills/review/references/axes.md` — the six finder briefs. Step 2 hands each agent its own section.
- `${CLAUDE_PLUGIN_ROOT}/skills/review/references/verify.md` — the refutation brief. Step 3.
- `${CLAUDE_PLUGIN_ROOT}/skills/review/references/comment.md` — the comment contract, shared with `/dev:fix-pr-comments`. Step 4.
