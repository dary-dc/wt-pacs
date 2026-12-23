state: done
started: 2026-12-23 17:24 UTC
heartbeat: 2026-12-23 17:29 UTC
by: U6s3Bf2B
outputs: claude/work-ledger, findings.md; PR 747 at b3c5bd4cd reviewed, not merged

## Plan
Decided: whether the fix (claude/one-connection-trial b3c5bd4cd, PR 747, by RdRKnokS; this session wrote none) closes B1, M1, m1, m2 of EXACT-ONE-DOWNLOADER-THEORY-REVIEW/findings.md and changes nothing else.
1. Diff d9e6158a4..b3c5bd4cd: only §Under the new goal, design.md's E line and the line doc moved.
2. B1: (a) chosen; the send part counted in §1 with its test named; §2's terms recomputed (461 127 B, 2 113 277 B over 90/50/20/18 Mbit/s); the window premise's rows and quinn-proto's write_limit quote checked at the source; §3 J1 row, §4, §5 readings corrected.
3. M1: the 96-round cap recomputed from the keep rates; written before any counted visit.
4. m1, m2 as worded. Line doc size step on the tree merged onto the target.
Output: findings.md beside this file; "ready to run" for EXACT-ONE-DOWNLOADER-TRIAL, or fix rows.

## Resume

2026-12-23 17:24 UTC: claimed. Next: the brief.

## Result

Blind review of PR 747 (`claude/one-connection-trial` d9e6158a4..b3c5bd4cd), theory only, nothing built or run: no blocker; ready to run: EXACT-ONE-DOWNLOADER-TRIAL at `b3c5bd4cd`. Not merged (the brief).
* B1 closed by option (a): the ask's write is moved out of the session's loop, with a test that can be mutated. Both serial-send terms recompute (41-205 ms; +0.09 to +0.84 s). The quinn-proto 0.11.19 quotes are verbatim; its default send window is 10 000 000 B.
* M1 closed as asked: 96 rounds recomputes from the rows' keep rates. m1 and m2 closed as worded. Nothing else changed. The line doc is 12 286 of 12 288 bytes on the tree merged onto `claude/exact-pauses-fill`.
* Minors, which the trial's brief now asks to be applied before the count:
  * m1: the window premise's worst row is mislabelled (an LTE row, not DEEP18), and its rates are not this trial's medians. quinn's `buffered_data` also counts data already acknowledged past a gap. The conclusion holds more simply: E asks nothing again, so at most 7.38 MB is written before the exact ask, under 10 − 2.11 MB with nothing acknowledged.
  * m2: a cap where 8 pairs are only the expected number leaves LTE undecided 45 % of the time (derived); 144 rounds gives 8 %.
  * n1 and n2 are citation details and a stream-limit reading for the pilot.
Findings: `docs/queue/EXACT-ONE-DOWNLOADER-THEORY-FIX-REVIEW/findings.md`. Fixtures: `dbts_b1`, one container, the link relay, headless Chromium; not a phone.
For the owner: the fix answers the review. In the one-downloader design, the server no longer waits to finish handing over the lossless picture before it starts the next request. The recorded runs show the server's buffer has room for that picture on the test links. One planning number still leaves the LTE link undecided about half the time, so the trial should raise it before counting.
