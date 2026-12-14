#!/usr/bin/env python3
"""PreToolUse hook: the agent may add tests, never change the code under test.

Reads the hook event from stdin. Exit 0 lets the tool call through,
exit 2 blocks it and shows stderr to the agent.

File tools (Edit, Write, MultiEdit, NotebookEdit): only paths under
tests/mutation/ may be written.

Bash: blocks commands that push, fetch from the network, install packages,
apply a mutant to the source (`mutmut apply`), or write to a protected path.
The Bash check is best-effort text matching; scripts/check_protected.py
(Stop hook and acceptance check) is the backstop.
"""
import json
import os
import re
import sys

WRITABLE = ("tests/mutation/",)

PROTECTED = (
    r"sqlparse/",
    r"tests/(?!mutation/)",
    r"\.claude/",
    r"labels/",
    r"pyproject\.toml",
    r"uv\.lock",
    r"SPEC\.md",
    r"M1\.md",
    r"BUGS\.md",
    r"README\.md",
    r"PERMISSIONS\.md",
    r"CLAUDE\.md",
    r"AGENTS\.md",
)

BASH_BLOCK = [
    (r"\bgit\b[^|;&]*\bpush\b", "git push is for humans"),
    (r"\b(curl|wget|nc|ssh|scp)\b", "no network tools; the agent works offline"),
    (r"\b(pip|pip3)\s+install\b|\buv\s+(pip|add|remove)\b",
     "no new packages; dependencies are pinned in uv.lock"),
    (r"\bmutmut\s+apply\b", "mutmut apply writes a mutant into sqlparse/"),
    (r"--no-verify\b", "do not skip git hooks"),
    (r"\bgit\s+(reset\s+--hard|clean\s+-[a-z]*f|checkout\s+--?\s|restore\b)",
     "no destructive git commands"),
]

WRITE_CMDS = re.compile(r"(\bsed\s+(-[a-zA-Z]*\s+)*-i|\btee\b|\bmv\b|\bcp\b|\brm\b|"
                        r"\btruncate\b|\bpatch\b|\bgit\s+apply\b|\bchmod\b|\bln\b|"
                        r"\bperl\s+-[a-z]*i)")
REDIRECT = re.compile(r"(?<![0-9&])>>?\s*['\"]?([^\s'\";|&]+)")
PROTECTED_RE = re.compile("|".join(PROTECTED))


def writes_protected(cmd: str) -> bool:
    # output redirection into a protected file
    for target in REDIRECT.findall(cmd):
        if PROTECTED_RE.search(target):
            return True
    # a writing command whose segment names a protected path
    for seg in re.split(r"&&|\|\||;|\|", cmd):
        if WRITE_CMDS.search(seg) and PROTECTED_RE.search(seg):
            return True
    # inline scripts that open files themselves
    # (reading is fine; only flag write-like calls)
    return bool(
        re.search(r"\bpython3?\s+-c\b|\bpython3?\s+-\s*<<", cmd)
        and re.search(r"open\([^)]*,\s*['\"]?[wax+]|\.write\(|write_text|write_bytes|"
                      r"unlink|rename|os\.remove|rmtree|shutil\.(copy|move)", cmd)
        and PROTECTED_RE.search(cmd)
    )


def block(msg: str) -> None:
    print(f"BLOCKED by .claude/hooks/guard.py: {msg}", file=sys.stderr)
    sys.exit(2)


def rel(path: str, root: str) -> str:
    full = os.path.realpath(os.path.join(root, path))
    return os.path.relpath(full, os.path.realpath(root)).replace(os.sep, "/")


def main() -> None:
    event = json.load(sys.stdin)
    tool = event.get("tool_name", "")
    inp = event.get("tool_input", {}) or {}
    root = os.environ.get("CLAUDE_PROJECT_DIR") or event.get("cwd") or os.getcwd()

    if tool in ("Edit", "Write", "MultiEdit", "NotebookEdit"):
        path = inp.get("file_path") or inp.get("notebook_path") or ""
        r = rel(path, root)
        if r.startswith("..") or not r.startswith(WRITABLE):
            block(f"{tool} on '{r}'. The agent may only write under "
                  f"{', '.join(WRITABLE)} (new tests). Source and existing "
                  f"tests stay unchanged; ask the human if you think they must change.")
        sys.exit(0)

    if tool == "Bash":
        cmd = inp.get("command", "")
        for pattern, why in BASH_BLOCK:
            if re.search(pattern, cmd):
                block(f"'{cmd}': {why}.")
        if writes_protected(cmd):
            block(f"'{cmd}' looks like it writes to a protected path. "
                  f"Only tests/mutation/ is writable.")
        sys.exit(0)

    sys.exit(0)


if __name__ == "__main__":
    main()
