#!/usr/bin/env bash
# block.sh mobile|survival LABEL ARM [CELLS]: one block of the ranked sitting on the phone, rows into $ROWS/ranked/LABEL, then copied
# to the ledger and pushed. The host's arm is switched before, by host-arm.sh. docs/queue/PHONE-ROUND-SITTING-RANKED.md
set -uo pipefail
R=/home/dardev/phone-round-2026-12; . $R/env
export ADB=/home/dardev/opt/platform-tools/adb
kind=${1:?mobile|survival} label=${2:?label} arm=${3:?A|B} cells=${4:-}
declare -A SERVER=([A]=54d92c0b6 [B]=62a084283)
out=$ROWS/ranked/$label
ledger=/home/dardev/Desktop/projects/wt-pacs
kept=$ledger/docs/phone-rows/raw/2026-12-11/sitting-ranked/$label
mkdir -p "$out"
cd $R/wt-ranked-sitting || exit 1
echo "$(date -u +%T) start $kind $label arm $arm"
case $kind in
  mobile)
    $ADB shell svc wifi disable; $ADB shell svc data enable; sleep 6
    python3 -u lab/devices/release_round.py mobile "$out" --dial "${HOST:?HOST, from the private notes}" \
      --code "server-$arm-${SERVER[$arm]}+client-$(git rev-parse --short=9 HEAD)" --cells "${cells:?CELLS: J, D or T}" --pairs "$([[ $cells == D ]] && echo 3 || echo 4)" --gb 1.2 </dev/null 2>&1 | tee -a "$out/round.log" ;;
  survival)
    python3 -u lab/devices/survival.py phone "$out" --dial "${HOST:?HOST, from the private notes}" --cells O,O-press --runs 2 </dev/null 2>&1 | tee -a "$out/driver.log" ;;
esac
echo "$(date -u +%T) exit ${PIPESTATUS[0]}"
mkdir -p "$kept"
for f in "$out"/*.jsonl "$out"/*.log "$out"/*.txt; do [[ -f $f ]] && sed -e "s/$HOST/HOST/g" "$f" >"$kept/$(basename "$f")"; done
echo "arm $arm, server ${SERVER[$arm]}, client $(git rev-parse --short=9 HEAD)" >"$kept/arm.txt"
