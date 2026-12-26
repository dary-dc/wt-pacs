state: done
started: 2026-12-25 22:08 UTC
heartbeat: 2026-12-25 22:21 UTC
by: 8zGrc7M9
outputs: claude/order-claims-check 18e141cd9 PR 936; claude/order-claims-write-ahead f7602318a PR 937; page 201570440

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

Page: `docs/queue/ORDER-CLAIMS-CHECK/page.md` (201570440). Code at `claude/release-v0` f238db911; one 120-frame reading, window 24, D_min 4; a tick is one frame, no round trip; real controller and store everywhere, real downloader for today's messages, server rules modelled; nothing timed.
(1) Partly true: the page asks the nearest frame not yet asked, in the want's order (0 order differences); the newest ask is the farthest wanted only in the steady scroll (4/4), 6/24 in a fast scroll, 1/24 in a jump; farther than every owed ask in 48/52.
(2) The owner's rule as stated, with today's one-frame asks: jump with asks owed 2 ticks against 5, but from rest 24 against 1 (*corrected 2026-12-26*, ORDER-CLAIMS-CHECK-FIX: this said only "jump 2 against 5"); fast scroll's last stop 1 against 4, but the three nearest owed frames starve (sent 45 ticks late, holding 3 of 4 page places: one ask on the wire), and a dropped ask is never asked again (tested). With a want's number and owed asks named again, or with the list: the same gains at the last stop and both jumps (1 tick from rest), nothing starved or lost; passed stops wait up to 7 against 4 (*corrected 2026-12-26*).
(3) The server needs no jump signal, for order or dropping: the newest want's order and what it no longer names do both.
(4) Right: `write-ahead.md` §1 lacked the read-not-handed place (P0r: 1+1 frames behind a fill, 3+1 behind asks; nobody overtakes it; letting go costs a disk read). Corrected, PR 937. Memory drops: only with paused frames, past one jump within a drain time, on frames above ~0.5 MB.
Outputs: `claude/order-claims-check` 18e141cd9, draft PR 936 into `claude/release-v0` (`ask-order.test.mjs`, 3 tests, 4 mutants killed; `lab/ask-order/`; `docs/transport/evidence/ask-order.md`; line doc). `claude/order-claims-write-ahead` f7602318a, draft PR 937 into `claude/list-bounded`.
Gate: local `gate.sh --quick` stops at prerequisites (no wasm-pack); node tests touched and the comment budget pass; CI did not run.
No fix row appended: what ships is unchanged by this check; the repair (named asks or the list) is LIST-PROPOSAL's, which needs this row's review.
