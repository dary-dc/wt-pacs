#!/bin/sh
# The review's mutants of ledger.py's rebase and retry path: ledger_test.py must fail on each.
# usage: mutants.sh DIR   (DIR holds ledger.py and ledger_test.py, e.g. a worktree of claude/ledger-cmds at docs/queue)
set -u
Q=$1
T=$(mktemp -d); trap 'rm -rf "$T"' EXIT
mutate() {  # name, exact text, replacement
  python3 -I - "$Q/ledger.py" "$T/ledger.py" "$2" "$3" <<'PY'
import sys
src, dst, old, new = sys.argv[1:]
s = open(src).read()
assert s.count(old) == 1, old
open(dst, "w").write(s.replace(old, new))
PY
  if LEDGER_PY="$T/ledger.py" timeout 120 python3 -I "$Q/ledger_test.py" >/dev/null 2>&1; then echo "SURVIVED $1"; else echo "killed   $1"; fi
}
mutate stale-base-on-retry '    for _ in range(TRIES):
        base = fetch()' '    base = fetch()
    for _ in range(TRIES):'
mutate stale-log-on-rebuild '        log = show(tip, "docs/queue/DONE.log")' '        log = done.__dict__.setdefault("log", show(tip, "docs/queue/DONE.log"))'
mutate stale-due-on-move 'rows = [r for r in due_rows(fetch(), args.fable, me) if r != row]' 'rows = [r for r in due_rows(tip, args.fable, me) if r != row]'
