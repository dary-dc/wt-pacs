state: started
started: 2026-12-25 22:08 UTC
heartbeat: 2026-12-25 22:19 UTC
by: 8zGrc7M9
outputs: claude/order-claims-check 18e141cd9 PR 936; claude/order-claims-write-ahead f7602318a

## Plan

Decided: whether each of four claims holds in the code at `claude/release-v0` (f238db911); none is taken on trust.
1. Read `controller.js` (the want and its order), `downloader.js` `serveWant` (asks as sent), and the server's `planner.rs`,
   `pipeline.rs`, `frame_store.rs`, `link.rs` (order, cancel, what is buffered where).
2. Claim 1: a node test on `claude/order-claims-check` (from `claude/release-v0`) drives the real controller and downloader
   with a fake transport through opening, ten steps, a fast scroll, a jump; prints want order, asks as sent, held, owed.
   Mutated (reverse the ask order) to show the test sees it. Counts where last-ask = farthest-wanted.
3. Claim 2: from the printed asks, apply the owner's rule (newest first, drop unwritten, lower written) by hand and by a
   small pure model in the same test; then with a want number on each ask, and with the list. Derived, not timed.
4. Claim 3: from 2's tables, what the server's order and drops need; theory, labelled.
5. Claim 4: every buffer a frame's bytes pass, file to wire, with bound from the code (frames, bytes), who overtakes/drops;
   a correction of `write-ahead.md` §1 on its own branch from `claude/server-write-ahead`, draft PR into it, if it lacks one.
6. Page `docs/queue/ORDER-CLAIMS-CHECK/page.md`, plain prose and two drawn examples; line doc; gate; done.

## Resume

2026-12-25 22:19 UTC: 23:45 draft PR 936 (claude/order-claims-check 18e141cd9 into release-v0), draft PR for write-ahead §1. Next: docs/queue/ORDER-CLAIMS-CHECK/page.md on the ledger, then done.
2026-12-25 22:19 UTC: 23:35 claude/order-claims-write-ahead f7602318a (write-ahead.md §1 corrected, from claude/list-bounded). Local gate cannot run (no wasm-pack: transport_wasm_bg.wasm missing); node tests green. Next: ledger page, line doc, draft PRs, done.
2026-12-25 22:17 UTC: 23:25 805e20c4c: ask-order.test.mjs (3 tests, 4 mutants killed), docs/transport/evidence/ask-order.md, rows. Next: gate --quick in background; write-ahead.md §1 correction on claude/order-claims-write-ahead from claude/list-bounded; the ledger page.
2026-12-25 22:14 UTC: 23:05 lab/ask-order/trace.mjs pushed on claude/order-claims-check (bbecaeb9e): ships/newest/named/list x written 4,2,1. Next: client/transport/ask-order.test.mjs (real page claims, mutated), then the page.
2026-12-25 22:12 UTC: 22:50 first trace on claude/order-claims-check (local, lab/ask-order/trace.mjs): steady asks only the far edge; fast scroll asks nearest-unsent once 4 owed; jump waits for 4 stale asks. Next: server models with a write-ahead W (ships, newest, named, list), waits per stop.
2026-12-25 22:10 UTC: 22:25 code read (controller, store, downloader serveWant, planner, link, pipeline, read_path). Next: branch claude/order-claims-check from claude/release-v0, a node test driving controller+store+downloader with a fake transport.
2026-12-25 22:08 UTC: claimed. Next: the brief.

## Result
