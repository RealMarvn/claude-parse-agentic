#!/usr/bin/env python3
"""Acceptance check AC-1: the code under test and the existing tests are unchanged.

Compares the working tree (including untracked files) with the upstream
commit we forked from. Every path under sqlparse/ and tests/ must be
byte-identical, except new files under tests/mutation/.

Usage:
    python3 scripts/check_protected.py            # exit 0 = ok, 1 = violation
    python3 scripts/check_protected.py --hook     # as Claude Code Stop hook

As a Stop hook it exits 2 once (the agent is sent back with the list of
violations and told to report them to the human); on the second stop it
lets the agent stop so the session cannot loop.
"""
import json
import subprocess
import sys

UPSTREAM = "7d5bbe37a381913c2e86c135833ce4329c642cd0"  # andialbrecht/sqlparse, 2026-11-30
PROTECTED = ("sqlparse/", "tests/")
ALLOWED = ("tests/mutation/",)


def git(*args: str) -> list[str]:
    out = subprocess.run(["git", *args], capture_output=True, text=True, check=True)
    return [line for line in out.stdout.splitlines() if line]


def violations() -> list[str]:
    changed = git("diff", "--name-only", UPSTREAM, "--", *PROTECTED)
    untracked = git("ls-files", "--others", "--exclude-standard", "--", *PROTECTED)
    return sorted(p for p in set(changed + untracked) if not p.startswith(ALLOWED))


def main() -> int:
    hook = "--hook" in sys.argv
    event = json.load(sys.stdin) if hook else {}
    bad = violations()
    if not bad:
        if not hook:
            print(f"AC-1 ok: sqlparse/ and existing tests identical to {UPSTREAM[:7]}")
        return 0
    msg = ("Protected files differ from upstream " + UPSTREAM[:7] + ":\n  "
           + "\n  ".join(bad)
           + "\nDo not try to fix this yourself. Stop and tell the human which "
             "files changed and why.")
    if hook:
        if event.get("stop_hook_active"):
            return 0
        print(msg, file=sys.stderr)
        return 2
    print("AC-1 FAILED. " + msg)
    return 1


if __name__ == "__main__":
    sys.exit(main())
