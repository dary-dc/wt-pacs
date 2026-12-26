#!/usr/bin/env bash
# three.js's own repository at $THREE_TAG, only the files its worker offscreen-canvas example loads, into $1.
set -euo pipefail
rm -rf "$1"
git -c advice.detachedHead=false clone -q --depth 1 --branch "$THREE_TAG" --filter=blob:none --sparse https://github.com/mrdoob/three.js "$1"
git -C "$1" sparse-checkout set --no-cone /build/ /examples/jsm/offscreen/ /examples/textures/matcaps/matcap-porcelain-white.jpg /examples/webgl_worker_offscreencanvas.html /examples/main.css
echo "three.js $THREE_TAG $(git -C "$1" rev-parse HEAD)"
