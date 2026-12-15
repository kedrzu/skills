"""Tests for block_paseo_worktrees.py: hook input in, block or allow out. Nothing here runs git.

Every run gets an explicit environment with the Paseo variables and the plugin option removed, so
the tests pass the same inside a Paseo session and outside one.
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
import unittest
from pathlib import Path

HOOK = Path(__file__).parent / "block_paseo_worktrees.py"
OPTION = "CLAUDE_PLUGIN_OPTION_PASEO_WORKTREES"
PASEO = {"PASEO_AGENT_ID": "agent-1"}


def environment(extra: dict[str, str]) -> dict[str, str]:
    env = {k: v for k, v in os.environ.items() if not k.startswith("PASEO_") and k != OPTION}
    return {**env, **extra}


def run(payload: object, env: dict[str, str] | None = None) -> tuple[int, str, str]:
    raw = payload if isinstance(payload, str) else json.dumps(payload)
    proc = subprocess.run([sys.executable, "-I", str(HOOK)], input=raw, capture_output=True, text=True,
                          timeout=10, env=environment(PASEO if env is None else env))
    return proc.returncode, proc.stdout, proc.stderr


def bash(command: str) -> dict:
    return {"tool_name": "Bash", "tool_input": {"command": command}, "cwd": "/tmp"}


def agent(**tool_input: str) -> dict:
    return {"tool_name": "Agent", "tool_input": {"description": "d", "prompt": "p", **tool_input}}


ENTER = {"tool_name": "EnterWorktree", "tool_input": {"name": "x"}}
BLOCKED_COMMANDS = [
    "git worktree add ../x", "cd r && git -C r worktree add -b b ../x", "bash -c 'git worktree add x'",
    "timeout 9 git worktree add x", "git -c core.x=1 worktree add x", "git --git-dir=.git --work-tree . worktree add x",
    "/usr/bin/git worktree add x", "FOO=1 git worktree add x", "echo ok; git worktree add --detach x HEAD",
    "eval 'git worktree add x'",
]


class BlockedTests(unittest.TestCase):
    def assertBlocked(self, payload: dict, env: dict[str, str] | None = None) -> None:
        code, _, err = run(payload, env)
        self.assertEqual(code, 2, payload)
        self.assertIn("Blocked by the guardrails plugin", err)
        self.assertIn("mcp__paseo__create_workspace", err)
        self.assertIn("mcp__paseo__create_agent", err)
        self.assertIn("paseo worktree create", err)

    def test_git_worktree_add(self):
        for command in BLOCKED_COMMANDS:
            with self.subTest(command=command):
                self.assertBlocked(bash(command))

    def test_enter_worktree(self):
        self.assertBlocked(ENTER)
        self.assertBlocked({"tool_name": "EnterWorktree", "tool_input": {}})

    def test_agent_with_worktree_isolation(self):
        self.assertBlocked(agent(isolation="worktree"))

    def test_option_on(self):
        for value in ["true", "1", "", "yes", "TRUE"]:
            with self.subTest(value=value):
                self.assertBlocked(ENTER, {**PASEO, OPTION: value})

    def test_message_does_not_name_the_switch(self):
        _, _, err = run(ENTER)
        self.assertNotIn(OPTION, err)
        self.assertNotIn("paseo_worktrees", err)


class AllowedTests(unittest.TestCase):
    def assertAllowed(self, payload: object, env: dict[str, str] | None = None) -> None:
        code, _, err = run(payload, env)
        self.assertEqual(code, 0, payload)
        self.assertEqual(err, "")

    def test_outside_paseo(self):
        for env in [{}, {"PASEO_AGENT_ID": ""}, {"PASEO_WORKSPACE_ID": "w"}]:
            for payload in [bash("git worktree add x"), ENTER, agent(isolation="worktree")]:
                with self.subTest(env=env, payload=payload):
                    self.assertAllowed(payload, env)

    def test_option_off(self):
        for value in ["false", "0", "OFF", " no ", "False"]:
            for payload in [bash("git worktree add x"), ENTER, agent(isolation="worktree")]:
                with self.subTest(value=value, payload=payload):
                    self.assertAllowed(payload, {**PASEO, OPTION: value})

    def test_enter_existing_worktree(self):
        self.assertAllowed({"tool_name": "EnterWorktree", "tool_input": {"path": "/some/worktree"}})

    def test_agent_without_worktree_isolation(self):
        self.assertAllowed(agent())
        self.assertAllowed(agent(isolation="remote"))

    def test_other_commands(self):
        for command in [
            "git worktree list", "git worktree remove x", "git worktree prune", "git worktree move a b",
            "git worktree lock x", "git log --grep 'worktree add'", "echo git worktree add",
            "git commit -m 'block git worktree add'", "grep -r 'git worktree add' .", "git add worktree",
            "paseo worktree create --mode branch-off --new-branch b", "git status",
        ]:
            with self.subTest(command=command):
                self.assertAllowed(bash(command))

    def test_other_tools(self):
        self.assertAllowed({"tool_name": "Read", "tool_input": {"file_path": "/x"}})

    def test_malformed_input(self):
        for payload in ["not json", "[]", {"tool_name": "Bash"}, {"tool_name": "Bash", "tool_input": {}},
                        {"tool_name": "Agent"}]:
            with self.subTest(payload=payload):
                self.assertAllowed(payload)

    def test_odd_input_fails_open(self):
        code, out, _ = run({"tool_name": "Bash", "tool_input": "git worktree add x"})
        self.assertEqual(code, 0)
        self.assertIn("systemMessage", out)
        code, out, _ = run(bash("git worktree add 'x"))
        self.assertEqual(code, 0)
        self.assertIn("systemMessage", out)


if __name__ == "__main__":
    unittest.main()
