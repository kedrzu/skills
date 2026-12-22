#!/usr/bin/env python3
"""Fetch what was written on every PR of the task, each thread with the state it is in.

The one read of the threads: a review takes all of them, to know what is settled, and
whoever answers them, or lands the change, takes `--open`. Two readers would drift apart, and the thread
one of them missed looks exactly like a thread that does not exist.

Every PR means every node of the chain, bottom first, then every submodule's PR or chain.
Each entry carries the PR a comment or an answer goes to. A thread's `state` is one of
`review/references/comment.md` → "What state a thread is in".

Any failure stops the script rather than return a part.
"""

import argparse
import json
import os
import sys

from pr_stack import ChainError, describe_chain, get_current_branch, get_repo_info, get_repo_root, run_or_raise
from pr_threads import OPEN_STATES, ask_index, fetch_conversation, fetch_threads


def submodule_paths(root):
    """The GitHub submodules checked out on a branch, relative to `root`.

    A detached one is normally just a pin. One standing on a commit of an open PR, its head
    or an older one, is that PR's work read from the wrong place, and skipping it would hide
    its threads: that stops the read.
    """
    paths = []
    for line in run_or_raise(["git", "submodule", "status"], cwd=root, what="listing the submodules").splitlines():
        path = line.split()[1]
        cwd = os.path.join(root, path)
        # A leading `-` is a submodule that was never checked out.
        if line.startswith("-") or not all(get_repo_info(cwd=cwd)):
            continue
        if get_current_branch(cwd=cwd):
            paths.append(path)
            continue
        repo, sha = "/".join(get_repo_info(cwd=cwd)), run_or_raise(
            ["git", "rev-parse", "HEAD"], cwd=cwd, what=f"reading the commit of submodule {path}",
        )
        pulls = json.loads(run_or_raise(
            ["gh", "api", f"repos/{repo}/commits/{sha}/pulls"], what=f"looking up the PR of submodule {path}",
        ))
        branches = [pull["head"]["ref"] for pull in pulls if pull["state"] == "open"]
        if branches:
            raise ChainError(f"submodule {path} is detached on a commit of an open PR: "
                             f"check out {' or '.join(branches)} in it")
    return paths


def read_chain(cwd, prefix, only_open):
    """One entry per PR of the chain checked out in `cwd`, bottom first; none for a branch without a PR."""
    chain = describe_chain(cwd=cwd)
    repo, nodes = chain["repo"], chain["nodes"]
    if nodes[0]["prNumber"] is None:
        print(f"No PR for branch '{chain['branch']}' in {repo}", file=sys.stderr)
        return []
    return [read_pr(repo, node, len(nodes), prefix, only_open) for node in nodes]


def read_pr(repo, node, node_count, prefix, only_open):
    """One PR's entry: its threads and its top-level comments."""
    return {
        "repo": repo,
        "prNumber": node["prNumber"],
        "branch": node["branch"],
        "headSha": node["headSha"],
        "node": node["index"],
        "nodeCount": node_count,
        "isCurrent": node["isCurrent"],
        "pathPrefix": prefix,
        "threads": [
            {**thread, "askCommentIndex": ask_index(thread["comments"])}
            for thread in fetch_threads(repo, node["prNumber"])
            if not only_open or thread["state"] in OPEN_STATES
        ],
        "conversation": [
            item for item in fetch_conversation(repo, node["prNumber"])
            if not only_open or not item["answered"]
        ],
    }


def read_named_pr(name, only_open):
    """A PR named `[<path>=]<owner/repo>#<number>` that the checkout no longer leads to, such as a
    submodule's already merged by the landing and parked on its main line; `path` is the submodule's."""
    path, _, name = name.rpartition("=")
    repo, number = name.rsplit("#", 1)
    pull = json.loads(run_or_raise(["gh", "api", f"repos/{repo}/pulls/{number}"], what=f"reading PR {name}"))
    node = {"prNumber": int(number), "branch": pull["head"]["ref"], "headSha": pull["head"]["sha"],
            "index": 1, "isCurrent": False}
    return read_pr(repo, node, 1, path and path.rstrip("/") + "/", only_open)


def read_task(root, only_open=False, named=()):
    """Every PR of the task checked out in `root`: its own chain, then each submodule's, then each
    PR in `named` not read yet."""
    entries = read_chain(root, "", only_open)
    for path in submodule_paths(root):
        entries += read_chain(os.path.join(root, path), path + "/", only_open)
    read = {f"{entry['repo']}#{entry['prNumber']}" for entry in entries}
    return entries + [read_named_pr(name, only_open) for name in named if name.rpartition("=")[2] not in read]


def main():
    parser = argparse.ArgumentParser(description="Fetch the comments on every PR of the task.")
    parser.add_argument("--open", action="store_true",
                        help="Only what still waits for somebody: threads in an open state, and the "
                             "owner's top-level comments no answer of ours links.")
    parser.add_argument("--pr", action="append", default=[], metavar="[PATH=]OWNER/REPO#NUMBER",
                        help="Also read this PR, e.g. a submodule's the landing already merged.")
    args = parser.parse_args()

    try:
        root = get_repo_root()
        if not root:
            raise ChainError("not in a git repository")
        entries = read_task(root, args.open, args.pr)
        if not entries:
            raise ChainError("no PR for the current branch in any repository")
    except ChainError as error:
        print(json.dumps({"error": str(error)}))
        sys.exit(1)
    print(json.dumps(entries, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
