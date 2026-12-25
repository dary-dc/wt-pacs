state: done
started: 2026-12-25 18:22 UTC
heartbeat: 2026-12-25 18:30 UTC
by: F3rArsFx
outputs: claude/work-ledger docs/queue/SERVER-WRITE-AHEAD-MODEL-REVIEW/findings.md; fix row SERVER-WRITE-AHEAD-MODEL-FIX appended

## Plan

Blind review of claude/server-write-ahead e8c5036e5 (PR 904, into claude/list-bounded), theory only. Checks, simplest first:
1. Every statement on quinn read in quinn-proto/quinn source at the version the server pins with its patches (Cargo.lock, [patch]).
2. The page's claims on our code (rank, serveWant, Media::send, the 10 MB window) read at the branch's server/ and client/.
3. table.py rerun: the page's cells recomputed; three links the page did not choose run through it, cells worse than shipped named.
4. The brief's 13 items and the advocate each answered; nothing outside the brief changed; gate's comment budget and line-doc size.
Ends "ready to merge: branch, commit" or fix rows (a blocker appends a fix row and its review).

## Resume

2026-12-25 18:26 UTC: quinn/wtransport read at patched versions in /tmp/qp; table.py reproduces §4; candidate B1: wtransport writes the WT stream header before set_priority, so a new stream's pending-heap entry is priority 0 (under paused streams ranked >0). Next: prove with a quinn-proto test, three new links, findings file.
2026-12-25 18:22 UTC: claimed. Next: the brief.

## Result

Blind review of claude/server-write-ahead e8c5036e5 (PR 904), not merged; one blocker: docs/queue/SERVER-WRITE-AHEAD-MODEL-REVIEW/findings.md.
Read at the patched quinn-proto 0.11.19, quinn 0.11.11 and wtransport 0.7.2: every quinn statement in the page's §1 holds (scheduler, fairness, reset, retransmit, set_priority, 10 MB window, 12 000 B initial window), and so do its readings of our server and page. table.py reproduces §4.
B1: wtransport writes each new stream's header before Media::send calls set_priority. quinn queues the stream at priority 0 and keeps it there until it is popped, so a new want's frame does not go ahead of paused frames ranked above 0.
B1 is measured by a quinn-proto unit test (header_before_priority.rs): with the header first, the old stream sends first; with the priority set first, the new one does.
Designs (b), (c) and the trial's arms R and LR, as specified, would then wait behind the paused bytes. Derived: (c) at r150 2.15 MB goes from 1.01 to about 1.44 s. Today's ranks are unaffected.
Three links the page did not choose (cellular p90, 5G mmWave, a 7 Mbit/s fixed line): in the model (c) is still nowhere worse. L is worse than what ships on two of them at 2.15 MB (+3 %, +12 %).
Minors m1–m5: the queue term exceeds quinn's window on fast deep links; §1's arithmetic; wakes at mmWave rates; the table stops at 2.15 MB; the Result's wording on reset.
Fixtures: theory on others' link medians, one unit test in quinn-proto, nothing timed. The gate was not run: no code changed, and the comment budget and line-doc size were checked on the branch.
Action: SERVER-WRITE-AHEAD-MODEL-FIX (rank every begun frame ≤ 0, or set the priority before the header; page and trial corrected) and its review appended.
For the owner: the server can send the newest image first, but as written today the network library never sees the new rank in time. The fix is small and is queued.
