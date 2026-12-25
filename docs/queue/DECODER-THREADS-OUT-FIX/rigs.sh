# run_browser.sh's two TS rigs without its WASM-client prerequisite (no wasm-pack in this container)
cd "$1"; source client/contract/browser_env.sh; T=$(mktemp -d); STATIC=""
trap 'kill "$STATIC" 2>/dev/null || true' EXIT
start_static "$T/static.log"
for rig in dispatch downloader; do
  node client/contract/drive_page.cjs "http://127.0.0.1:$PORT/client/contract/page.html?rig=$rig&client=ts" > "$T/$rig.log" 2>&1; echo "$rig exit $?: $(grep -E 'checks passed' "$T/$rig.log" | tail -1)"
done
