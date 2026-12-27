#!/usr/bin/env bash
# client/view/store.js for the trial's planner check: CommonJS, and lowered to ES2019, since Valdi's minifier parses
# neither `#private` members nor `?.` and `??`. docs/app/evidence/valdi-trial.md §Results
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/../.." && pwd)
npx -y esbuild@0.28.2 "$ROOT/client/view/store.js" --format=cjs --target=es2019 --log-level=warning \
  --outfile="$ROOT/lab/valdi-app/modules/planner_check/src/store.js"
