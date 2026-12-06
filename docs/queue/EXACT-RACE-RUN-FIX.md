state: done
started: 2026-12-06 07:06 UTC
heartbeat: 2026-12-06 07:08 UTC
by: B2dRVJyY
outputs: claude/exact-race-run 063f6351a (README corrections), 7f1142621 (docs/lines/client.md); docs/queue/EXACT-RACE-RUN.md corrected on claude/work-ledger. No PR (lab). Text only: no rows, no rerun, no code.
## Resume

Done. EXACT-RACE-RUN-FIX-REVIEW is due (a session that wrote neither the run nor this fix).

## Result

Text only on `claude/exact-race-run`, by `docs/queue/EXACT-RACE-RUN-REVIEW.md`; each change labelled *corrected 2026-12-06, after the review*, the old words quoted:
- **B1** closed: `lab/exact-race/README.md` §The race in plain words and this queue's `EXACT-RACE-RUN.md` plain words now say the view's other slices finished later under C once, +37 [+28, +68] ms (103 Mbit/s 46 ms 360 ms, press 2 during), and 0.2-1.0 s sooner on three links (*measured*, `rows/race-1206.race.md`).
- **M1** closed: the host check's correction now says that, read as registered, it cannot pass at 103 Mbit/s 46 ms (RTT + F / R = 0.213 s = 1.28 times F / R, *derived*), so it decides whether cells 4, 7, 8 count; the check at 04:36 used the corrected reading, written after the rows; the verdict is *not decided* either way (18 Mbit/s 800 ms press 2 during fails alone: -54 [-616, -4] against a -389 ms bar).
- **m1**: "10 of 10" -> 6 of 6 C loads (rounds 0-2); the 4 C rows of rounds 3-4 and `base`'s round-2 load at rest are the runner stopped; A arms' loads 11 of 12 (*re-counted from* `race-18m-46-20-loss1-cut-1206.jsonl`).
- **m2**: the host check at 103 Mbit/s 46 ms: A 1.01-1.18 on every queue, C 1.02-1.06 on 20 and 360 ms, 1.30 on 5 ms.
- **m3**: 92 ms: 1.40-1.44, `base` 1.40 (*re-computed*: medians 362.6 / 372.0 / 368.6 ms against 0.259 s).
- **m4**: noted beside the table: `race.py`'s rule column omits the view clause; checked by hand, no *pass* row moves.
- `race.py` over the six files still regenerates `rows/race-1206.race.md` byte for byte (*re-run*). No other claim moved. Gate not run: markdown only, no code touched.

Fixtures as the run's: one 4-core cloud host, headless Chromium, the userspace link, `dbts_b1` with its view at Q 8 G 1; this row ran no load.

In plain words, for the owner: the race's report told you C never slowed the rest of the series; on one link it did, by four hundredths of a second on a second press, and the report now says so. It also now says plainly that a check of the test machine was reinterpreted after the runs, that this reinterpretation decides whether three of the five links count, and that the conclusion, not decided yet, is the same either way. A few counts were also put right. Nothing was re-measured and no decision is asked of you.
