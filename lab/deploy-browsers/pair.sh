#!/usr/bin/env bash
# The visits' pair, unpacked: FRAMES copies of client/contract/frames/grey-16 as the exact series, and its AV1 view by
# lab/redial-after-drop/pair.py (ffmpeg and aomenc), so that Lossless has something to ask. Packed by each commit's own
# pack-series in serve.sh. docs/queue/DEPLOY-BROWSERS/page.md on claude/work-ledger
#
#   pair.sh OUT [FRAMES]
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
OUT="$(mkdir -p "$1/frames" && cd "$1" && pwd)" FRAMES=${2:-40}
FRAME="$ROOT/client/contract/frames/grey-16"
for i in $(seq -f %03g 0 $((FRAMES - 1))); do cp "$FRAME.j2c" "$OUT/frames/$i.htj2k"; done
python3 - "$OUT/metadata.json" "$FRAMES" "$(cat "$FRAME.xxh3")" <<'PY'
import json, sys
out, n, d = sys.argv[1], int(sys.argv[2]), sys.argv[3]
json.dump({"frameCount": n, "codec": "htj2k", "photometric": "MONOCHROME2", "modality": "OT",
           "window": {"center": [30000], "width": [60000], "function": "LINEAR"},
           "digests": {"algorithm": "xxh3-64", "frames": [d] * n}}, open(out, "w"))
PY
python3 "$ROOT/lab/redial-after-drop/pair.py" "$OUT" "$FRAMES" 160 160
rm -f "$OUT/view.y4m" "$OUT/view.ivf"
ls "$OUT"
