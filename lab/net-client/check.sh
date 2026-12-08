#!/usr/bin/env bash
# The lab host checked from this runner, every line, stderr included, scrubbed of the host: docs/design/net-client-actions.md §4.
set -euo pipefail
cd "$(dirname "$0")"
{
  ./where.sh
  if [[ -z "${LAB_HOST_URL:-}" ]]; then echo "no host"; exit 0; fi
  NODE_PATH="$(npm root -g)" node rounds.mjs
} 2>&1 | python3 scrub.py
