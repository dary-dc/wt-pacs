state: done
started: 2026-12-22 17:57 UTC
heartbeat: 2026-12-22 18:12 UTC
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

Done on `claude/idle-decoders` (PR 646, no PR of its own): the lab's `?exactOpts` reaches the exact series' downloader (`lab/viewer/levers.js`, any key outside `LAB_KEYS` refused, test mutated 3 ways; `client/viewer/viewer.js` one spread; `client/viewer/head.js` lists the parameter so a host without `lab/` refuses it) `fe02a92a2`.
Page §Option 1 (predictions E1–E3, protocol) pushed at `172ffda4b` before the first counted row; 12 rows (6 rounds × 2 arms, seed 20261222, no miss) at `350ed69c5`; results `823a5b45f`.
Measured, `dbts_a1` AV1 view `-q8-g8-cut` + exact HTJ2K, one 4-core container, SwiftShader, headless Chromium, loopback: before the ask `today` holds 1 exact decoder, 4.3 MB; `on-ask` 0, 0 (E1 held). First lossless ask to exact frame: 263.9 (243.4–288.3) ms against 278.2 (204.3–359.8) ms, paired median +6.5 ms, slower 5 of 6, under half today's range: not beyond noise (E2 refuted as registered). After the ask both hold 1 decoder, 10.4 MB (E3 held).
Limits: one DBT volume, slice 0 asked once per session, cold; no phone, Firefox, WebKit or real link; times only between the interleaved arms.
Gate: `scripts/gate.sh --quick` stops at its prerequisite `client/transport/wasm/pkg/transport_wasm_bg.wasm` (wasm-pack and the wasm32 target not in this container; not installed by rule); run instead: `lab/viewer/levers.test.mjs`, `client/transport/downloader.test.mjs`, `scripts/comment_budget.sh`, all green. CI runs no gate on this branch or on PRs into `claude/release-v0`. Log: `docs/queue/EXACT-DECODER-ON-ASK/gate.log`.
For the owner, in plain words: the lossless decoder no longer needs to sit in memory from the moment a study opens; starting it when the reader first presses "lossless" saved 4.3 MB per session here and did not make that first lossless picture measurably slower on this machine. It serves the value statement by keeping the reader's device lighter for the many sessions that never ask a lossless frame.
Owner decision: make `decodersAtStart: false` the exact series' default (proposed, not made), after the same session on a phone.
