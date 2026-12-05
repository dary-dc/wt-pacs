#!/usr/bin/env bash
# The tour filmed hands-free: armed, started when the phone's screen recorder starts, its Chrome closed when the recorder stops.
#   lab/devices/tour_film.sh [--parts 1,2,…]   then start the recorder on the phone; tour.sh phone's options pass through
# The walk's log and the timeline (each step's time and the phone's battery temperature) go to a new temporary directory, printed first.
set -euo pipefail
cd "$(dirname "$0")/../.."
ADB=${ADB:-$(command -v adb || echo "$HOME/opt/platform-tools/adb")}
RECORDER=${RECORDER:-com.samsung.android.app.smartcapture}
out=$(mktemp -d)
log=$out/walk.log enter=$out/enter timeline=$out/timeline
echo "the walk's log and timeline: $out"
mkfifo "$enter"

recording() { "$ADB" shell dumpsys media_projection | grep -q "packageName: $RECORDER"; }
temperature() { "$ADB" shell dumpsys battery | grep -m1 '^  temperature' | tr -dc 0-9 | awk '{ print $1 / 10 " C" }'; }
note() { echo "$1 $(date -u +%H:%M:%SZ)${2:+, $2}" | tee -a "$timeline"; }

( exec 3<>"$enter"; exec lab/devices/tour.sh phone "$@" <&3 >"$log" 2>&1 ) &
tour=$!
until grep -q "Start the phone's screen recorder" "$log" 2>/dev/null; do kill -0 "$tour" 2>/dev/null || { cat "$log"; exit 1; }; sleep 0.5; done
note "armed: start the phone's screen recorder"
until recording; do kill -0 "$tour" 2>/dev/null || exit 1; sleep 0.5; done
echo >"$enter"
note "recording seen" "$(temperature)"
until grep -q "Stop the recorder\|stopped:" "$log"; do kill -0 "$tour" 2>/dev/null || break; sleep 1; done
note "walk ended" "$(temperature)"
while recording; do sleep 1; done
note "recorder stopped"
sleep 1
echo >"$enter"
wait "$tour" && status=0 || status=$?
echo "tour exit $status"
tr '\r' '\n' <"$log" | sed -n '/^1 *$/,$p'
"$ADB" shell 'ls -la "/sdcard/DCIM/Screen recordings"' | tail -2
