state: started
started: 2026-12-04 13:22 UTC
heartbeat: 2026-12-04 13:25 UTC
by: T8dquftN
outputs: (pending) claude/phone-screen-build
## Resume
Pushed on claude/phone-screen-build: the tap in touch.js with its tests (mutated: every mutant killed but the "stepped" one, equivalent since condition 2 implies 3); panelOn and numberOf in screen.js with tests; index.html and viewer.js for body.tap (pointer: coarse, chosen once): the panel, the number top left, touch-action none, the strip and #ask fixed.
Next: browser check at 360, 412 and both landscapes (touch emulated), screenshots to docs/queue/PHONE-SCREEN-BUILD/, check.mjs --phones claims to the new rules, client/README.md, gate --quick.
Commands: cargo build --release -p series-server -p pack-series; bash client/transport/wasm/build.sh; bash client/decode/wasm/fetch_openjph.sh; bash client/decode/wasm/fetch_xxh3.sh.
