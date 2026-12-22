state: started
started: 2026-12-22 17:57 UTC
heartbeat: 2026-12-22 18:10 UTC
by: ZK2kKcbT
outputs: claude/idle-decoders 823a5b45f, PR 646 (no PR of its own)

## Resume

2026-12-22 18:10 UTC: results pushed 823a5b45f (page, design.md, lines/client.md); next: scripts/gate.sh --quick --brief --log /tmp/wt-ledger/docs/queue/EXACT-DECODER-ON-ASK/gate.log, then done
2026-12-22 18:09 UTC: rows pushed 350ed69c5 (12, no miss); next: page §Option 1 results, docs/client/design.md Open line, docs/lines/client.md, gate, done
2026-12-22 18:07 UTC: page §Option 1 pushed 172ffda4b; running 6 rounds: EXACT=demo-series/dbts_a1.sbnd ARMS='today on-ask' lab/idle-decoders/run.sh lab/idle-decoders/exact-rows.jsonl dbts_a1=demo-series/dbts_a1-q8-g8-cut.sbnd (demo-series built by scripts/demo-series.sh demo-series dbts_a1); next summary, results, design.md, line doc
2026-12-22 18:04 UTC: tools built; running scripts/demo-series.sh lab/idle-decoders/series dbts_a1 (ignored output); next pilot, page §Option 1, 6 rounds
2026-12-22 18:00 UTC: harness pushed 51a55c544 (session.mjs --exact, arms today|on-ask); waiting on ingest/tools.sh + cargo; next: scripts/demo-series.sh lab/idle-decoders/series dbts_a1 (not committed), pilot, page §Option 1 pushed, then SEED=20261222 6 rounds
2026-12-22 17:58 UTC: lever pushed fe02a92a2 (levers.js exactOpts, head.js, viewer.js, test mutated x3); building: lab/av1/fetch_data.sh dbts_a1, ingest/tools.sh, cargo series-server; next demo-series.sh lab/demo dbts_a1, page addition, session harness arm on-ask
2026-12-22 17:58 UTC: claimed; on claude/idle-decoders: next the lever (levers.js exactOpts, viewer.js spread), then build fixtures (fetch_data.sh dbts_a1, ingest tools, demo-series.sh dbts_a1), page addition, 6 rounds
2026-12-22 17:57 UTC: claimed. Next: the brief.

## Result
