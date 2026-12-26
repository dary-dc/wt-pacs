#!/usr/bin/env bash
# client/view/store.js in the trial's planner check: its one `export` becomes `module.exports`, and its private members
# (`#name`) plain ones (`_name`), which Valdi's minifier does not parse. docs/app/evidence/valdi-trial.md §Results
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/../.." && pwd)
OUT="$ROOT/lab/valdi-app/modules/planner_check/src/store.js"
sed -e 's/^export class FrameStore/class FrameStore/' -e 's/#\([A-Za-z]\)/_\1/g' "$ROOT/client/view/store.js" > "$OUT"
echo 'module.exports = { FrameStore };' >> "$OUT"
! grep -nE '^(import|export) |#[A-Za-z]' "$OUT"
