state: done
started: 2026-12-01 09:06 UTC
heartbeat: 2026-12-01 09:11 UTC
by: P5258jxV
outputs: claude/cache-design-1130 at 9f3f3cb4e (cache-plan.md §11.13 Review, 6579b9501; docs/lines/client.md); queue rows
  CACHE-DESIGN-1130-FIX and -FIX-REVIEW appended (54eb32a08); no PR
## Resume
Done. Next: CACHE-DESIGN-1130-FIX (latest 12-01 16:00), then -FIX-REVIEW (latest 20:00); CACHE-WRITE-CELLS may start
(its need, this review, is done) and should read §11.13 B3; the owner answers §11.13's three questions this evening.
## Result
Three blockers (cache-plan.md §11.13), read from code at claude/eval-release 1fdb51eb; nothing run.
B1: the AV1 view carries no frame digests (FIXTURES.md; ingest_coded.py), so its decode is "unchecked" and §11.6,
keeping only exact:true, keeps nothing of the view; only exact frames would be cached.
B2: askFor (the exact frame, the page view's misses) and the opening run go to the wire uncovered; path 6 stays open;
no record state during a cache read, so a want can ask a frame being read; path 4 needs the dispatch copy.
B3: Amendment 1 not reflected: the two questions are answered; decoded frames dropped by theory although §9 measured
OPFS-ASYNC at 493/480 MB/s against the cloud's 125 MB/s decoded fill (fits ~4x there); phone figures are CDD floors;
LRU eviction designed against "no eviction". M1: heartbeats 17:58 and 18:25 written at 17:32 and 17:37.
Holds: the refetch paths, the 669 lines removed, the move to the downloader, §11.2's arithmetic.
Fixtures: none run; the numbers reviewed are §9's (one cloud container, synthetic frames) and one phone's evening.
Owner (tonight): (1) keep AV1 view frames on a decode that did not fail, guarded by their bytes' XXH3: yes;
(2) decoded frames on Friday if the desktop cells fit: no, coded only, decoded next week; (3) no eviction from the
device's store either, a full store keeps the series in memory: yes.
For the owner: the plan to keep each slice's compressed bytes is right, but as written it would skip the very slices
the demo shows, because only lossless slices carry a fingerprint to check; the fix keeps view slices with a check of
their stored bytes. Two request paths and the reopen still go to the server, and decoded slices may fit on desktops.
