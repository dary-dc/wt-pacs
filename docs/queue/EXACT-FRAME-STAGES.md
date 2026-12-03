state: started
started: 2026-12-03 11:26 UTC
heartbeat: 2026-12-03 11:37 UTC
by: wBAWgQnc
outputs: claude/exact-frame-stages (lab/exact-stages, predictions pushed)
## Resume
Plan: a lab-only stage recorder in the view worker under `?stages=1` (lab/exact-stages/stages-view.js, wired by
lab/viewer/hooks.js and levers.js, "stages" added to client/viewer/head.js's lab parameter list) reads each exact ask's own
stamps (ask, lastByte, dispatched, decodeStart, decodeEnd) plus the press, the paint and the label; a Playwright runner
(lab/exact-stages/run.mjs) opens dbts_b1-q8-g8 by scripts/demo-pair.sh, three presses a load (first one cold), fresh
context a load. Series built by `PATH=lab/av1/.venv/bin:$PATH scripts/demo-series.sh /tmp/claude-0/efs/series dbts_b1`
(meson from the venv). Branch claude/exact-frame-stages from claude/eval-release c5b811b9b.
Done: lab files and README with theory and predictions pushed (claude/exact-frame-stages). Next: series build (running),
then `node lab/exact-stages/run.mjs /tmp/claude-0/efs/series dbts_b1-q8-g8 --loads 10 --out lab/exact-stages/rows/loopback.jsonl`.
Done: rows (lab/exact-stages/rows/loopback.jsonl) and the result in lab/exact-stages/README.md §Result, c3e7d8b08.
Next: the gate (`scripts/gate.sh --quick`, after `cargo install wasm-pack` and client/transport/wasm/build.sh), then done.
