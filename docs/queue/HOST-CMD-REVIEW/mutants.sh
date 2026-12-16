#!/bin/sh
# The review's own mutants of host.py: host_test.py should fail on each.
set -u
Q=${Q:?the folder holding host.py, ledger.py and host_test.py}
T=$(mktemp -d); trap 'rm -rf "$T"' EXIT
cp "$Q/ledger.py" "$T/ledger.py"
mutate() {  # name, exact text, replacement
  python3 -I - "$Q/host.py" "$T/host.py" "$2" "$3" <<'PY'
import sys
src, dst, old, new = sys.argv[1:]
s = open(src).read()
assert s.count(old) == 1, old
open(dst, "w").write(s.replace(old, new))
PY
  if HOST_PY="$T/host.py" timeout 600 python3 -I "$Q/host_test.py" >/dev/null 2>&1; then echo "SURVIVED $1"; else echo "killed   $1"; fi
}
mutate job-unique 'if show(tip, f"jobs/{job}.json") is not None:' 'if False:'
mutate wait-needs-job 'if show(fetch(JOBS), f"jobs/{args.job}.json") is None:' 'if False:'
mutate answered-needs-status 'if f"results/{job}/status.json" in found:' 'if found:'
mutate same-row-beats 'if h == row:
        return dict(f, heartbeat=t)' 'if False:
        return dict(f, heartbeat=t)'
mutate free-clears '{"held by": "(free)", "since": t' '{"held by": row, "since": t'
mutate word-check 'if not re.fullmatch(WORD, args.word) or not re.fullmatch(WORD, args.script):' 'if False:'
mutate still-running-code 'sys.exit(STILL_RUNNING)' 'sys.exit(0)'
mutate crashed-summary 'if status.get("crashed"):' 'if False:'
mutate scrubbed-summary 'if status.get("scrubbed") is False:' 'if False:'
mutate timeout-bounds '1 <= args.timeout <= 3600' '1 <= args.timeout'
mutate last-kept '"taken": taken, "last": f.get("last")}' '"taken": taken}'
mutate job-id-form 'job = f"{datetime.now(timezone.utc):%Y%m%d-%H%M}-{args.word}"' 'job = f"{datetime.now(timezone.utc):%Y%m%d%H%M}-{args.word}"'
