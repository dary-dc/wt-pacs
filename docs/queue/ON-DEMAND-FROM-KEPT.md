state: done
started: 2026-12-23 01:35 UTC
heartbeat: 2026-12-23 02:33 UTC
by: HgpTLvgF
outputs: claude/on-demand-from-kept d37bb2803, PR 702

## Resume

2026-12-23 02:28 UTC: 8d2666748: §3 g1024 results+verdict pushed. ct512 round 2 rerunning (counted.sh). Next: §3.1 ct512, line doc, draft PR into claude/release-v0, done.
2026-12-23 02:27 UTC: 8d2666748: §3 g1024 results+verdict pushed. ct512 round 2 rerunning (counted.sh). Next: §3.1 ct512, line doc, draft PR into claude/release-v0, done.
2026-12-23 02:26 UTC: g1024 5 rounds and ct512 rounds 0-1 pushed (1cd7c39d7..c869307d5); ct512 round 2 rerunning (first try cut at 24/28 rows by a time limit, discarded). Next: page §3 results and verdict, design.md Open line, line doc, draft PR into claude/release-v0.
2026-12-23 02:11 UTC: Counted runs: g1024 rounds 0-3 pushed, 4 running, then ct512 0-2 (scratch counted.sh). Resume: rerun missing rounds with run.mjs --first-round R --rounds 1; then summary and the page's §3.
2026-12-23 02:02 UTC: Counted runs in progress (scratch counted.sh): g1024 rounds 0-1 pushed; rows lab/on-demand-scroll/rows/g1024.jsonl. If stalled: rerun missing rounds with --first-round R --rounds 1, then ct512 rounds 0-2, then node lab/on-demand-scroll/summary.mjs
2026-12-23 01:52 UTC: Protocol pushed at 0e3e8c958. Next: counted runs, g1024 5 rounds then ct512 3 rounds: NODE_PATH=$(npm root -g) node lab/on-demand-scroll/run.mjs --series <sbnd> --out lab/on-demand-scroll/rows/<fixture>.jsonl (fixtures: gen_htj2k_fixtures.sh ct512 g1024 FRAMES=64, pack-series, metadata in the page)
2026-12-23 01:49 UTC: 5f4f58359 on claude/on-demand-from-kept: harness lab/on-demand-scroll (run.mjs, summary.mjs, a/b/c patches), hooks ?scroll=1. Pilot on g1024 running. Next: evidence page docs/client/evidence/on-demand-past-the-decoder.md (designs + protocol), push it, then counted runs: node lab/on-demand-scroll/run.mjs --series <g1024.sbnd> --out lab/on-demand-scroll/rows/g1024.jsonl
2026-12-23 01:36 UTC: Claimed 01:36; branch claude/on-demand-from-kept from release-v0 2e57ee97a (local only). Building wasm+series-server; next: design page docs/client/evidence/on-demand-from-kept.md, push, then harness.
2026-12-23 01:35 UTC: claimed. Next: the brief.

## Result

Done. Page docs/client/evidence/on-demand-past-the-decoder.md on claude/on-demand-from-kept (d37bb2803), draft PR 702 into claude/release-v0; protocol pushed at 0e3e8c958 before the first counted run; rows lab/on-demand-scroll/rows/ (g1024 5 rounds, ct512 3; 140 runs, no failure; ct512 round 2 cut twice by session limits, discarded and rerun whole).
Measured (product viewer, headless Chromium 159, one 4-core host, synthetic 64-frame HTJ2K, unchecked frames, loopback): by the pre-registered bar none clears it: it asked +0.10 at 20 steps/s, where today already shows 0.94 of the steps (the bar's error, kept as set and named).
Outside the bar: only (c) from kept helps: 1024² at 30/s, 0.95 of the steps' own frames shown vs today 0.52 (A/A 0.01), wait 2 ms vs ~27 ms at every speed, for the series decoded and held (128 MiB) and ~1.4 s decoder time at the open. (a) shows fewer own frames (0.22), (b) halves a scroll back (0.52 vs 1.00), holds 1 frame. 512²: every arm shows every step to 40/s.
Host saturates at 40/s on 1024² (step-to-paint path, CPU <= 0.44): nothing claimed there.
Gate: stops at prerequisites here (no wasm-pack); CI's run is the gate's. No fix row appended: the defect is the known limit already documented; whether to build (c) waits on ON-DEMAND-FROM-KEPT-REVIEW, whose advocates also owe each loser's re-check (no advocate fixed the designs before the run).
For the owner: on demand throws away frames decoded after you pass them, so a fast scroll draws about half its slices; your option (c) decodes the slices around you from the copies on the device and drew 95 %, each at once, for memory and some decoding at the open. My pre-set test could not be passed at 20 slices/s because today is already near perfect there; that is the test's fault, not a result against (c).
Owner decision: build (c) for on demand after the review, yes or no.
