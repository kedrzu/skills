#!/usr/bin/env python3
"""Fetch what the owner or a review still waits for on every PR of the task.

Per PR: the threads the fix loop has to read (unresolved ones, and a resolved one where the
owner wrote under our answer) and the owner's top-level comments and review bodies that no
`## 🤖` comment of ours links yet.

A task can land as a chain of stacked pull requests, and review publishes each finding on
the node whose diff holds its lines. Reading only the branch's own PR would therefore skip
every thread posted below the node you are standing on — silently, since a missing thread
looks exactly like a PR with no comments. So the whole chain is fetched, bottom node first,
which is also the order the fix loop travels.

Each entry carries the PR a fix for it has to be committed on and answered against. An
unstacked branch is a chain of one and reads exactly as it always has.

Reading the chain and the comments is imported from the review skill rather than copied: both
skills have to agree on what the nodes are and who wrote what, and two implementations of that
would eventually disagree.
"""

import json
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent / "review" / "scripts"))

from pr_stack import (  # noqa: E402
    ChainError,
    describe_chain,
    get_current_branch,
    get_pr_for_branch,
    get_repo_info,
    get_repo_root,
    run,
)
from pr_threads import ask_index, fetch_conversation, fetch_threads, needs_work  # noqa: E402


def fetch_open_items(repo, pr_number):
    """The `threads` and `conversation` of one PR that still need an answer."""
    return {
        "threads": [
            {**thread, "askCommentIndex": ask_index(thread["comments"])}
            for thread in fetch_threads(repo, pr_number) if needs_work(thread)
        ],
        "conversation": [
            item for item in fetch_conversation(repo, pr_number) if not item["answered"]
        ],
    }


def get_submodules(cwd=None):
    result = run(["git", "submodule", "status"], cwd=cwd)
    if not result:
        return []
    submodules = []
    for line in result.strip().split("\n"):
        if not line.strip():
            continue
        parts = line.strip().split()
        if len(parts) >= 2:
            submodules.append(parts[1])
    return submodules


def main():
    repo_root = get_repo_root()
    if not repo_root:
        print(json.dumps({"error": "Not in a git repository"}))
        sys.exit(1)

    try:
        chain = describe_chain(cwd=repo_root)
    except ChainError as error:
        print(json.dumps({"error": str(error)}))
        sys.exit(1)

    branch = chain["branch"]
    results = []

    # Every node of the chain, bottom first — one entry per PR, the same shape an
    # unstacked branch has always produced.
    nodes = chain["nodes"]
    if nodes[0]["prNumber"] is not None:
        for node in nodes:
            try:
                items = fetch_open_items(chain["repo"], node["prNumber"])
            except ChainError as error:
                print(json.dumps({
                    "error": f"node {node['index']}/{len(nodes)} (PR #{node['prNumber']}): {error}"
                }))
                sys.exit(1)
            results.append({
                "repo": chain["repo"],
                "prNumber": node["prNumber"],
                "branch": node["branch"],
                "node": node["index"],
                "nodeCount": len(nodes),
                "isCurrent": node["isCurrent"],
                "pathPrefix": "",
                **items,
            })
    else:
        print(json.dumps({"error": f"No PR found for branch '{branch}' in {chain['repo']}"}), file=sys.stderr)

    # Submodule PRs
    submodules = get_submodules(cwd=repo_root)
    for sub_path in submodules:
        sub_full = os.path.join(repo_root, sub_path)
        if not os.path.isdir(sub_full):
            continue
        sub_owner, sub_repo = get_repo_info(cwd=sub_full)
        sub_branch = get_current_branch(cwd=sub_full)

        if not all([sub_owner, sub_repo, sub_branch]):
            continue

        try:
            sub_pr = get_pr_for_branch(sub_owner, sub_repo, sub_branch)
        except ChainError as error:
            print(json.dumps({"error": f"submodule {sub_path}: {error}"}))
            sys.exit(1)
        if sub_pr:
            try:
                items = fetch_open_items(f"{sub_owner}/{sub_repo}", sub_pr)
            except ChainError as error:
                print(json.dumps({"error": f"submodule {sub_path} (PR #{sub_pr}): {error}"}))
                sys.exit(1)
            results.append({
                "repo": f"{sub_owner}/{sub_repo}",
                "prNumber": sub_pr,
                "branch": sub_branch,
                # A submodule PR is never a node of the main repo's chain: it is a
                # separate PR in a separate repository, read as a chain of one.
                "node": 1,
                "nodeCount": 1,
                "isCurrent": True,
                "pathPrefix": sub_path + "/",
                **items,
            })

    if not results:
        print(json.dumps({"error": "No PRs found for current branch in any repo"}))
        sys.exit(1)

    print(json.dumps(results, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
