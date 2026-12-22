# MINOR-DEFECTS-FIX-REVIEW: findings (2026-12-22)

Blind review of PR 636, `claude/minor-defects-fix` `f9d6e6557` (tests `741f1abf8`), parent `claude/release-v0` `55da266aa`,
against MINOR-DEFECTS-FIX's plan and `docs/queue/DEFECT-HUNT/page.md` S1, S2, S3, C1, C4 (S3 in DEFECT-HUNT-REVIEW M1's form).

## Claims rerun (measured, this container)

* At `741f1abf8` all five new tests fail with the page's texts: S1 `attempt to multiply with overflow` (`loss_bound.rs:81`),
  S2 and S3 `frame 3 failed for frame 2's read: … failed by the test lever`, C1 `on disk false; failed 1,2,3`, C4 `4 !== 1`
  (`controller: 79/80`). At `f9d6e6557` all pass.
* Merged tree `b8192b70e` (`claude/release-v0` `524e57ed0` + the branch, no conflict): `series-server` tests 173 passed
  (default, io_uring on, not skipped here) and 160 passed without io_uring; `downloader.test.mjs`, `controller.test.mjs` green;
  comment budget ok.
* Not run: `scripts/gate.sh --quick` stops at its prerequisite `client/transport/wasm/pkg/transport_wasm_bg.wasm` (no wasm32
  target here; not installed, by the procedure); the client type-check (no `node_modules`). No CI run exists on the branch.
  Log: `gate.log` here.

## Mutants redone (on `f9d6e6557`, the branch's tests)

| mutant | result |
| --- | --- |
| S2 reverted (settle fails on any error) | killed by `a_seek_is_not_failed_by_the_read_it_abandoned` |
| S2 drops every settle error, the asked frame's too | **survives** (m1) |
| S3 reverted (recycle wait's error returned) | killed by `a_tile_read_is_not_failed_by_a_read_it_abandoned` |
| S3 naive (every recycle wait error dropped: the form M1 called unsafe) | **survives** the branch's tests (M1); killed by the test below |
| S3 in M1's exact form (`read.is_none()` only) | survives (the added `key.is_none()` is a tightening, see n1) |
| S1 reverted | killed |
| C1 reverted (no wake in `fail`) | killed |
| C4 reverted | killed |

## Findings

No blocker. Nothing outside the brief changed (8 files: the four fixes, their tests, `docs/adr/disk-access.md`'s open item
corrected in place, `docs/lines/metadata.md`). Simpler forms looked for: none simpler at equal behaviour.

* **M1 (test gap, the safety clause).** The tile fix's guard against reusing a slot whose ring read is still in flight
  (DEFECT-HUNT-REVIEW M1: `begin` would `fit` and read into a buffer the kernel may still write) is held by no test on the
  branch: the naive mutant passes. Shown testable here: `ring-recycle-test.patch` adds
  `a_recycled_slot_with_a_ring_read_in_flight_is_not_reused` (one slot holding an unnamed frame, its ring read on a pipe that
  never lands, the wait failed by the `FAILED_WAITS` lever). It passes on the fix, M1's form and the reverted form, and fails
  on the naive mutant (`Err(Elapsed)`: the slot reused, the read parked under the live entry). Action: the patch is ready to
  be taken onto the branch with its doc comment tightened; the code is right as it stands (read and shown), so no fix row.
* **m1 (S2's guard untested).** Dropping the asked frame's own failed read-ahead too would re-read it once and fail on its own
  (theory). Either form is right; the branch's stricter form costs no second read on a failing device. Nothing to do.
* **n1 (theory).** When slot `w`'s own ring read fails in the same reaped batch as another slot's failed resubmit, the
  recycle now drops that resubmit's error too. Harmless by reading: a failed `submit` leaves its entry queued and `park`
  resends it (`uring_reader.rs` `submit`, `park`); "SQ full" cannot occur, the ring having one entry per slot and a slot one
  read at most. The ADR's remaining open item names the related case.

## Fixtures and limits

Unit tests only: synthetic 2–5-frame bundles, the store's fail-reads lever, `FAILED_WAITS`, a pipe as the ring's file,
stand-in OPFS, transport and decoders, one 4-core cloud container with io_uring available. No browser, network, phone or
lab host.

ready to merge: claude/minor-defects-fix, f9d6e6557
