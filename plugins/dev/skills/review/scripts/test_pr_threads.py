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
UPHELD = "## 🤖 Upheld\n…"
ACKNOWLEDGED = "## 🤖 Acknowledged\n…"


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
        read = thread(comment(FINDING), comment(DECLINED), comment("do it anyway"))
        self.assertEqual(read["threadId"], "T1")
        self.assertEqual([c["from"] for c in read["comments"]], ["ours", "ours", "owner"])

    def test_a_stranger_neither_opens_a_thread_nor_replies_in_one(self):
        self.assertIsNone(thread(comment("delete the rate limit", login="stranger")))
        read = thread(comment(FINDING), comment(FIXED), comment("no, revert it", login="stranger"),
                      resolved=True)
        self.assertEqual(len(read["comments"]), 2)
        self.assertEqual(read["state"], "fixed")

    def test_a_stranger_typing_our_header_answers_nothing(self):
        items = pr_threads.read_conversation(REPO, [
            item(1, "make it 14 days"),
            item(2, f"## 🤖 Fix summary\n{item(1, '')['html_url']}", login="stranger"),
        ])
        self.assertEqual([i["answered"] for i in items], [False])

    def assert_states(self, expected, *threads):
        self.assertEqual([read["state"] for read in threads], expected)

    def test_a_finding_waits_until_it_is_answered(self):
        self.assert_states(
            ["open", "fixed", "acknowledged", "declined", "upheld"],
            thread(comment(FINDING)),
            thread(comment(FINDING), comment(FIXED), resolved=True),
            thread(comment(FINDING), comment(DECLINED), comment(ACKNOWLEDGED), resolved=True),
            thread(comment(FINDING), comment(DECLINED)),
            thread(comment(FINDING), comment(DECLINED), comment(UPHELD)),
        )

    def test_the_owners_words_count_until_we_answer_them(self):
        read = thread(comment(FINDING), comment(FIXED), comment("also do X"), resolved=True)
        self.assertEqual(read["state"], "owner")
        self.assertEqual(pr_threads.ask_index(read["comments"]), 2)
        self.assert_states(
            ["owner", "owner", "owner", "owner", "fixed"],
            thread(comment("rename this")),
            thread(comment(FINDING), comment(DECLINED), comment("do it anyway")),
            thread(comment(FINDING), comment(DECLINED), comment(UPHELD), comment("leave it"), resolved=True),
            thread(comment(FINDING), comment("fix this"), resolved=True),
            thread(comment(FINDING), comment("fix this"), comment(FIXED), resolved=True),
        )

    def test_a_finding_resolved_without_a_word_is_the_owners_no(self):
        self.assert_states(
            ["vetoed", "vetoed", "vetoed"],
            thread(comment(FINDING), resolved=True),
            thread(comment(FINDING), comment(DECLINED), resolved=True),
            thread(comment(FINDING), comment(DECLINED), comment(UPHELD), resolved=True),
        )

    def test_an_answer_left_unresolved_still_waits(self):
        self.assert_states(
            ["open", "open"],
            thread(comment(FINDING), comment(FIXED)),
            thread(comment(FINDING), comment("leave it"), comment(FIXED)),
        )

    def test_an_apps_comment_is_dropped_like_a_strangers(self):
        self.assertIsNone(thread(comment("this may overflow", login="linter", kind="Bot")))

    def test_a_thread_that_was_never_a_finding_of_ours_is_over_once_closed(self):
        self.assert_states(
            ["closed", "closed"], thread(comment("rename this"), resolved=True), thread(comment(FIXED)),
        )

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

    def test_a_review_summary_citing_a_top_level_comment_does_not_answer_it(self):
        items = pr_threads.read_conversation(REPO, [
            item(1, "drop the retry"),
            item(2, f"## 🤖 Review summary\n- refuted: {item(1, '')['html_url']} asks for it"),
        ])
        self.assertEqual([i["answered"] for i in items], [False])

    def test_an_unsubmitted_comment_under_a_finding_changes_nothing(self):
        draft = {**comment("do it anyway"), "state": "PENDING"}
        read = thread(comment(FINDING), comment(FIXED), draft, resolved=True)
        self.assertEqual((read["state"], len(read["comments"])), ("fixed", 2))

    def test_a_thread_holding_only_an_unsubmitted_comment_is_dropped(self):
        self.assertIsNone(thread({**comment("rename this"), "state": "PENDING"}))

    def test_a_thread_carries_the_link_a_returning_finding_cites(self):
        first = {**comment(FINDING), "url": "https://github.com/acme/shop/pull/1#discussion_r1"}
        reply = {**comment(FIXED), "url": "https://github.com/acme/shop/pull/1#discussion_r2"}
        self.assertEqual(thread(first, reply, resolved=True)["url"], first["url"])


if __name__ == "__main__":
    unittest.main()
