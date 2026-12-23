# PHONE-ROWS-READER-REVIEW: findings (2026-12-23)

Blind review of PR 745, `claude/phone-rows-reader` at `7140dd940` into `claude/switch-wait-first-ask` (`cfcae20f6`,
an ancestor). The reviewer wrote none of it. The brief's plan is option (b), with the wait code shared and not copied.
That holds: `waited()` and `wait_columns()` are moved out of `one()` unchanged in effect. The diff touches only the six
files the brief names or implies: the reader, its test, `emulated_rows.py`, the gate's step, the README and the line doc.

## What was checked (measured, this container)

* **Waits recomputed by hand, one round of each arm, pace and fill.** The fixture is real client rows, not hand-made
  ones: the switch client's own `rows.tsv` from `lab/switch-client/rows/2026-12-22-emulated/runner-cells/lost-0-loss0-{pace,fill}`
  (`runs.tar.gz`), block 0. Each is put in a `phone.py` layout by `to_phone.py` (here), with a `switch` row
  `svc wifi disable` at the run's first `del_addr` netlink, which is the emulated reader's own switch time. Hand values
  were taken from the rows with `awk` alone. In each tuple, `a` is the first ask minus the switch, `wait` is the last byte
  minus max(ask, switch), and `land` is the last byte minus the switch (ms, rounded).
  * pace, frame 8: C0 (6, 189, 195); D1 (566, 107, 673); E-os (653, 107, 760); E-err (251, 199, 450).
  * fill, the frame in flight at the switch: D1, frame 8 (wait 516 967 − 322 527 µs = 194; part 9 367 / 86 803 = 0.108);
    E-os (489 601 − 306 392 = 183); E-err (780 805 − 296 696 = 484). C0 never lands it: "no frame landed after the switch".
  * `phone_rows.py` gives every one of these values. It also matches the committed `runner-cells/runs.tsv`
    (`emulated_rows.py` at the base) on frame, `a_ms`, `wait_ms` and `land_ms` in **240 of 240** runs (both loss cells,
    fill and pace, all four arms).
* **The writer's seven mutants, redone** (`mutate.py`, here): all seven fail `phone_rows_test.py`.
  * The reviewer's own eight: three fail (land from the ask, pace's latest frame, `os_ms` from a netlink before the switch).
  * **Five live**:
    1. the fill's frame in flight taken as the earliest-landing one;
    2. the in-flight test dropping `first_byte ≤ t_sw`;
    3. "positive" counting ties;
    4. the part summed over `broken` rows of any frame;
    5. the block dropped from the pairing.
* `phone_rows_test.py` passes (9 ok); `emulated_rows_test.py` is unchanged and green; `phone_test.py` green. The comment
  budget is ok and the line docs are within 12 288 bytes.
* **The gate**: `scripts/gate.sh --quick --no-browser --brief` stops at its prerequisite: no
  `client/transport/wasm/pkg/transport_wasm_bg.wasm`, the same stop the writer reports; log `gate.log`. `gate.yml` runs
  on no push to, and no PR into, `claude/phone-rows-reader` or `claude/switch-wait-first-ask`, and the commit has no
  check run, so no CI gate has run on it.

## Blocker

**B1. The summary groups rounds by the setting; the pre-registered rule groups them by the cellular network's
presence.**
`docs/native/evidence/native-migration.md` §5.3, verbatim: "the settle time and the cellular network's presence at the
switch are logged per round, and each rule below groups rounds by that presence, not by the setting", and "The decision
rule, fixed now. Wi-Fi lost, mobile up at the switch:".
`phone_rows.py` keys every line and both stderr tables on `condition = f"{cycle['ask']}-{cycle['always_on']}"`, the
setting. It never reads the cycle's `cellular_present`, which `phone.py` logs per cycle, and its lines do not carry it.

The two differ whenever a settle does not hold. `set_always_on` logs `held` and goes on after 60 s. They also differ
whenever the network appears or goes between the settle and a cycle.
In those cases, the D1 − E-os medians and the 9-of-12 count that sitting N's verdict is read from are computed over the
wrong rounds. The tables are also labelled with a grouping the rule forbids, and the output TSV gives no way to regroup
without a join on `rounds.jsonl`.
The fix:
* carry `cellular` (the cycle's `cellular_present`) on each line;
* group both tables by ask and presence, the setting kept as a column;
* add a test where one cycle's presence differs from its setting.

## Major

**M1. The new test's fill cycles are not shaped as the client writes a fill, so the branch §5.3's fill statistic runs
through has no test.**
The fixture's `fill` cycles carry `ask` rows (frames 7 and 8). A fill writes one `fill` row (`run.rs`, `StreamFrames`)
and no `ask` rows. That is also what the 240 real runs above and the fake adb's client write.
So `waited()`'s no-ask branch ("the last frame in flight at it") is the one every phone fill takes, and it is not
exercised. Mutants 1 and 2 above live in both tests.
The code is right on real rows (the hand values and the 240 above), so this does not block. Fix it with B1: a fill
written as the client writes it, with two frames in flight at the switch landing at different times.

## Minor

* **m1.** Three lines of the summary and the part are untested (mutants 3 to 5): a zero difference, more than one block,
  and a `broken` row of another frame. One more block and one tie in the fixture close them.
* **m2.** The PR body says "CI's run is the full check". No gate runs on this branch or its base (above), so the
  sentence promises a run that does not happen. Name the steps run by hand instead, as the status file does.
* **m3.** The medians are over landed cycles only. On the emulated C0 fill cell the table gives `cycles 20, done 1,
  median_wait_ms 207`: one landed and 19 did not. Sitting N runs no C0, but a column of the waits counted would make it
  plain.

## Fixtures and limits

Real switch-client rows from GitHub's runner under the emulated link (2026-12-22, `dbts_a1` frames, two loss cells,
one switch per run, Wi-Fi lost only). No `back` switch, and no `phone.py`-written `rounds.jsonl` beyond the fake adb's.
The switch row is placed at the netlink time, not at a `sh -c` command's time as on a phone. No phone's rows exist yet.
Behaviour only: no time here is a phone's.

Not merged: B1 is open. PHONE-ROWS-READER-FIX and PHONE-ROWS-READER-FIX-REVIEW are appended.
