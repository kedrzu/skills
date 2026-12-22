"""Tests for fetch_pr_comments.py: which PRs are read, and what `--open` leaves out."""

import json
import os
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import fetch_pr_comments
from pr_stack import ChainError


def chain(repo, *numbers):
    nodes = [
        {"index": i, "prNumber": n, "branch": f"b{n}", "headSha": f"sha{n}", "isCurrent": n == numbers[-1]}
        for i, n in enumerate(numbers, start=1)
    ]
    return {"repo": repo, "branch": "task", "nodes": nodes}


def thread(state):
    return {"threadId": state, "state": state, "comments": [{"from": "ours", "body": "…"}]}


class ReadTaskTest(unittest.TestCase):
    def setUp(self):
        self.chains = {"/shop": chain("acme/shop", 1, 2), "/shop/lib": chain("acme/lib", 7)}
        for name, value in {
            "describe_chain": lambda cwd: self.chains[cwd],
            "submodule_paths": lambda root: ["lib"],
            "fetch_threads": lambda repo, pr: [thread("declined"), thread("fixed"), thread("vetoed")],
            "fetch_conversation": lambda repo, pr: [{"answered": True}, {"answered": False}],
        }.items():
            patch = mock.patch.object(fetch_pr_comments, name, value)
            patch.start()
            self.addCleanup(patch.stop)

    def test_every_node_and_every_submodule_pr_is_read_with_its_settled_threads(self):
        entries = fetch_pr_comments.read_task("/shop")
        self.assertEqual(
            [(e["repo"], e["prNumber"], e["pathPrefix"]) for e in entries],
            [("acme/shop", 1, ""), ("acme/shop", 2, ""), ("acme/lib", 7, "lib/")],
        )
        self.assertEqual([t["state"] for t in entries[2]["threads"]], ["declined", "fixed", "vetoed"])

    def test_open_leaves_out_what_is_settled(self):
        entry = fetch_pr_comments.read_task("/shop", only_open=True)[2]
        self.assertEqual([t["state"] for t in entry["threads"]], ["declined"])
        self.assertEqual(entry["conversation"], [{"answered": False}])

    def test_a_branch_without_a_pr_does_not_hide_its_submodules_pr(self):
        self.chains["/shop"] = chain("acme/shop", None)
        self.assertEqual([e["repo"] for e in fetch_pr_comments.read_task("/shop")], ["acme/lib"])

    def test_a_named_pr_the_checkout_no_longer_leads_to_is_read_too(self):
        self.chains["/shop/lib"] = chain("acme/lib", None)
        merged = {"head": {"ref": "fix", "sha": "sha7"}}
        with mock.patch.object(fetch_pr_comments, "run_or_raise", return_value=json.dumps(merged)):
            entries = fetch_pr_comments.read_task("/shop", named=["lib=acme/lib#7", "acme/shop#2"])
        self.assertEqual(
            [(e["repo"], e["prNumber"], e["pathPrefix"]) for e in entries],
            [("acme/shop", 1, ""), ("acme/shop", 2, ""), ("acme/lib", 7, "lib/")],
        )

    def test_a_pr_that_cannot_be_read_stops_the_whole_read(self):
        failing = mock.patch.object(fetch_pr_comments, "fetch_threads", side_effect=ChainError("down"))
        with failing, self.assertRaises(ChainError):
            fetch_pr_comments.read_task("/shop")


class SubmodulePathsTest(unittest.TestCase):
    def paths(self, status, branch, *pulls):
        """`pulls`: `(state, branch, head sha)` of every PR that holds the commit `sha7`."""
        answer = json.dumps([{"state": s, "head": {"ref": ref, "sha": sha}} for s, ref, sha in pulls])
        with mock.patch.multiple(
            fetch_pr_comments,
            get_repo_info=lambda cwd: ("acme", "lib"),
            get_current_branch=lambda cwd: branch,
            run_or_raise=lambda cmd, cwd=None, *, what: (
                status if "submodule" in cmd else "sha7" if "rev-parse" in cmd else answer
            ),
        ):
            return fetch_pr_comments.submodule_paths("/shop")

    def test_a_submodule_on_a_branch_is_read_and_a_pinned_one_is_not(self):
        self.assertEqual(self.paths(" sha7 lib (v1)", "fix-lib"), ["lib"])
        self.assertEqual(self.paths(" sha7 lib (v1)", "", ("closed", "fix-lib", "sha7")), [])
        self.assertEqual(self.paths("-sha7 lib", "fix-lib"), [])

    def test_a_failing_listing_is_not_a_repository_without_submodules(self):
        with tempfile.TemporaryDirectory() as root:
            for command in (
                ["init", "-q"],
                ["update-index", "--add", "--cacheinfo", f"160000,{'1' * 40},lib"],
            ):
                subprocess.run(["git", *command], cwd=root, check=True)
            with self.assertRaisesRegex(ChainError, "listing the submodules"):
                fetch_pr_comments.submodule_paths(root)

    def test_a_detached_submodule_with_an_open_pr_is_not_skipped_in_silence(self):
        with self.assertRaisesRegex(ChainError, "check out fix-lib in it"):
            self.paths(" sha7 lib (v1)", "", ("open", "fix-lib", "sha7"))

    def test_a_commit_behind_the_head_of_open_prs_counts_too(self):
        with self.assertRaisesRegex(ChainError, "check out fix-lib or fix-lib-2 in it"):
            self.paths(" sha7 lib (v1)", "", ("open", "fix-lib", "sha8"), ("open", "fix-lib-2", "sha9"))


if __name__ == "__main__":
    unittest.main()
