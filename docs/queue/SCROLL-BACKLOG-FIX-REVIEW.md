state: done
started: 2026-12-03 07:26 UTC
heartbeat: 2026-12-03 07:53 UTC
by: tWgGoAk4
outputs: PR 478 merged --no-ff into claude/eval-release 0d3f342f4 (claude/scroll-backlog 0d05fb691 over eval-release 5ef5da302), line doc bd36b2be1; PR 478 body §Fix review; docs/queue/SCROLL-BACKLOG-FIX-REVIEW/ (run.sh, rows, read.txt, gate logs)
## Resume
Done. Merged before RELEASE-REVIEW's claim (none at 07:55 UTC), so Amendment 8's cutoff did not apply.
## Result
1. No blocker; B1 closed. The fix is one line: a want's frame counts against the G = 1 read bound only if kept or in hand.
2. S1-S10 pass; mutants: the fix reverted fails S10, two more fail, one hangs the file; `reading` dropped survives (N5, SCROLL-BACKLOG's line).
3. Re-timed blind, interleaved against b390ad038 with an A/A (measured on the stand-in): kept 8-49 at 143/200/300/400 ms G 1 and
   400 ms G 8, kept 20-29 at 300 ms (5 pairs; 200 ms and 20-29 new), four scroll cells (3 pairs). No value more than 2 ms above
   the parent; A/A within 4 ms; the 25/s gain held (300 ms G 1: last picture 2001 -> 762 ms; G 8: 1682 -> 1362).
4. Non-blockers N5-N7 in PR 478: no test pins `reading`; cache-plan.md 11.16 has 279/1481 where read.txt has 277/1479; a
   dead wait hangs the test file.
5. Gate on the merged tree bd36b2be1: green up to the decoders' rebuild (no Docker daemon; no decoder touched); absence checks by hand OK.
6. Merged --no-ff into claude/eval-release (0d3f342f4; docs/lines/client.md conflicted, both kept), line doc bd36b2be1.
Fixtures: the node stand-in only (real controller and downloader, three decoders at a fixed time, a 100 ms-a-frame wire after a
30 ms round trip, no OPFS read time, no paint), 50 frames at dbts_b1's size, a 15-frame window; not a browser, not a device.

For the owner: the scroll fix's one problem was that a partly seen series, reopened, filled more slowly, because slices still
coming over the network held decoders that slices already on the device could have used. The fix row changed that one rule. I
timed it again on my own, adding two series shapes, and every first picture and fill matches the old code within 2 ms, while a
fast scroll still catches up about 1.2 s sooner where decoding is slower than the scroll. A simulation, not a phone: the device
round's scroll cell says whether the phone gains. It is now in the release branch. No owner decision.
