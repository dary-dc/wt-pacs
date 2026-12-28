# SCHEME-CHECK-SLOW-BYTES-WRITE-TIMES-FIX-REVIEW: findings

Reviewed: `claude/iphone-scheme-check-stall` at `dcc6b77b79` (PR 1084), the fix's commit `1d19f94763` against
`docs/queue/SCHEME-CHECK-SLOW-BYTES-WRITE-TIMES-REVIEW/findings.md` (B1, M1, M2). Blind: this session wrote none of
the work or the review. Every number below is *derived* from the committed rows under
`docs/app/evidence/scheme-check-stops-short/runs/52200230052-524dc72cf-ios27/` and `.../52206518625-09b916398-ios27/`.

## Nothing else changed

The fix's work is `1d19f94763` (the page only, 28+/13−) and the line-doc pair `25b1102a6e`/`dcc6b77b79`, whose net
diff is nil. `253844e2ab` and `bdca38b44d` in the same range (the 50 ms lateness probe, `lab/viewer-shell/ios/`) are the
probe row's, not this fix's. Every edit in `1d19f94763` is a strike-and-date correction in place.

## B1: closed

* 52200230052, relay session 9 (path 8): asks for frames 6, 7, 8, 9 at 416.130/416.131, 17 at 416.350, 15 at 416.473;
  `ended: the page closed` at 419.403. `server.out` has `ask written` for frame 6 at 416.644 (0.51 s) and for 8, 9,
  17, 15 only at 420.555 to 420.618, after the close and after session 10 asked for the same frames (420.189 to
  420.446); none for 7. Unwritten 2.93 to 3.27 s to the close: **W**.
* 52206518625, relay session 7 (path 6): ask for frame 1 at 453.561, `ask written frame=1` at 02:20:56.2198Z =
  456.220, **2.66 s**, before the close at 456.557; session 8 opened at 456.609, so the write is session 7's. **W**.
* `slow_sessions_logs.py` on both runs: cwnd/RTT under 1 MB/s in paths 1 (0.5) and 14 (0.3) of 52200230052 only;
  a write over 1 s in paths 8, 17 there and 4, 6 here. **S in 9, W in 4, cwnd/RTT under 1 MB/s in 2** — the page's.
* `slow_sessions_runner.py`: the four W windows overlap `ps` gaps of 27, 9, 25 and 25 s, as the page says.
* The ledger's `SCHEME-CHECK-SLOW-BYTES-WRITE-TIMES.md` Result is corrected the same way.

## M1: closed

The runner script prints chance 0.41 to 0.42 per window and P(at least 4) 0.0304 for 52206518625; paths 4, 5, 6 share
the 25 s gap. The page strikes P(4 of 4) 0.03 and gives two stalls, P about 0.14 to 0.17 (0.38², 0.41 × 0.42), no
evidence on its own. P(at least 9 of 11) 0.0005 is kept, and is unaffected.

## M2: closed

My own matcher (each relay `request_frame` to the first `ask written` of the same frame at or after it, 5 s window):
**1 263 asks, 1 260 matched, median 0.29 s, 445 over 0.5 s, max 4.42 s; unmatched session 9 frame 7 (45.3 s), session
20 frames 5 (5.71 s) and 6 (5.17 s)** — the page's sentence word for word, with the across-sessions caveat.

## The verdict's direction

Kept, and rightly: W is now 4 of 15, all inside `ps` gaps over 8 s; cwnd/RTT over 1 MB/s in 13 of 15; no server fix
due, provisional. Line 252's "13 of the 15 windows (… 4 of 4 here)" is a count of windows, not the struck P: right.

## Minors (wording, for the gathering row)

* n1. Line 237 keeps "Paths 5 and 6 … **S**" with "(path 6 W, corrected below)" in the middle; striking "and 6" would
  read cleaner.
* m1 to m4 of the earlier review remain for the gathering row, as the fix's Result says.

## Gate

`scripts/gate.sh --quick --no-browser --parts lab` at `dcc6b77b79`: OK in 194 s (two lab tests skipped: pydicom/FFmpeg, netem); `gate.log` in this folder. CI's gate did not
run (PR 1084's base is not `claude/release-v0`).

## Verdict

ready to merge: claude/iphone-scheme-check-stall, dcc6b77b79 — for this fix (B1, M1, M2). The probe commits
`253844e2ab` and `bdca38b44d` on the same branch are not reviewed here; they go by their own row's review. Not merged.
