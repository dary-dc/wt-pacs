state: started
started: 2026-12-28 14:34 UTC
heartbeat: 2026-12-28 15:10 UTC
by: KnRS2r6g
outputs: claude/fill-frames-twice-release a30476f96d, no PR (refused)

## Plan

Decided by the brief: first show the fault on `claude/release-v0`'s server with its own test means, or stop with the code that prevents it.
1. Fault: a test on the release tip in `server/src/transport/server.rs`'s style: a fill streams frames, the peer asks one whose fill stream
   is written and not yet acknowledged; count writes of that frame (the `written` test hook). Fails (two writes) = fault shown.
2. Port, simplest first: PR 1090's shape (the fill's streams kept by frame until acknowledged; an ask marked as it arrives; an ask
   answered by a stream still underway, ranked up), cut to what the release's link and planner need; nothing else carried.
3. Tests, each mutated: ask while fill stream underway (one write); ask after delivered (written again); after stopped (written again).
4. Repeated-ask cases listed from `client/` source: failed decode, dropped frame, new session, each with what it gets.
5. Worth: protocol page pushed before any counted run; Chromium page WebTransport, scroll during fill, emulated mobile link,
   base and fix in seeded interleaved pairs; frames twice, server bytes over series bytes, asked frame's wait; refutation stated.
6. Gate, draft PR into `claude/release-v0`, line doc, done.

## Resume

2026-12-28 15:10 UTC: Run done and written (ee46156fe3; 6 frames twice/visit on base, 0 on fix). Draft PR creation via gh api refused by the session's permission classifier. Next: gate on the branch, then done as blocked on the PR.
2026-12-28 14:58 UTC: Counted run in progress (rows to docs/transport/evidence/fill-frame-asked-in-the-page/rows.jsonl, unpushed until it ends; log in session scratch). Next: summary.py, results into the page, WIRE.md, design.md, gate, PR.
2026-12-28 14:53 UTC: Protocol pushed at 8e601caec6 (docs/transport/evidence/fill-frame-asked-in-the-page.md). Next: counted run, 12 pairs: BASE_BIN/FIX_BIN telemetry builds of 8f4e57e668 and tip, series from lab/ask-during-fill-page/series.sh, node lab/ask-during-fill-page/run.mjs OUT=docs/transport/evidence/fill-frame-asked-in-the-page/rows.jsonl
2026-12-28 14:40 UTC: Fix ported b25e36b93e (tests pass, 4 mutants each killed: docs/queue/FILL-FRAMES-TWICE-ON-RELEASE/mutants.txt). Next: repeated-ask cases from client source, then the browser protocol page (pushed before runs), runs, evidence, gate, PR.
2026-12-28 14:36 UTC: Fault shown on the release (d900429e62: two tests fail, frame carried twice; docs/queue/FILL-FRAMES-TWICE-ON-RELEASE/fault-on-release.txt). Next: port the fix to link.rs/pipeline.rs/server.rs read_asks, mutate, then the protocol page.
2026-12-28 14:34 UTC: claimed. Next: the brief.

## Result
