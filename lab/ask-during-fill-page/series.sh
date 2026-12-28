#!/usr/bin/env bash
# The series of docs/transport/evidence/fill-frame-asked-in-the-page.md: 48 synthetic 1024 x 1024 16-bit HTJ2K frames, digests included.
#   lab/ask-during-fill-page/series.sh OUT_DIR    needs pack-series built and python's xxhash (PYTHONPATH)
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
OUT="$(realpath -m "$1")"
mkdir -p "$OUT/frames"
OUT_ROOT="$OUT/raw" FRAMES=48 "$ROOT/lab/scripts/gen_htj2k_fixtures.sh" g1024 >/dev/null
for f in "$OUT"/raw/decode_g1024/*.j2c; do cp "$f" "$OUT/frames/$(basename "$f" .j2c).htj2k"; done
python3 "$ROOT/lab/ask-during-fill-page/digests.py" "$ROOT" 48 "$OUT/metadata.json"
"${CARGO_TARGET_DIR:-$ROOT/target}/release/pack-series" --metadata "$OUT/metadata.json" --frames "$OUT/frames" --output "$OUT/g1024.sbnd"
cat "$OUT"/frames/*.htj2k | wc -c
