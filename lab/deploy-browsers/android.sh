#!/usr/bin/env bash
# The emulator's Chrome on each commit's deployment (deploy/compose.yml, its images tagged wt-pacs-server:<arm> and
# wt-pacs-web:<arm>), the visits in a seeded order: the server's certificate pinned by hash as
# lab/release-on-android/compose.hash.yml has it (no visit reports), or the page's own leaf (reports kept). Writes $OUT.
# docs/queue/DEPLOY-BROWSERS/page.md on claude/work-ledger
#
#   OUT=dir STUDIES_candidate=dir STUDIES_before=dir CANDIDATE=tree BEFORE=tree TLS_DIR=dir NO_TLS=dir SPKI=b64 CA=pem \
#     lab/deploy-browsers/android.sh [ROUNDS]
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
ROUNDS=${1:-2} SEED=20261226 P=wtpacs
mkdir -p "$OUT"
compose=()
up() {  # ARM MODE
  local arm=$1 mode=$2 tree studies extra=() reports=1
  tree=$CANDIDATE studies=$STUDIES_candidate
  [[ $arm == before ]] && tree=$BEFORE studies=$STUDIES_before
  [[ $mode == pinned ]] && extra=(-f "$HERE/../release-on-android/compose.hash.yml") reports=0
  [[ $arm == candidate ]] && extra+=(-f "$HERE/compose.flags.yml")
  [[ ${#compose[@]} -eq 0 ]] || "${compose[@]}" down -v > /dev/null 2>&1
  compose=(docker compose -p $P -f "$tree/deploy/compose.yml" "${extra[@]}")
  for image in wt-pacs-server wt-pacs-web; do docker tag "$image:$arm" "$image:latest"; done
  STUDIES="$studies" SERIES=exact EVERY_SERIES=1 WT_URL=https://10.0.2.2:4433/ WS_URL=wss://10.0.2.2/ VISIT_REPORTS=$reports \
    "${compose[@]}" up -d --wait --no-build > /dev/null
}

udp_off='sudo iptables -t raw -C OUTPUT -p udp --dport 4433 -j DROP 2>/dev/null || sudo iptables -t raw -I OUTPUT -p udp --dport 4433 -j DROP'
udp_on='while sudo iptables -t raw -D OUTPUT -p udp --dport 4433 -j DROP 2>/dev/null; do :; done'
drop='adb shell svc wifi disable && adb shell svc data disable'
restore='adb shell svc wifi enable && adb shell svc data enable'
kept="docker compose -p $P exec -T server sh -c 'cat /reports/* 2>/dev/null | wc -l'"

up candidate supplied
CA="$CA" SPKI="$SPKI" PROBE_URL="https://10.0.2.2/?series=view" "$HERE/../release-on-android/emulator_chrome.sh" "$OUT"
python3 -I -c 'import random, sys; u = sys.argv[3:]; r = [f"{x} {k}" for k in range(int(sys.argv[2])) for x in u]
random.Random(int(sys.argv[1])).shuffle(r); print("\n".join(r))' "$SEED" "$ROUNDS" candidate:pinned before:pinned candidate:supplied before:supplied > "$OUT/order.txt"
k=0
while read -r -u 3 unit round; do
  k=$((k + 1)) arm=${unit%%:*} mode=${unit#*:}
  up "$arm" "$mode"
  flags=()
  [[ $arm == candidate ]] && flags=(--candidate)
  [[ $arm == candidate && $mode == supplied ]] && flags+=(--kept "$kept")
  echo "unit $k: $arm $mode round $round"
  # Chrome's DevTools socket again: a restarted Chrome answers on a new one.
  curl -sf -o /dev/null http://127.0.0.1:9222/json/version || {
    adb shell am start -W -n com.android.chrome/com.google.android.apps.chrome.Main -d about:blank > /dev/null
    python3 -I "$HERE/../phone/devtools.py" --adb adb --port 9222 --package com.android.chrome forward || true
  }
  timeout 1200 python3 "$HERE/reader.py" --arm "$arm-android-$mode" --round "$round" --driver devtools:9222 \
    --page https://10.0.2.2 --ws-page https://10.0.2.2 --ws-before "$udp_off" --ws-after "$udp_on" \
    --drop "$drop" --restore "$restore" --out "$OUT/rows.jsonl" ${flags[@]+"${flags[@]}"} || echo "unit $k: reader exited $?"
  bash -c "$udp_on"; bash -c "$restore" || true
  "${compose[@]}" logs --no-color > "$OUT/compose-$k.log" 2>&1 || true
done 3< "$OUT/order.txt"
"${compose[@]}" down -v > /dev/null 2>&1 || true
