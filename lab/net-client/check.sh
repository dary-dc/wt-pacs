#!/usr/bin/env bash
# The lab host checked from this runner, every line, stderr included, scrubbed of the host: docs/design/net-client-actions.md §4.
# `"check": "ceiling"` measures the path instead, against ceiling.sh's server: docs/design/lab-host.md §5; `"check": "h3"`
# runs h3.mjs against h3.sh's: docs/transport/delivery-prior-art.md §8.1.
set -euo pipefail
cd "$(dirname "$0")"
{
  ./where.sh
  if [[ -z "${LAB_HOST_URL:-}" ]]; then echo "no host"; exit 0; fi
  kind=$(python3 -c 'import json; print(json.load(open("ask.json")).get("check", ""))')
  if [[ "$kind" == ceiling ]]; then
    host=$(python3 -c 'import os, urllib.parse; print(urllib.parse.urlsplit(os.environ["LAB_HOST_URL"]).hostname)')
    python3 ../host/ceiling.py client --host "$host" --rounds "$(python3 -c 'import json; print(json.load(open("ask.json"))["rounds"])')"
  elif [[ "$kind" == h3 ]]; then
    if python3 -c 'import json, sys; sys.exit(not {"T0", "T1", "T2"} & set(json.load(open("ask.json")).get("cells", [])))'; then
      bash ../../client/transport/ts/build.sh --product  # the WS arm's client, dist/ws-session.js: §8.2 The TCP ways
    fi
    NODE_PATH="$(npm root -g)" node h3.mjs
  else
    NODE_PATH="$(npm root -g)" node rounds.mjs
  fi
} 2>&1 | python3 scrub.py
