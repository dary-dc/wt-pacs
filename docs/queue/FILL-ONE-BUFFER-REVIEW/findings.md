# FILL-ONE-BUFFER-REVIEW: findings (2026-12-23)

Blind review of `claude/fill-one-buffer` at `f78f47dff` (PR 705, draft into `claude/disk-fills-first` at `1062edaf6`,
the merge base: the merge is a fast-forward, so the merged tree is the tip's). Fixture: a 4-vCPU cloud container; no
time is quoted from it.

## Checked

* **The lever reaches the fill on every path (read).** Every session, WebTransport's ask and fill paths
  (`server.rs:382`, `:388`, `:413`) and WebSocket's (`websocket.rs:172`), builds its pipeline through
  `Sessions::pipeline`, which sets `fill_one_buffer`; `ProductPipeline::read_store` builds the one `FillReader` of a
  `Next::Fill` with it and the `TileReader` of a `Next::Tiles` without it. No other `FillReader::new` outside tests.
* **Nothing changes in the default build (read, then rerun).** `Sessions::new` sets `fill_one_buffer: false`; only
  `LabLevers::onto`, under `cfg(feature = "lab-levers")`, sets it; the default build refuses the flag (`main.rs` test).
  The one default-path edit, `peak_named` from `Ahead::Named` rather than `next.is_some()`, is the same value in both
  of today's arms (`Some` makes `Named`, `None` makes `Idle`; the error arm returns first).
* **Tests rerun (measured, this container):** `cargo test -p series-server --lib` passes in the `lab-levers` (184) and
  `telemetry` (180) builds. The default build passes 174 except `an_ask_finishes_ahead_of_the_fill_queued_before_it`,
  which failed 2 of 9 full-suite runs on the tip and 2 of 8 on the parent `1062edaf6`, interleaved: the known flake
  FLAKY-CHECKS-FIX owns, not this change.
* **Mutants redone** (`mutants.sh`, `mutants.txt`): M1 the lever ignored in `FillReader::read`, M2 its advice dropped,
  M3 the pipeline building its fill reader without it, M5 `onto` not copying it, M6 `peak_named` back to
  `next.is_some()`: each fails a test. **M4 survives** (B1). M7 (the default `Sessions::new` with the lever on)
  survives the default build's tests; no default-build path can set it, so it is not a finding.
* `run.sh`: `F1` passes `--fill-one-buffer` to the server `run.sh:112` builds with `lab-levers`; it joins the seeded
  order through `order.py row 4`; `--plan` lists the four arms and its read budget grows by 4/3 (24 525 to 32 700 MiB on
  this container), as the page's ~151 to ~167 GiB says for a 16 GiB host (derived, not run there).
* The page's prediction and its refutation (§3) are stated before any counted run; nothing was timed.
* Comment budget and the line-doc size step pass. `scripts/gate.sh --quick --no-browser` stops at its prerequisites
  (`client/transport/wasm/pkg/transport_wasm_bg.wasm` missing; nothing installed), as the work's own gate did: `gate.log`.
* The simpler form looked for: passing `next = None` under the lever would also drop the advice the brief keeps, so the
  guarded arm in `FillReader::read` is the least code.

## Blocker

**B1. Nothing tests that `Sessions::pipeline` carries the lever into the pipeline it builds.** Deleting
`.fill_one_buffer(self.fill_one_buffer)` from `Sessions::pipeline` (M4) leaves every test green, in the `lab-levers`
build too. `lab_lever_fill_one_buffer_reaches_the_sessions` says "reaches every session's pipeline" but asserts only
the `Sessions` field. The smoke does not catch it either: the lever's warning is logged by `apply`, before any
pipeline. So the link this row was asked to check (§its brief: "the lever reaches the fill on every path") is read
correct today but unguarded, and a break would make `F1` run as `F10` on the hosts and report the very tie §3
predicts. Fix: a test that a fill read through `Sessions::pipeline` names one frame with the lever and two without
(the shape `the_one_buffer_lever_reaches_the_fill_reader` uses), mutated by M4; the server test's claim stated as
what it tests.

## Minor (for the row that gathers minors)

**m1.** `docs/lines/codecs.md`'s trim cut why the element comparison was unfair (under `?play=element-url` the view
worker booted and a WebTransport session was dialled beside the MP4's fetch) and points "why" at
`docs/design/us-element-play.md`, whose head says only that it was shelved; restore the clause or point at where it is.
