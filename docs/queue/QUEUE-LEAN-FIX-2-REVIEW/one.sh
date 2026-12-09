#!/bin/bash
IFS='|' read h d s <<<"$1"; r=${s%%:*}
o=$(cd /tmp/claude-0/wl && TZ=UTC python3 -I /tmp/claude-0/rv/due.py "$h^" "$d"); rc=$?
if grep -q " $r |" <<<"$o"; then st=$(grep " $r |" <<<"$o" | head -1 | awk '{print $2}'); echo "OK $d $r $st rc=$rc"; else echo "MISS $d $r rc=$rc"; fi
