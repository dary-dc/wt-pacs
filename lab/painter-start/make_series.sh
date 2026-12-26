#!/usr/bin/env bash
# The timed series: N frames of 512² 12-bit CT-like content, lossless HTJ2K, digests, packed; as lab/waste-client/make_series.sh (claude/waste-client 8a5abc31b)
#   lab/painter-start/make_series.sh OUT_DIR [N]
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
OUT=$1
N=${2:-600}
BUILD="${BUILD:-$ROOT/lab/.openjph-build}"
ojph="$BUILD/install/bin/ojph_compress"
export LD_LIBRARY_PATH="$BUILD/install/lib${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}"
# Builds OpenJPH as gen_htj2k_fixtures.sh does, with its tag and profile.
[[ -x "$ojph" ]] || FRAMES=1 OUT_ROOT="$(mktemp -d)" "$ROOT/lab/scripts/gen_htj2k_fixtures.sh" g160 >/dev/null
mkdir -p "$OUT/frames"
for ((i = 0; i < N; i++)); do
  f=$(printf '%s/frames/%03d' "$OUT" "$i")
  python3 "$ROOT/lab/scripts/gen_frame_pnm.py" "$f.pgm" 512 512 1 4095 "$i" "$N" ct
  "$ojph" -i "$f.pgm" -o "$f.htj2k" -num_decomps 5 -block_size "{64,64}" -prog_order RPCL -reversible true >/dev/null
done
node "$ROOT/lab/painter-start/digests.mjs" "$OUT/frames" "$N" >"$OUT/metadata.json"
rm -f "$OUT"/frames/*.pgm "$OUT"/frames/*.sha256
"${CARGO_TARGET_DIR:-$ROOT/target}/release/pack-series" --metadata "$OUT/metadata.json" --frames "$OUT/frames" --output "$OUT/ct.sbnd" >/dev/null
