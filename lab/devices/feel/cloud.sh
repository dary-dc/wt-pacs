#!/usr/bin/env bash
# The feel round's cloud cells: cell C's seven arms in headless Chromium, on four conditions taken round by round in a turning order:
# unshaped or LTE by the relay; a `-floor` condition floors each decode at the phone's 135 ms. docs/phone-rows/view-feel.md §4
#   CHROME=... [CONDITIONS="open-plain lte-plain"] lab/devices/feel/cloud.sh OUT ROUNDS    with lab/devices/feel/decode-floor.patch applied
set -euo pipefail
cd "$(dirname "$0")/../../.."
OUT=$(mkdir -p "$1" && cd "$1" && pwd)
ROUNDS=$2
read -ra CONDITIONS <<<"${CONDITIONS:-open-plain lte-plain}"
git apply --check -R lab/devices/feel/decode-floor.patch 2>/dev/null || { echo "refused: apply lab/devices/feel/decode-floor.patch first" >&2; exit 1; }
relay=
trap '[[ -z $relay ]] || kill $relay 2>/dev/null' EXIT
# LTE as PREVIEW-RUN's relay had it: docs/client/evidence/preview-vs-preview.md §12, 19 ms each way, 50 Mbit/s, 0.1 % loss.
python3 lab/scripts/link_impair.py --udp 5433:4433 --udp 5434:4434 --udp 5435:4435 --udp 5436:4436 \
  --delay-ms 19 --rate-kbit 50000 --queue-pkts 3300 --loss 0.1 &>"$OUT/relay.log" &
relay=$!
sleep 1
for ((r = 1; r <= ROUNDS; r++)); do
  for ((k = 0; k < ${#CONDITIONS[@]}; k++)); do
    c=${CONDITIONS[$(((k + r - 1) % ${#CONDITIONS[@]}))]}
    options=(--series demo-series --pairs "$r" --code "$(git rev-parse --short=10 HEAD)+floor-patch")
    [[ $c != lte-* ]] || options+=(--through 1000)
    [[ $c != *-floor ]] || options+=(--opts '{"decodeAtLeastMs":135}')
    echo "== round $r $c $(date -u +%H:%M:%S)"
    PROFILE=$OUT/profile python3 -u lab/devices/release_round.py cloud "$OUT/$c" "${options[@]}" 2>&1 | tee -a "$OUT/$c.log" | grep -E '^  C |FAILED|stopped|refused' || true
  done
done
