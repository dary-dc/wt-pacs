state: done
started: 2026-12-24 23:42 UTC
heartbeat: 2026-12-25 01:15 UTC
by: WwvXRR6Y
outputs: claude/ask-depth-by-link 8176300a3 PR 839; claude/ask-depth-by-link-metrics 50e771a93 PR 840

## Resume

2026-12-25 01:03 UTC: 01:03 UTC: rerun 2 big rows 15 of 24 pushed; running.
2026-12-25 00:54 UTC: 00:54 UTC: rerun 2 big rows in part pushed (8 of 24); running.
2026-12-25 00:44 UTC: 00:44 UTC: rerun 2 small rows pushed (DOWN 679 vs 509 ms, depth 8). Big running (OUT rows/ask-depth-fix2-big.jsonl, resume FIRST=). Next: big rows, results, docs, tests, PR 839 body.
2026-12-25 00:39 UTC: 00:39 UTC: rerun 1 ruled out (big depth 6,7) in evidence 0c98c4d7e; Tf = mean of a run's last 4 gaps; rerun 2 pre-registered 760796a03, rig 2ac73cea5 (/home/user/wm). Running: same commands as rerun 1, OUT rows/ask-depth-fix2-{small,big}.jsonl.
2026-12-25 00:31 UTC: 00:31 UTC: big rows 25135d1da: waits tie (DOWN 0.978, SCROLL 0.996, SCROLL-JUMP 0.934) but L's depth read 5, 6, 7 at visit ends: over 5, option 1 ruled out by the pre-registered rule. Next: a debug visit (runGaps, headMs) to see why, then option 2 (damping) or a cleaner estimate, a new dated pre-registration, rerun big.
2026-12-25 00:22 UTC: 00:22 UTC: big rows in part pushed on claude/ask-depth-by-link-metrics; run continues. Next: last rows, results.
2026-12-25 00:02 UTC: 00:02 UTC: small rows 8cf590138 on claude/ask-depth-by-link-metrics: DOWN L/A4 0.744 (681 vs 507 ms), depth 8-9, all VOID. Big run in progress (OUT rows/ask-depth-fix-big.jsonl; resume missing rounds with FIRST=). Next: big rows, results section, ARCHITECTURE/ADR lines, tests run, PR 839 body.
2026-12-24 23:57 UTC: 23:57 UTC: c208f90aa (Tf = 2nd shortest of 8 run gaps, after calibration: median gave depth 7), pre-registration final at fe4a3a54f; rig 1ca3f144c. Counted run started: worktree /home/user/wm, fixtures /tmp/claude-0/fx/{small,big} (series.mjs, SIZE=50000 COUNT=50 for small), RUNS=4 ARMS=A4,L LINKS=r150; small CELLS=DOWN OUT=lab/want-message/rows/ask-depth-fix-small.jsonl; big CELLS=DOWN,SCROLL,SCROLL-JUMP OUT=.../ask-depth-fix-big.jsonl. A resume reruns missing rounds with FIRST=.
2026-12-24 23:49 UTC: 23:49 UTC: rerun pre-registered 20c294354 (date fixed in next commit) on claude/ask-depth-by-link; rig 42dd24cdb on claude/ask-depth-by-link-metrics (worktree /home/user/wm). Next: build fixtures, counted run: small r150 DOWN, then big r150 DOWN,SCROLL,SCROLL-JUMP, A4/L, 4 rounds, OUT rows/ask-depth-fix-{small,big}.jsonl.
2026-12-24 23:47 UTC: 23:47 UTC: 575b09006 on claude/ask-depth-by-link: estimator fixed (Tf = median gap in one fill run, RTT = min ask-to-head); tests bigFramesSharingTheLinkKeepFour and theAskDepthStopsAtTheServersSixteen, mutants (old estimator, clamp 64, trip to last byte, fixed 4) each fail. Next: rig on claude/ask-depth-by-link-metrics: add JUMP-after-SCROLL cell, pre-register a dated rerun section, run.
2026-12-24 23:45 UTC: 23:45 UTC: brief read; on claude/ask-depth-by-link c8e60fe99. Finding (derived): the 'alone' ask is issued with 3 more in one loop, so its trip is RTT + 4 Tf = 0.15 + 4 x 0.84 = 3.5 s, as measured. Plan: RTT = min ask-to-head, Tf = median gap within one fill run (one stream); remove gaps/aloneMs/askedAlone. Next: code, tests (shared-link 2 MB, bound 16), push.
2026-12-24 23:42 UTC: claimed. Next: the brief.

## Result

Estimator fixed on `claude/ask-depth-by-link` (575b09006 to 8176300a3, PR 839 body updated): RTT = the shortest ask-to-head wait, `Tf` = the mean of a run's last 4 gaps; the arrival gaps and the "idle" ask's trip removed. Cause (derived, then a debug build): that ask left with 3 more and shared the link, 0.15 + 4 × 0.84 = 3.5 s, as measured.
Tests: `bigFramesSharingTheLinkKeepFour` (2 MB frames, a run ending two at a time) and `theAskDepthStopsAtTheServersSixteen`; mutants fail them (the replaced estimator, the second-shortest gap, the clamp at 64, ask-to-last-byte, a fixed 4).
Rerun (pre-registered 20c294354, amended after calibration before counting): `Tf` as the second shortest gap; small DOWN 0.744 but big's depth read 6 and 7: ruled out by its rule (debug: a run's 2.1 MB frames also end together, gaps 3–2 308 ms).
Rerun 2 (pre-registered 760796a03, no calibration), rig 2ac73cea5, A4 against L interleaved, 4 rounds, 32 visits, none failed: small r150 DOWN 679 → 509 ms, **0.750**, depth 8; big r150 depth 4 at every reading; DOWN 1.010, SCROLL 0.998, jump after a scroll 0.956 (about 4 s on both arms). Every prediction held.
Bytes written for each byte taken: equal on both arms per cell (small 1.000; big DOWN 1.131, SCROLL 1.000, SCROLL-JUMP 1.170).
Fixtures and limits: 16×16 HTJ2K stand-ins padded to 50 kB and to dbts_b1's 2.08–2.20 MB, link r150 at 20 Mbit/s (relay), headless Chromium in a 4-core container; times between arms only; small rows all VOID (relay p99 > 1 ms; effect 170 ms); depth read twice a visit, not its peak; r40, a real decode and a phone not measured.
Rows and rig: `claude/ask-depth-by-link-metrics` 50e771a93 (PR 840 body updated). Evidence: `docs/client/evidence/ask-depth-by-link.md` §Rerun, §Rerun 2; ARCHITECTURE, the ADR and the line doc follow it (the branch name dropped from ARCHITECTURE: review m2).
Nothing new to fix: the 4 s jump behind owed frames is the fixed 4's cost too (no per-ask withdrawal), the open server-queue candidate in ARCHITECTURE §The downloader.
Gate: `--quick` stops at prerequisites (no WASM build here; log in docs/queue/ASK-DEPTH-BY-LINK-FIX/gate.log); downloader, consumer, cache, controller, window tests and comment budget pass; line docs within size on the merge with claude/release-v0.
Plain words: the number of images asked at once now follows the connection without being fooled by big images arriving together. On small images over a slow-to-answer link a jump still refills a quarter faster; on large images it stays at the old four, so a reader who jumps waits no longer than before. ASK-DEPTH-BY-LINK-FIX-REVIEW is next.
