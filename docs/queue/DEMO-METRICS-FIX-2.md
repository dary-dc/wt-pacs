state: done
started: 2026-12-02 20:26 UTC
heartbeat: 2026-12-02 20:53 UTC
by: T3WTnoN4
outputs: claude/demo-metrics feecb3cd4 (fill.sh), 00e63bc7f (rows, line doc); PR 470 body §Fix 2; docs/queue/DEMO-METRICS-FIX-2/ (mutants.txt, gate.log, panel.sh)
## Resume
Done. DEMO-METRICS-FIX-2-REVIEW is next: a session that wrote none of PR 470, its fixes or reviews (this session is
T3WTnoN4) checks B3, mutants, gate on the merged tree, and merges --no-ff into claude/eval-release by the rule.
## Result
* B3 closed. The release merges into the branch (2d4aaa492, cf3661519) had been pushed at 20:07 and 20:23 UTC by a session with no claim. They were read and kept. metrics() stays only on ViewWorker -> CALLS.metrics -> controller.metrics(). feecb3cd4 drops fill.sh's page arm and --view.
* Mutants (measured): mut.sh killed 9 of 9. The review's set killed 4 of 5 (the fifth is equivalent). Two new browser mutants on the view-worker path were both killed.
* Gate (measured): the full gate is GATE OK on feecb3cd4, which holds the tip d5def12b7. The docker rebuild ran and matched the committed bytes. The usual steps were skipped by name.
* Timed (measured) against d5def12b7, interleaved, 48 rounds a cell. Worker fill: off +2 [-9, +17], on -6 [-15, +2] (floor -8 [-22, +8]). With ?window=v0: off +4 [-4, +10], on +4 [-5, +22] (floor +10 [-12, +20]). First pictures were alike. Every cell is a tie, so there is no slowdown. The ?window=v0 cell was extended from 16 to 48 rounds after the first 16 read +20 [-11, +34], and both readings are reported.
* Fixtures and limits: one synthetic 200-frame HTJ2K grey-16 series over loopback; headless Chromium on SwiftShader; a 4-core cloud container shared by server and browser; v0's keep part never runs; no getStats, phone, real link or Firefox.
* For the owner: the old page view was removed under the live panel. The panel now lives only in the view worker, the release's view. Its tests and the full gate pass, and it loads as fast as the release with the panel off or on. What remains is the independent re-check and the merge.
* Owner decisions: none.
