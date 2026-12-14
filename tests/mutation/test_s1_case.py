"""Mutation tests for slice s1-case: ReindentFilter._process_case."""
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
