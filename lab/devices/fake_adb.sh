#!/usr/bin/env bash
# `adb` for release_round.sh's dry run of the phone's path: CHROME, with a DevTools port, stands for the phone's browser.
set -uo pipefail
PATTERN="--user-data-dir=$PROFILE"
stop() {
  pkill -f -- "$PATTERN"
  while pgrep -f -- "$PATTERN" >/dev/null; do sleep 0.1; done
}
case "$1" in
  get-state) echo device ;;
  get-serialno) echo FAKESERIAL ;;
  shell)
    # A phone's shell splits the one string again, so a URL left unquoted breaks here as it does there.
    eval "set -- $2"
    case "$1 ${2:-}" in
      "am start")
        while [[ "$1" != -d ]]; do shift; done
        [[ "$2" == about:blank ]] && exit 0
        mkdir -p "$PROFILE"
        pgrep -f -- "$PATTERN" >/dev/null && stop
        setsid "$CHROME" "$PATTERN" --no-first-run --remote-debugging-port=9222 ${CHROME_FLAGS:-} "$2" </dev/null >/dev/null 2>&1 &
        ;;
      "am force-stop") stop ;;
      "dumpsys power") echo "mWakefulness=Awake" ;;
      "dumpsys battery") echo "  temperature: 301" ;;
      "dumpsys meminfo") awk '/^VmRSS/ {print "TOTAL PSS: " $2 "  TOTAL RSS: " $2}' "/proc/$3/status" ;;
      "dumpsys package") echo "versionName=158.0.8127.88" ;;
      "dumpsys telephony.registry") cat "$(dirname "$0")/telephony_registry.txt" ;;
      "cmd wifi") echo "Wifi is disabled" ;;
      "settings get") echo 0 ;;
    esac
    ;;
esac
exit 0
