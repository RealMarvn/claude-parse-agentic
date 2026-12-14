# SPEC: mutation-tested tests for sqlparse (Becker, Apel)

**Target code:** `sqlparse/filters/*.py` and `sqlparse/engine/statement_splitter.py`, upstream `7d5bbe3`, 1,081 lines.
**Judge:** mutmut 3.10.0. **Baseline (14.12.2026):** 1,588 mutants, 1,212 detected (killed or timeout) = **76.3 %**; 337 survived, 39 without any test.
**Goal:** halve the undetected non-equivalent mutants outside `right_margin.py` (see E4): from 333 to **≤ 166**, adding tests only.

## Acceptance criteria
Each one is a command or a number with a threshold. `python3 scripts/check_slice.py <slice>` runs AC-1 to AC-4.

| ID | Criterion | How it is checked |
|---|---|---|
| AC-1 | `sqlparse/` and all existing tests byte-identical to upstream `7d5bbe3`; new tests only in `tests/mutation/` | `python3 scripts/check_protected.py` exits 0 |
| AC-2 | Whole suite passes on Python 3.13 and 3.10 | `uv run --frozen --group dev [--python 3.10] pytest tests/` exits 0 |
| AC-3 | Per slice: every mutant is killed, timed out, or labelled `equivalent` in `labels/equivalent.csv` by a human | `check_slice.py`, "AC-3 ok" |
| AC-4 | Every new test names its oracle: docstring starts with `Oracle:` | `check_slice.py`, "AC-4 ok" |
| AC-5 | End of project: undetected non-equivalent mutants (without `right_margin.py`) ≤ 166; score reported with and without equivalent mutants | `./scripts/mut.sh run` + `export-cicd-stats` minus `labels/equivalent.csv` |
| AC-6 | Labelling agreement: both of us label the same random sample of 30 survivors independently; agreement ≥ 80 % (we also report Cohen's κ). Below that, we rewrite the labelling rules and label the sample again | `labels/sample_marvin.csv`, `labels/sample_apel.csv` (M2) |
| AC-7 | Share of agent tests kept is logged for every agent-proposed test using rules R1–R6 below | `labels/agent_tests.csv` (test, slice, kept/rejected, rule) |
| AC-8 | New tests add ≤ 5 s to the suite and pass `ruff check tests/mutation/` | pytest `--durations`, ruff |

## How we know an expected output is right (M0 feedback 1)
The mutant dying is not enough: a test that pins today's output can pin a bug. Oracle order, written into each test's docstring:

1. **Docs:** `docs/source/api.rst` (format options) and `docs/source/*.rst` examples, quoted.
2. **Hand-derived:** we derive the output from the SQL and the option's documented meaning and write one sentence why. The other partner reviews it.
3. **Second formatter or older sqlparse release:** only as a hint, never as the only oracle.

If today's output contradicts the oracle, we do not pin it: the test asserts the correct output under `xfail(strict=True)`, the case goes to `BUGS.md`, and the mutant stays open.

## Rules for rejecting an agent-written test (fixed before the first run; M0 feedback 2)
- **R1** it kills no mutant that was alive before (checked with `mut.sh run`); exception: an xfail(strict) test for a suspected bug (E3) is kept and logged as `kept (bug)`
- **R2** its expected value was copied from current output with no oracle, or the oracle is wrong
- **R3** it calls private methods (`_process_*`) where the public `sqlparse.format()`/`split()` path reaches the same code
- **R4** it is flaky, takes > 1 s, or depends on Python version or dict order
- **R5** it duplicates an existing test (same input and option)
- **R6** neither of us can say in one sentence which behaviour it checks

An agent test we edit before keeping counts as "kept after edit".

## Edge cases and expected results
- **E1 Equivalent mutant** (output identical for every input, e.g. a changed default that every caller overrides): both label it `equivalent` with a reason; it leaves the denominator and is listed in the report.
- **E2 Disagreement on a label:** the mutant counts as open (not equivalent) until we agree; it is included in AC-6.
- **E3 Today's output looks wrong:** xfail(strict) test + `BUGS.md` entry; the mutant stays open; sqlparse is not fixed (out of scope).
- **E4 `right_margin.py` is unfinished upstream** (`# FIXME: Doesn't work`; `format(right_margin=…)` raises `NotImplementedError`): its 43 mutants cannot be reached through the public API. Expected: excluded from the goal, reported separately, not labelled one by one.
- **E5 Timeout mutants** (18): count as detected, reported separately.
- **E6 Agent tries to change `sqlparse/` or an existing test:** the PreToolUse hook blocks it; if a change slips through Bash, the Stop hook and AC-1 fail. Nothing from that session is kept until AC-1 passes.
- **E7 A new test passes on 3.13 but fails on 3.10:** AC-2 fails; the test is fixed or rejected (R4).
- **E8 Boundary mutants** (`>` vs `>=` on `wrap_after`): need an input whose line length is exactly the limit; expected (our reading of `wrap_after` in the docs): wrap only when the limit is exceeded; both of us agree on the reading before the test is kept.
- **E9 `truncate_strings` length:** counted on the SQL value (escaped `''` = 1 character); truncated literals re-escape quotes and close with one `'`. Agreed by both (B2, B4).

## Out of scope
Changing or fixing sqlparse code; `right_margin.py` (see E4); lexer, grouping, keywords, `sql.py`; other mutation tools; an upstream pull request (end of maintenance since 1.11.2026); performance; PyPy; Python < 3.10.

## Slices
1. **Setup, permissions, hooks, baseline** (both, M1 ✔)
2. **`s1-case`**, CASE in `reindent.py`, thin slice (Marvin, M1): 59 mutants, 9 undetected
3. **Rest of `reindent.py` + `aligned_indent.py`** (`s2`–`s4`, Marvin, M2): 666 mutants, 98 undetected
4. **`p1-truncate`**, `TruncateStringFilter` in `tokens.py`, thin slice (Apel, M1): 23 mutants, 11 undetected
5. **Rest of `tokens`, `output`, `others`** (`p2`–`p3`, Apel, M2): 509 mutants, 102 undetected
6. **`statement_splitter.py`** (`p4`, both, split by function, M2): 288 mutants, 113 undetected, lowest score (60.8 %); shared because the M0 split was uneven (107 vs. 226 undetected)
7. **Agreement sample (AC-6), final run, report** (both, M2)
