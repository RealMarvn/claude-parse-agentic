"""Mutation tests for slice s1-case: ReindentFilter._process_case."""
import pytest

import sqlparse


def test_case_end_aligned_with_case_when_case_not_at_line_start():
    """Oracle: hand-derived; CASE layout as in upstream tests test_case/test_case2
    (WHEN/ELSE 4 columns right of CASE, END in the column of CASE). Here CASE
    starts at column 7 after "select ", so the whole block shifts by 7: WHEN at
    column 11, END at column 7.
    """
    sql = 'select case when a then b end'
    assert sqlparse.format(sql, reindent=True) == '\n'.join([
        'select case',
        '           when a then b',
        '       end',
    ])


def test_case_and_inside_when_is_indented_past_when_keyword():
    """Oracle: hand-derived; CASE layout as in upstream tests test_case/test_case2
    (WHEN 4 columns right of CASE, END in the column of CASE), plus the comment in
    ReindentFilter._process_case that lines inside a branch get an extra offset of
    len("when "). WHEN is at column 4, so the AND line starts at column 4 + 5 = 9,
    under "a".
    """
    sql = 'case when a and b then c end'
    assert sqlparse.format(sql, reindent=True) == '\n'.join([
        'case',
        '    when a',
        '         and b then c',
        'end',
    ])


def test_case_short_branch_stays_on_case_line_within_wrap_after():
    """Oracle: hand-derived by analogy. docs/source/api.rst documents wrap_after
    only for lists ("The column limit (in characters) for wrapping
    comma-separated lists."). We apply the same "wrap only when exceeded" reading
    to CASE, as agreed; END stays on its own line as in upstream tests
    test_case/test_case2. "case when a then b" is 18 characters, well below 25,
    so the branch is not wrapped.
    """
    sql = 'case when a then b end'
    assert sqlparse.format(sql, reindent=True, wrap_after=25) == '\n'.join([
        'case when a then b',
        'end',
    ])


def test_case_branch_wraps_when_case_line_exceeds_wrap_after():
    """Oracle: hand-derived by analogy. docs/source/api.rst documents wrap_after
    only for lists ("The column limit (in characters) for wrapping
    comma-separated lists."). We apply the same "wrap only when exceeded" reading
    to CASE, as agreed; layout (WHEN 4 columns right of CASE, END in the column
    of CASE) as in upstream tests test_case/test_case2. "case when a then b" is
    18 characters, more than 17, so the branch wraps; on its own line
    "    when a then b" is 17 characters and fits.
    """
    sql = 'case when a then b end'
    assert sqlparse.format(sql, reindent=True, wrap_after=17) == '\n'.join([
        'case',
        '    when a then b',
        'end',
    ])


def test_case_branch_does_not_wrap_one_below_wrap_after():
    """Oracle: hand-derived by analogy. docs/source/api.rst documents wrap_after
    only for lists ("The column limit (in characters) for wrapping
    comma-separated lists."). We apply the same "wrap only when exceeded" reading
    to CASE, as agreed; END stays on its own line as in upstream tests
    test_case/test_case2. "case when a then b" is 18 characters, which does not
    exceed 19, so the branch is not wrapped.
    """
    sql = 'case when a then b end'
    assert sqlparse.format(sql, reindent=True, wrap_after=19) == '\n'.join([
        'case when a then b',
        'end',
    ])


@pytest.mark.xfail(strict=True, reason=(
    "suspected bug: _process_case counts the whitespace before END in end_pos, "
    "so a branch whose line is exactly wrap_after characters long is wrapped"))
def test_case_branch_does_not_wrap_at_exactly_wrap_after():
    """Oracle: hand-derived by analogy. docs/source/api.rst documents wrap_after
    only for lists ("The column limit (in characters) for wrapping
    comma-separated lists."). We apply the same "wrap only when exceeded" reading
    to CASE, as agreed; END stays on its own line as in upstream tests
    test_case/test_case2. "case when a then b" is exactly 18 characters, which
    does not exceed 18, so the branch is not wrapped.
    """
    sql = 'case when a then b end'
    assert sqlparse.format(sql, reindent=True, wrap_after=18) == '\n'.join([
        'case when a then b',
        'end',
    ])
