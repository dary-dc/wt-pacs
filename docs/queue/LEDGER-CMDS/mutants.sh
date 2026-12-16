#!/bin/sh
# Each conflict check of ledger.py broken on purpose: ledger_test.py must fail on every mutant.
set -u
Q=$(cd "$(dirname "$0")/.." && pwd)
T=$(mktemp -d); trap 'rm -rf "$T"' EXIT
mutate() {  # name, exact text, replacement
  python3 -I - "$Q/ledger.py" "$T/ledger.py" "$2" "$3" <<'PY'
import sys
src, dst, old, new = sys.argv[1:]
s = open(src).read()
assert s.count(old) == 1, old
open(dst, "w").write(s.replace(old, new))
PY
  if LEDGER_PY="$T/ledger.py" python3 -I "$Q/ledger_test.py" >/dev/null 2>&1; then echo "SURVIVED $1"; else echo "killed   $1"; fi
}
mutate lost-race-check 'elif old != first["seen"]:' 'elif False:'
mutate takeable-check 'if st not in ("none", "stalled", "blocked"):' 'if False:'
mutate move-once 'rows, retries = due_rows(tip, args.fable, me), 1' 'rows, retries = due_rows(tip, args.fable, me), 2'
mutate own-claim-check 'if fields(text).get("by") != me:' 'if False:'
mutate done-twice-check 'if old is not None and state(old, datetime.now(timezone.utc)) == args.state:' 'if False:'
mutate stall-threshold '< STALL_SECONDS else' '< STALL_SECONDS * 10**6 else'
mutate rebuild-on-reject 'for _ in range(TRIES):' 'for _ in range(1):'
mutate fable-check '!= fable:' 'and not fable:'
