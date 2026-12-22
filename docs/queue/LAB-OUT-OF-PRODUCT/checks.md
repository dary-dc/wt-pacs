# LAB-OUT-OF-PRODUCT: what was run, 2026-12-22, on `claude/lab-out-of-product` b1c7a996f (merged with `claude/release-v0` 55da266aa)

Container: 4-core cloud container, Chromium's SwiftShader, Node 22.24; no wasm-pack, no wasm32 target, no docker.
`scripts/gate.sh --brief` stops at its prerequisites (gate.log: the WASM client's pkg is missing); run instead, each passing:

* `cargo test -p series-server`: 159 lib tests (170 at 822bfd511 by count: 11 lab-arm tests now under lab-levers only);
  `--features lab-levers`: 177; `--features telemetry`; `cargo check` `--no-default-features`, `lab-frame-cache`,
  `cert-compression` (`--all-targets`); `lab`: `container-bench`, `disk-access-bench` tests (`--locked`).
* Every `node …` test step of the gate but four that need the TS and WASM builds (`client/transport/ts/test/run.mjs`,
  `client/telemetry/test/run.mjs`, `client/telemetry/test/session.mjs`, `client/contract/run.mjs`), which fail the same way at 822bfd511.
* `lab/paint-settle/check.mjs` (fence waits, counts right) and `mutants`: 4 of 5 caught; "one turn, no poll" survives,
  as it does at 822bfd511 with the old `client/paint/settle-check.mjs` (README corrected in place).
* `lab/frame-clock/sources.test.mjs` 3/3; mutants (no slice bound in `wait`; `raf` not re-armed) each fail one test.
* `client/paint/check.mjs --zoom1` and `bench --rounds 1` (the read settle now reaches the bench's paints).
* `deploy/web-files_test.sh`; `scripts/check_lab_absent.sh` OK here, and with this branch's script at 822bfd511 it fails
  twice: the stall literal in the default binary, `painter.js` in the web image.
* `scripts/comment_budget.sh` ok.
