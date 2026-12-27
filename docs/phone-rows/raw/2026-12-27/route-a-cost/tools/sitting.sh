#!/usr/bin/env bash
# route A's cost on the S23, as page-whole-phone-cost.md §The one command gives it: first one uncounted visit of each arm
# (the arm64 libraries never ran on a device), then the 7 rounds; the phone's settings back as they were.
#   sitting2.sh first|counted
S=$HOME/phone-sitting-2026-12-26; export PATH=$S/cost-bin:$PATH CHROME=com.chrome.beta ADDR=192.168.1.21
K=$S/kit-apks; case $1 in first) export ROUNDS=1 OUT=$S/route-a-first ;; counted) export ROUNDS=7 OUT=$S/route-a ;; dialog) export ROUNDS=1 OUT=$S/route-a-dialog ARMS="relay compose" ;; *) exit 2 ;; esac
[[ -e $OUT/device-arms.txt ]] && { echo "$OUT holds a run already"; exit 2; }
stay=$(adb shell settings get global stay_on_while_plugged_in </dev/null | tr -d '\r')
back() { adb shell settings put global stay_on_while_plugged_in "$stay" </dev/null; adb shell rm -f /data/local/tmp/chrome-command-line </dev/null
  adb forward --remove tcp:9222 2>/dev/null; echo "stay_on was=$stay now=$(adb shell settings get global stay_on_while_plugged_in </dev/null | tr -d '\r')"; }
trap back EXIT
adb shell svc power stayon true </dev/null
n=0; until adb shell dumpsys window </dev/null | grep -q 'isKeyguardShowing=false'; do
  ((n == 0)) && { echo "waiting for the unlock"; notify-send -u critical -a phn-1227 "wt-pacs: unlock the phone" "Route A's test starts by itself once it is unlocked; the text is in the console too."; }
  ((++n > 900)) && { echo "not unlocked in 30 minutes"; exit 3; }; sleep 2; done
echo "unlocked $(date -u +%FT%TZ)"; adb shell dumpsys battery </dev/null | grep -E '^ *(level|temperature)'
"$S/toolbox/box" localhost/wtpacs-phone-base env PAGE_APK=$K/page-whole.apk lab/page-whole/cost/run.sh $K/dbts_a1.sbnd $K/dbts_a1.metadata.json $K/compose.apk
rc=$?; echo "ended $(date -u +%FT%TZ) exit $rc"; adb shell dumpsys battery </dev/null | grep -E '^ *(level|temperature)'; exit $rc
