#!/usr/bin/env bash
# rig.sh <log>: the dispatch rig over the TS client, as run_browser.sh runs it, without the WASM client's check
set -uo pipefail
cd /tmp/rv
source client/contract/browser_env.sh
T=$(mktemp -d); STATIC=""
trap 'kill "$STATIC" 2>/dev/null || true; rm -rf "$T"' EXIT
start_static "$T/static.log"
timeout 600 node client/contract/drive_page.cjs "http://127.0.0.1:$PORT/client/contract/page.html?rig=dispatch&client=ts" >"$1" 2>&1
echo "rig exit $?"
