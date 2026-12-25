state: done
started: 2026-12-25 00:08 UTC
heartbeat: 2026-12-25 00:12 UTC
by: 5zi84cWp
outputs: findings docs/queue/NATIVE-KEEP-ALIVE-LATE-ROUTE-REVIEW/findings.md (ledger 7421ec8f4); reviewed 19ad38453, PR 845

## Plan

Decided by the brief: a blind review of PR 845 (`claude/native-keep-alive-late-route` at `19ad38453`), §Reviews, not merged.
1. Did the choice follow the amendment: the knob only if a source shows the route's timing is the cause; read M1 and the corrected sentence.
2. The page: pushed before the first counted run (commit times vs the workflow push and CI run's start); `d1c2ee891` changes nothing counted.
3. The rows: are they what the page says (arms, 20 rounds, seeded order, cell); recompute `runs.tsv` from the rows with `keep_alive_rows.py`, and the 109–134 ms and pings claims.
4. Does the third row follow from the pre-registered table; does C0-ka sit below its best (its keep-alive never fired).
5. Code: `emulated.py` default unchanged, `keep_alive_rows_test.py` mutants redone, nothing outside the brief changed; simpler form looked for.
6. The scope edits in `migration-arms-emulated.md` and NM §5.3, and the appended NATIVE-C0-FILL-MOVES.
Ends "ready to merge: branch, commit" or fix rows by the review fix loop.

## Resume

2026-12-25 00:10 UTC: 00:20 UTC: choice, page timing, order, runs.tsv recomputed, CPU checked. Found: E-err's resume measured from its own change row (send error, 67-96 ms after Wi-Fi lost); from Wi-Fi lost the arms tie; first-from-cell times are at the router, after the 40 ms cell delay. Next: mutants, then findings + fix rows
2026-12-25 00:08 UTC: claimed. Next: the brief.

## Result

Done, one blocker. Reviewed blind: PR 845, `claude/native-keep-alive-late-route` at `19ad38453`. Findings are in `docs/queue/NATIVE-KEEP-ALIVE-LATE-ROUTE-REVIEW/findings.md`.
Holds: the simpler form follows the amendment. No source shows the route's timing is the cause: `emulated.py` adds the route at once, and 12-22's C0 fill timed out in 19 of 20 (recounted). The page `1da9f5afc` came before the workflow `b231eb140` and CI run 51690059903. The order equals seed 20261225's, and `runs.tsv` regenerates identically. C0 and C0-ka were unbound and `done` 20 of 20, E-err `done` 20 of 20, CPU at most 8 %. The third row follows: nothing joins N, and `phone.py` is untouched. Five test mutants were redone and each was caught.
B1 (blocker): the resumes are timed from each arm's own `change` row. For C0 that row is the route (about 1.5 ms after Wi-Fi lost); for E-err it is its send error (67–96 ms). Measured from Wi-Fi lost, the three arms tie at 241–279 ms (measured, recomputed), so "E-err below C0-ka in all 20" is wrong. The "first datagram from `cell` 109–134 ms" was captured at the router, after `cell`'s 40 ms delay, so it left the client about 69–97 ms after Wi-Fi lost (derived). The verdict does not move.
Action: NATIVE-KEEP-ALIVE-LATE-ROUTE-FIX and its review appended (ledger `7421ec8f4`), and NATIVE-C0-FILL-MOVES amended on the capture's timing. Two minors (m1, m2) are noted.
Fixtures: one GitHub Linux runner, a netem emulation (20/40 ms, 50 Mbit/s, loss 0), release builds, one cell. No time here is a phone's.
For the owner, in plain words: the rerun was done the way the earlier review asked, and its conclusion holds: no keep-alive arm for the phone. But one of its tables made the "switch networks" client look about 80 ms faster than the "do nothing" client. That came from starting the stopwatch at different moments for each. Started at the same moment, the two recover equally fast here. A small fix row corrects the column and the sentence.
