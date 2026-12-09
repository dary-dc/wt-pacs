#!/usr/bin/env bash
# The lab host checked from this runner, every line, stderr included, scrubbed of the host: docs/design/net-client-actions.md §4.
# `"check": "ceiling"` measures the path instead, against ceiling.sh's server: docs/design/lab-host.md §5.
set -euo pipefail
cd "$(dirname "$0")"
{
  ./where.sh
  if [[ -z "${LAB_HOST_URL:-}" ]]; then echo "no host"; exit 0; fi
  if [[ "$(python3 -c 'import json; print(json.load(open("ask.json")).get("check", ""))')" == ceiling ]]; then
    host=$(python3 -c 'import os, urllib.parse; print(urllib.parse.urlsplit(os.environ["LAB_HOST_URL"]).hostname)')
    python3 ../host/ceiling.py client --host "$host" --rounds "$(python3 -c 'import json; print(json.load(open("ask.json"))["rounds"])')"
  else
    NODE_PATH="$(npm root -g)" node rounds.mjs
  fi
} 2>&1 | python3 scrub.py
