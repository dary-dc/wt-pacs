#!/usr/bin/env bash
# Lab only: a copy of the viewer at <dir> whose painter keeps its drawing buffer, served by run.sh beside the product's.
# docs/client/evidence/where-safari-holds-the-asks.md §9
set -euo pipefail
cd "$(dirname "$0")/../.."
D=$1
rm -rf "$D" && mkdir -p "$D/server" "$D/lab/redial-after-drop"
cp -R client "$D/"
cp server/dev-server.py "$D/server/"
cp lab/redial-after-drop/beat.js "$D/lab/redial-after-drop/"
sed -i 's/preserveDrawingBuffer: false/preserveDrawingBuffer: true/' "$D/client/paint/paint-worker.js"
grep -c "preserveDrawingBuffer: true" "$D/client/paint/paint-worker.js"
