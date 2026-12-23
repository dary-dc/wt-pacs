# FILL-ONE-BUFFER-FIX-REVIEW: findings (2026-12-23)

Blind review of `claude/fill-one-buffer` at `cbf03fb32` (PR 705, draft into `claude/disk-fills-first`, whose tip is an
ancestor: the merge is a fast-forward, so the merged tree is the tip's) against FILL-ONE-BUFFER-REVIEW's B1 and the
fix's brief. Fixture: a 4-vCPU cloud container; no time is quoted from it.

## Checked

* **B1 closed (read, then mutated).** `lab_lever_fill_one_buffer_reaches_a_sessions_fill` (`server.rs`, `lab-levers`)
  builds the pipeline with `sessions.pipeline(store, Link::Detached)`, reads one fill frame (`Next::Fill { after:
  Some(1), first: true }`) and asserts `peak_named` 2 without the lever and 1 with it, the shape of
  `the_one_buffer_lever_reaches_the_fill_reader`. Its doc states that claim.
* **Mutants redone (measured, `mutants.sh` from the review, `mutants.txt`, `lab-levers` build):** M4 (the
  `.fill_one_buffer(self.fill_one_buffer)` line deleted from `Sessions::pipeline`), M4b (it passes `false`), M5 (`onto`
  drops the copy) each fail the new test, 183 pass 1 fail; M3 (the pipeline builds its fill reader without the lever)
  fails it and the pipeline's own test. M4 survived before the fix.
* **Tests rerun (measured):** `cargo test -p series-server --lib`: default 174, `telemetry` 180, `lab-levers` 184 pass,
  one run each (the known default-build flake did not show).
* **Nothing else changed (read).** `f78f47dff..cbf03fb32` touches `server.rs` (the test), `pipeline.rs` (a
  `#[cfg(test)] pub(super) fn fill_stats`, used by both tests, so no dead code in any build) and one line of
  `docs/lines/codecs.md`. No product line changes.
* **Simpler form looked for:** the test sits in `server.rs` beside `Sessions`, a sibling of `pipeline`, so it cannot
  read the private `fill` field; a test-only accessor at `pub(super)` is the least visibility that reaches it.
* Comment budget ok; every line doc within 12 288 bytes. `scripts/gate.sh --quick --no-browser` stops at its
  prerequisites (`client/transport/wasm/pkg/transport_wasm_bg.wasm` missing; nothing installed): `gate.log`. No CI check
  ran on `cbf03fb32` (none listed by the check-runs API).

## Blockers

None.

## Minor (for the row that gathers minors)

**m1.** The new test's doc ends "off by default", but both cases set `fill_one_buffer` explicitly; the default's value
(`LabLevers::default()`, `Sessions::new`) is not what this test asserts. Drop the clause or build the off case from
`LabLevers::default()`.

FILL-ONE-BUFFER-REVIEW's m1 (the codecs line's cut clause) still stands; this fix did not touch it, as its brief said.

ready to merge: claude/fill-one-buffer, cbf03fb32
