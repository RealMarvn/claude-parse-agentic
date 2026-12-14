@AGENTS.md

# Our project: mutation-tested tests for sqlparse (Becker, Apel)

The text above comes from upstream sqlparse. The rules below are ours and win
where they differ.

## Goal
Kill surviving mutmut mutants in `sqlparse/filters/` and
`sqlparse/engine/statement_splitter.py` by adding tests. See SPEC.md.

## Hard rules
- You may only create or edit files under `tests/mutation/`. Never change
  `sqlparse/`, existing tests, `tests/files/`, `.claude/`, `scripts/`,
  `labels/`, `pyproject.toml`, `uv.lock` or SPEC.md. A hook enforces this;
  if it blocks you, stop and tell the human instead of finding another way.
- Do not label mutants as equivalent. Only humans write `labels/`. If you
  think a mutant is equivalent, say so and explain why; then move on.
- Never run `make test` (it downloads five Python versions). Use:
  `uv run --frozen --group dev pytest tests/ -q`
- No network, no new packages.

## Writing a test
1. Look at the mutant: `./scripts/mut.sh show <mutant-name>`.
2. Work out the CORRECT output by hand from the SQL and the docs in
   `docs/source/`, not by running `sqlparse.format()` and pasting what it
   prints. If today's output looks wrong, do not pin it: write the test with
   the output you believe is correct, mark it `@pytest.mark.xfail(strict=True,
   reason="suspected bug: ...")` and tell the human.
3. Every test function starts with a docstring `Oracle: <docs section | hand-derived: why | second formatter>`.
   `scripts/check_slice.py` fails without it.
4. One behaviour per test, small inputs, no snapshot of a whole file.
5. Check the mutant dies: `./scripts/mut.sh run "<mutant-name-or-glob>"`.

## Done for a slice
`python3 scripts/check_slice.py <slice>` prints `SLICE PASSED`.
