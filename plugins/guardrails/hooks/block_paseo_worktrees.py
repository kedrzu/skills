#!/usr/bin/env python3
"""PreToolUse guard for Bash, EnterWorktree and Agent: in a session Paseo runs, refuse a git worktree
created behind Paseo's back.

A worktree made with `git worktree add`, Claude Code's `EnterWorktree` tool or a subagent started
with `isolation: "worktree"` lands outside Paseo's worktrees and never becomes a workspace, so the
user cannot see or reach the work in Paseo. The agent is told to create it through Paseo instead.

Blocked (exit 2, the reason goes back to the agent): `git … worktree add` wherever `shellparse.walk`
reaches (chains, wrappers, `bash -c`, `eval`), with git's global options before the subcommand
(`-C dir`, `-c k=v`, `--git-dir=…`); the `EnterWorktree` tool when it creates a worktree; the `Agent`
tool with `isolation: "worktree"`. Other `git worktree` subcommands pass, and so does `EnterWorktree`
with `path`, which only switches into a worktree that already exists.

Active only when `PASEO_AGENT_ID` is set, and the `paseo_worktrees` plugin option is not off
(`CLAUDE_PLUGIN_OPTION_PASEO_WORKTREES` = `false`, `0`, `off` or `no`; unset counts as on).
Anything it cannot parse is allowed with a warning.
"""

from __future__ import annotations

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from guard import run_tool_guard  # noqa: E402
from shellparse import program, skip_options, walk  # noqa: E402

OPTION = "CLAUDE_PLUGIN_OPTION_PASEO_WORKTREES"
OFF = {"false", "0", "off", "no"}
GIT_VALUE_OPTIONS = {"-C", "-c", "--git-dir", "--work-tree", "--namespace", "--exec-path", "--super-prefix",
                     "--config-env"}


def active() -> bool:
    return bool(os.environ.get("PASEO_AGENT_ID")) and os.environ.get(OPTION, "").strip().lower() not in OFF


def refusal(what: str) -> str:
    return (
        f"Blocked by the guardrails plugin: {what} would create a git worktree that Paseo does not know "
        "about, so the work would be invisible in Paseo. "
        "Create the worktree through Paseo instead, so it shows up as a workspace:\n"
        "- `mcp__paseo__create_workspace` with `isolation: \"worktree\"` (and `branchName`, `baseBranch`, "
        "`title`), then `mcp__paseo__create_agent` with its `workspaceId` to run an agent there;\n"
        "- without the MCP tools: `paseo worktree create --mode branch-off --new-branch <name>`, or "
        "`paseo run --new-workspace worktree …`."
    )


def worktree_add(words: list[str], _cwd: object, _cmd: object) -> str | None:
    """The visitor: the reason to refuse `words` when it is `git … worktree add`, or None."""
    if program(words[0]) != "git":
        return None
    rest = skip_options(words[1:], GIT_VALUE_OPTIONS)
    return refusal("`git worktree add`") if rest[:2] == ["worktree", "add"] else None


def check(data: dict) -> str | None:
    if not active():
        return None
    tool, tool_input = data.get("tool_name"), data.get("tool_input") or {}
    if tool == "Bash":
        command = tool_input.get("command")
        return walk(command, worktree_add) if isinstance(command, str) else None
    if tool == "EnterWorktree" and not tool_input.get("path"):
        return refusal("`EnterWorktree`")
    if tool == "Agent" and tool_input.get("isolation") == "worktree":
        return refusal('a subagent with `isolation: "worktree"`')
    return None


def main() -> int:
    return run_tool_guard(check, 5, "native git worktree creation")


if __name__ == "__main__":
    sys.exit(main())
