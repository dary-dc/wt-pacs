state: done
started: 2026-12-22 17:10 UTC
heartbeat: 2026-12-22 17:33 UTC
by: h8ip9add
outputs: claude/paint-reuse a32dd6c38, PR 645

## Resume

2026-12-22 17:21 UTC: results pushed 15f0cafb1; next: scripts/gate.sh --brief --log /tmp/wt-ledger/docs/queue/PAINT-REUSE-FIX/gate.log, then PR, line doc, done
2026-12-22 17:20 UTC: timing rows pushed (rows.jsonl loaded host, rows-quiet.jsonl); next: count.mjs from claude/waste-decode c1991bcc0 copied untracked into lab/waste-decode/, ROUNDS=3 run.sh on /tmp/pr/s/dbts_a1.sbnd
2026-12-22 17:17 UTC: protocol pushed (docs/client/evidence/paint-reuse.md); next: NODE_PATH=$(npm root -g) node lab/paint-reuse/time.mjs --out lab/paint-reuse/rows.jsonl; count.mjs once ingest/tools.sh is built
2026-12-22 17:13 UTC: b18943ed5 pushed (change, tables probe, 3 mutants caught); next: count.mjs from claude/waste-decode on dbts_a1, then an interleaved paint-time run
2026-12-22 17:11 UTC: claimed; branch claude/paint-reuse from release-v0 55da266aa; next: paint-worker.js keyed table + kept textures, a tables probe in check.html/check.mjs with mutants
2026-12-22 17:10 UTC: claimed. Next: the brief.

## Result

Built and measured: draft PR 645 (`claude/paint-reuse` a32dd6c38 into `claude/release-v0`, not merged). The paint worker keeps the frame's and the picture's textures while the size and format hold. It rebuilds the window table only when its key changes; the key now includes the frame's bits, sign and components.
Tests: `tables()` in check.html runs five frames of other bits, sign or samples in a row. Three mutants are each caught: the key without bits, the key without sign, the kept texture not bound. check.mjs, voi.test.mjs and settle-check.mjs pass.
Counted (measured) with count.mjs on dbts_a1, 3 sessions: 1 table and 3 createTexture a session. Before the change: 34–42 tables and 102–126 allocations.
Time (measured, SwiftShader, 15 interleaved rounds, quoted only between the arms): a switch takes 1.30 → 0.89 ms at 1142×1785 12-bit and 24.26 → 7.47 ms at 2560×3328 10-bit, faster in every round. Protocol pushed at bbc0a6b5e before the runs.
Miss: the first timing run overlapped a build on the same cores. Both runs are kept; the quiet run is the one quoted.
Evidence: docs/client/evidence/paint-reuse.md; design.md gains one Decided line. Not run: a GPU, a phone, Firefox, WebKit.
Gate: scripts/gate.sh stops at its prerequisite because wasm-pack is absent from this container (not installed). The steps it would run here were run by hand; their log is in docs/queue/PAINT-REUSE-FIX/. Links: the same 3 unresolved as on the base.
In plain words: changing slice no longer throws away and rebuilds the painter's GPU textures and brightness table. A session builds them once, and every slice change paints faster on the software renderer.
