# Suspected bugs found while writing tests

One entry per case: input, options, current output, expected output, oracle, xfail test name.

## B1: CASE wraps one character too early (wrap_after)
- Input: `sqlparse.format("case when a then b end", reindent=True, wrap_after=18)`
- Current: `case\n    when a then b\nend`
- Expected: `case when a then b\nend` (the line is exactly 18 characters, so it does not exceed the limit)
- Oracle: hand-derived by analogy to wrap_after in docs/source/api.rst (documented for lists only); reading agreed by Becker and Apel (SPEC E8)
- Suspected cause: end_pos in ReindentFilter._process_case includes the whitespace before END
- Test: tests/mutation/test_s1_case.py::test_case_branch_does_not_wrap_at_exactly_wrap_after (xfail, strict)
