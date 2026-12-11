#!/usr/bin/env bash
# phone-bytes.sh LOG: the phone's received bytes each second, mobile (rmnet_data*, the IP sessions; not rmnet_ipa0, their aggregate) and Wi-Fi (wlan*) apart: "utc_ms mobile wifi".
A=/home/dardev/opt/platform-tools/adb
while :; do
  line=$(timeout 5 $A shell cat /proc/net/dev 2>/dev/null | awk -F'[: ]+' '{ sub(/^ +/, "") } /^rmnet_data/ { m += $2 } /^wlan/ { w += $2 } END { print m + 0, w + 0 }')
  [[ -n $line ]] && echo "$(date +%s%3N) $line" >>"$1"
  sleep 1
done
