import pytest

import sqlparse
from sqlparse.exceptions import SQLParseError


def test_truncate_leaves_empty_string_literal_unchanged():
    """Oracle: docs/source/api.rst, truncate_strings: "If truncate_strings is a
    positive integer, string literals longer than the given value will be
    truncated." Hand-derived: the empty literal '' has length 0, which is not
    longer than 2, so the output equals the input."""
    assert sqlparse.format("''", truncate_strings=2) == "''"


def test_truncate_counts_escaped_quote_as_one_character():
    """Oracle: docs/source/api.rst, truncate_strings: "If truncate_strings is a
    positive integer, string literals longer than the given value will be
    truncated." Hand-derived, content reading (chosen by Apel, to be reviewed
    by Becker): an escaped '' counts as one character, so the content of
    '''a''' is 'a' (3 characters), which is not longer than 3, and the output
    equals the input."""
    assert sqlparse.format("'''a'''", truncate_strings=3) == "'''a'''"


def test_truncate_literal_starting_with_escaped_quote_keeps_prefix():
    """Oracle: docs/source/api.rst, truncate_strings: "string literals longer
    than the given value will be truncated." and truncate_char (default:
    "[...]"): "this value will be append to the truncated string."
    Hand-derived, content reading (chosen by Apel, to be reviewed by Becker):
    the content of '''a''' is 'a' (3 characters), longer than 2; its first 2
    characters 'a plus [...], with ' re-escaped as '' and wrapped in single
    quotes, give '''a[...]'. Only this prefix is asserted, because the current
    output adds one more quote (see the xfail test below)."""
    out = sqlparse.format("'''a'''", truncate_strings=2)
    assert out.startswith("'''a[...]'")


@pytest.mark.xfail(strict=True, reason=(
    "suspected bug: TruncateStringFilter wraps a truncated literal that starts "
    "with '' in '' on both sides, so it ends with an escaped quote and is "
    "never closed"))
def test_truncate_literal_starting_with_escaped_quote_is_one_valid_literal():
    """Oracle: docs/source/api.rst, truncate_strings: "string literals longer
    than the given value will be truncated." and truncate_char (default:
    "[...]"): "this value will be append to the truncated string."
    Hand-derived, content reading (chosen by Apel, to be reviewed by Becker):
    content 'a' (3) is longer than 2; first 2 characters 'a plus [...] give
    'a[...]; re-escaping ' as '' and wrapping in single quotes gives
    '''a[...]', read as: open ', escaped '', a[...], close '.
    """
    assert sqlparse.format("'''a'''", truncate_strings=2) == "'''a[...]'"


def test_truncate_keeps_first_n_characters_of_content():
    """Oracle: docs/source/api.rst, truncate_strings: "string literals longer
    than the given value will be truncated." and truncate_char (default:
    "[...]"): "this value will be append to the truncated string."
    Hand-derived: the content of 'abc' is abc (3 characters), longer than 2;
    its first 2 characters ab plus [...], wrapped in quotes, give 'ab[...]'.
    """
    assert sqlparse.format("'abc'", truncate_strings=2) == "'ab[...]'"


def test_truncate_leaves_literal_of_exactly_n_characters_unchanged():
    """Oracle: docs/source/api.rst, truncate_strings: "string literals longer
    than the given value will be truncated." Hand-derived: the content of 'ab'
    is ab (2 characters), which is not longer than 2, so the output equals the
    input (SPEC E8: act only when the limit is exceeded).
    """
    assert sqlparse.format("'ab'", truncate_strings=2) == "'ab'"


@pytest.mark.xfail(strict=True, raises=SQLParseError, reason=(
    "suspected bug: formatter.py rejects truncate_strings=1 (check is <= 1) "
    "although the docs allow any positive integer"))
def test_truncate_strings_accepts_one():
    """Oracle: docs/source/api.rst, truncate_strings: "If truncate_strings is
    a positive integer, string literals longer than the given value will be
    truncated." Hand-derived: 1 is a positive integer; the content of 'ab'
    (2 characters) is longer than 1, so it keeps a plus [...]: 'a[...]'.
    """
    assert sqlparse.format("'ab'", truncate_strings=1) == "'a[...]'"
