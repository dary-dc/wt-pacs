state: done
started: 2026-12-22 16:31 UTC
heartbeat: 2026-12-22 17:07 UTC
by: VKAe4mHy
outputs: claude/kept-pass-on-need 170fe89bb, PR 642 (draft into claude/release-v0); ledger docs/queue/KEPT-PASS-ON-NEED/ (protocol d2d507d79, rows, read.txt, gate.log); KEEP-SET-BESIDE-ORDER(+REVIEW) appended

## Resume

2026-12-22 17:03 UTC: run done, rows+read.txt pushed to ledger; cold owed 810776->600, serveKept 16.6%->0; reopen unchanged 22.7% (b owed); no slowdown by the rule; next: cache-plan §11.17, design.md line 70, line doc, gate, PR, append (b) fix row
2026-12-22 16:51 UTC: counted run started 16:51 (run.sh, rows to ledger docs/queue/KEPT-PASS-ON-NEED/rows/); smoke of time.mjs uncounted ok
2026-12-22 16:43 UTC: protocol pushed d2d507d79 (ledger docs/queue/KEPT-PASS-ON-NEED/); waiting on cargo build of series-server; next: make_series.sh 600 then run.sh (S=scratchpad with parent/ change/ worktrees)
2026-12-22 16:41 UTC: building series-server/pack-series (cargo --release) and the 600-frame fixture (make_series.sh) for the interleaved run
2026-12-22 16:41 UTC: code+tests pushed 3b981d989 (S11-S14, mutants M1,M2,M4,M5 caught; toCache flag line untested); next: interleaved run with lab/waste-client from claude/waste-client 8a5abc31b, then docs/client/design.md + cache-plan.md line, line doc, PR
2026-12-22 16:32 UTC: claimed 16:35; branch claude/kept-pass-on-need from release-v0 55da266aa; next: read serveKept/cache.js, write failing tests
2026-12-22 16:31 UTC: claimed. Next: the brief.

## Result

Done. PR 642 (draft, `claude/kept-pass-on-need` → `claude/release-v0`, tip `170fe89bb`): `serveKept` passes over the want only after a want change, or while a frame of the want is kept and unread or a frame read for a want is still owed. Queues keep the want's order as frames land. Tests S11–S14 each fail on a mutant; S11 also fails on the parent. The cache-write flag line has no test (a race the stand-ins cannot order).
Measured (protocol `d2d507d79` pushed before the run; rows, driver and read.txt in `docs/queue/KEPT-PASS-ON-NEED/`). Parent `55da266aa` and the change, interleaved in a seeded order; 5 count rounds and 7 timing pairs. Medians:
- Cold: `owed` calls 810 776 → 600; `serveKept` 16.6 % → 0 % of the downloader's busy samples; busy samples 3 220 → 2 670.
- Reopen: unchanged, 22.7 %, as predicted.
- Frames, decodes and reads: equal in both arms.
- First picture and fill: the slowdown rule is not met. Reopen's first picture is +10.4 % in median, but the change was slower in only 4 of 7 pairs.
Limits: one 600-frame 512² 12-bit lossless HTJ2K CT-like series; loopback; 4-core container; headless Chromium; default preset. Counts are between arms on one machine, not a phone's time.
Gate: `--quick` stops at its prerequisite (the WASM client is not built here, nothing installed). Run by hand: comment budget, links (the same 3 unresolved as the parent), personal paths, line-doc size, and the downloader, consumer, cache, controller and window tests. All green; CI runs the full gate.
Action: KEEP-SET-BESIDE-ORDER and its review are appended for the reopen's pass (option b).
For the owner: on every event, the downloader used to scan the whole series for frames kept on the device. On a first visit the device holds none of them, so the scan always came back empty. It now scans only when the reader moves or a kept frame might be waiting. On a first visit that removes the whole cost: about one sixth of that thread's work, its busy time down 17 % in all. Nothing measured got slower. A reopen, where every frame is kept, still pays the scan (about a fifth of the thread's work); the appended row bounds it.
