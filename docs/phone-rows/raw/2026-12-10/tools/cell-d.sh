#!/usr/bin/env bash
# Survival cells on the phone against the lab host. Usage: cell-d.sh CELLS
R=/home/dardev/phone-round-2026-12; . $R/env
cd $R/wt-phone-host-cells || exit 1
echo "$(date -u +%T) start $1"
ADB=/home/dardev/opt/platform-tools/adb python3 -u lab/devices/survival.py phone "$ROWS/survival" --dial "${HOST:?HOST: the lab host name, from the private notes}" --cells "$1" </dev/null
echo "$(date -u +%T) exit $?"
