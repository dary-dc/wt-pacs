state: started
started: 2026-12-04 02:46 UTC
heartbeat: 2026-12-04 02:50 UTC
by: Lqy7nfN3
outputs: claude/full-screen (from claude/release-2026-12-03 at its tip, Amendment 16)
## Resume
Pushed on claude/full-screen: 3c058be34 (client/viewer/fullscreen.js and its test, five mutants killed; index.html viewport-fit=cover, safe-area insets as --top/--left/--right/--bottom, the bar's #full; viewer.js `f`, Escape left to the browser in full screen; strip.js; deploy/web-files.sh; gate line) and the check (check.mjs --phones: widths 320-430, the control's cost in height, fullScreen()). Next: run client/viewer/run_check.sh's --phones line (prereqs building: wasm-pack, transport wasm, fetch_openjph/xxh3, cargo release), mutate the check, docs/client/evidence/full-screen.md with the sources, client/README.md *Full screen*, docs/lines/client.md, gate --quick.
