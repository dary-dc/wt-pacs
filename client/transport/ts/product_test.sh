#!/usr/bin/env bash
# Claim: the product build (deploy/Containerfile's `build.sh --product`) writes the three bundles head.js's `ts`, `ws` and
# `app` clients load, WebTransport's, the WebSocket's and the app's link, and no other: nothing of the contract's or the lab's.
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
[[ "$built" == "app-session.js session.js ws-session.js " ]] || { echo "FAIL: build.sh --product wrote: $built"; exit 1; }
echo "ok: build.sh --product writes dist/session.js, dist/ws-session.js and dist/app-session.js alone"
