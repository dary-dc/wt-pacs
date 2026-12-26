#!/usr/bin/env bash
# One macOS runner: the control's tree ($CONTROL, §15's) on the product's dev server, the pages without our code on
# Python's own static server, three.js at $THREE_TAG. Arguments go to rounds.py. docs/client/evidence/safari-hold-whose-fault.md §3
set -euo pipefail
cd "$(dirname "$0")/../.."
HERE=lab/safari-hold-whose-fault
RUN=$HERE/run
rm -rf "$RUN" && mkdir -p "$RUN"
{
  sw_vers
  echo "Safari $(defaults read /Applications/Safari.app/Contents/Info CFBundleShortVersionString) $(defaults read /Applications/Safari.app/Contents/Info CFBundleVersion)"
  echo "Chrome $(defaults read '/Applications/Google Chrome.app/Contents/Info' CFBundleShortVersionString 2>/dev/null || echo none)"
  echo "control tree $(cat "$CONTROL/TREE")"
  uname -m
} > "$RUN/where.txt" 2>&1

rm -rf "$RUN/three"
git -c advice.detachedHead=false clone -q --depth 1 --branch "$THREE_TAG" --filter=blob:none --sparse https://github.com/mrdoob/three.js "$RUN/three"
git -C "$RUN/three" sparse-checkout set --no-cone /build/ /examples/jsm/offscreen/ /examples/textures/matcaps/matcap-porcelain-white.jpg /examples/webgl_worker_offscreencanvas.html /examples/main.css
echo "three.js $THREE_TAG $(git -C "$RUN/three" rev-parse HEAD)" >> "$RUN/where.txt"

echo '{}' > "$RUN/metadata.json"
(cd "$CONTROL" && exec python3 server/dev-server.py --port 8766 --metadata "$OLDPWD/$RUN/metadata.json") > "$RUN/page-control.log" 2>&1 &
PIDS=$!
python3 -m http.server 8770 --bind 127.0.0.1 --directory . > "$RUN/page-smallest.log" 2>&1 &
PIDS="$PIDS $!"
python3 -m http.server 8771 --bind 127.0.0.1 --directory "$RUN/three" > "$RUN/page-three.log" 2>&1 &
PIDS="$PIDS $!"
trap 'kill $PIDS 2>/dev/null || true' EXIT
for port in 8766 8770 8771; do for _ in $(seq 60); do curl -sf -o /dev/null "http://127.0.0.1:$port/" && break; sleep 1; done; done
for url in 8766/lab/redial-after-drop/handoff.html 8770/$HERE/smallest.html 8771/examples/webgl_worker_offscreencanvas.html; do
  echo "== $url"; curl -sI "http://127.0.0.1:$url" | tr -d '\r'
done > "$RUN/headers.txt"
python3 "$HERE/rounds.py" --out "$RUN" "$@"
python3 "$HERE/summary.py" "$RUN" | tee "$RUN/summary.txt"
