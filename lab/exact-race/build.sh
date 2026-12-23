#!/usr/bin/env bash
# Option C's two ends: the relay (the lab workspace) and the session module the runner serves in place of the TS one.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
(cd "$ROOT/lab" && cargo build --release -p exact-race)
cd "$ROOT/client/transport/ts"
[[ -d node_modules ]] || npm install
npx esbuild ../../../lab/exact-race/one-session.ts --bundle --format=esm --outfile=../../../lab/exact-race/dist/session.js --platform=browser --target=es2022
