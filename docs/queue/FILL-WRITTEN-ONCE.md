state: done
started: 2026-12-22 19:33 UTC
heartbeat: 2026-12-22 21:25 UTC
by: bW9GnCB6
outputs: claude/fill-written-once, de4f1f7bc, PR 667

## Resume

2026-12-22 21:24 UTC: F0 re-check run 51167148428 still in its visits. Next: rows, §8.1, Result, done
2026-12-22 21:12 UTC: F0 re-check run 51167148428 still in its visits (started 20:55). Next: rows, §8.1, Result, done
2026-12-22 20:58 UTC: F0 re-check run 51167148428 (c150 plain, runs 3,4) in its visits. Next: rows -> once-rows/counted/c150-run-3/4.jsonl, summary F0/F, §8.1, Result, ledger done
2026-12-22 20:54 UTC: draft PR 667 into claude/sent-bytes-fix; line doc and design.md updated. F0 re-check run 51167148428 at aa195ec14 running. Next: on its end rows -> once-rows/counted (c150-run-3/4), summary, §8.1, then ledger done
2026-12-22 20:53 UTC: counted run 51159746210 done: WT unshown 0.000 (WT0 0.235-0.294), JF better 0.77/0.82, F tie, J not conclusive both forms, F0 c150 worse (unpredicted); page §8 at cea4541e3. F0 re-check (c150 plain, 20 rounds x runs 3,4) pre-registered and running at aa195ec14. Next: design.md, line doc, draft PR into claude/sent-bytes-fix; on re-check end §8.1 and Result
2026-12-22 20:36 UTC: counted run 51159746210 still in its visits (4 jobs, ~60 visits each). Next: artifacts -> lab/sent-bytes/once-rows/counted/, summary.py --ref WT0, analyse.py, page §8, design.md, line doc, PR
2026-12-22 20:28 UTC: counted run 51159746210 visits in progress (4 jobs). Next: artifacts -> lab/sent-bytes/once-rows/counted/, summary.py --ref WT0, analyse.py, page §8, design.md, line doc, PR
2026-12-22 20:18 UTC: smoke 2 (c98db352a): WT unshown 0.000 vs WT0 0.294 both forms, JF 15.4/15.8 s vs 19.9/20.4. Counted run 51159746210 at 48002a354 (page 92cdcfbb1) running: 4 jobs. Contract clauses updated cb6797b70 (dispatch 735/735 ts, wire ts/ws/downloader pass; wasm not built here). Next: on end, artifacts -> lab/sent-bytes/once-rows/counted/, summary.py OUT ... --ref WT0, analyse.py, page §8, design.md line, line doc, draft PR into claude/sent-bytes-fix
2026-12-22 20:08 UTC: first smoke (9f56f1128) showed WT unchanged: the rig's jump is an ask, re-issued on its head; fixed at 92cdcfbb1 (filling flag, no re-issue on head, fill_ended drives asks), page §3 corrected before any counted row. Smoke 2 run 51157603698 at c98db352a running. Next: check WT unshown<0.02 in smoke, then once-plan.json mode counted page 92cdcfbb1
2026-12-22 19:49 UTC: page 5bf85f8ec (docs/transport/evidence/a-jump-writes-each-frame-once.md) + workflow fill-written-once.yml pushed; smoke run 51153507519 at 9f56f1128 running (arms WT0,WT0',WT; c40,c150). Next: smoke rows check, then once-plan.json mode counted (page 5bf85f8ec), push, wait, rows -> lab/sent-bytes/once-rows/counted, summary.py --ref WT0, analyse.py, §8
2026-12-22 19:46 UTC: change at 5d8867ba5 (planner Step::FillEnded, FodMsg fill_ended, TS/WASM onEnded, downloader keeps ended frames owed); planner 4 tests failed without it, downloader + TS tests mutated. Next: evidence page (decision first) pushed, then sent-bytes rig jump kind today vs change interleaved c40/c150 via a workflow on this branch
2026-12-22 19:37 UTC: proposal pushed at 2c7b60de0 (docs/WIRE.md §Proposed: the server names what an ended fill did not write, option b); next: build planner Step::FillEnded + Link fill_ended + FodMsg::FillEnded, TS session onFillEnded, downloader keeps ended frames, native/WASM accept; then tests mutated, gate, rig run
2026-12-22 19:33 UTC: claimed. Next: the brief.

## Result

Done 2026-12-22: `claude/fill-written-once` de4f1f7bc, draft PR 667 into `claude/sent-bytes-fix`; not merged.
Proposal first: docs/WIRE.md §Proposed: the server names what an ended fill did not write (2c7b60de0, before code). Option (1), client only, ruled out (an unwritten frame and one in flight look the same); (2) as briefed ruled out (a skip-set stalls a re-wanted evicted frame and a page loaded before the change); built (b): `fill_ended {next,to}` on control, the downloader keeps the ended run owed until it lands and asks only what is named.
Cause corrected (read, then shown by smoke 1): the rig's jump is an ask, re-issued on its head; the want path's forgetting is the second path. Both fixed.
Tests: planner 4 failed without the change + 2 new; downloader 3 new, 5 updated, mutants killed; TS session 1 new (mutated); window test stand-in; contract dispatch clauses (3 fail on the old downloader); run_browser ts 52/52, 735/735; run_wire ts/ws/downloader pass. WASM built nowhere here (no wasm-pack; cargo check passes); gate.sh stops at its WASM prerequisite (log on the ledger).
Measured (page docs/transport/evidence/a-jump-writes-each-frame-once.md at 92cdcfbb1, run 51159746210, 240 visits, 0 VOID/TIMEOUT/failed): jump unshown share 0.000 on every WT visit vs 0.235-0.294; JF better 0.77/0.82 (3.6-4.5 s sooner); BJ 1.34->1.04 (c40), 2.61->2.13 (c150); server CPU on a jump 0.78-0.79; F tie; J not conclusive both forms (medians within 0.5 %).
F0 at c150 worse once (unpredicted); pre-registered re-check (run 51167148428, 120 visits) not conclusive: nothing to do.
Verdict: none of the page's outcomes by the letter (J not conclusive); proposed for review.
Fixtures: GitHub ubuntu-24.04 runners, headless Chrome, dbts_b1 HTJ2K frames 0-15 and 40, userspace relay 20 Mbit/s at 40/150 ms tail drop, server bbr; busiest core <= 0.18 per visit. One server build for all arms (today's never sent fill_ended). Not a phone, no deep queue, loss or kernel qdisc.
Known limit (theory, for the review): a fill_ended arriving after a later run was issued would mark that run's later frames unwritten: duplicates, no stall; not seen in any row.
For the owner, plainly: on a jump mid-download the server was resending the images already on their way (about a quarter of the bytes); it now tells the client where it stopped, so nothing is sent twice and the download after a jump finishes about 4 s (a fifth) sooner on the runners. Recommended; by the letter of your rule the jumped-to image's time is "not conclusive" (same within 0.5 %), so the call is yours.
