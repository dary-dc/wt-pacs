#!/usr/bin/env bash
# The page's files in one directory: page.sh DIR (the probe's three, the client's AV1 modules and transport it imports)
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
D=$1
mkdir -p "$D"
cp "$HERE"/features.html "$HERE"/features.js "$HERE"/features-worker.js "$D/"
cp "$HERE"/../../../client/decode/{av1-webcodecs,av1-payload,av1-probe}.js "$D/"
cp "$HERE"/../../../client/transport/ts/dist/session.js "$D/"
