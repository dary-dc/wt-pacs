#!/usr/bin/env bash
# The trial's rounds on the booted emulator, each round's files in OUT/<round>/: docs/app/evidence/react-native-runs-the-page.md §10.
#   android/run.sh SERIES.sbnd METADATA.json    adb on PATH, the emulator rooted by `adb root`; GRADLE= the gradle command;
#   series-server built; the native libraries in core/android/{rust,native}/x86_64/; npm ci and nitrogen done
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
ROOT="$(cd "$HERE/../../../.." && pwd)"
SBND=$1 METADATA=$2
OUT="$(mkdir -p "${OUT:-$HERE/out}" && cd "${OUT:-$HERE/out}" && pwd)"
ROUNDS="${ROUNDS:-2}"
PKG=net.wtpacs.rnpage

source "$ROOT/lab/rn-app/serve.sh"
trap 'kill "$SERVED" 2>/dev/null || true' EXIT
serve "$SBND" "$METADATA" "$OUT/host" 10.0.2.2
(cd "$HERE" && $GRADLE assembleRelease)
APK="$HERE/app/build/outputs/apk/release/app-release.apk"
adb install -r "$APK" >/dev/null
unzip -l "$APK" >"$OUT/apk-files.txt"

has() { [[ "$(adb shell "run-as $PKG test -e files/$1 && echo yes" 2>/dev/null | tr -d '\r')" == yes ]]; }
# Up to $2 s for file $1; gives up at once when the app's process has gone.
wait_for() {
  for _ in $(seq "$2"); do
    has "$1" && return 0
    [[ -n "$(adb shell pidof "$PKG" | tr -d '\r')" ]] || { sleep 2; has "$1" && return 0; echo "the app exited before $1" >>"$dir/timeout.txt"; return 1; }
    sleep 1
  done
  return 1
}

# C2: quinn's socket is unconnected, so no far end is listed: the UDP sockets of PID's uid, each held by PID or not
# (by its inode under /proc/PID/fd); the bytes are received()'s, read before the launch and at the hold.
sockets() {
  local pid=$1 who=$2 uid inodes
  uid=$(adb shell stat -c %u "/proc/$pid" | tr -d '\r')
  inodes=$(adb shell "ls -l /proc/$pid/fd 2>/dev/null" | grep -oE 'socket:\[[0-9]+\]' | grep -oE '[0-9]+' | sort -u | tr '\n' ' ')
  adb shell cat /proc/net/udp /proc/net/udp6 | awk -v uid="$uid" -v pid="$pid" -v inodes=" $inodes" -v who="$who" '
    $8 == uid || index(inodes, " "$10" ") { printf "{\"who\":\"%s\",\"pid\":%s,\"uid\":%s,\"local\":\"%s\",\"inode\":%s,\"held\":%s}\n", who, pid, $8, $2, $10, index(inodes, " "$10" ") ? "true" : "false" }'
  echo "{\"who\":\"$who\",\"pid\":$pid,\"uid\":$uid}"
}

# The bytes UID has received by the system's own count, its untagged rows summed over sets and buckets, as one JSON row;
# polled and read again until its history is listed, else "unread"; listed counts every uid's untagged rows.
received() {
  local uid=$1 at=$2 tries=$3 dump row
  for _ in $(seq "$tries"); do
    adb shell dumpsys netstats --poll >/dev/null 2>&1 || true
    dump=$(adb shell dumpsys netstats detail 2>/dev/null | tr -d '\r')
    row=$(awk -v uid="$uid" '
      / ident=.* tag=0x0$/ { listed++; mine = index($0, " uid=" uid " set=") > 0; next }
      / ident=/ { mine = 0; next }
      mine && match($0, / rb=[0-9]+/) { rb += substr($0, RSTART + 4, RLENGTH - 4); rows++ }
      END { printf "%s %d %d", rows ? rb : "unread", rows, listed }' <<<"$dump")
    read -r rb rows listed <<<"$row"
    [[ $rb == unread ]] || break
    sleep 3
  done
  grep -E " uid=$uid set=.* tag=0x0$" -A3 <<<"$dump" >"$dir/netstats-$at.txt" || true
  [[ $rb == unread ]] && rb='"unread"'
  echo "{\"at\":\"$at\",\"uid\":$uid,\"rb\":$rb,\"rows\":$rows,\"listed\":$listed}"
}

round() {
  local round=$1 dir="$OUT/$1" pid uid
  mkdir -p "$dir"
  adb shell am force-stop "$PKG"
  adb shell pm clear "$PKG" >/dev/null
  uid=$(adb shell pm list packages -U "$PKG" | tr -d '\r' | grep -oE 'uid:[0-9]+' | cut -d: -f2)
  received "$uid" before 10 >"$dir/received.jsonl"
  adb shell "am start -W -n $PKG/.MainActivity" >/dev/null
  if wait_for hold.json 600; then
    pid=$(adb shell pidof "$PKG" | tr -d '\r')
    { sockets "$pid" app; sockets "$(adb shell pidof zygote64 | tr -d '\r' | awk '{print $1}')" mutant-zygote; } >"$dir/sockets.jsonl"
    adb shell "cat /proc/$pid/status" | grep -E '^(Name|Uid|Threads):' >"$dir/process.txt"
    received "$uid" hold 20 >>"$dir/received.jsonl"
  else
    echo "no hold.json within 600 s" >>"$dir/timeout.txt"
  fi
  wait_for done.json 1500 || echo "no done.json within 1500 s" >>"$dir/timeout.txt"
  adb exec-out screencap -p >"$dir/screen.png"
  for f in $(adb shell "run-as $PKG ls files" | tr -d '\r' | grep -E '\.json$'); do
    adb exec-out run-as "$PKG" cat "files/$f" >"$dir/$f"
  done
  timeout 60 adb logcat -d -b main,system,crash >"$dir/logcat.txt" 2>&1 || true
  adb shell "ls -t /data/tombstones | head -1" | tr -d '\r' | while read -r t; do [[ -z $t ]] || adb shell cat "/data/tombstones/$t" >"$dir/tombstone.txt"; done
  adb logcat -c || true
  echo "round $round: $(ls "$dir" | tr '\n' ' ')"
}

for r in $(seq "$ROUNDS"); do round "$r"; done
