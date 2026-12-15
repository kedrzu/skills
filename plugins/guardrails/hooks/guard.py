"""The runner shared by the guards of this plugin: hook input in, exit code out.

`run_tool_guard(check, seconds, what)` reads the PreToolUse hook input as JSON from stdin and calls
`check(data)` with the whole input under a `seconds` alarm. A returned reason is printed on stderr
and the call is refused (exit 2); `None` allows it (exit 0). Any exception allows it too, with a
`{"systemMessage": …}` warning on stdout naming `what` was being checked: a guard that crashes
must never block every call.

`run_guard(check, seconds, what)` is the same for a Bash guard: `check(command, cwd)` gets the
command line and the hook input's `cwd`, and is not called when there is no command string.
"""

from __future__ import annotations

import json
import signal
import sys
from typing import Callable


def _timeout(*_: object) -> None:
    raise TimeoutError("the command took too long to check")


def run_tool_guard(check: Callable[[dict], str | None], seconds: int, what: str) -> int:
    try:
        data = json.load(sys.stdin)
    except ValueError:
        return 0
    if not isinstance(data, dict):
        return 0
    if hasattr(signal, "SIGALRM"):
        signal.signal(signal.SIGALRM, _timeout)
        signal.alarm(seconds)
    try:
        found = check(data)
    except Exception as error:  # fail open: one odd input must not block every call
        message = f"guardrails: could not check this command for {what} ({error}); allowed it."
        print(json.dumps({"systemMessage": message}))
        return 0
    if found:
        print(found, file=sys.stderr)
        return 2
    return 0


def run_guard(check: Callable[[str, object], str | None], seconds: int, what: str) -> int:
    def check_command(data: dict) -> str | None:
        command = (data.get("tool_input") or {}).get("command")
        return check(command, data.get("cwd")) if isinstance(command, str) else None

    return run_tool_guard(check_command, seconds, what)
