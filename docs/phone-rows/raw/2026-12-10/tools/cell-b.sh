#!/usr/bin/env bash
# Step b or c of the cellular sitting: release_round.sh mobile, Enter answered. Usage: cell-b.sh LOGNAME CELLS GB
R=/home/dardev/phone-round-2026-12; A=/home/dardev/opt/platform-tools/adb
cd $R/wt-phone-host-cells || exit 1
$A shell svc wifi disable; $A shell svc data enable; sleep 6
echo "$(date -u +%T) start $2 --gb $3"
printf '\n' | ADB=$A lab/devices/release_round.sh mobile "${HOST:?HOST: the lab host name, from the private notes}" --cells "$2" --gb "$3"
echo "$(date -u +%T) exit $?"
