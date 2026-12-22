#!/usr/bin/env bash
# The HTJ2K decoder's C ABI against its parent's embind build, decode time a frame (docs/decode/evidence/htj2k-binding.md):
# arms par (PARENT's committed OpenJPH), parA (par under a second name) and cabi (this tree's), every frame checked.
#
#   PARENT=<rev> OUT=<dir> lab/decode-bench/c-abi/run.sh set[,set...]
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/../../.." && pwd)"
cd "$ROOT"
SETS=$1
OUT="${OUT:-lab/decode-bench/c-abi/raw}"
FRAMES=lab/.av1-work/c-abi
mkdir -p "$OUT" lab/.av1-build/ojph-wasm

arm() {  # arm <name> <glue> <wasm>
  cp "$2" "lab/.av1-build/ojph-wasm/$1-3.1.74.js" && cp "$3" "lab/.av1-build/ojph-wasm/$1-3.1.74.wasm"
}
P=$(mktemp -d)
git show "$PARENT:client/decode/wasm/built/openjph/openjph.js" >"$P/openjph.js"
git show "$PARENT:client/decode/wasm/built/openjph/openjph.wasm" >"$P/openjph.wasm"
arm par "$P/openjph.js" "$P/openjph.wasm"
arm parA "$P/openjph.js" "$P/openjph.wasm"
arm cabi client/decode/wasm/built/openjph/openjph.js client/decode/wasm/built/openjph/openjph.wasm
sha256sum lab/.av1-build/ojph-wasm/{par,parA,cabi}-3.1.74.* | tee "$OUT/arms.sha256"

IFS=, read -r -a sets <<<"$SETS"
fetched=() made=()
for s in "${sets[@]}"; do
  [[ $s == g512 ]] && made+=(g512) || { fetched+=("$s"); made+=("lab/av1/data/$s"); }
done
[[ ${#fetched[@]} -eq 0 ]] || lab/av1/fetch_data.sh "${fetched[@]}"
[[ -x lab/av1/.venv/bin/python ]] || { python3.11 -m venv lab/av1/.venv && lab/av1/.venv/bin/pip install -q --require-hashes -r lab/av1/requirements.txt; }
[[ -x lab/.openjph-build/install/bin/ojph_compress ]] \
  || PATH=lab/av1/.venv/bin:$PATH FRAMES=1 OUT_ROOT="$(mktemp -d)" lab/scripts/gen_htj2k_fixtures.sh g160 >/dev/null
lab/av1/.venv/bin/python lab/decode-bench/emsdk/make_frames.py "$FRAMES" "${made[@]}"

export NODE_PATH; NODE_PATH="$(npm root -g)"
names=$(for s in "${sets[@]}"; do basename "$s"; done | paste -sd,)
node lab/av1/tools/newer/decode.mjs --rounds 10 --throttles 1,4 --browsers 141 \
  --variants ojph-par-3.1.74,ojph-parA-3.1.74,ojph-cabi-3.1.74 --frames "$FRAMES" --sets "$names" --out "$OUT/frame.json"
node lab/av1/tools/newer/decode.mjs --rounds 1 --throttles 1 --browsers 141 --variants ojph-cabi-3.1.74 \
  --frames "$FRAMES" --sets "$names" --mutate sample --out "$OUT/frame-mutant.json" || true
