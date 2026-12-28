# SCHEME-CHECK-SLOW-BYTES-WRITE-TIMES-REVIEW: findings

Reviewed: `claude/iphone-scheme-check-stall` at `0ff7ceecea` (PR 1084), `docs/app/evidence/scheme-check-stops-short.md`
§Slow sessions by the server's write times (protocol and results), its rows under `runs/52200230052-524dc72cf-ios27/` and
`runs/52206518625-09b916398-ios27/`, and `lab/viewer-shell/ios/slow_sessions*.py`. Blind: this session wrote none of it.
The scripts I wrote to recompute are under "Recomputed". Every number below is *derived* from the committed rows.

## Checked and holding

* **Protocol before the run.** `dfd847690f` (02:02:24 UTC) and the stop change `09b9163989` (02:02:36) come before
  run 52206518625 (created 02:02:40, head `09b9163989`, push event). No run started at `dfd847690f`. Between `524dc72cf`
  and `09b9163989`, only `named-link.sh` (the stop: `SLOW=2`, `VISITS=48`) and the new `slow_sessions.py` changed in
  `lab/`, `server/` and `.github/`. The protocol held as written.
* **Slow sessions recounted** by my own reading of the rule (any span over 3 s under 3×10⁵ B/s between the first rise
  and the last 16 kB). I wrote it before reading `slow_sessions.py`. 52200230052: 11 of 26 path sessions (0, 1, 8,
  14 to 18, 20, 21, 24). 52206518625: 4 of 8 (1, 4, 5, 6). Both match the page. None of them lost a packet.
* **The runner's sampler.** `slow_sessions_runner.py` reproduces the page: 9 of 11 and 4 of 4 windows meet a `ps` gap
  over 8 s, with a chance of 0.29 to 0.42 per window. The chance stays about the same when it is measured only over
  the time path sessions were open (0.30 and 0.38, against 0.29 to 0.41 and 0.41 to 0.42 over the whole span). So
  idle time between visits does not inflate P(at least 9 of 11) = 0.0005.
* The server's `ps` share is 30.3 % at most (52200230052) and 14.3 % (52206518625). It appears only in samples where it
  ranks in the top six (76 of 282, 4 of 27). The page's "when sampled" is right.
* The fix row SCHEME-CHECK-RUNNER-STALL-PROBE and its review are in the queue file. The verdict is marked provisional,
  and its scope names the fixtures. The comment budget holds on the four lab files.

## B1: the S/W tally breaks the protocol's own W threshold (blocks: the results' counts are wrong)

The protocol says W is an ask "written over 1 s after the ask". The page applies that to path 4 (52206518625): its
asks for frames 2 and 3 were not written before the close 3.2 s later, so W. It does not apply it to two other sessions:

* **52200230052, path 8 (relay 9):** the page asked for frames 7, 8, 9, 15 and 17 at 416.130 to 416.473. None of them
  was written by the close at 419.403, which is over 1 s. The page counts this session as "S at its edge". It reads
  only frame 6 (0.51 s).
* **52206518625, path 6 (relay 7):** the ask for frame 1 came at 1798424453.561 and `ask written frame=1` at 02:20:56.220
  (1798424456.220), **2.66 s** later and before the close at 456.557. `slow_sessions_logs.py` prints `(1, 2.66)` for
  it. The page says "asks written 0.14 to 0.18 s after the relay passed them" and counts S.

By the protocol's threshold the 15 are **S in 9, W in 4, cwnd/RTT under 1 MB/s in 2**. The page says S in 11, W in 2,
and the commit says S in 12. The fix: correct the counts in place in the results, in the verdict's "cwnd/RTT over
1 MB/s in 13 of 15" where it is used as S's premise, and in the status file's Result. The verdict's direction stands:
path 8's window overlaps a 27 s `ps` gap and path 6's a 25 s one, so all 4 W cases lie inside the runner's stalls.

## M1: P(4 of 4) = 0.03 counts one stall three times

In 52206518625, paths 4, 5 and 6 all lie inside one 25 s `ps` gap (1798424434 to 459). The binomial treats them as
four independent draws. As two independent events (path 1's gap and the 25 s one) the chance is about 0.38² ≈ 0.14.
The 52200230052 windows each meet a different gap, so P(at least 9 of 11) = 0.0005 is not affected. The fix: say
"two stalls" for this run, or drop its P.

## M2: the previous review's m1 is not corrected (the brief's note)

The page still says "over all 1 260 asks matched to their first `ask written` … up to 4.4 s". Recomputed: 1 260 of
1 263 asks are matched within a 5 s window, with a median of 0.29 s, 445 over 0.5 s and a maximum of 4.42 s. With a
10 s window, 1 262 are matched, and relay session 20's frames 6 and 5 wait 5.17 and 5.71 s. With no window, frame 7
of relay session 9 waits 45.3 s. The matching is by frame across sessions, because the server's log names no session.
So session 9's "4.2 to 4.4 s" lags are another session's writes of the same frames, not session 9's. The sentence
should name the window, the 3 unmatched asks and that caveat.

## Minors (wording only, for the gathering row)

* m1. Session 24 meets P3 only by the letter. Its window's samples come 0.27 to 0.44 s apart except one at 0.79 s, its
  cwnd stays at 0.03 MB, and it meets no `ps` gap over 8 s. "P3 is borne out in all 15" should name it as the weak
  case, and the "read before this run" paragraph already does. P3's refutation threshold (under 0.4 s) is loose
  enough that one late sample passes it.
* m2. `docs/lines/app.md` line 63 says "(slow: the runner stalls)", which reads as settled. The verdict is provisional.
* m3. `docs/app/evidence/iphone-named-buffer-link.md` line 180 says "Its cause is owed, and is read next". It could
  point to `scheme-check-stops-short.md` (a new figure reaches the old choices).
* m4. Commit `0ff7ceecea`'s message says "S in 12". The worker already noted this, and B1 changes the count again.

## Recomputed

Scripts in this session's scratchpad, not committed: a slow-session recount from `path.jsonl`, the `ps`-gap chance
over the time sessions were open, and the asks matched to `ask written` by window. Their outputs are quoted above.

## Verdict

Not ready to merge. B1 and M1 to M2 are corrections in place on one page. None of them changes the verdict
(provisional: the runner stalls and the server stalls with it) or its fix row. Fix row appended:
SCHEME-CHECK-SLOW-BYTES-WRITE-TIMES-FIX and its review.
