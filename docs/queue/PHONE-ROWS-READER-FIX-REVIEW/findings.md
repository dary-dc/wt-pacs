# PHONE-ROWS-READER-FIX-REVIEW: findings (2026-12-23)

Blind review of PR 745's fix. The PR is `claude/phone-rows-reader` 7140dd940..840c6951b, into `claude/switch-wait-first-ask`
`cfcae20f6`, which is an ancestor. The reviewer wrote none of it. It is read against `docs/queue/PHONE-ROWS-READER-REVIEW/findings.md` (B1, M1),
the fix's brief and `docs/native/evidence/native-migration.md` §5.3 on the branch.

## What was checked (measured, this container)

* **Nothing else changed.** The diff touches four files: `phone_rows.py`, `phone_rows_test.py`, `lab/switch-client/README.md` and
  `docs/lines/native.md`. `emulated_rows.py` and `emulated_rows_test.py` are untouched.
* **B1 is closed.** Each line carries `ask`, `setting` and `cellular`, which is `int(cycle["cellular_present"])` and is bool in
  `phone.py` l. 155. Both stderr tables are keyed on ask and presence, and they list the settings each group ran under.
  A round is (block, ask, setting) and stays the pairing key. That holds because a block holds each condition once (`phone.py` l. 42–47).
  A round whose two arms logged different presence is `mixed`. The test has a cycle with setting 0 and presence 1 (cycle 9).
  This is the simplest form: the key is changed where it is built, and no file is added.
* **M1 is closed.** Fill cycles 2 to 7 carry one `fill` row and no `ask`. A reconnect's re-fill row `fill 7 conn=1` has the
  shape that `run.rs` l. 162 and l. 605 write. Frames 7 and 8 are in flight at the switch and land 50 and 100 ms after it.
  Frame 9 begins after it.
  Recomputed by hand on cycle 3: the switch is at 1 150 000 µs and frame 8's last byte at 1 250 000 µs, so the wait is 100 ms, from the switch.
  The test asserts (8, 0, 100, 100).
* **Tests.** `phone_rows_test.py`, `emulated_rows_test.py` and `phone_test.py` pass.
* **Mutants.** The fix's `mutate.py`, rerun, gives 20 of 20 killed (`mutants-fix-script.txt`). The first review's `mutate.py`,
  rerun, gives 14 of 14 that apply killed; its block mutant does not apply to the new code, and the fix's script carries it in adapted form (`mutants-review-script.txt`).
  Ten mutants of my own (`mutate-mine.py`, `mutants-mine.txt`): **five killed, five live** (below).
* **320 emulated runs.** These are the four `lost-0` cells of `rows/2026-12-22-emulated/runner-cells`, put in `phone.py`'s
  layout by the fix's `to_phone.py`. The reader equals the committed `runs.tsv` on frame, a_ms, wait_ms and land_ms in **320 of 320**.
* **Scratch merge onto `claude/switch-wait-first-ask`.** It is clean. The comment budget is ok, the line docs are within
  12 288 bytes, and all three tests exit 0 (`hand-steps.txt`). `scripts/gate.sh --quick --no-browser --brief` stops at
  its prerequisite here, with no built WASM client, as it did for the writer and the first review (`gate.log`). No CI gate runs on these branches.

## Blocker

**B1. A fill round that did not straddle the switch is counted.**
§5.3, verbatim: "A fill round counts only when its rows show at least one frame with its first byte before the switch and
its last after; one that does not is reported and run again once."
`phone.py` logs each cycle's `straddles`. It also reruns a non-straddling fill once as attempt 2 (l. 164).
`phone_rows.py` never reads `straddles`, and the summary takes each round's last attempt. When attempt 2 does not straddle
either, `waited()` falls back to the next frame to land after the switch. The round then enters the medians and the D1 − E-os count.
Shown on `demo/` (here): one fill cycle, attempt 2, `straddles: false`. Frame 7 lands before the switch. Frame 8 begins 300 ms after it.
The reader gives frame 8 a 500 ms wait, and the summary counts it (`fill 1 lost D1 … waits 1, median 500`).
The fix:
* a fill line whose cycle has `straddles` false carries a note, such as `no frame in flight at the switch`, and no wait;
* it stays out of both tables, which count it apart as reported;
* a test with such a cycle, mutated.

Pace is unaffected: its frame is the first one asked.

## Minor (these are test gaps; the code is right on every row read here)

Five of my mutants live:
* **m1.** `if arm == "D1"` → `if arm != "E-os"`. With this mutant, C0 − E-os enters the D1 − E-os pairs. No test round has a C0 that lands beside an E-os.
* **m2.** The land median computed from the waits. Pace `back` D1 has a land that differs from its wait (150 against 250 ms), but the test asserts only its paired difference.
* **m3.** `<=` → `<` in the fill's in-flight test. This is a first byte at the switch's microsecond. Note also that `phone.py`'s `straddled()` uses
  `<`, the reverse of the reader's `<=`. With B1's fix the two should agree. `straddled()`'s `<` is the protocol's "before".
* **m4.** The no-frame-in-flight fallback made to return none. This is the path B1 is about, so B1's test closes it.
* **m5.** The E-os partner looked up by ask and block without the setting. No test block is one where taking the other setting's E-os changes a value.

These cost a fixture line each. They go in B1's fix if they fit; none blocks alone.

## Fixtures and limits

The fixtures are hand-made rows (the test and `demo/`) and GitHub-runner emulated rows (2026-12-22, `dbts_a1` frames, `lost-0` cells,
Wi-Fi lost only). The switch row was placed at the netlink time. The emulated rows contain no `back` switch and no non-straddling fill.
Behaviour only: no time here is a phone's, and no phone's rows exist yet.

Not merged: B1 is open. PHONE-ROWS-READER-FIX-2 and PHONE-ROWS-READER-FIX-2-REVIEW are appended.
