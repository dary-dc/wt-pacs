#!/usr/bin/env bash
# `adb` for cell D: round.py's phone calls served by the laptop's own Chrome, a fresh profile at each start.
#   ADB=lab/devices/desktop_adb.sh python3 lab/devices/round.py … --fresh-chrome …   docs/phone-rows/round-2.md §Round 2 on 2026-12-01
# CHROME: the browser to run (default google-chrome); CHROME_FLAGS: more flags (the cloud's dry run: --headless=new).
# --password-store=basic: a fresh profile asks no keyring, whose prompt would hold the load.
set -uo pipefail
CHROME="${CHROME:-google-chrome}"
PROFILE="${DESKTOP_PROFILE:-${TMPDIR:-/tmp}/wtpacs-cell-d}"
read -r -a EXTRA <<< "${CHROME_FLAGS:-}"

running() { pgrep -o -f -- "--user-data-dir=$PROFILE" ; }

stop() {
  pkill -f -- "--user-data-dir=$PROFILE"
  for _ in $(seq 50); do running >/dev/null || return 0; sleep 0.1; done
  pkill -9 -f -- "--user-data-dir=$PROFILE"
}

start() {  # URL; about:blank is the phone's way of closing the page's connections, which a stop does here
  [[ "$1" == about:blank ]] && return 0
  stop
  rm -rf "$PROFILE" && mkdir -p "$PROFILE"
  setsid "$CHROME" --user-data-dir="$PROFILE" --no-first-run --no-default-browser-check --password-store=basic --start-maximized \
    "${EXTRA[@]}" "$1" </dev/null >/dev/null 2>&1 &
}

[[ "${1:-}" == shell ]] || exit 0  # start-server, logcat, reverse, forward, reboot: nothing to do on the laptop
shift
case "$*" in
  "am start "*) url=""; while (($#)); do [[ "$1" == -d ]] && url="$2"; shift; done; start "$url" ;;
  "am force-stop "*) stop ;;
  "pidof "*) running ;;
  "echo @meminfo"*) bash -c "$*" 2>/dev/null ;;  # round.py's resource snapshot, read on the laptop
  *) ;;
esac
exit 0
