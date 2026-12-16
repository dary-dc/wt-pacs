#!/bin/sh
# Each check of host.py broken on purpose: host_test.py must fail on every mutant.
set -u
Q=$(cd "$(dirname "$0")/.." && pwd)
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
mutate fresh-hold-check 'if h is not None and not stale:' 'if False:'
mutate stale-threshold '>= STALE_SECONDS
' '>= STALE_SECONDS * 10**6
'
mutate stale-noted 'taken = f"from {h}' 'taken = None and f"from {h}'
mutate free-holder-check 'if holder(f) != row:
        raise Refused' 'if False:
        raise Refused'
mutate run-holder-check 'if holder(f) != row:
        sys.exit' 'if False:
        sys.exit'
mutate hold-beat-age '>= BEAT_SECONDS:' '>= BEAT_SECONDS * 10**6:'
mutate pushed-commit-check 'if not git("branch", "-r", "--contains", sha, check=False).stdout.strip():' 'if False:'
mutate script-exists-check 'if show(sha, f"lab/host/{args.script}.sh") is None:' 'if False:'
mutate arg-check 'if bad or not 1 <= args.timeout <= 3600:' 'if not 1 <= args.timeout <= 3600:'
mutate wait-limit 'if time.monotonic() >= deadline:' 'if False:'
mutate copy-once 'return None if blobs(tip, to) == copies else' 'return'
mutate copy-bytes '{p: Blob(sha) for p, sha in copies.items()}' '{p: sha for p, sha in copies.items()}'
mutate refused-summary 'if "refused" in status:' 'if False:'
mutate rebuild-recheck 'def write_lock(change, message):
    def build(tip):
        return {LOCK: lock_text(change(show(tip, LOCK),' 'def write_lock(change, message):
    first = []

    def build(tip):
        first.append(show(tip, LOCK))
        return {LOCK: lock_text(change(first[0],'
