#!/usr/bin/env bash
# Usage: mutants.sh <dir holding floor.py and floor_test.py>; each mutant on a copy, the test's last line printed.
set -euo pipefail
src=$1
tmp=$(mktemp -d)
mutate() {
  cp "$src/floor.py" "$src/floor_test.py" "$tmp/"
  python3 - "$tmp/floor.py" "$1" "$2" <<'PY'
import sys
path, old, new = sys.argv[1:]
text = open(path).read()
assert text.count(old) == 1, old
open(path, "w").write(text.replace(old, new))
PY
  echo "$3 => $(cd "$tmp" && python3 floor_test.py 2>&1 | tail -1)"
}
mutate '("quic", "after"): "bbr"' '("quic", "after"): "cubic-restart"' "after column on Cubic"
mutate '"bbr": 240_000' '"bbr": 12_000' "BBR's window 12 000"
mutate 'iw = INITIAL_WINDOW[sender]' 'iw = INITIAL_WINDOW["cubic-restart"]' "one window for every column"
mutate '"tcp": 14_480' '"tcp": 12_000' "TCP's window 12 000"
mutate 'restart = sender_floor(size, bps, rtt, loss, "new", iw)' 'restart = sender_floor(size, bps, rtt, loss, "new")' "restart ignores the sender's window"
rm -r "$tmp"
