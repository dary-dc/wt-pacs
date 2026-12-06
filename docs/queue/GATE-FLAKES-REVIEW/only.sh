#!/usr/bin/env bash
# only.sh CLAUSES: the ts dispatch rig with only= those clauses, through drive_page.cjs
set -uo pipefail
cd /home/user/wt-pacs
source client/contract/browser_env.sh
require_browser
T="$(mktemp -d)"; STATIC=""
trap 'kill "$STATIC" 2>/dev/null || true; rm -rf "$T"' EXIT
start_static "$T/static.log"
node client/contract/drive_page.cjs "http://127.0.0.1:$PORT/client/contract/page.html?rig=dispatch&client=ts&only=$1" 120000
