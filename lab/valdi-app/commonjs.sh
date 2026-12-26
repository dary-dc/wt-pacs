#!/usr/bin/env bash
# client/view/store.js as a CommonJS module in the trial's screen: its one `export` becomes `module.exports`.
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/../.." && pwd)
OUT="$ROOT/lab/valdi-app/modules/planner_check/src/store.js"
sed 's/^export class FrameStore/class FrameStore/' "$ROOT/client/view/store.js" > "$OUT"
echo 'module.exports = { FrameStore };' >> "$OUT"
! grep -nE '^(import|export) ' "$OUT"
