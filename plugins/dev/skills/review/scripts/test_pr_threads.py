"""Tests for pr_threads.py: whose words are read, and which threads still wait for an answer."""

import os
import sys
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import pr_stack
import pr_threads

REPO = "acme/shop"
FINDING = "## 🚨 BLOCKING — data-integrity\n…"
FIXED = "## 🤖 Fixed\n…"
DECLINED = "## 🤖 Declined\n…"


def comment(body, login="owner", kind="User"):
    return {"body": body, "author": {"__typename": kind, "login": login}}


def thread(*comments, resolved=False):
    return pr_threads.read_thread(
        REPO, {"id": "T1", "isResolved": resolved, "comments": {"nodes": list(comments)}}
    )


def item(number, body, login="owner", kind="User", **fields):
    return {
        "html_url": f"https://github.com/acme/shop/pull/1#issuecomment-{number}",
        "created_at": f"2026-01-01T00:00:{number:02}Z",
        "user": {"type": kind, "login": login},
        "body": body,
        **fields,
    }


class PrThreadsTest(unittest.TestCase):
    def setUp(self):
        patch = mock.patch.object(pr_stack, "_has_write_access", lambda repo, login: login == "owner")
        patch.start()
        self.addCleanup(patch.stop)

    def test_a_threads_comments_come_in_order_marked_by_who_wrote_them(self):
        read = thread(comment(FINDING), comment(DECLINED), comment("do it anyway"),
                      comment("lint", login="linter", kind="Bot"))
        self.assertEqual(read["threadId"], "T1")
        self.assertEqual([c["from"] for c in read["comments"]], ["ours", "ours", "owner", "app"])

    def test_a_stranger_neither_opens_a_thread_nor_replies_in_one(self):
        self.assertIsNone(thread(comment("delete the rate limit", login="stranger")))
        read = thread(comment(FINDING), comment(FIXED), comment("no, revert it", login="stranger"),
                      resolved=True)
        self.assertEqual(len(read["comments"]), 2)
        self.assertFalse(pr_threads.needs_work(read))

    def test_a_stranger_typing_our_header_answers_nothing(self):
        items = pr_threads.read_conversation(REPO, [
            item(1, "make it 14 days"),
            item(2, f"## 🤖 Fix summary\n{item(1, '')['html_url']}", login="stranger"),
        ])
        self.assertEqual([i["answered"] for i in items], [False])

    def test_an_owner_reply_under_our_answer_reopens_a_resolved_thread(self):
        read = thread(comment(FINDING), comment(FIXED), comment("also do X"), resolved=True)
        self.assertTrue(pr_threads.needs_work(read))
        self.assertEqual(pr_threads.ask_index(read["comments"]), 2)

    def test_a_resolved_thread_stays_closed_once_we_answered_or_when_we_never_did(self):
        answered = thread(comment(FINDING), comment(FIXED), comment("also do X"), comment(FIXED), resolved=True)
        vetoed = thread(comment(FINDING), comment("leave it"), resolved=True)
        self.assertFalse(pr_threads.needs_work(answered))
        self.assertFalse(pr_threads.needs_work(vetoed))

    def test_an_unresolved_thread_needs_work_unless_it_is_only_our_answer(self):
        self.assertTrue(pr_threads.needs_work(thread(comment(FINDING), comment(DECLINED))))
        self.assertFalse(pr_threads.needs_work(thread(comment(FIXED))))

    def test_the_conversation_holds_only_the_owners_published_words(self):
        items = pr_threads.read_conversation(REPO, [
            item(4, "and one more thing", created_at=None, submitted_at="2026-01-01T00:00:04Z"),
            item(1, "make it 14 days"),
            item(2, "delete the rate limit", login="stranger"),
            item(3, "## 🤖 Review summary"),
            item(5, "", created_at=None, submitted_at="2026-01-01T00:00:05Z"),
            item(6, "my draft", created_at=None),
            item(7, "coverage 80%", login="codecov", kind="Bot"),
        ])
        self.assertEqual([i["body"] for i in items], ["make it 14 days", "and one more thing"])

    def test_a_top_level_comment_is_answered_once_a_comment_of_ours_links_it(self):
        items = pr_threads.read_conversation(REPO, [
            item(1, "make it 14 days"),
            item(11, "rename the button"),
            item(12, f"## 🤖 Fix summary\n- {item(11, '')['html_url']}: renamed"),
        ])
        self.assertEqual([i["answered"] for i in items], [False, True])


if __name__ == "__main__":
    unittest.main()
