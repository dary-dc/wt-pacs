#!/usr/bin/env bash
# The port-change tests on a real [::] socket, per arm of docs/transport/evidence/port-only-change.md §IPv6.
#   lab/port-change/run.sh OUT [REPS]   needs IPv6 and fd00::2 on lo (sudo ip -6 addr add fd00::2/128 dev lo nodad)
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
OUT="${1:?usage: $0 OUT [REPS]}" REPS="${2:-5}"
PATCH=patches/quinn-proto-0.11.19-port-only-mapped.patch
KEEP_IF='+        let mut new_path = if ip.is_ipv4() \&\& ip == prev_ip {'
mkdir -p "$OUT/bin"
cd "$ROOT"

build() {
  local exe
  exe="$(cargo test -q -p series-server --lib --no-run --message-format=json \
    | python3 -c 'import json,sys; print([m["executable"] for m in map(json.loads, sys.stdin) if m.get("executable") and m["target"]["name"] == "series_server"][0])')"
  cp "$exe" "$OUT/bin/$1"
  git checkout -q -- "$PATCH" scripts/patch_crate.sh
}

build patched
sed -i 's/ port-only-mapped"/"/' scripts/patch_crate.sh && build unpatched
sed -i "s/^$KEEP_IF/+        let mut new_path = if ip == prev_ip {/" "$PATCH" && build keep-ipv6
sed -i "s/^$KEEP_IF/+        let mut new_path = if true {/" "$PATCH" && build keep-always

run() {
  local arm="$1" rep="$2" log="$OUT/$1.$2.log"
  "$OUT/bin/$arm" --ignored --nocapture --test-threads 1 _the_window >"$log" 2>&1 || true
  grep -E '^test |cwnd|->|^(ok|FAILED)$|failed:' "$log" | sed "s/^/$arm $rep | /" >>"$OUT/rows.txt"
}

: >"$OUT/rows.txt"
python3 -c "import random; r=random.Random(20261222); o=[(a,i) for a in ('patched','unpatched') for i in range(1,$REPS+1)]; r.shuffle(o); print('\n'.join(f'{a} {i}' for a,i in o))" >"$OUT/order.txt"
while read -r arm rep; do run "$arm" "$rep"; done <"$OUT/order.txt"
for arm in keep-ipv6 keep-always; do run "$arm" 1; done
grep '| test result' "$OUT/rows.txt"
