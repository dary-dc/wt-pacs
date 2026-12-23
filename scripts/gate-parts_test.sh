#!/usr/bin/env bash
# scripts/gate-parts.sh: product on every change; lab and native exactly when a path they use changed; all three when the base is unknown.
set -euo pipefail
parts="$(cd "$(dirname "$0")" && pwd)/gate-parts.sh"
T="$(mktemp -d)"
trap 'rm -rf "$T"' EXIT
cd "$T"
git init -q
git -c user.name=t -c user.email=t@t commit -q --allow-empty -m base
base=$(git rev-parse HEAD)
fail=0
expect() {
  local want=$1 path=$2
  git checkout -q --detach "$base"
  mkdir -p "$(dirname "$path")" && echo x >"$path"
  git add -A && git -c user.name=t -c user.email=t@t commit -q -m "$path"
  local got
  got=$("$parts" "$base")
  [[ $got == "$want" ]] || { echo "FAIL $path: $got, want $want"; fail=1; }
}
expect '["product"]' docs/x.md
expect '["product"]' README.md
expect '["product"]' carrier/src/x.rs
expect '["product"]' ingest/coded-frames/x.py
expect '["product","lab"]' deploy/compose.yml
expect '["product","lab"]' ingest/requirements.txt
expect '["product","lab"]' lab/x.py
expect '["product","lab"]' client/viewer/x.js
expect '["product","lab"]' scripts/perf_campaign.mjs
expect '["product","lab"]' .github/workflows/image.yml
expect '["product","native"]' ingest/tools.sh
expect '["product","lab","native"]' lab/cc-classify/src/x.rs
expect '["product","lab","native"]' client/native/src/x.rs
expect '["product","lab","native"]' client/paint/x.mjs
expect '["product","lab","native"]' server/src/x.rs
expect '["product","lab","native"]' common/fod/x.rs
expect '["product","lab","native"]' patched/quinn/x.rs
expect '["product","lab","native"]' Cargo.lock
expect '["product","lab","native"]' scripts/gate.sh
expect '["product","lab","native"]' .github/workflows/gate.yml
expect '["product","lab","native"]' client/contract/x.bin
expect '["product","lab","native"]' fixtures/us_cine_smoke/x.sbnd
expect '["product","lab","native"]' lab/fixtures/window_grey16/x.json
expect '["product","lab","native"]' lab/scripts/gen_frame_pnm.py
expect '["product","lab","native"]' lab/av1/requirements.txt
for base in "" 0000000000000000000000000000000000000000 deadbeef; do
  got=$("$parts" "$base")
  [[ $got == '["product","lab","native"]' ]] || { echo "FAIL base '$base': $got"; fail=1; }
done
(( fail == 0 )) && echo "gate parts as their paths say"
