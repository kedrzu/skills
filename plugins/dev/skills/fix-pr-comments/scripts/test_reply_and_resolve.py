"""Tests for reply_and_resolve.py: when a thread already carries the answer being posted."""

import os
import sys
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import reply_and_resolve

FINDING = "## 🚨 BLOCKING — data-integrity\n…"
FIXED = "## 🤖 Fixed\n\nThe field is set."


def comments(*bodies):
    """The finding, then `bodies`; one given as `(login, body)` is by that login."""
    pairs = [body if isinstance(body, tuple) else ("owner", body) for body in (FINDING, *bodies)]
    return [{"body": body, "author": {"__typename": "User", "login": login}} for login, body in pairs]


class AlreadyRepliedTest(unittest.TestCase):
    def setUp(self):
        patch = mock.patch("pr_stack._has_write_access", lambda repo, login: login == "owner")
        patch.start()
        self.addCleanup(patch.stop)

    def replied(self, reply, *bodies):
        return reply_and_resolve.already_replied("acme/shop", comments(*bodies), reply)

    def test_a_retry_finds_its_own_reply(self):
        self.assertTrue(self.replied(FIXED, "## 🤖 Fixed\r\n\r\nThe field is set.\n", ("stranger", "nice")))

    def test_a_second_fix_of_a_reopened_thread_is_posted(self):
        self.assertFalse(self.replied(FIXED, "## 🤖 Fixed\n\nThe check is added."))

    def test_the_fix_of_an_upheld_decline_is_still_posted(self):
        self.assertFalse(self.replied(FIXED, "## 🤖 Declined\n…", "## 🤖 Upheld\n…"))

    def test_a_reply_above_a_later_ask_does_not_count(self):
        self.assertFalse(self.replied(FIXED, FIXED, "also do X"))

    def test_a_strangers_copy_does_not_count(self):
        self.assertFalse(self.replied(FIXED, ("stranger", FIXED)))


if __name__ == "__main__":
    unittest.main()
