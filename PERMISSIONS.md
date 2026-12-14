# Permission plan

Source of truth: `.claude/settings.json`. One reason per rule. Deny wins over ask, and ask wins over allow. The hooks run before any rule.

## Allow (no prompt)

| Rule | Reason |
|---|---|
| `Bash(uv run --frozen --group dev pytest *)` | The agent needs fast test feedback; it is read-only on the source, and the lock file pins every package. |
| `Bash(uv run --frozen --group dev --python 3.10 pytest *)` | AC-2 also requires Python 3.10. |
| `Bash(./scripts/mut.sh show *)`, `results` | Reads mutmut results only; the wrapper refuses `apply`. |
| `Bash(python3 scripts/check_protected.py)` | Read-only check (AC-1). |
| `Edit(/tests/mutation/**)` | The only place the agent may write: new tests. |

## Ask (prompt every time)

| Rule | Reason |
|---|---|
| `Bash(./scripts/mut.sh run *)` | Runs outside the sandbox (the sandbox blocks mutmut's workers) and executes the agent's tests, so a human approves after reading the test. |
| `Bash(python3 scripts/check_slice.py *)` | Same: it runs mutmut outside the sandbox. |
| `Bash(git add *)`, `Bash(git commit *)` | Only humans decide what goes into history. |
| `Bash(uv run *)`, `Bash(python3 *)` | Any other code run, e.g. `format()` to copy outputs, which CLAUDE.md forbids. |

## Deny

| Rule | Reason |
|---|---|
| `Edit(/sqlparse/**)` | Code under test stays unchanged (M0 feedback 5, AC-1). |
| `Edit(/tests/test_*.py)`, `conftest.py`, `__init__.py`, `tests/files/**` | Existing tests stay unchanged (AC-1); weakening one would fake the score. |
| `Edit(/.claude/**)`, `Edit(/scripts/**)` | The agent must not change its own rules, hooks or checks. |
| `Edit(/labels/**)`, `BUGS.md`, `M1.md`, `SPEC.md`, `README.md`, `PERMISSIONS.md` | Labels, bug decisions and the spec are human judgement. |
| `Edit(/CLAUDE.md)`, `Edit(/AGENTS.md)` | The agent must not rewrite its own instructions. |
| `Edit(/pyproject.toml)`, `Edit(/uv.lock)` | No new packages and no change to the mutmut config. |
| `Read(./.env*)`, `Read(~/.ssh/**)`, `Read(~/.aws/**)`, `Read(~/.config/gh/**)` | Keeps secrets out of the context, which an injected prompt could leak. |
| `Bash(git push *)` | Publishing stays with humans. |
| `Bash(curl *)`, `Bash(wget *)`, `WebFetch`, `WebSearch` | No network: the docs are in the repo, and this closes leak paths. |
| `Bash(pip install *)`, `Bash(uv pip *)`, `Bash(uv add *)` | No new packages (supply chain). |
| `Bash(rm -rf *)` | No bulk deletes. |

## Beyond rules

- **Sandbox:** on, no unsandboxed retry, no allowed hosts. Writes go only to the repo and `~/.cache/uv`. Protected paths are listed one by one in `denyWrite`, because Linux ignores globs.
- **Env:** `UV_OFFLINE=1` and `UV_PYTHON_DOWNLOADS=never`, so uv never downloads anything during a session.
- **PreToolUse hook `guard.py`:** blocks file-tool writes outside `tests/mutation/`, plus Bash commands that push, use the network, install packages, run `mutmut apply`, or write to a protected path. This is the backstop for rule gaps, such as Bash or `python -c` writes.
- **Stop hook `check_protected.py`:** if `sqlparse/` or an existing test differs from upstream when the agent stops, the agent is sent back to report it.
- **Mode:** default mode. In M1 both slice sessions ran in auto mode, which answered the ask prompts. M2 stays in default mode.
