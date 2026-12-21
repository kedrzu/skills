"""Tests for reply_and_resolve.py: which threads one call answers and resolves."""

import contextlib
import io
import json
import os
import sys
import tempfile
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import reply_and_resolve

FINDING = "## 🚨 BLOCKING — data-integrity\n…"
FIXED = "## 🤖 Fixed\n\nThe field is set."


def comments(*bodies):
    """The finding, then `bodies`, a minute apart; one given as `(login, body)` is by that login."""
    pairs = [body if isinstance(body, tuple) else ("owner", body) for body in (FINDING, *bodies)]
    return [
        {"body": body, "createdAt": at(minute), "author": {"__typename": "User", "login": login}}
        for minute, (login, body) in enumerate(pairs)
    ]


def at(minute):
    return f"2026-01-01T00:{minute:02}:00Z"


class GitHub:
    """The threads as GitHub holds them, and what one call of the script did to them."""

    def __init__(self, **threads):
        self.threads = {
            key: {"id": key, "isResolved": resolved, "comments": {"nodes": nodes}}
            for key, (nodes, resolved) in threads.items()
        }
        self.pending, self.resolved, self.while_submitting = [], [], lambda: None

    def run(self, cmd):
        """`gh api graphql` with the thread ID as its first field."""
        key = cmd[4].split("=", 1)[1]
        if "resolveReviewThread" in cmd[-1]:
            self.resolved.append(key)
            return json.dumps({"data": {"resolveReviewThread": {"thread": {"isResolved": True}}}}), None
        return json.dumps({"data": {"node": self.threads[key]}}), None

    def say(self, key, body):
        nodes = self.threads[key]["comments"]["nodes"]
        author = {"__typename": "User", "login": "owner"}
        nodes.append({"body": body, "createdAt": at(len(nodes)), "author": author})

    def submit(self, _review):
        self.while_submitting()
        for key, reply in self.pending:
            self.say(key, reply)

    def answer(self, *keys, read_until):
        """Answers `keys` with `FIXED`; the exit code and what was printed as an error."""
        answers = [
            {"repo": "acme/shop", "pr": 1, "threadId": key, "readUntil": read_until,
             "header": "Fixed", "message": "The field is set."}
            for key in keys
        ]
        errors = io.StringIO()
        with tempfile.NamedTemporaryFile("w", suffix=".json") as file, mock.patch.multiple(
            reply_and_resolve,
            run=self.run,
            clear_stale=lambda repo, pr: None,
            open_pending=lambda repo, pr: "review",
            add_reply=lambda review, key, reply: self.pending.append((key, reply)),
            submit=self.submit,
            discard_all=lambda reviews: None,
        ), mock.patch("sys.argv", ["reply", "--answers", file.name]), \
                contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(errors):
            json.dump(answers, file)
            file.flush()
            try:
                reply_and_resolve.main()
            except SystemExit as stop:
                return stop.code, errors.getvalue()
        return 0, errors.getvalue()


class ReplyAndResolveTest(unittest.TestCase):
    def setUp(self):
        patch = mock.patch("pr_stack._has_write_access", lambda repo, login: login == "owner")
        patch.start()
        self.addCleanup(patch.stop)

    def assert_left_alone(self, github, key, **answer):
        code, errors = github.answer(key, "other", **answer)
        self.assertEqual(code, 1)
        self.assertIn(f"after you read it: {key}", errors)
        self.assertEqual([k for k, _ in github.pending], ["other"])
        self.assertEqual(github.resolved, ["other"])

    def test_an_answer_is_posted_and_the_thread_resolved(self):
        github = GitHub(asked=(comments("also set it on import"), False))
        self.assertEqual(github.answer("asked", read_until=at(1))[0], 0)
        self.assertEqual(github.pending, [("asked", FIXED)])
        self.assertEqual(github.resolved, ["asked"])

    def test_a_comment_the_owner_wrote_meanwhile_is_not_buried(self):
        github = GitHub(late=(comments("no, leave this as it is"), False), other=(comments(), False))
        self.assert_left_alone(github, "late", read_until=at(0))

    def test_a_thread_the_owner_closed_meanwhile_is_not_answered(self):
        github = GitHub(closed=(comments(), True), other=(comments(), False))
        self.assert_left_alone(github, "closed", read_until=at(0))

    def test_a_comment_written_while_the_review_is_submitted_keeps_the_thread_open(self):
        github = GitHub(late=(comments(), False))
        github.while_submitting = lambda: github.say("late", "no, leave this as it is")
        code, errors = github.answer("late", read_until=at(0))
        self.assertEqual(code, 1)
        self.assertIn("late", errors)
        self.assertEqual(github.resolved, [])

    def test_a_strangers_comment_does_not_stop_the_answer(self):
        github = GitHub(open=(comments(("stranger", "revert it")), False))
        self.assertEqual(github.answer("open", read_until=at(0))[0], 0)

    def test_a_retry_resolves_without_replying_again(self):
        github = GitHub(open=(comments("## 🤖 Fixed\r\n\r\nThe field is set.\n", ("stranger", "nice")), False))
        self.assertEqual(github.answer("open", read_until=at(0))[0], 0)
        self.assertEqual((github.pending, github.resolved), ([], ["open"]))

    def test_a_second_fix_of_a_reopened_or_upheld_thread_is_posted(self):
        for earlier in (["## 🤖 Fixed\n\nThe check is added."], ["## 🤖 Declined\n…", "## 🤖 Upheld\n…"]):
            github = GitHub(open=(comments(*earlier), False))
            github.answer("open", read_until=at(len(earlier)))
            self.assertEqual(github.pending, [("open", FIXED)])


if __name__ == "__main__":
    unittest.main()
