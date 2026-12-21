#!/usr/bin/env python3
"""Answer a run's PR review threads: reply on each thread, and resolve the ones it settles.

The header says which: `Fixed` and `Acknowledged` settle a thread, so it is resolved at
once. `Declined` (the builder's no to a serious finding) and `Upheld` (the next review's
answer to that no) leave it open, because the other side still has to act on it.

Everything one call posts goes out as **one review per PR** (`review/scripts/pr_review.py`
says why and how), so the whole run's answers come in one call, after the last push:

1. clear a leftover pending review of ours
2. per thread, add a `## 🤖 <header>` reply — unless that is already the latest comment
3. submit, then resolve every thread its answer settles

Idempotent, not atomic. A thread whose latest comment is this same reply is not replied to
again, which is what makes a retry safe. Resolving comes last and fails open: a failure
there leaves the thread visible and safe to re-run, where resolving first could
close a finding whose answer never landed.
"""

import argparse
import json
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent / "review" / "scripts"))

from pr_review import (  # noqa: E402
    ReviewError, add_reply, clear_stale, discard_all, open_pending, submit,
)
from pr_stack import ChainError, is_trusted_author  # noqa: E402

# Whether an answer settles its thread.
SETTLES = {"Fixed": True, "Acknowledged": True, "Declined": False, "Upheld": False}


def run(cmd):
    result = subprocess.run(cmd, capture_output=True, text=True)
    if result.returncode != 0:
        return None, result.stderr.strip()
    return result.stdout.strip(), None


FETCH_THREAD_QUERY = """
query($threadId: ID!) {
  node(id: $threadId) {
    ... on PullRequestReviewThread {
      comments(first: 50) {
        nodes {
          body
          author { __typename login }
        }
      }
    }
  }
}
"""

RESOLVE_MUTATION = """
mutation($threadId: ID!) {
  resolveReviewThread(input: {threadId: $threadId}) {
    thread {
      id
      isResolved
    }
  }
}
"""


def fetch_thread_comments(thread_id):
    result, err = run([
        "gh", "api", "graphql",
        "-F", f"threadId={thread_id}",
        "-f", f"query={FETCH_THREAD_QUERY}"
    ])
    if result is None:
        print(f"Failed to fetch thread: {err}", file=sys.stderr)
        return None
    node = json.loads(result).get("data", {}).get("node")
    if not node:
        print("Thread not found", file=sys.stderr)
        return None
    return node["comments"]["nodes"]


def already_replied(repo, comments, reply):
    """True when the latest trusted comment under the source comment is this same reply, as
    it is on a retry. The whole text counts, not the header: a thread the owner reopened gets
    a second `Fixed`, and it says something else. A reply above a later comment of the
    owner's answered an earlier ask.
    Only trusted authors count, as in the fetch scripts: anyone can type the `## 🤖`
    header, and a stranger's comment must not get a thread resolved with no answer of
    ours on it, nor hide his ask behind it. Exits on a failed lookup — falling through
    would post a second reply on exactly the retry this check exists to protect."""
    for comment in reversed(comments[1:]):
        try:
            if not is_trusted_author(repo, comment.get("author") or {}):
                continue
        except ChainError as error:
            print(f"Failed to check a comment's author: {error}", file=sys.stderr)
            sys.exit(1)
        return _normalised(comment.get("body") or "") == _normalised(reply)
    return False


def _normalised(body):
    """`body` as it can be compared: GitHub may change its line endings and outer space."""
    return "\n".join(body.split("\r\n")).strip()


def resolve_thread(thread_id):
    result, err = run([
        "gh", "api", "graphql",
        "-F", f"threadId={thread_id}",
        "-f", f"query={RESOLVE_MUTATION}"
    ])
    if result is None:
        print(f"Failed to resolve thread: {err}", file=sys.stderr)
        return False

    resolved = (
        json.loads(result)
        .get("data", {})
        .get("resolveReviewThread", {})
        .get("thread", {})
        .get("isResolved", False)
    )
    if resolved:
        print("Thread resolved.")
    else:
        print("Warning: thread may not have been resolved.", file=sys.stderr)
    return resolved


def main():
    parser = argparse.ArgumentParser(
        description="Reply on the source threads and resolve the settled ones — one GitHub review per PR."
    )
    parser.add_argument(
        "--answers", required=True,
        help="JSON file: a list of {repo, pr, threadId, header, message}. header: Fixed (the "
             "code changed) or Acknowledged (it did not, and the message says why) resolve the "
             "thread; Declined (a blocking finding the builder changed nothing for, whatever the "
             "reason) and Upheld (a decline the verifier did not accept) leave it open.",
    )
    args = parser.parse_args()

    with open(args.answers) as f:
        answers = json.load(f)
    for answer in answers:
        if answer.get("header") not in SETTLES:
            print(f"Thread {answer.get('threadId')}: header must be one of {', '.join(SETTLES)}",
                  file=sys.stderr)
            sys.exit(1)
        answer["pr"] = int(answer["pr"])

    reviews = {}
    try:
        # A leftover pending reply is invisible to him, so it must be gone before
        # anything below decides a thread was already answered.
        for key in {(a["repo"], a["pr"]) for a in answers}:
            clear_stale(*key)

        for answer in answers:
            repo, pr = answer["repo"], answer["pr"]
            comments = fetch_thread_comments(answer["threadId"])
            if not comments:
                print(f"{answer['threadId']}: could not read the thread; nothing posted",
                      file=sys.stderr)
                sys.exit(1)
            reply = f"## 🤖 {answer['header']}\n\n{answer['message']}"
            if already_replied(repo, comments, reply):
                print(f"Already answered, not replying again: {answer['threadId']}")
                continue
            if (repo, pr) not in reviews:
                reviews[(repo, pr)] = open_pending(repo, pr)
            add_reply(reviews[(repo, pr)], answer["threadId"], reply)

        for key in list(reviews):
            print(f"Review submitted on {key[0]}#{key[1]}: {submit(reviews[key])}")
            del reviews[key]
    except ReviewError as error:
        print(f"Failed: {error}", file=sys.stderr)
        sys.exit(1)
    finally:
        # Any exit halfway leaves reviews open under his account, where his next
        # browser comment would join them. A review already submitted is published
        # and left out; the rest go.
        discard_all(reviews.values())

    settled = [a["threadId"] for a in answers if SETTLES[a["header"]]]
    unresolved = [thread_id for thread_id in settled if not resolve_thread(thread_id)]
    if unresolved:
        print(f"Replies posted, but these threads are still open: {', '.join(unresolved)}",
              file=sys.stderr)
        sys.exit(1)
    print(f"Answered {len(answers)} thread(s), resolved {len(settled)}.")


if __name__ == "__main__":
    main()
