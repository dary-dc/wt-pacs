#!/bin/bash
# Each mutant of tick_windows.busy, the test run against it in a copy of the directory.
D=$1; W=$(mktemp -d)
mut() { rm -rf $W/m; cp -r $D $W/m; python3 - "$W/m/tick_windows.py" "$2" "$3" <<'P'
import sys; p, a, b = sys.argv[1:]; s = open(p).read(); assert a in s, a; open(p, "w").write(s.replace(a, b, 1))
P
  (cd $W/m && python3 tick_windows_test.py >/dev/null); echo "$1: test exit $?"; }
mut "outside-sleep span dropped" "spans += [(p, t - late - PERIOD_MS), (t - late, t)]" "spans += [(t - late, t)]"
mut "past-due span dropped" "spans += [(p, t - late - PERIOD_MS), (t - late, t)]" "spans += [(p, t - late - PERIOD_MS)]"
mut "period not subtracted" "t - late - PERIOD_MS)" "t - late)"
mut "lateness ignored" "spans += [(p, t - late - PERIOD_MS), (t - late, t)]" "spans += [(p, t - PERIOD_MS), (t, t)]"
mut "no union" "ms += max(0, b - max(a, end))" "ms += b - a"
mut "no clip" "spans = sorted((max(a, x_ms), min(b, y_ms))" "spans = sorted((a, b)"
mut "end not advanced" "end = max(end, b)" "end = end"
(cd $D && python3 tick_windows_test.py); echo "unmutated: exit $?"
rm -rf $W
