#!/usr/bin/env python3
"""What people and agents wrote on a pull request — read one way by both fetch scripts.

Two places hold it: review threads (inline, resolvable) and the conversation (top-level
comments and review bodies, which GitHub cannot resolve). Everything here passes the same
two tests from `pr_stack.py`: whoever cannot write to the repository is dropped before
anything reads them, and what is left is ours or the owner's by its header.
"""

import json

from pr_stack import ChainError, has_our_header, is_trusted_author, run_or_raise

ANSWER_HEADER = "## 🤖"

THREADS_QUERY = """
query($owner: String!, $repo: String!, $number: Int!, $cursor: String) {
  repository(owner: $owner, name: $repo) {
    pullRequest(number: $number) {
      reviewThreads(first: 100, after: $cursor) {
        pageInfo { hasNextPage endCursor }
        nodes {
          id
          isResolved
          isOutdated
          path
          line
          startLine
          comments(first: 100) {
            nodes {
              body
              createdAt
              diffHunk
              author { __typename login }
            }
          }
        }
      }
    }
  }
}
"""


def written_by(body, author):
    """`ours`, `app` (a GitHub App: CodeRabbit, Dependabot, …) or `owner`. Holds only for a
    trusted author."""
    if has_our_header(body):
        return "ours"
    return "app" if (author or {}).get("__typename") == "Bot" else "owner"


def is_answer(comment):
    """True for an answer or summary of ours, as opposed to a finding."""
    return comment["from"] == "ours" and comment["body"].lstrip().startswith(ANSWER_HEADER)


def read_thread(repo, thread):
    """One GraphQL thread as `{threadId, …, comments}`, its trusted comments in order, each
    with `from`. None when nobody trusted wrote in it."""
    comments = [
        {
            "from": written_by(c.get("body"), c.get("author")),
            "author": c["author"]["login"],
            "createdAt": c.get("createdAt"),
            "body": c.get("body") or "",
        }
        for c in thread["comments"]["nodes"]
        if is_trusted_author(repo, c.get("author"))
    ]
    if not comments:
        return None
    return {
        "threadId": thread["id"],
        "path": thread.get("path"),
        "line": thread.get("line"),
        "startLine": thread.get("startLine"),
        "isResolved": thread.get("isResolved", False),
        "isOutdated": thread.get("isOutdated", False),
        "diffHunk": thread["comments"]["nodes"][0].get("diffHunk"),
        "comments": comments,
    }


def ask_index(comments):
    """The operative comment: the owner's latest, or the first when they wrote none."""
    return max((i for i, c in enumerate(comments) if c["from"] == "owner"), default=0)


def needs_work(thread):
    """True when the fix loop has something to read in this thread.

    A resolved thread is closed, except when the owner wrote under our answer: that reply is
    a new ask, and GitHub neither reopens the thread nor shows it anywhere we look. An
    unresolved one is open, except a lone answer of ours, which older runs posted as a
    comment of its own.
    """
    comments = thread["comments"]
    if thread["isResolved"]:
        answers = [i for i, c in enumerate(comments) if is_answer(c)]
        return bool(answers) and ask_index(comments) > answers[-1]
    return not (len(comments) == 1 and is_answer(comments[0]))


def read_conversation(repo, items):
    """The owner's top-level comments and review bodies, oldest first, from REST `items`.

    `answered` is true once a later `## 🤖` comment of ours links the item: nothing else
    marks it, because GitHub cannot resolve a top-level comment.
    """
    trusted = []
    for item in items:
        user, body = item.get("user") or {}, item.get("body") or ""
        created = item.get("created_at") or item.get("submitted_at")
        author = {"__typename": user.get("type"), "login": user.get("login")}
        # A review without a submission date is a draft nobody has published yet.
        if body.strip() and created and is_trusted_author(repo, author):
            trusted.append({
                "from": written_by(body, author),
                "author": author["login"],
                "createdAt": created,
                "url": item["html_url"],
                "body": body,
            })
    trusted.sort(key=lambda item: item["createdAt"])
    answers = [item["body"] for item in trusted if is_answer(item)]
    return [
        {**item, "answered": any(_links(body, item["url"]) for body in answers)}
        for item in trusted if item["from"] == "owner"
    ]


def _links(body, url):
    """True when `body` holds `url` itself, not a longer one that starts with it."""
    return any(not rest[:1].isdigit() for rest in body.split(url)[1:])


def fetch_threads(repo, pr_number):
    """Every review thread of the PR that somebody trusted wrote in, resolved included."""
    owner, name = repo.split("/", 1)
    what = f"fetching review threads for {repo}#{pr_number}"
    threads, cursor = [], None
    while True:
        cmd = [
            "gh", "api", "graphql",
            "-F", f"owner={owner}",
            "-F", f"repo={name}",
            "-F", f"number={pr_number}",
            "-f", f"query={THREADS_QUERY}",
        ]
        if cursor:
            cmd += ["-F", f"cursor={cursor}"]
        result = run_or_raise(cmd, what=f"{what} failed")
        if not result:
            # `gh` succeeded but said nothing. Ending the loop here would truncate the
            # thread list silently, which is the failure this call was made loud to avoid.
            raise ChainError(f"{what} returned no output")
        page = json.loads(result)["data"]["repository"]["pullRequest"]["reviewThreads"]
        threads.extend(page["nodes"])
        if not page["pageInfo"]["hasNextPage"]:
            break
        cursor = page["pageInfo"]["endCursor"]
    return [read for read in (read_thread(repo, t) for t in threads) if read]


def fetch_conversation(repo, pr_number):
    """The owner's top-level items on the PR. See `read_conversation`."""
    items = []
    for path in (f"issues/{pr_number}/comments", f"pulls/{pr_number}/reviews"):
        what = f"fetching {path} of {repo}"
        result = run_or_raise(
            ["gh", "api", "--paginate", f"repos/{repo}/{path}?per_page=100"], what=f"{what} failed"
        )
        if not result:
            raise ChainError(f"{what} returned no output")
        items += json.loads(result)
    return read_conversation(repo, items)
