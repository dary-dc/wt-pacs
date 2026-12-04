state: started
started: 2026-12-04 18:08 UTC
heartbeat: 2026-12-04 18:27 UTC
by: SzJmyAt8
outputs: claude/full-screen-check-fix (from claude/release-2026-12-04 c299b0c32); runs in docs/queue/FULL-SCREEN-CHECK-FIX/
## Resume
Tip c299b0c32 (after PHONE-SCREEN-BUILD-REVIEW). Built: client/decode/wasm/fetch_openjph.sh, fetch_xxh3.sh,
client/transport/wasm/build.sh, cargo build --release -p series-server -p pack-series. One run of --phones: 27 s, pass.
Running from the product's root: bash <ledger>/docs/queue/FULL-SCREEN-CHECK-FIX/repeat.sh 30 0 <ledger>/docs/queue/FULL-SCREEN-CHECK-FIX/idle.log,
then the same with 30 3 and load.log. A resume re-runs only the runs missing from the logs.
Idle: 30 of 30 pass (idle.log). Loaded: run 4 of 30 failed (47 s) and repeat.sh stopped on it with no FAIL line kept (set -e on an empty grep); fixed to keep each failing run whole, the other 26 running (load.log). A resume runs only what the log lacks.
