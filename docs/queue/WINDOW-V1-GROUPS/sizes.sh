#!/usr/bin/env bash
# The view's coded bytes per frame through the product's ingest (ingest_coded.py --lossy Q G), G 1 against G 8,
# one row a (set, Q, G) to ROWS. Usage: sizes.sh ROWS "SETS" "QS" "GS"
set -euo pipefail
ROOT=/home/user/rel
BUILD=$ROOT/ingest/.build
DATA=/home/user/wt-pacs/lab/av1/data
PY=/home/user/wt-pacs/lab/av1/.venv/bin/python
ROWS=$1; SETS=($2); QS=($3); GS=($4)
WORK=$(mktemp -d)
for set in "${SETS[@]}"; do for q in "${QS[@]}"; do for g in "${GS[@]}"; do
  if [[ -f "$ROWS" ]] && grep -q "\"set\": \"$set\", \"q\": $q, \"g\": $g," "$ROWS"; then continue; fi
  t=$SECONDS
  rm -rf "$WORK/out"
  "$PY" "$ROOT/lab/av1/tools/ingest_coded.py" "$BUILD" "$DATA/$set" "$WORK/out" --jobs "$(nproc)" --lossy "$q" "$g" --exact-series "$set" >/dev/null
  "$PY" - "$WORK/out" "$set" "$q" "$g" "$((SECONDS - t))" >>"$ROWS" <<'EOF'
import json, sys
from pathlib import Path
out, s, q, g, sec = sys.argv[1:]
sizes = [p.stat().st_size for p in sorted(Path(out).glob("*.av1"))]
print(json.dumps({"set": s, "q": int(q), "g": int(g), "frames": len(sizes), "bytes": sum(sizes), "sizes": sizes, "seconds": int(sec)}))
EOF
  tail -n1 "$ROWS" | cut -c1-90
done; done; done
rm -rf "$WORK"
