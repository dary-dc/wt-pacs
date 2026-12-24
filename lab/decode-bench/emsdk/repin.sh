#!/usr/bin/env bash
# The emscripten 6.0.11 pin's run (docs/decode/evidence/emscripten-6-pin.md): arms del (DEL_REV's committed OpenJPH),
# delA (del under a second name) and em6 (this tree's), one measure over some sets, rows into OUT.
#
#   DEL_REV=<rev> OUT=<dir> lab/decode-bench/emsdk/repin.sh frame|ask|fill set[,set...]
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/../../.." && pwd)"
cd "$ROOT"
MEASURE=$1 SETS=$2
OUT="${OUT:-lab/decode-bench/emsdk/raw/repin}"
FRAMES=lab/.av1-work/emsdk
mkdir -p "$OUT" lab/.av1-build/ojph-wasm lab/.openjph-build/wasm

arm() {  # arm <name> <version> <glue source> <wasm source>
  cp "$3" "lab/.av1-build/ojph-wasm/$1-$2.js" && cp "$4" "lab/.av1-build/ojph-wasm/$1-$2.wasm"
  cp "$3" "lab/.openjph-build/wasm/$1.js" && cp "$4" "lab/.openjph-build/wasm/$1.wasm"
}
DEL=$(mktemp -d)
git show "$DEL_REV:client/decode/wasm/built/openjph/openjph.js" >"$DEL/openjph.js"
git show "$DEL_REV:client/decode/wasm/built/openjph/openjph.wasm" >"$DEL/openjph.wasm"
arm del 3.1.74 "$DEL/openjph.js" "$DEL/openjph.wasm"
arm delA 3.1.74 "$DEL/openjph.js" "$DEL/openjph.wasm"
arm em6 6.0.11 client/decode/wasm/built/openjph/openjph.js client/decode/wasm/built/openjph/openjph.wasm
sha256sum lab/.av1-build/ojph-wasm/* | tee "$OUT/arms-$MEASURE-${SETS//,/_}.sha256"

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
for v in "$FRAMES"/*/variants.json; do  # every arm by its copy, as the frame harness has them; the release server's controller
  python3 -c 'import json,sys; p=sys.argv[1]; d=json.load(open(p)); d["variants"]={a: dict(ext="htj2k", codec="htj2k", openjph=a, congestion="bbr") for a in ("del","delA","em6")}; json.dump(d, open(p,"w"), indent=1)' "$v"
done

export NODE_PATH; NODE_PATH="$(npm root -g)"
names=$(for s in "${sets[@]}"; do basename "$s"; done | paste -sd,)
case $MEASURE in
  frame)
    node lab/av1/tools/newer/decode.mjs --rounds 10 --throttles 1,4 --browsers 141 \
      --variants ojph-del-3.1.74,ojph-delA-3.1.74,ojph-em6-6.0.11 --frames "$FRAMES" --sets "$names" --out "$OUT/frame-$names.json"
    node lab/av1/tools/newer/decode.mjs --rounds 1 --throttles 1 --browsers 141 --variants ojph-em6-6.0.11 \
      --frames "$FRAMES" --sets "$names" --mutate sample --out "$OUT/frame-mutant-$names.json" || true ;;
  ask | fill)
    fill=(); [[ $MEASURE == ask ]] && fill=(--fill 1)
    for r in $(seq 0 9); do
      node lab/av1/delivery/total-time/run.mjs --rounds 1 --first-round "$r" --links r50000,lte-good --throttles 1,4 \
        --engines chromium --sets "$names" --variants del,delA,em6 --frames "$FRAMES" "${fill[@]}" --out "$OUT/$MEASURE-$names.jsonl"
    done ;;
esac
