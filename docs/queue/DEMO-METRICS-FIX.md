state: done
started: 2026-12-02 18:26 UTC
heartbeat: 2026-12-02 18:56 UTC
by: JkCGYKRg
outputs: claude/demo-metrics 5724bc2ed (merge 1bf81fdce of claude/eval-release 86f19817d with B2, M1, m1; c1cb41e63 fill.sh WINDOW/VIEWS; 46117b824 timing rows, summary.py; 5724bc2ed line doc), PR 470 body §Review (copied) and §Fix; docs/queue/DEMO-METRICS-FIX/fix.md
## Resume
Done. Nothing more is owed by this row; its review is DEMO-METRICS-FIX-REVIEW (in the table), which reruns the decoders' rebuild where Docker Hub answers and merges by the rule.
## Result
* B1 closed: claude/eval-release 86f19817d merged into claude/demo-metrics, eight conflicts resolved on the release's side; the PR now merges cleanly.
* B2 closed: the panel's bandwidth reads the downloader's `arrivals` (coded bytes) and its cached count the consumer's `cached` (of them kept ahead); `bytesIn` and the cache's `count()` removed; *decoded ahead* named; the wire time starts at any frame's last byte.
* M1 closed (both READMEs: the loss of the client's sent packets); m1 closed (a failed poll shown, the next tried; browser-only, not unit-tested).
* Mutants: 9 of 9 killed (`lab/demo-metrics/mut.sh`).
* Timed (measured), interleaved against 86f19817d: panel off, a tie in both views; on, worker fill -14 ms [-36, +1], first picture -10 [-16, -2], ?window=v0 fill -22 [-30, -8]; page first picture +12 [-3, +28] over 32 rounds, unresolved, under the 30 ms floor. No slowdown.
* Fixtures and limits: one synthetic 200-frame HTJ2K grey-16 series over loopback, headless Chromium 158 SwiftShader, 4-core cloud host; the series fits the window so v0's keep part never ran; round trip and loss lines not exercised (no getStats in Chromium 158); no phone, no real link.
* Gate: full, green to the decoders' rebuild (54 steps); the rebuild not run, Docker Hub 429 twice (no decoder file changed); the three absence checks after it run by hand, OK; skipped by name: native painter and window, stacks end to end, cross-codec and Firefox, nginx.
* For the owner: the live panel now uses the release's own counts instead of its own, says plainly that its "loss" is of the browser's small outgoing packets, no longer freezes on a failed reading, and costs nothing measurable in the release's view.
