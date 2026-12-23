#!/usr/bin/env bash
# The units of visits.py's plan, each on its arm's images brought up fresh: the emulator's Chrome over adb's DevTools,
# the runner's Chrome over its own. docs/client/evidence/release-on-an-android-emulator.md
#
#   STUDIES=DIR SERIES=ID TLS_DIR=DIR NO_TLS=DIR ARMS="name=commit-dir[:desktop] ..." SEED=S ROUNDS=R [SCENARIOS="s ..."] \
#     lab/release-on-android/run.sh <out-dir>
#   each arm's images are tagged wt-pacs-server:<name> and wt-pacs-web:<name>; <commit-dir> holds that commit's deploy/
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
OUT="$(mkdir -p "$1" && cd "$1" && pwd)"
P=wtpacs
declare -A DIR DESKTOP
names=()
for a in $ARMS; do
  name="${a%%=*}" rest="${a#*=}"
  DIR[$name]="${rest%%:*}"
  [[ "$rest" == *:desktop ]] && DESKTOP[$name]=1
  names+=("$name")
done
plan_args=()
for n in "${!DESKTOP[@]}"; do plan_args+=(--desktop-arm "$n"); done
for s in ${SCENARIOS:-}; do plan_args+=(--scenario "$s"); done
python3 "$HERE/visits.py" plan --seed "$SEED" --rounds "$ROUNDS" --arms "$(IFS=,; echo "${names[*]}")" "${plan_args[@]}" > "$OUT/plan.jsonl"
wc -l < "$OUT/plan.jsonl"

udp_off='sudo iptables -t raw -C OUTPUT -p udp --dport 4433 -j DROP 2>/dev/null || sudo iptables -t raw -I OUTPUT -p udp --dport 4433 -j DROP'
udp_on='while sudo iptables -t raw -D OUTPUT -p udp --dport 4433 -j DROP 2>/dev/null; do :; done'
ws_count="docker logs $P-web-1 2>&1 | grep -cE '\"GET /id/[^ ]* HTTP/1.1\" 101' || true"
compose=()

up() {
  local arm=$1 host
  host=10.0.2.2
  [[ -n "${DESKTOP[$arm]:-}" ]] && host=127.0.0.1
  [[ ${#compose[@]} -eq 0 ]] || "${compose[@]}" down -v > /dev/null 2>&1
  compose=(docker compose -p $P -f "${DIR[$arm]}/deploy/compose.yml" -f "$HERE/compose.hash.yml")
  for image in wt-pacs-server wt-pacs-web; do docker tag "$image:$arm" "$image:latest"; done
  WT_URL="https://$host:4433/" WS_URL="wss://$host/" VISIT_REPORTS=0 \
    "${compose[@]}" up -d --wait --no-build > /dev/null
}

k=0
while read -r -u 3 unit; do
  k=$((k + 1))
  arm=$(python3 -c 'import json,sys; print(json.loads(sys.argv[1])["arm"])' "$unit")
  up "$arm"
  if [[ -n "${DESKTOP[$arm]:-}" ]]; then
    origin=https://127.0.0.1 port=9223 adb=()
  else
    origin=https://10.0.2.2 port=9222 adb=(--adb "$(command -v adb)")
  fi
  echo "unit $k: $unit"
  timeout 900 python3 "$HERE/visits.py" unit --port $port --origin $origin --unit "$unit" --out "$OUT/rows.jsonl" "${adb[@]}" \
    --udp-off "$udp_off" --udp-on "$udp_on" --ws-count "$ws_count" || echo "unit $k: driver exited $?"
  bash -c "$udp_on"
  "${compose[@]}" logs --no-color > "$OUT/compose-$k.log" 2>&1 || true
done 3< "$OUT/plan.jsonl"
"${compose[@]}" down -v > /dev/null 2>&1 || true
python3 "$HERE/visits.py" read "$OUT/rows.jsonl" | tee "$OUT/summary.txt"
