# LAB-OUT-OF-PRODUCT-FIX: checks, 2026-12-22

Fixture: a cloud container, Node 22, Chromium's SwiftShader; no wasm-pack, so the gate stops at its prerequisites (gate.log: the WASM client pkg missing).

* `cargo test --lib` default 159 passed, `--features lab-levers` 177 passed (at e5088d728); default build one warning, the pre-existing `uring_reader.rs` deprecation.
* `check_lab_absent.sh` OK; `comment_budget.sh` ok; `clock.test.mjs` 3/3; `measure.test.mjs` 13/13.
* The gate's 48 `node` steps run one by one: 42 pass. Four are TypeScript build outputs the gate compiles first (missing here: contract/run, telemetry run and session, transport ts run). `client/viewer/crafted.mjs` (`?client=ws`) and `scripts/perf_counts.mjs` fail the same way at b1c7a996f, before this row's commits: not this change.
* m1's callers: `git grep` for `LAB_SOURCES`, `frame-clock/sources`, and any import of `sources` in js/mjs/ts/html/sh/py: only the file's own test.
