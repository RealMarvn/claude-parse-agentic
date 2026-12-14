#!/bin/sh
# Thin wrapper around mutmut (pinned in the "mut" dependency group).
# Only read-only and run subcommands; `mutmut apply` would write a mutant
# into sqlparse/ and is refused here as well as in .claude/hooks/guard.py.
set -eu
case "${1:-}" in
  run|results|show|export-cicd-stats) ;;
  *) echo "scripts/mut.sh: allowed subcommands: run, results, show, export-cicd-stats" >&2; exit 2 ;;
esac
exec uv run --offline --frozen --group dev --group mut mutmut "$@"
