#!/usr/bin/env bash
# Copies what the viewer loads, and nothing else, into DEST/client (and, for dev, DEST/lab): the web image's root and --local's.
# The clients' builds are not among them: the image builds its own (TS's build.sh --product, the wasm stage's pkg/).
# WEB_SET=product|dev and VIEWS, the view candidates carried, as the Containerfile's build arguments: deploy/README.md §Dev and prod images.
# usage: deploy/web-files.sh DEST
set -euo pipefail
WEB_SET="${WEB_SET:-product}"
VIEWS="${VIEWS-view}"
DEST="$(mkdir -p "$1" && cd "$1" && pwd)"
cd "$(dirname "$0")/.."
# paint/reference.js loads on a view's `valueAt`; the viewer check's modules are lab/'s, which only a dev image serves.
FILES=(
  client/viewer/index.html client/viewer/head.js client/viewer/viewer.js client/viewer/fullscreen.js client/viewer/pair.js client/viewer/dial-link.js client/viewer/screen.js client/viewer/slider.js client/viewer/touch.js client/viewer/strip.js client/viewer/visit-report.js client/viewer/list.html client/viewer/list.js
  client/transport/cache.js client/transport/consumer.js client/transport/downloader.js client/transport/wasm/session-adapter.js
  client/decode/*.js client/decode/wasm/build/manifest.sha256 client/decode/wasm/built
  client/paint/painter.js client/paint/paint-worker.js client/paint/settle.js client/paint/voi.js client/paint/reference.js
)
[[ -n "${VIEWS// }" ]] || { echo "web-files.sh: VIEWS names no view candidate" >&2; exit 2; }
for view in $VIEWS; do
  case "$view" in
    view) FILES+=(client/view/clock.js client/view/controller.js client/view/presets.js client/view/store.js client/view/view.js client/view/view-worker.js) ;;
    view-element) FILES+=(client/view-element/element.js client/view-element/element-page.js client/view-element/fmp4.js) ;;
    *) echo "web-files.sh: no view candidate \"$view\"; one of: view, view-element" >&2; exit 2 ;;
  esac
done
# What head.js's lab gate imports; each is also let through both ignore files (.containerignore).
case "$WEB_SET" in
  product) ;;
  dev) FILES+=(lab/viewer/levers.js lab/viewer/hooks.js lab/viewer/trace.js lab/viewer/check-page.js lab/viewer/check-view.js lab/frame-clock/busy.js lab/frame-clock/phase.js) ;;
  *) echo "web-files.sh: WEB_SET is product or dev, not \"$WEB_SET\"" >&2; exit 2 ;;
esac
for f in "${FILES[@]}"; do
  mkdir -p "$DEST/$(dirname "$f")"
  cp -R "$f" "$DEST/$f"
done
