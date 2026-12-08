#!/usr/bin/env bash
# Copies what the viewer loads from client/, and nothing else, into DEST/client: the web image's root and --local's.
# The clients' builds are not among them: the image builds its own (TS's build.sh --product, the wasm stage's pkg/).
# usage: deploy/web-files.sh DEST
set -euo pipefail
DEST="$(mkdir -p "$1" && cd "$1" && pwd)/client"
cd "$(dirname "$0")/../client"
# paint/reference.js loads on a view's `valueAt`; the viewer check's modules are lab/'s, which no image serves.
FILES=(
  viewer/index.html viewer/head.js viewer/viewer.js viewer/fullscreen.js viewer/pair.js viewer/dial-link.js viewer/screen.js viewer/slider.js viewer/touch.js viewer/strip.js viewer/visit-report.js viewer/list.html viewer/list.js
  transport/cache.js transport/consumer.js transport/downloader.js transport/wasm/session-adapter.js
  decode/*.js decode/wasm/build/manifest.sha256 decode/wasm/built
  paint/painter.js paint/paint-worker.js paint/settle.js paint/voi.js paint/reference.js
  view/clock.js view/controller.js view/store.js view/view.js view/view-worker.js view/element.js view/element-page.js
)
for f in "${FILES[@]}"; do
  mkdir -p "$DEST/$(dirname "$f")"
  cp -R "$f" "$DEST/$f"
done
