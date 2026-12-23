#!/usr/bin/env bash
# The viewer's page check in headless Chromium on a series the gate can make, filled with a cine and on demand, on each
# client, and the downloader's cache across tabs: the contract's 16-bit grey codestream three times, with its digest.
# The cross-codec arm and Firefox need the DICOM ingest's bundles:
# client/README.md §The viewer.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
cd "$ROOT"
source client/contract/browser_env.sh
require_browser
require_vendor
require_transport_wasm
cargo build -q --release -p series-server -p pack-series
T="$(mktemp -d)"
trap 'rm -rf "$T"' EXIT
mkdir "$T/frames"
for i in 000 001 002; do cp client/contract/frames/grey-16.j2c "$T/frames/$i.htj2k"; done
d="$(cat client/contract/frames/grey-16.xxh3)"
cat >"$T/metadata.json" <<JSON
{"frameCount": 3, "codec": "htj2k", "photometric": "MONOCHROME2", "modality": "OT",
 "window": {"center": [30000], "width": [60000], "function": "LINEAR"},
 "digests": {"algorithm": "xxh3-64", "frames": ["$d", "$d", "$d"]}}
JSON
"${CARGO_TARGET_DIR:-target}/release/pack-series" --metadata "$T/metadata.json" --frames "$T/frames" --output "$T/grey.sbnd" >/dev/null
for client in ts wasm; do
  node client/viewer/check.mjs --series "$T/grey.sbnd" --decoder htj2k --client $client --cine
  node client/viewer/check.mjs --series "$T/grey.sbnd" --decoder htj2k --client $client --preset on-demand
done
# A series wider than the memory window: its metadata says 2048×2048 over 160×160 frames, a window of 32 of 40. client/README.md §The viewer
mkdir "$T/wide"
cat >"$T/wide.json" <<JSON
{"frameCount": 40, "width": 2048, "height": 2048, "bitsStored": 16, "codec": "htj2k", "photometric": "MONOCHROME2", "modality": "OT",
 "window": {"center": [30000], "width": [60000], "function": "LINEAR"},
 "digests": {"algorithm": "xxh3-64", "frames": [$(printf '"%s",' $(for i in $(seq 40); do echo "$d"; done) | sed 's/,$//')]}}
JSON
for i in $(seq -w 0 39); do cp client/contract/frames/grey-16.j2c "$T/wide/0$i.htj2k"; done
"${CARGO_TARGET_DIR:-target}/release/pack-series" --metadata "$T/wide.json" --frames "$T/wide" --output "$T/wide.sbnd" >/dev/null
for arm in "" "--preset whole-series"; do node client/viewer/check.mjs --series "$T/wide.sbnd" --decoder htj2k --strip $arm; done
# The window strip, `?strip=1`, under nearby, wider and on demand: client/README.md §The viewer.
for arm in "" "--preset wider" "--preset on-demand"; do node client/viewer/check.mjs --series "$T/grey.sbnd" --decoder htj2k --strip $arm; done
# The folded bar at a phone's width, 320 and 412 px, strip off and on: client/README.md §The viewer.
node client/viewer/check.mjs --series "$T/grey.sbnd" --decoder htj2k --phones
node client/viewer/check.mjs --series "$T/grey.sbnd" --decoder htj2k --leave
# The downloader's cache across tabs: docs/client/evidence/cache-plan.md §11.6, test 13.
node client/viewer/check.mjs --series "$T/grey.sbnd" --decoder htj2k --cine --tabs
# The resolution preview, a level series beside the exact one: client/README.md §Deliveries.
node client/viewer/level-check.mjs
# A finger on the picture at a phone's width: client/README.md §The viewer, *Touch on the picture*.
node client/viewer/finger-check.mjs
# Several series of one host, ?series=<id>: client/README.md §The viewer, *Several series*.
node client/viewer/series-check.mjs
node client/viewer/fallback-check.mjs
echo "SKIPPED: the viewer's cross-codec arm and Firefox — they need the DICOM ingest's bundles and a GL display (client/README.md §The viewer)"
