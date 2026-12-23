state: started
started: 2026-12-23 01:35 UTC
heartbeat: 2026-12-23 02:28 UTC
by: HgpTLvgF
outputs: claude/on-demand-from-kept 8d2666748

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
