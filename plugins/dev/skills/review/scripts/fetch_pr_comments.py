#!/usr/bin/env python3
"""Fetch every review thread of the chain, resolved ones included, and the owner's top-level
comments, so the review can judge what is new and what was already settled.

Each thread carries its id and all its comments in order, marked `ours`, `owner` or `app`:
a reply is a decision the review has to read, and an unresolved finding of ours that
carries a decline is one the verifier has to rule on.

Dedup is chain-wide even though publishing is per node: the same finding raised on a
lower node's PR is not new because it also shows up in a higher node's diff. So every
node of the stack is fetched, each with the head SHA a comment on it must be posted
against. An unstacked branch is one node and reads exactly as it always has.
"""

import json
import sys

from pr_stack import ChainError, describe_chain
from pr_threads import fetch_conversation, fetch_threads


def main():
    import argparse

    parser = argparse.ArgumentParser(description="Fetch PR review comments for deduplication.")
    parser.add_argument("--cwd", default=None, help="Working directory (for submodule support)")
    args = parser.parse_args()

    try:
        chain = describe_chain(cwd=args.cwd)
    except ChainError as error:
        print(json.dumps({"error": str(error)}))
        sys.exit(1)

    repo, branch, nodes = chain["repo"], chain["branch"], chain["nodes"]
    if nodes[0]["prNumber"] is None:
        print(json.dumps({"error": f"No PR found for branch '{branch}' in {repo}"}))
        sys.exit(1)

    for node in nodes:
        try:
            node["threads"] = fetch_threads(repo, node["prNumber"])
            node["conversation"] = fetch_conversation(repo, node["prNumber"])
        except ChainError as error:
            print(json.dumps({
                "error": f"node {node['index']}/{len(nodes)} (PR #{node['prNumber']}): {error}"
            }))
            sys.exit(1)

    print(json.dumps({
        "repo": repo,
        "stacked": chain["stacked"],
        "stackNumber": chain["stackNumber"],
        "nodes": nodes,
    }, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
