#!/usr/bin/env bash
# The fetch carrier's bundle and its test, beside the TS client's (client/transport/ts/build.sh); dist/ is never committed.
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
TS="$HERE/../../client/transport/ts"
bash "$TS/build.sh" --product >/dev/null 2>&1
for f in fetch-session:browser:es2022 ws-dials:browser:es2022 fetch-session.test:node:node20; do
  IFS=: read -r name platform target <<<"$f"
  ext=js; [[ $platform == node ]] && ext=mjs
  "$TS/node_modules/.bin/esbuild" "$HERE/$name.ts" --bundle --format=esm --platform="$platform" --target="$target" \
    --outfile="$HERE/dist/$name.$ext" --log-level=warning
done
echo "wrote lab/htj2k-transports/dist/fetch-session.js dist/ws-dials.js dist/fetch-session.test.mjs"
