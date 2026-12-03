#!/usr/bin/env bash
# Claim: the product build (deploy/Containerfile's `build.sh --product`) writes the two bundles head.js's `ts` and `ws`
# clients load, WebTransport's and the WebSocket's, and no other; the race session stays the contract's and the lab's.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")" && pwd)"
copy="$(mktemp -d)"
trap 'rm -rf "$copy"' EXIT
cp -p "$ROOT"/*.ts "$ROOT"/package.json "$ROOT"/package-lock.json "$ROOT"/build.sh "$copy"/
[[ -d "$ROOT/node_modules" ]] || (cd "$ROOT" && npm install)
ln -s "$ROOT/node_modules" "$copy/node_modules"
mkdir "$copy/dist"
bash "$copy/build.sh" --product >/dev/null
built=$(cd "$copy/dist" && ls | tr '\n' ' ')
[[ "$built" == "session.js ws-session.js " ]] || { echo "FAIL: build.sh --product wrote: $built"; exit 1; }
echo "ok: build.sh --product writes dist/session.js and dist/ws-session.js alone"
