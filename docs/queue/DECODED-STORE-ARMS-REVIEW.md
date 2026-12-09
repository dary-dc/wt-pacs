# DECODED-STORE-ARMS-REVIEW

state: done
started: 2026-12-08 23:17 UTC
heartbeat: 2026-12-09 00:06 UTC
by: xnfJKvbk
outputs: findings here; claude/cache-cold-read e739b8880 (movement 2's count, §8.7 corrected), 2f992dc3e (round 3 rows and summary, §8.7 rerun section, docs/lines/client.md)

## Result

Done 2026-12-09 00:06 UTC. **No blocker open.** The arms match §8.6 as amended (D the view's frames only, V2's writer, reads with XXH3
before the coded cache, D1/D3/DW, M at 1 GiB, movements 1-6 as REVISIT-COST's); nothing under `client/`, `server/`,
`ingest/`, `scripts/` or `deploy/` differs from the branch's base, and no arm hook is in the tip. arm.test.mjs 6/6,
mut.sh 7 of 7 killed (re-run). §8.7's table re-read from the raw rows by an independent script: every number matches.
* B1 (fixed, e739b8880): rule (iv) is "no frame let go unwritten **in movement 2**", but the count was per visit; run.mjs
  now reads D's counts around movement 2 and summary.mjs reports "m2 let go unwritten" (0 in all six D visits of round 3).
* M1 (corrected in place, owed before the phone): summary.mjs's A/A judges movements 1-5's raw waits with a 50 ms floor;
  §8.6 says every cell. On every timed cell only G 8 round 0 holds (movement 6's stalled time differs 11-69 %). A dated
  amendment to §8.6 naming the A/A's cells and floor is owed before any phone row (the run card's session).
* m1: VOID relay visits are counted (round 0 G 8 D1; round 3's D1 at both G); dropping round 0's moves D1's G 8 fast-scroll
  stall 1751 to about 1683 ms, no order. m2: "DW by under a tenth" was 12 % at G 8; corrected to 8-12 %.
* m3: two mutants survive arm.test.mjs: an exact slice written to the store (the amendment's scope; no run presses
  Lossless, so no row is touched) and a read landing on a held frame taken again. m4: why DW's reopen first picture is
  ~550 ms behind D1's is not explained (its reader worker's start is the candidate; unmeasured).
* m5: the writer picks the farthest frame by distance only, the store lets go frames outside the want first; no frame was
  let go unwritten, so no row is touched.
Blind round 3 (measured; both G, STEADY_S 120, another 4-vCPU host, Xeon 2.10 GHz; dbts_b1 only, headless Chromium,
software decode, warm page cache): the A/A keeps neither G, and every ranking of §8.7 holds (reopen first picture C
1522-1671 ms, D1/D3 753-824, DW 1318-1346; fast scroll back D1 2.5-2.8 s, D3 1.0-1.1, C/M/DW 0; movement 6 CPU C 70-88 s,
D 20-23, M 11; M's fill 6x). The gate was not run: only lab/decoded-store/ and docs changed, comment_budget.sh ok.

For the owner, in plain words: the test rig for keeping decoded pictures on the phone's flash was checked by a second
session on a second cloud machine, and it tells the same story: reopening a study shows the first picture in about half
the time, and holding still costs a third of the CPU, but a single reader falls seconds behind on a fast scroll back,
which a separate reader thread fixes. Nothing is decided: the phone decides. Two things were fixed so a phone sitting
is not wasted: the rig now counts frames lost from the store during the slow pass back specifically (the rule asks
exactly that), and the record now says plainly that the noise check covered only some measurements. Before the phone
runs, someone must write down which measurements the noise check covers.

## Resume
2026-12-08 23:17 UTC: claimed. Next: read DECODED-STORE-ARMS's status, claude/cache-cold-read (lab/decoded-store/, cache-options.md §8.6-8.7), re-run the cloud cells blind, check the switches are absent from the product's default.
2026-12-08 23:19 UTC: the raw rows re-read independently (/tmp script, not summary.mjs): every number of cache-options.md §8.7's table matches. Found so far: the A/A in summary.mjs checks movements 1-5 only, with a 50 ms floor (§8.6: every cell); the let-go-unwritten count is per visit, not per movement 2 (rule iv); "DW by under a tenth" is 12 % at G 8. Running: the tip 77ee2a51e built in /tmp/v0 (README's setup), then one blind round GS=1,8 STEADY_S=120 into a -review rows file on claude/cache-cold-read.
2026-12-08 23:20 UTC: arm.test.mjs 6/6, mut.sh 7 of 7 killed on 77ee2a51e; two mutants of mine survive (exact slices written; a read landing on a held frame taken again). Pushed e739b8880 on claude/cache-cold-read: run.mjs reads D's counts around movement 2, summary.mjs gives "m2 let go unwritten"; §8.7 corrected (A/A's cells, DW 8-12 %). Next: the setup ends (fetch running), then TREE=/tmp/v0 DIR=/tmp/v0/demo-series GS=1,8 RUNS=1 FIRST=3 STEADY_S=120 OUT=lab/decoded-store/rows/cloud-2026-12-09-review.jsonl NODE_PATH=$(npm root -g) taskset -c 0-2 node lab/decoded-store/run.mjs from /home/user/ccr.
2026-12-08 23:25 UTC: setup done (host Xeon 2.10 GHz, 4 vCPU: not the 2.30 GHz host of rounds 0-2). Running the blind round 3 (both G, STEADY_S=120, about 45 min) into lab/decoded-store/rows/cloud-2026-12-09-review.jsonl on claude/cache-cold-read; if stalled, rerun only the missing G with GS=<g>.
2026-12-08 23:41 UTC: five visits of G 1 pushed. Found too: VOID relay visits are counted by summary.mjs (round 0 G 8 D1; this round's G 1 D1); dropping round 0's moves D1's G 8 fast-scroll stall 1751 to about 1683 ms, no order.
2026-12-08 23:56 UTC: the round's process hit this session's 30-minute limit after 9 visits; the three error rows its stop left are dropped (not the harness's). Running: GS=8 ARMS=M,AA,C RUNS=1 FIRST=3 into the same file (their order is not the rotation's).
2026-12-09 00:06 UTC: done. Nothing owed by this row; the A/A amendment is the run card's (before any phone row).
