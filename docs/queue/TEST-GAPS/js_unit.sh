#!/bin/bash
# The gate's client unit tests that need no build ("client: build bundles + unit tests"), four at a time; the first failure is printed.
cd "${1:-.}"
printf '%s\n' client/decode/htj2k.test.mjs client/decode/decoder.test.mjs client/decode/wasm-glue.test.mjs client/decode/xxh3.test.mjs \
  client/transport/downloader.test.mjs client/transport/consumer.test.mjs client/transport/cache.test.mjs client/decode/av1.test.mjs \
  client/paint/voi.test.mjs client/view/controller.test.mjs client/view/window.test.mjs client/viewer/list.test.mjs \
  client/viewer/dial-link.test.mjs client/viewer/pair.test.mjs client/viewer/pair-source.test.mjs client/viewer/fullscreen.test.mjs \
  scripts/pair-check.test.mjs client/viewer/screen.test.mjs client/viewer/strip.test.mjs client/viewer/slider.test.mjs \
  client/viewer/touch.test.mjs client/viewer/telemetry.test.mjs client/viewer/viewer-names.test.mjs client/view/depth-cut.test.mjs \
  client/view/view.test.mjs client/view/view-worker.test.mjs client/view/presets.test.mjs client/view/clock.test.mjs \
| xargs -P4 -I{} sh -c 'timeout 300 node {} >/dev/null 2>&1 || { echo "FAIL {}"; exit 255; }'
