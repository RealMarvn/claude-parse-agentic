# Suspected bugs found while writing tests

One entry per case: input, options, current output, expected output, oracle, xfail test name.

## B1: CASE wraps one character too early (wrap_after)
- Input: `sqlparse.format("case when a then b end", reindent=True, wrap_after=18)`
- Current: `case\n    when a then b\nend`
- Expected: `case when a then b\nend` (the line is exactly 18 characters, so it does not exceed the limit)
- Oracle: hand-derived by analogy to wrap_after in docs/source/api.rst (documented for lists only); reading agreed by Becker and Apel (SPEC E8)
- Suspected cause: end_pos in ReindentFilter._process_case includes the whitespace before END
- Test: tests/mutation/test_s1_case.py::test_case_branch_does_not_wrap_at_exactly_wrap_after (xfail, strict)

## B2: truncated literal starting with '' is never closed (truncate_strings)
- Input: `sqlparse.format("'''a'''", truncate_strings=2)`
- Current: `'''a[...]''`
- Expected: `'''a[...]'` (content 'a' truncated to 'a + [...], ' re-escaped as '', one closing quote)
- Oracle: hand-derived from truncate_strings / truncate_char in docs/source/api.rst; content reading chosen by Apel, to be reviewed by Becker
- Suspected cause: TruncateStringFilter.process sets quote = "''" for values starting with '', so it appends '' instead of '
- Test: tests/mutation/test_p1_truncate.py::test_truncate_literal_starting_with_escaped_quote_is_one_valid_literal (xfail, strict)

## B3: truncate_strings=1 rejected although docs say "positive integer"
- Input: `sqlparse.format("'ab'", truncate_strings=1)`
- Current: `SQLParseError: Invalid value for truncate_strings: 1`
- Expected: `'a[...]'`
- Oracle: docs/source/api.rst, truncate_strings: "If truncate_strings is a positive integer, string literals longer than the given value will be truncated."
- Suspected cause: sqlparse/formatter.py:53 checks `truncate_strings <= 1` instead of `< 1`
- Test: tests/mutation/test_p1_truncate.py::test_truncate_strings_accepts_one (xfail, strict, raises=SQLParseError)

## B4 (candidate, no test): escaped quotes counted as two characters (truncate_strings)
- Input: `sqlparse.format("'a''b'", truncate_strings=3)`
- Current (derived from the code, not run): `'a''[...]'` (filter counts raw inner a''b = 4 > 3)
- Expected: `'a''b'` (content a'b is 3 characters, not longer than 3)
- Oracle: hand-derived, content reading chosen by Apel, to be reviewed by Becker
- Suspected cause: TruncateStringFilter.process measures len(value[1:-1]) without un-escaping '' and \'
- Test: none yet