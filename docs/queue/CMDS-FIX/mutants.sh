#!/bin/sh
# CMDS-FIX's mutants: each fix undone, and the reviews' survivors re-run; the tests must fail on each but the expected survivors.
set -u
Q=$(cd "$(dirname "$0")/.." && pwd)
T=$(mktemp -d); trap 'rm -rf "$T"' EXIT
mutate() {  # file, name, exact text, replacement
  cp "$Q/ledger.py" "$Q/host.py" "$T/"
  python3 -I - "$Q/$1.py" "$T/$1.py" "$3" "$4" <<'PY'
import sys
src, dst, old, new = sys.argv[1:]
s = open(src).read()
assert s.count(old) == 1, old
open(dst, "w").write(s.replace(old, new))
PY
  if [ "$1" = ledger ]; then
    LEDGER_PY="$T/ledger.py" timeout 300 python3 -I "$Q/ledger_test.py" >/dev/null 2>&1
  else
    HOST_PY="$T/host.py" timeout 600 python3 -I "$Q/host_test.py" >/dev/null 2>&1
  fi && echo "SURVIVED $1 $2" || echo "killed   $1 $2"
}
mutate ledger f1-blocked-taken 'if st not in ("none", "stalled"):' 'if st not in ("none", "stalled", "blocked"):'
mutate ledger stale-log-on-rebuild '        log = show(tip, "docs/queue/DONE.log")' '        log = done.__dict__.setdefault("log", show(tip, "docs/queue/DONE.log"))'
mutate ledger stale-due-on-move 'rows = [r for r in due_rows(fetch(), args.fable, me) if r != row]' 'rows = [r for r in due_rows(tip, args.fable, me) if r != row]'
mutate host m1-heartbeat-only 'parse_stamp(f.get("heartbeat")) or parse_stamp(f.get("since"))' 'parse_stamp(f.get("heartbeat"))'
mutate host m1-unreadable-taken 'if h is not None and hb is None:
        raise' 'if h is not None and hb is None:
        return {"held by": row, "since": t, "heartbeat": t, "taken": "unreadable", "last": f.get("last")}
        raise'
mutate host m1-unreadable-crash 'if h is not None and hb is None:' 'if False:'
mutate host job-unique 'if show(tip, f"jobs/{job}.json") is not None:' 'if False:'
mutate host wait-needs-job 'if show(fetch(JOBS), f"jobs/{args.job}.json") is None:' 'if False:'
mutate host answered-needs-status 'if f"results/{job}/status.json" in found:' 'if found:'
mutate host crashed-summary 'if status.get("crashed"):' 'if False:'
mutate host scrubbed-summary 'if status.get("scrubbed") is False:' 'if False:'
