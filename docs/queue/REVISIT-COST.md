state: done
started: 2026-12-05 20:26 UTC
heartbeat: 2026-12-05 23:00 UTC
by: fTbPQnvy
outputs: claude/revisit-cost 91bb2fc80 (from claude/release-2026-12-04 abc59e2c7; lab and docs only, not merged, no PR): docs/client/evidence/revisit-cost.md (§1 protocol pre-registered at 3d4be6970, §2 results, §3 the phone command), lab/revisit-cost/run.mjs and summary.mjs, rows lab/revisit-cost/rows/cloud-2026-12-05.jsonl (336) and summary-2026-12-05.txt; docs/design/client.md §4 Open moved; docs/lines/client.md
## Resume
Done 2026-12-05 23:00 UTC. Nothing left to resume. The full gate was not run: the branch adds lab files and docs only (comment budget checked on both lab files).

## Result

1. One step from slice 49 back past the 15-frame window, `dbts_b1`, median ms (*measured*, cloud): held in memory 24-25; read from the cache 269-302 at G = 1 and on a G = 8 keyframe, 1036 mid-group at G = 8; asked of the wire on `LTE` 363-373, 1005 mid-group.
2. The read is 1.4-3.8 % of the cache's wait (T1 confirmed). The decode is the rest, and mid-group at G = 8 the four frames before it in its group (644 ms queued): x3.43 a keyframe (T2).
3. Cache against wire: 60-100 ms saved a step at G = 1 and on keyframes (wire/cache 1.20-1.37, differ); mid-group at G = 8 nothing (0.97): on the wire the group's decodes hide behind its transfer (T3 refuted there).
4. Not predicted: from the cache a frame's own decode takes about twice as long (227-339 against 123-130 ms), likely the refill handed to three decoders at once on three cores; not shown.
5. A fast scroll back (49 steps, 100 ms each): G = 1 waits on 6 steps from the cache against 28 from the wire (p90 52 against 405 ms); G = 8 on about 10 either way.
6. The premise: the store is not the lever. The group length, the refill's burst (decode the reader's slice first: theory, not built) and the window's 256 MiB (852 MB would hold `dbts_b1` whole) are.
7. Fixtures and limits: one 4-vCPU cloud host, CPU-bound during a refill; headless Chromium, software AV1 decode and GPU; one DBT volume; one relay form, no radio. 21 rounds (A/A 0.016 in 8 M, 0.18 in 8 S), 320 of 336 rows counted. Four deviations recorded in §2. Nothing claimed for a phone; §3 is its command (about 40 minutes of the phone).
8. No owner decision. REVISIT-COST-REVIEW is next.

**For the owner, in plain words.** When you scroll back to a slice the phone no longer holds in memory, the viewer reads its compressed bytes from the device's storage and decodes them again. I timed each part of that wait in the cloud. Reading from storage is almost free, a few milliseconds out of a quarter to a full second; the waiting is all decoding. On a slice in the middle of a group of eight, the viewer must first decode the earlier frames of the group, so the wait is three and a half times longer, about a second here. Keeping frames on the device still helps: one step back is 60 to 100 ms quicker than asking the server over a mobile-like link, and a fast scroll back over single-frame slices mostly keeps up instead of stalling on more than half the steps. But it does not help at all in the middle of a group of eight, where decoding hides the link's time anyway. So a faster store would not change what you feel; shorter groups, decoding the slice you are on before its neighbours, or a bigger memory window would. These are cloud numbers on a busy 4-core machine; the phone's command is ready for the next phone round.
