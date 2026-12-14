#!/usr/bin/env python3
"""Executable acceptance check for one slice (see SPEC.md, AC-1 to AC-4).

    python3 scripts/check_slice.py s1-case

AC-1  sqlparse/ and existing tests unchanged (scripts/check_protected.py)
AC-2  the whole test suite passes on Python 3.13 and 3.10
AC-3  every mutant of the slice is killed, or labelled `equivalent`
      by a human in labels/equivalent.csv
AC-4  there is at least one test, and every test function in tests/mutation/ names its oracle: its
      docstring starts with "Oracle:" (quoted docs or hand-derived; a second
      formatter only in addition)

Exit 0 only if all four hold. Prints the slice's mutation score with and
without the labelled equivalent mutants.
"""
import ast
import csv
import os
import pathlib
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
R = "sqlparse.filters.reindent.xǁReindentFilterǁ"
A = "sqlparse.filters.aligned_indent.xǁAlignedIndentFilterǁ"

SLICES = {
    # Marvin: reindent.py + aligned_indent.py
    "s1-case": [R + "_process_case*"],
    "s2-identifierlist": [R + "_process_identifierlist*"],
    "s3-reindent-rest": [R + "*"],
    "s4-aligned": [A + "*"],
    # Partner: output.py, others.py, tokens.py, statement_splitter.py
    # (right_margin.py is excluded: unfinished upstream, raises NotImplementedError)
    "p1-truncate": ["sqlparse.filters.tokens.xǁTruncateStringFilterǁ*"],
    "p2-output": ["sqlparse.filters.output.*"],
    "p3-others-tokens": ["sqlparse.filters.others.*", "sqlparse.filters.tokens.*"],
    "p4-splitter": ["sqlparse.engine.statement_splitter.*"],
}
DETECTED = {"killed", "timeout"}


def run(cmd: list[str], **kw) -> subprocess.CompletedProcess:
    return subprocess.run(cmd, cwd=ROOT, text=True, capture_output=True, **kw)


def ac1() -> bool:
    r = run([sys.executable, "scripts/check_protected.py"])
    print(r.stdout.strip())
    return r.returncode == 0


def ac2() -> bool:
    ok = True
    for py in ("3.13", "3.10"):
        r = run(["uv", "run", "--offline", "--frozen", "--group", "dev", "--python", py, "pytest", "tests/", "-q"],
                env={**os.environ, "UV_PYTHON_DOWNLOADS": "never"})
        last = (r.stdout.strip().splitlines() or r.stderr.strip().splitlines() or ["(no output)"])[-1]
        if r.returncode != 0 and "Python downloads are set to 'never'" in r.stdout + r.stderr:
            last = f"Python {py} not installed; run `uv python install {py}` outside the agent"
        print(f"AC-2 [{py}] {'ok' if r.returncode == 0 else 'FAILED'}: {last}")
        ok = ok and r.returncode == 0
    return ok


def ac3(patterns: list[str]) -> bool:
    run(["./scripts/mut.sh", "run", *patterns])
    r = run(["./scripts/mut.sh", "results", "--all", "true"])
    status = {}
    for line in r.stdout.splitlines():
        if ":" not in line:
            continue
        name, st = line.strip().rsplit(":", 1)
        if any(_match(name, p) for p in patterns):
            status[name] = st.strip()
    labels = {}
    lf = ROOT / "labels" / "equivalent.csv"
    if lf.exists():
        with lf.open() as f:
            labels = {row["mutant"]: row["label"] for row in csv.DictReader(f)}
    total = len(status)
    detected = sum(st in DETECTED for st in status.values())
    equiv = [n for n, st in status.items() if st not in DETECTED and labels.get(n) == "equivalent"]
    open_ = [n for n, st in status.items() if st not in DETECTED and n not in equiv]
    if total == 0:
        print("AC-3 FAILED: no mutants matched the slice")
        return False
    print(f"AC-3 score: {detected}/{total} = {detected / total:.1%} "
          f"(without {len(equiv)} equivalent: {detected}/{total - len(equiv)} = "
          f"{detected / max(total - len(equiv), 1):.1%})")
    for n in open_:
        print(f"  open: {n} [{status[n]}]")
    print(f"AC-3 {'ok' if not open_ else 'FAILED'}: {len(open_)} survivors neither killed nor labelled")
    return not open_


def _match(name: str, pattern: str) -> bool:
    import fnmatch
    return fnmatch.fnmatchcase(name, pattern)


def ac4() -> bool:
    missing = []
    count = 0
    for path in sorted((ROOT / "tests" / "mutation").glob("test_*.py")):
        tree = ast.parse(path.read_text())
        for node in ast.walk(tree):
            if isinstance(node, ast.FunctionDef) and node.name.startswith("test"):
                count += 1
                doc = ast.get_docstring(node) or ""
                if not doc.startswith("Oracle:"):
                    missing.append(f"{path.relative_to(ROOT)}::{node.name}")
    for m in missing:
        print(f"  no oracle: {m}")
    if count == 0:
        print("AC-4 FAILED: no test functions in tests/mutation/ yet")
        return False
    print(f"AC-4 {'ok' if not missing else 'FAILED'}: {len(missing)} of {count} tests without 'Oracle:' docstring")
    return not missing


def main() -> int:
    if len(sys.argv) != 2 or sys.argv[1] not in SLICES:
        print(f"usage: check_slice.py {{{','.join(SLICES)}}}")
        return 2
    results = [ac1(), ac2(), ac3(SLICES[sys.argv[1]]), ac4()]
    print("SLICE PASSED" if all(results) else "SLICE NOT DONE")
    return 0 if all(results) else 1


if __name__ == "__main__":
    sys.exit(main())
