#!/usr/bin/env bash
# Lab only, on a CI checkout: each worker imports beat.js first. Never committed applied. docs/client/evidence/where-safari-holds-the-asks.md §8
set -euo pipefail
cd "$(dirname "$0")/../.."
for f in client/view/view-worker.js client/transport/downloader.js client/decode/decoder.js; do
  sed -i '1i import "/lab/redial-after-drop/beat.js";' "$f"
done
git diff --stat
