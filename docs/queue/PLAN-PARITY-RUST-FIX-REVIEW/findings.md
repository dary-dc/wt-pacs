# PLAN-PARITY-RUST-FIX-REVIEW: findings

Blind review of `claude/plan-parity-rust-review` at `5eac1b221` (fix `dbef1ba88`, line doc `5eac1b221`; PR 882 into
`claude/plan-parity-rust`, which is PR 880), by a session that wrote neither the study, its review nor the fix. Against
`docs/queue/PLAN-PARITY-RUST-REVIEW/findings.md`.

## Closed as findings.md states them (*read*, 2026-12-25)

* **B1 closed.** T8 and §3's lost-link row are corrected in place, the old words quoted; §4's table has a row for a loss
  longer than one dial, labelled *read*, its Rust cost labelled *estimate* (about 8 lines) and the re-want *theory*; the
  limits say the stand-in runs neither re-dial; §5 and `design.md`'s one line carry it. The outcome of the verdict does not
  move (still "it differs in cases a reader meets", with a price list), only the total, about 50 to about 60 lines.
* **Cited lines reread at `2b7610d05`**, each as the page states it: `client/transport/downloader.js` `deadlines`
  (l. 32: `redialMs: 1000, tries: 6`), `resume` l. 713–737 (25 lines; after six tries it fails every wanted and owed frame
  with `lost` true), `live` and `DialError` l. 1043–1058 (15 lines and a blank); `client/view/controller.js`
  `refused` l. 472–485, its lost branch l. 474–480 (7 lines with its brace, "6"); `client/native/src/view.rs`
  `redialling` l. 201 (`dial_bounded(...).await?`, no retry: `transport.rs` `dial_bounded` is one `connect`);
  `client/native/src/window.rs` `on_thread` l. 430–439 (an error ends the process, `std::process::exit(1)`).
* **m1 to m4 closed**: m1 in §2's limits; m2 in §4 and §5 (23 and 19 of 39); m3 in §4's eviction row (5 of 16); m4 in T6.
* **Nothing else changed**: three files since `a4bc1cbdb`, `docs/native/evidence/plan-parity.md`, `docs/native/design.md`
  (one line), `docs/lines/native.md`; no code, no rows. `scripts/check_links.py` adds nothing new (3 unresolved, all in
  older files). No mutant to redo: the fix holds no code.

## Minors (wording; for the end-of-file gathering row, no fix row)

* **n1.** T8: "A loss longer than one dial the browser's controller sees". The controller sees it only after six re-dials
  a second apart (about 6 s, more if a dial hangs); a loss of two to six dials is mended inside the browser's downloader,
  seen by neither planner, while the Rust closes. §4's row says it rightly; T8 should say "longer than six".
* **n2.** §5: "It stops at the first and last frame" now follows "the Rust app closes", so "It" reads as the app; it is
  the planner.

## Not run here, and the gate

* **Rig and wire `--expect`: not rerun.** `plan-probe` needs `ingest/tools.sh`'s `libdecode.so`, and its build stops at
  `meson: command not found` in this container; nothing is installed (the worker's procedure). Both scripts end on a
  missing `target/debug/plan-probe`. The fix changes no code and no rows, and the previous review reproduced all 19 rig
  rows and 8 wire rows at the same plans.
* **Gate on the merged tree** (`claude/plan-parity-rust` + `--no-ff` of `5eac1b221`, local `7d0d32d18`, `--quick
  --parts lab,native`; the product part needs `wasm-pack`, absent): **red** on one test,
  `lab/phone/viewer_cells_test.py` `test_each_switch_keeps_when_its_command_was_issued_and_returned`:
  `0.049999999999999996 not greater than or equal to 0.05`. Not this change: it touches nothing under `lab/phone/`, and
  the test fails alone 6 of 6 at `da79093cf` (PR 880's tip), 4 of 6 at `claude/release-v0` `851d5130c`, 1 of 6 on the
  merge. *Cause, read:* `switching` (`lab/phone/viewer_cells.py` l. 381–393) rounds `issued` and `s` to the millisecond
  each, so a 50 ms sleep can read 0.049; the test asks 0.05 of the difference. Log: `gate.log` beside this file. Fix row
  VIEWER-CELLS-SWITCH-TEST and its review appended. CI did not run.

**Not merged**: the merge rule asks the gate green on the merged tree, and it is red (above, not this change). The
review finds no blocker: **ready to merge: `claude/plan-parity-rust-review`, `5eac1b221`** into `claude/plan-parity-rust`
(PR 882), and PR 880 after it, once VIEWER-CELLS-SWITCH-TEST lands or the coordinator accepts the red step as the base's.
