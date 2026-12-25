# JUMPS-THAT-WAIT-REVIEW: findings

Blind review, 2026-12-25, of PR 919 (`claude/jumps-that-wait` `859156ada` into `claude/release-v0`, merge base = its tip
`f238db911`) and `docs/queue/JUMPS-THAT-WAIT/page.md`. Not merged (the row's output).

## What was rerun (this container, Linux)

* Node tests of `client/view/` and `client/viewer/`: green. `jumps_test.py`, `pauses_test.py`: green. `cargo test -p series-server reports`: 11 passed.
* Comment budget ok; every line doc ≤ 12 288 bytes (the branch is a fast-forward of `claude/release-v0`, so the scratch merge is the branch).
* `scripts/gate.sh --quick --no-browser`: stops at its prerequisites, the WASM client not built here (`gate.log`), as the worker's did. Not installed.
* **CI did run** on `859156ada` (read 12-25): gate (product, lab, native), parts, deploy, gate-passed, all success. The page's "CI did not run" was true when written.
* Page §3 recomputed from `docs/FIXTURES.md`'s frame sizes (12- and 10-bit stored in 2 bytes), 256 MiB, and `dbts_b1`'s 107.4/23.2 MB: windows 15, 9, 54, 64, 65 (56 held); fills 28.8–33.5 MB exact, 6.2–7.2 MB view; times match the table to its RTT. §4's 60, ~140, ~625 recomputed.

## Mutants (15 made, by hand, each against the tests that cover its file)

Killed: the fill/after swap, the frame match dropped, held always, the tell not advancing, `filling` inverted, `held: true`,
jumps at `>= 1`, untold counted, schema 6 read, the first report read, the jump at step 0, `pauses.py`'s old unpacking.

**Survived:**
* **M8** `view-worker.js` `show` emits no `step`, and **M9** `viewer.js` drops the `step` event: every node test and the gate stay green, and `client/viewer/telemetry-check.mjs` (CI's deploy job) asserts the scroll's frames and waits but not `where`. The field the row exists for could be `null` in every real report with nothing red.
* **M7** `controller.js` `whereOf` without `!this.#oneFrame`: under the one-frame preset (`decode: 1`, which never sets `fillMs`) every unheld step would read "in the opening fill"; no test holds that branch.

## Findings

* **B1** (blocker): M8/M9. Fix: `telemetry-check.mjs`'s scripted scroll also asserts each kept step's fourth element is 0, 1 or 2 (not `null`), so CI's deploy job holds the wiring end to end. Mutate it.
* **m1**: M7. A controller test with `decode: 1`: `whereOf` gives `filling: false` before and after any take.
* **m2** (no action): `told` matches only the oldest untold step, so one tell lost would leave every later step `null`. Today a tell cannot be lost (messages ordered, `controller` set synchronously in `start`, `whereOf` cannot throw); recorded so a later change knows.
* **n1**: `jumps.py` counts any step of more than one frame as a jump, a fast wheel or slider step and a wrap (last→first) included. The page's question is a jump to a far frame; say the definition in the page and `jumps.py`'s usage, or count by distance outside the window. The `step` totals already answer the decision.
* **n2**: page §2 "about 880 steps": (16 384 − ~1 000) ÷ 17 ≈ 900; and "CI did not run" now reads as run, green.

Simpler form looked for: deriving `where` on the page from schema 6's fields is not possible (page §1, confirmed by reading:
`fillMs` on the dial's clock, steps on the module's). A boolean `held` plus the fill's end on the steps' clock would be one field
and one number instead of one field; it is not simpler to read. The 0/1/2 is the simplest found. Nothing outside the brief changed
(the line doc's trim: one moot owner wait dropped, wording shortened).

Fixtures and limits: synthetic report lines and node unit rigs only; no browser here; CI's runs read, not rerun. Nothing timed.
