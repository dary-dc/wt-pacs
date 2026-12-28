state: blocked
started: 2026-12-28 14:34 UTC
heartbeat: 2026-12-28 15:16 UTC
by: KnRS2r6g
outputs: claude/fill-frames-twice-release a30476f96d, no PR (opening refused)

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

**Blocked on the draft PR alone:** opening it (`POST repos/dary-dc/wt-pacs/pulls`, draft, head `claude/fill-frames-twice-release`, base `claude/release-v0`) was refused by this session's permission classifier; the work is pushed on the branch at `a30476f96d`.
Fault on the release shown first (`d900429e62`, PR 1090's tests, server unchanged): "frame 63 carried 2 times", "frame 0 carried 2 times".
Fix `b25e36b93e` (`link.rs` `FillStreams`, `Link::fill_answers`; `pipeline.rs` serve; `server.rs` `read_asks`): an ask arriving while its frame's fill stream is on its way is answered by that stream, ranked up; delivered, stopped, another session's or WebSocket: written again.
Four tests, each failed by a mutant (`mutants.txt` here); server suite green with and without `telemetry`.
Every repeated ask and what it gets: `docs/transport/evidence/fill-frame-asked-in-the-page.md` §Every case.
Page run (*measured*, protocol pushed at `8e601caec6` before it): product viewer, headless Chromium 159, 20 Mbit/s 92 ms RTT emulated link, scroll through frames 1–16 during the fill, 12 seeded pairs, none void.
Frames written twice a visit: base 6, fix 0. Bytes on the link for each byte needed: 1.150 against 1.023 (−0.127 [−0.128, −0.127]). Frame 16's wait: 5.44 s against 3.05 s (−2.39 s [−2.82, −2.04]). Verdict (A), prediction held.
Fixtures and limits: one 4-vCPU cloud container, a synthetic 48-frame 1.64 MB HTJ2K series, one cell, one engine; no phone; times are this container's.
Also seen: quinn's `bbr` sent 2.2–3.3× the series on both arms at the 92 ms tail-drop queue; already the transport design's §Open question, the figure added there.
WIRE.md §An ask during a fill, the transport design's line, the transport line doc, and a dated note in exact-frame-behind-the-fill.md moved.
Gate: product part stops at the missing WASM client (`wasm-pack` absent; not installed by rule); lab and native parts green; the server's gate steps run by hand green (logs here). CI did not run.
Owner: to open the draft PR into `claude/release-v0` by hand, or allow the worker to; then FILL-FRAMES-TWICE-ON-RELEASE-REVIEW can run.
In plain words: while a reader scrolls during loading, the release's server sent some frames twice; with the fix it moves the copy already on its way to the front instead. In the browser test, 6 frames (about 10 MB of 79 MB) were not sent twice each visit and the frame the reader stopped on showed about 2.4 s sooner.
