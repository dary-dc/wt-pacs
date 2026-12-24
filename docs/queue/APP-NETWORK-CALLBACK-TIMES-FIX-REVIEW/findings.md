# APP-NETWORK-CALLBACK-TIMES-FIX-REVIEW: findings

Blind review, 2026-12-24, of `claude/app-network-callback-times-fix` at `2d71722db` (draft PR 835 into
`claude/app-network-callback-times` `33bb68470`, a fast-forward). The reviewer wrote none of the work. Read against
`docs/queue/APP-NETWORK-CALLBACK-TIMES-REVIEW/findings.md`, the fix's brief and its plan.

## Closed as asked

* **B1.** For a move to no network the default `onLost` is heard from `max(line − LOSS_BEFORE_S, previous switch)`;
  `d_os_s` may be negative; `summary()` keeps `to is None` out of `k` (unchanged). The review's hand-made case now gives
  `heard: True, d_os_s: -0.06`, `unheard: 0`, no `k`. Nothing else in `switches()` changed but the anchor loop (m2).
* **M1.** `clocks_joined()`: every `clock` row's logcat stamp 0 to `JOIN_MS` = 5 ms after its `wall_ms`, else every
  switch of the sitting is void "the log's clock is not the app's wall clock"; no flag. The test's `app()` stamps logcat
  3 ms after the read. The page cites Android 11's `android_log_clockid()` and the two properties beside main's
  `CLOCK_REALTIME`; §On the phone records `ro.build.version.sdk`, `persist.logd.timestamp`, `ro.logd.timestamp`.
* **m1.** Checked on the rows: 48 of 48 lines `uid/pid:1000/642`; the order is `REQUEST`, `TRACK_DEFAULT` in all 24 switches.
* **m2.** The page states the first line is the anchor; the reader prints `second_line_s`, recomputed here 0.012 to
  0.285 s (24 of 24; the earlier review's "89 ms" lower end was not the reader's).
* **m3.** The three mutants are each killed by a new test (20 ms step, 2 s and 10.5 s windows, watch lost before the callback).

## Rerun here (*measured*, this container)

* `callback_times_test.py` on `2d71722db`: 37 ok. Against `33bb68470`'s reader: the join's three, the gap and both
  loss-before-the-line tests fail (6 FAIL); the m3 tests pass there, as they test rules the old reader already had.
* The reader on the committed `phone-net.jsonl`: `switches.jsonl` byte-identical, `summary.json` equal; against
  `33bb68470`'s `switches.jsonl` only `second_line_s` is added in each of 24 rows.
* 17 mutants written by this reviewer: 14 killed (JOIN_MS 50, the join's lower bound, the join always true, B1 reverted,
  the window without the previous-switch bound, at 50 s, applied to every move, `D_os` on logcat's stamp, events timed
  by logcat's stamp, the gap not printed, STEP_MS 50, MATCH_S 1, the watch at the callback removed, `to_none` in `k`).
  Three survive, n1 below.
* The page's decision, outcomes, prediction and table are not in the diff. Five files changed, all in the brief.
* `scripts/gate.sh --quick --brief` stops at its prerequisites (`client/transport/wasm/pkg` absent in this container,
  as for the fix row; not built here). The steps this change touches were run alone: the test above, `phone_net_test.py`,
  the comment budget (ok), the line-doc size (`docs/lines/native.md` 11 790 bytes, under 12 288, on the fast-forward).
  No CI check runs on this branch (not `claude/release-*`).

## Minors (none blocks)

* **n1.** Surviving mutants: the join's void applied only to heard switches (the page says "every switch of a
  sitting": an unjoined sitting's unheard switches would then count as unheard, which the table sends to §2's cover
  reopened — the code is right, the test lacks the case); `second_line_s` from the last line rather than the second
  (only two lines per switch on the emulator); the window's lower edge strict.
* **n2.** `clocks_joined()` is true for a sitting with no `clock` row (*derived*); `Logger.kt` writes them from the
  service, so a sitting in front only, with the service never started, is unchecked.
* **n3.** For a negative `D_os` the wall-clock step check compares the callback with itself (the last row at or before
  the line is the `onLost`), so it never voids; such a switch is kept out of `k`, so no number moves.
* **n4.** Merged onto `claude/release-v0`'s tip (scratch tree) PR 830's line doc conflicts in `docs/lines/native.md`
  with the 12-24 merges; both sides kept are 12 788 bytes, over 12 288. Not this fix's doing; whoever merges 830 trims.

Ready to merge: `claude/app-network-callback-times-fix`, `2d71722db` (into `claude/app-network-callback-times`).
