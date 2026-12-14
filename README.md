# sqlparse fork: mutation-tested tests (Becker, Apel)

Course project for *Agentic AI Programming*, Uni Konstanz, WS 2026/27.
Upstream: `andialbrecht/sqlparse` at `7d5bbe3` (2026-11-30). We only add tests
under `tests/mutation/`; `sqlparse/` and the existing tests stay identical to
upstream (`python3 scripts/check_protected.py`). Spec: [SPEC.md](SPEC.md),
milestone notes: [M1.md](M1.md). The upstream README follows below.

## From clean clone to first agent run

Tested on macOS (Apple silicon) and Linux. Versions we use:

| Tool | Version | Check with |
|---|---|---|
| git | any 2.x | `git --version` |
| uv | 0.11.x | `uv --version` |
| Python | 3.13 (installed by uv) | `uv run python --version` |
| pytest | 9.0.3 (from `uv.lock`) | `uv run --frozen --group dev pytest --version` |
| mutmut | 3.10.0 (pinned, group `mut`) | `./scripts/mut.sh results \| head -1` |
| ruff | 0.15.13 (from `uv.lock`) | `uv run --frozen --group dev ruff --version` |
| Claude Code | 2.1.332 or newer | `claude --version` |
| Model | Claude Opus 5.5 (`.claude/settings.json`) | `/status` in Claude Code |
| MCP servers | none; the project adds no `.mcp.json` | `claude mcp list` |

```bash
# 1. Clone and install (network needed once, outside the agent)
git clone <our-fork-url> sqlparse && cd sqlparse
uv sync --frozen --group dev --group mut
uv python install 3.10      # for AC-2 on the oldest supported Python

# 2. Sanity checks, by hand
uv run --frozen --group dev pytest tests/ -q      # 547 passed, 5 xfailed, 1 xpassed
python3 scripts/check_protected.py                # AC-1 ok

# 3. Baseline mutation score (about 5 min on 2 cores)
./scripts/mut.sh run --max-children 4
./scripts/mut.sh export-cicd-stats && cat mutants/mutmut-cicd-stats.json

# 4. First agent run
claude                 # start in the repo root, so .claude/settings.json and CLAUDE.md load
#   On first start: trust the folder (allow rules wait for trust; deny/ask apply at once).
#   Run /status: "Setting sources" must list Project settings, and no
#   "Sandbox not running" line. Run /hooks: PreToolUse guard.py and Stop
#   check_protected.py must be listed.
#   Then give it a slice, e.g.:
#   > Kill the surviving mutants of slice s1-case. Follow CLAUDE.md.
#     Done when `python3 scripts/check_slice.py s1-case` prints SLICE PASSED.

# 5. Export the session for transcripts/
#   /export transcripts/<date>_<name>_<slice>.txt   (or copy the JSONL from
#   ~/.claude/projects/<this-folder>/), then remove anything secret.
```

What the agent may do is set in `.claude/settings.json` (allow / ask / deny),
`.claude/hooks/guard.py` (PreToolUse) and `scripts/check_protected.py` (Stop).
Reasons for every rule: [PERMISSIONS.md](PERMISSIONS.md).

---

# sqlparse

[![Build Status](https://github.com/andialbrecht/sqlparse/actions/workflows/python-app.yml/badge.svg)](https://github.com/andialbrecht/sqlparse/actions/workflows/python-app.yml)
[![Coverage](https://codecov.io/gh/andialbrecht/sqlparse/branch/master/graph/badge.svg)](https://codecov.io/gh/andialbrecht/sqlparse)
[![Documentation](https://readthedocs.org/projects/sqlparse/badge/?version=latest)](https://sqlparse.readthedocs.io/en/latest/)
[![PyPI](https://img.shields.io/pypi/v/sqlparse?color=%2334D058&label=pypi%20package)](https://pypi.org/project/sqlparse)
[![Python versions](https://img.shields.io/pypi/pyversions/sqlparse)](https://pypi.org/project/sqlparse)
[![License](https://img.shields.io/badge/license-BSD--3--Clause-blue)](https://opensource.org/licenses/BSD-3-Clause)

> [!IMPORTANT]
> **Project Status: End of Maintenance**
>
> sqlparse is no longer actively maintained. Version 0.6.1 was its final release.
>
> No further bug fixes, feature updates, or security fixes are planned. The repository and published packages will remain available, but users should not expect ongoing maintenance or security support.
>
> Software Supply Chain Security: To minimize supply chain risks, I will retain control of the sqlparse project on PyPI and this GitHub repository. There are no plans to transfer ownership or grant publishing or commit access to third parties.
>
> After many years of maintaining sqlparse as a volunteer, I have decided to bring the project to a close. A more detailed explanation of this decision is available in [this discussion](https://github.com/andialbrecht/sqlparse/discussions/945).
>
> THANKS TO ALL USERS AND CONTRIBUTORS!
> I would like to thank everyone who has contributed to sqlparse over the years.

A non-validating SQL parser for Python. Split scripts into statements, format
them, and walk their token tree.

sqlparse tokenizes SQL text and groups the parts it recognizes into a tree of
statements, clauses, identifiers and expressions. It accepts any input without
validating it, and makes no assumptions about a particular SQL dialect, so
vendor extensions and templated SQL parse too. It is a building block for
formatters, linters, editors and query analysis tools.

Licensed under the
[New BSD license](https://opensource.org/licenses/BSD-3-Clause).

## Install

```bash
pip install sqlparse
```

## Usage

Three module-level functions cover most needs: `split()`, `format()` and
`parse()`.

### Split a script into statements

```python
import sqlparse

sqlparse.split("select * from foo; select * from bar;")
# ['select * from foo;', 'select * from bar;']
```

### Format a statement

```python
print(sqlparse.format("select id,name from users where active=1",
                      reindent=True, keyword_case="upper"))
```

```sql
SELECT id,
       name
FROM users
WHERE active=1
```

`format()` accepts the same options as the command line, among them
`reindent`, `keyword_case`, `strip_comments` and `indent_width`.

### Parse and inspect a statement

```python
statement = sqlparse.parse("select id, name from users where active = 1")[0]

print(statement.get_type())
for token in statement.tokens:
    if not token.is_whitespace:
        print(f"{token.ttype or type(token).__name__!s:20} {token!s}")
```

```
SELECT
Token.Keyword.DML    select
IdentifierList       id, name
Token.Keyword        from
Identifier           users
Where                where active = 1
```

Tokens with a `ttype` are leaves. The others are groups you can descend into,
which is how nested constructs like subqueries and `CASE` expressions are
represented. See
[Analyzing SQL statements](https://sqlparse.readthedocs.io/en/latest/analyzing.html)
for the traversal API.

## Command line

Installing sqlparse also provides the `sqlformat` command. It reads from stdin
when the filename is `-`, writes to stdout by default, and rewrites files in
place with `--in-place`:

```bash
sqlformat --reindent --keywords upper query.sql
```

Run `sqlformat --help` for all formatting options.

## Pre-commit hook

Format SQL files on commit with [pre-commit](https://pre-commit.com/):

```yaml
repos:
  - repo: https://github.com/andialbrecht/sqlparse
    rev: 0.5.5  # use the latest release
    hooks:
      - id: sqlformat
        args: [--in-place, --reindent, --keywords, upper]
```

The hook defaults to `--in-place --reindent`. When overriding `args`, keep
`--in-place`, or the hook writes to stdout and leaves your files unchanged.

## Links

| | |
|---|---|
| Documentation | <https://sqlparse.readthedocs.io/> |
| Release notes | <https://sqlparse.readthedocs.io/en/latest/changes.html> |
| Issues | <https://github.com/andialbrecht/sqlparse/issues> |
| Discussions | <https://github.com/andialbrecht/sqlparse/discussions> |
| Online demo | <https://sqlformat.org/> |

## Contributing

Contributions are welcome. See [CONTRIBUTING.md](CONTRIBUTING.md) to get
started.

sqlparse is maintained in spare time, so it can take a while before an issue or
pull request gets a reply. Thanks for your patience. A pull request that comes
with tests for the behavior it changes is usually the quickest to review.

For security issues, please follow [SECURITY.md](SECURITY.md) rather than
opening a public issue.

## License

sqlparse is licensed under the New BSD license; see [LICENSE](LICENSE) for the
full text. Parts of the code are based on [Pygments](https://pygments.org/),
written by Georg Brandl and others.
