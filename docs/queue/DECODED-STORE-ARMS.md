state: done
started: 2026-12-07 17:37 UTC
heartbeat: 2026-12-08 16:50 UTC
by: G4xXhDaw (resumed 2026-12-08 15:26 UTC; fXMS5uRr before)
outputs: claude/cache-cold-read f0820126a (lab/decoded-store/ as before; rows/cloud-2026-12-07-b.jsonl and .log, rounds 1-2; rows/cloud-2026-12-07-summary.txt, rounds 0-2; docs/client/evidence/cache-options.md §8.7; docs/client/design.md, docs/lines/client.md). No PR: the branch is the evidence branch of CACHE-COLD-READ and DECODED-CACHE-WORTH.
## Result

Done 2026-12-08 16:50 UTC. The arms of §8.6 (C, C' as the A/A, M, D1, D3, DW) ran three rounds on the 4-vCPU cloud host (headless
Chromium, software decode, dbts_b1 at G 1 and G 8 only, warm page cache, STEADY_S 120 s, not 600); the A/A kept rounds 0
and 1 at both G, round 2 failed on movement 1 alone. arm.test.mjs 6/6 and mut.sh 7 of 7 killed on the tip 77ee2a51e.
Measured (medians of rounds 0-2, this host only): a reopen's first picture C 1430-1533 ms, D1/D3 763-773, DW 1317-1349;
one step back past the window, rule (i)'s wait, C 148-168 ms, M 20-23, D 48-71; a fast scroll back stalls C 0, D1 1.8-1.9 s,
D3 0.6-1.2 s, DW 0; movement 6 C 505-528 decodes and 71-76 renderer CPU s, D 0 decodes and 21-23 s, M 0 and 11-12 s; M's
fill 15.4-16.1 s against C's 2.4-2.6 s and 460-540 MiB more renderer memory; D wrote 852 MB a visit, let none go unwritten.
No verdict: the rule is the phone's (cache-options.md §8.7). The gate was not run: no product or lab code changed in
this resume, only rows and docs; comment_budget.sh ok.

For the owner, in plain words: the test rig for "should the phone keep decoded pictures on its flash?" now works end
to end on a cloud machine. Keeping them makes reopening a study and holding still cheaper (half the time to the first
picture on reopen here, a third of the CPU while reading back and forth), but a single reader falls behind on a fast
scroll back, which three readers or a separate reader thread fix. Giving the window 1 GiB instead removes almost all
waiting but takes six times longer to fill and much more memory. The cloud's disk is faster than a phone's, so none of
this decides anything: the phone run does, and as registered it is about 28 hours of phone time (3.6 hours without the
steady state), so the run card has to choose which part a sitting carries. Next: DECODED-STORE-ARMS-REVIEW.

## Resume
2026-12-08 16:50 UTC: done. Nothing owed by this row; its review is DECODED-STORE-ARMS-REVIEW.
2026-12-08 15:26 UTC: resumed (stalled) by G4xXhDaw; following Next below from step (1). Setup running at 2026-12-08 15:27 UTC on a worktree of claude/release-v0 at 77ee2a51e (still its tip); setup done (171 s); arm.test.mjs 6/6 and mut.sh 7 of 7 killed on that tip; rounds 1-2 started 2026-12-08 15:33 UTC into lab/decoded-store/rows/cloud-2026-12-07-b.jsonl (about 70 min). If stalled: rows already pushed on claude/cache-cold-read count; rerun only the missing round(s) with FIRST=<n> RUNS=1 into a -c file.
2026-12-07 18:45 UTC: STOPPED at the owner's word mid-run ("stop without losing work"); state stays started, so the procedure resumes it once stalled. Everything is pushed (59da683ad).
Done: the arms built as served edits of the tip (claude/release-v0 77ee2a51e, nothing in client/); 6 tests on the tip's FrameStore with D's edits, 7 of 7 mutants killed; README with the cloud and phone commands and the phone's time (as registered about 28 h of the phone, 144 visits: not a sitting; movements 1-5 alone about 3.6 h; the card's choice, by a dated amendment to §8.6).
Rows: round 0 whole at G 1 and G 8 (12 visits; DW at G 1 failed: its reader worker, a worker's worker, is not routed by Playwright; fixed at 2c2f75129 by serving it from the tree); round 1 G 1 C, AA, D1 whole; rows 16-36 are the stop's artifacts (the servers killed under a harness still looping: errors only, written 18:43-18:45), drop them; rows 1-15 are valid, but keep only 1-12 (round 0 whole): rounds 1 and 2 are rerun whole, so round 1 is not counted twice.
Deviations to record in §8.7: 3 rounds planned, not 12, and STEADY_S=120, not 600 (the cloud run checks the arm, decides nothing); round 0 G 1 DW lost to the harness fault; the cloud's store reads hit a warm page cache (§7.3: about 3 ms off a cold read on this host).
Round 0's reading (cloud, 4 vCPU, headless Chromium, software decode, dbts_b1 only, one round, LTE relay): one step back C 186-230 ms (G 8 mid-group 590), D1/D3/DW 48-79, M 22-25; reopen first picture C ~1.4-1.5 s, D1/D3 ~0.77-0.80 s, DW 1.3 s; fast scroll back stalls C 0, D1 2.3-2.4 s, D3 1.3-1.7 s, DW 0; steady state (14 passes, 120 s) C 505-528 decodes and 72-76 renderer CPU s, D 0 decodes 19-22 s, M 0 and 10 s; M's fill 15-16 s (the series whole); D let go 0 frames unwritten, wrote 852 MB, writer busy 5-6 %.
Next, in order: (1) set up the tip and fixtures (below), (2) finish the run: rounds 1 and 2 with FIRST=1 RUNS=2 into a new OUT (cloud-2026-12-07-b.jsonl), keeping only rows 1-12 of the first file (head -n 12), (3) node lab/decoded-store/summary.mjs on both files joined, (4) write cache-options.md §8.7 (results with fixtures and limits, the deviations above, the phone command pointing at lab/decoded-store/README.md, no verdict: the cloud decides nothing) and in the same commit design.md's decoded-store line (arms built, cloud checked) and docs/lines/client.md's In flight entry, (5) state: done with the result and the owner's plain-words paragraph; DECODED-STORE-ARMS-REVIEW is next.
Setup: git worktree add /tmp/v0 origin/claude/release-v0; in it cargo build --release -p series-server -p pack-series; bash client/transport/ts/build.sh; server/scripts/gen_dev_cert.sh; OUT=lab/av1/data lab/av1/fetch_data.sh dbts_b1; pip install meson; ingest/tools.sh; scripts/demo-series.sh demo-series dbts_b1 (PYTHON unset, else numpy is missing).
Run, from claude/cache-cold-read: TREE=/tmp/v0 DIR=/tmp/v0/demo-series GS=1,8 FIRST=1 RUNS=2 STEADY_S=120 OUT=lab/decoded-store/rows/cloud-2026-12-07-b.jsonl NODE_PATH=$(npm root -g) taskset -c 0-2 node lab/decoded-store/run.mjs   (about 35 min a round)
