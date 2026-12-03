state: done
started: 2026-12-03 06:47 UTC
heartbeat: 2026-12-03 07:15 UTC
by: aoKSZirJ
outputs: claude/scroll-backlog 0d05fb691 (PR 478, draft into claude/eval-release, its §Fix): the fix 3071ee068, claude/eval-release dee246400 merged in 95baa168a, docs 0d05fb691; docs/queue/SCROLL-BACKLOG-FIX/ (rows, read.txt, scripts, gate.log, absence.log)
## Resume
Done. Not merged (a fix row; SCROLL-BACKLOG-FIX-REVIEW reviews and merges by the rule, or after PR 450 if RELEASE-REVIEW has claimed).
## Result
1. B1 closed: `serveKept` counts against the read bound only frames kept or in hand (3071ee068); test S10 fails on 7163378a0, passes on the fix; S1-S9 pass.
2. Timed against b390ad038 with an A/A, interleaved (measured on the stand-in): partly kept 8-49 at 143/300/400 ms G 1 and 400 ms G 8,
   7 pairs: fill 977->979, 1506->1507, 2005->2006, 3336->3339 ms; first picture equal. Stores 25-49, 5-14, 13-36: a tie.
   SCROLL-BACKLOG's scroll cells, 3 pairs: every fill and first picture a tie; the 25/s gain kept (300 ms G 1: last picture 2003->763 ms).
   A/A within 5 ms everywhere. Given back: the unfixed change's sooner first picture in the 8-49 cell (432->276).
3. claude/eval-release dee246400 merged in (docs/lines/client.md, both kept); downloader.js and controller.js unchanged there.
4. Gate on 0d05fb691: green up to the decoders' rebuild (no Docker daemon); nginx check skipped (no nginx); the absence checks by hand OK.
Fixtures: the node stand-in (fixed decode times, 100 ms a frame wire + 30 ms round trip, no OPFS read time, no paint), 50 frames at
dbts_b1's size; not a browser, not a device.

For the owner: the review found the scroll fix made a reopened, partly kept series fill more slowly, because it waited for slices
still coming over the network before letting the decoders work on slices already on the device. Now only slices on the device or
already received count, so the decoders stay busy meanwhile. In the simulation every fill and first picture ties the old code and
the fast scroll still stops about 1.2 s sooner where decoding is slower than the scroll. Given up: a sooner first picture in that
partly kept case, which came only from idle decoders. No owner decision.
