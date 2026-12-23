#!/usr/bin/env bash
# The two synthetic series of docs/transport/evidence/transport-waste.md §3: random frames the size of dbts_b1's.
#   lab/transport-waste/series.sh OUT_DIR    writes OUT_DIR/{exact,view}.sbnd and their metadata
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
OUT="$1"
for kind in exact view; do
  mkdir -p "$OUT/$kind"
  python3 -I - "$ROOT/lab/transport-waste/sizes.json" "$kind" "$OUT/$kind" <<'PY'
import json, os, sys
sizes = json.load(open(sys.argv[1]))[sys.argv[2]]
for i, n in enumerate(sizes):
    with open(f"{sys.argv[3]}/{i:03d}.htj2k", "wb") as f:
        f.write(os.urandom(n))
json.dump({"frameCount": len(sizes)}, open(f"{sys.argv[3]}.metadata.json", "w"))
PY
  "$ROOT/target/release/pack-series" --metadata "$OUT/$kind.metadata.json" --frames "$OUT/$kind" --output "$OUT/$kind.sbnd" >/dev/null
  rm -r "${OUT:?}/$kind"
done
