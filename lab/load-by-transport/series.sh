#!/usr/bin/env bash
# The series of docs/server/evidence/load-by-transport.md §5: transport-waste.md §3's exact series, random frames the
# size of dbts_b1's, with each frame's SHA-256 for the page's check. Writes DIR/{series.sbnd,metadata.json,digests.json}.
#   lab/load-by-transport/series.sh [DIR]    DIR defaults to lab/load-by-transport/.series
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
OUT="${1:-$ROOT/lab/load-by-transport/.series}"
mkdir -p "$OUT/frames"
python3 -I - "$ROOT/lab/transport-waste/sizes.json" "$OUT" <<'PY'
import hashlib, json, os, sys
sizes = json.load(open(sys.argv[1]))["exact"]
digests = []
for i, n in enumerate(sizes):
    body = os.urandom(n)
    digests.append(hashlib.sha256(body).hexdigest())
    with open(f"{sys.argv[2]}/frames/{i:03d}.htj2k", "wb") as f:
        f.write(body)
json.dump({"frameCount": len(sizes)}, open(f"{sys.argv[2]}/metadata.json", "w"))
json.dump(digests, open(f"{sys.argv[2]}/digests.json", "w"))
PY
"$ROOT/target/release/pack-series" --metadata "$OUT/metadata.json" --frames "$OUT/frames" --output "$OUT/series.sbnd" >/dev/null
rm -r "${OUT:?}/frames"
echo "$OUT/series.sbnd: $(python3 -I -c 'import json,sys; print(len(json.load(open(sys.argv[1]))))' "$OUT/digests.json") frames, $(stat -c %s "$OUT/series.sbnd") B"
