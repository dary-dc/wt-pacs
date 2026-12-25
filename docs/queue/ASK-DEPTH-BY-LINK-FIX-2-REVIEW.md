state: done
started: 2026-12-25 05:24 UTC
heartbeat: 2026-12-25 05:31 UTC
by: qYFnLP6E
outputs: docs/queue/ASK-DEPTH-BY-LINK-FIX-2-REVIEW/ (77bb79258); reviewed claude/ask-depth-by-link db6ba13f3, PR 839

## Resume

2026-12-25 05:30 UTC: interleaved rows (3 rounds: fix, floors removed, each floor alone) done in scratch; gate running on release-v0 + claude/ask-depth-by-link merged (6912a5d30, scratch). Next: gate log, findings.md, done.
2026-12-25 05:25 UTC: read brief, fix c163d6318 and test at db6ba13f3; full downloader test passes here. Next: interleaved runs of fix, base and two half-mutants with depths logged (scratchpad copies), then findings.
2026-12-25 05:24 UTC: claimed. Next: the brief.

## Result

No blocker. ready to merge: claude/ask-depth-by-link, db6ba13f3 (PR 839, fix c163d6318).
Depth range (*derived*, and 3 375 trip/gap combinations checked in node): with both times floored at 1 ms and the trip finite, every depth is a whole number in [4, 16]; only the lab's own `askDepth` override bypasses it.
Readings (*measured*, node 22 in a cloud container, the test's fake served link; 3 rounds, 4 variants interleaved): the three depth tests read 9/8/8, 4, 16 on the fix, the same as with the floors removed. The coarse-clock test passes 3 of 3 on the fix and fails 2 of 3 on the mutant.
Gate on the merge with claude/release-v0 (6912a5d30, scratch tree): stops at prerequisites (wasm pkg not built here); the affected steps pass (comment budget, line-doc size, downloader/consumer/cache/controller). CI did not run on PR 839.
Minors, no fix row: m1, the mutant survives about 1 run in 3 (the page says 4 of 4); m2, the frame-time floor alone is enough (measured), so the trip's floor can go; m3, on links where both times are under 1 ms the fix can ask one frame fewer (5 to 4, about 2 ms on a 32-frame want, *derived*): nothing to do, as a reader would not notice it.
For the owner: the fix does its job. The downloader always asks for 4 to 16 frames at a time, even when the clock is too coarse to time the link, and the earlier depth results are unchanged.
Findings: docs/queue/ASK-DEPTH-BY-LINK-FIX-2-REVIEW/findings.md.
