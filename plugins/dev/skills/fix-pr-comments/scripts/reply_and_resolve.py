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
again, which is what makes a retry safe. A thread the owner wrote in or closed after the
answer's author read it is neither answered nor resolved: a later `## 🤖` would bury his words.
Resolving comes last and fails open: a failure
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
from pr_stack import ChainError  # noqa: E402
from pr_threads import read_thread  # noqa: E402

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
      id
      isResolved
      comments(first: 100) {
        nodes {
          state
          body
          createdAt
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


def fetch_thread(repo, thread_id):
    """The thread as `read_thread` gives it, strangers dropped: a stranger's comment must
    neither get a thread resolved nor hide the owner's behind it. None when it cannot be read."""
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
    try:
        return read_thread(repo, node)
    except ChainError as error:
        print(f"Failed to check a comment's author: {error}", file=sys.stderr)
        return None


def already_replied(comments, reply):
    """True when the latest comment under the source comment is this same reply, as it is on
    a retry. The whole text counts, not the header: a thread the owner reopened gets a second
    `Fixed`, and it says something else."""
    return len(comments) > 1 and _normalised(comments[-1]["body"]) == _normalised(reply)


def spoken_since(thread, read_until):
    """True when the owner said something the answer cannot have taken into account: a comment
    newer than `read_until`, the last one its author read, or a resolve without a word."""
    return thread["state"] == "vetoed" or any(
        comment["from"] == "owner" and comment["createdAt"] > read_until for comment in thread["comments"]
    )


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
        help="JSON file: a list of {repo, pr, threadId, readUntil, header, message}. readUntil: the "
             "createdAt of the last comment you read in the thread. header: Fixed (the "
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
        if not answer.get("readUntil"):
            print(f"Thread {answer.get('threadId')}: readUntil is missing", file=sys.stderr)
            sys.exit(1)
        answer["pr"] = int(answer["pr"])

    reviews, unread = {}, []
    try:
        # A leftover pending reply is invisible to him, so it must be gone before
        # anything below decides a thread was already answered.
        for key in {(a["repo"], a["pr"]) for a in answers}:
            clear_stale(*key)

        for answer in answers:
            repo, pr = answer["repo"], answer["pr"]
            thread = fetch_thread(repo, answer["threadId"])
            if not thread:
                print(f"{answer['threadId']}: could not read the thread; nothing posted",
                      file=sys.stderr)
                sys.exit(1)
            reply = f"## 🤖 {answer['header']}\n\n{answer['message']}"
            if already_replied(thread["comments"], reply):
                print(f"Already answered, not replying again: {answer['threadId']}")
                continue
            if spoken_since(thread, answer["readUntil"]):
                unread.append(answer["threadId"])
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

    unresolved = []
    for answer in answers:
        if not SETTLES[answer["header"]] or answer["threadId"] in unread:
            continue
        # Read again: he may have written while the review was being submitted.
        thread = fetch_thread(answer["repo"], answer["threadId"])
        if thread and spoken_since(thread, answer["readUntil"]):
            unread.append(answer["threadId"])
        elif not thread or not resolve_thread(answer["threadId"]):
            unresolved.append(answer["threadId"])
    if unresolved:
        print(f"Replies posted, but these threads are still open: {', '.join(unresolved)}",
              file=sys.stderr)
    if unread:
        print("Left alone, the owner wrote there or closed the thread after you read it: "
              f"{', '.join(unread)}", file=sys.stderr)
    if unresolved or unread:
        sys.exit(1)
    print(f"Answered {len(answers)} thread(s).")


if __name__ == "__main__":
    main()
