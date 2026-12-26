state: done
started: 2026-12-26 02:14 UTC
heartbeat: 2026-12-26 02:22 UTC
by: GaTxpeHQ
outputs: claude/order-claims-check 65e9177d2 PR 936; page f8707e842

## Resume

2026-12-26 02:19 UTC: branch 65e9177d2, page 2efaac7ab: evidence, line doc, page §1/§2/prose/examples corrected. Next: m3 note, gate on scratch merge onto release-v0, PR 936 body, done.
2026-12-26 02:18 UTC: d0afce09a: evidence ask-order.md and line doc corrected. Next: the page on the ledger (docs/queue/ORDER-CLAIMS-CHECK/page.md §1 table, §2, plain prose, examples redrawn from --trace), then gate on merged scratch tree, done.
2026-12-26 02:17 UTC: 959058b51: trace has the jump from rest (to 60, 60 still ticks), rows re-run (old gestures identical; rest: ships 1, newest 24/24/1, named/list 1); no new test (the existing 'first four asks are the want's first four' kills the reversed-batch mutant). Next: evidence ask-order.md, the page on the ledger (§2, summary, prose, m1, m2), line doc.
2026-12-26 02:14 UTC: claimed. Next: the brief.

## Result

B1, m1, m2 closed; m3 written into the page as theory for LIST-PROPOSAL. Branch `claude/order-claims-check` 65e9177d2 (draft PR 936, body updated); page `docs/queue/ORDER-CLAIMS-CHECK/page.md` f8707e842; the check's status-file summary corrected in place.
Fixtures (unchanged): one 120-frame series, window 24, D_min 4, a tick = one frame on the wire, no round trip, no loss, no WebSocket, a begun frame sent whole; real controller and store everywhere, real downloader for ships/newest, modelled for named/list. Behaviour and order only, nothing timed.
Added (measured page, model server): after the jump with four asks owed, sixty still ticks, then a jump from rest to 60; each gesture's owed asks in the rows. Earlier gestures' rows identical to before.
Jump from rest, head's wait in ticks, written 4 (2, 1): ships 1, newest 24 (24, 1), named 1, list 1. At written 1 newest's head is written before the newer asks arrive and sent whole; with quinn's packet-level pause it would be overtaken too (theory). Under newest at written 2 and 1 the page starts the rest jump with 1 and 2 dropped asks still counted owed.
m1: the table now names the fast scroll's last stop and adds its passed stops: named/list wait up to 7 (13, 8) where ships waits 4.
m2: every drawn example redrawn from `--trace` (stop on 40; named lets nothing go, list lets 52–57 go; the rest jump added).
No new test: the page claim behind B1 (four asks in one pass, in the want's order) is already pinned by "the first four asks are the want's first four"; a reversed batch fails it (mutated, then reverted).
Gate: on claude/release-v0 2c2fc1849 merged with the branch (scratch), `gate.sh --quick` stops at prerequisites (no wasm-pack); the 39 node test scripts, comment budget, line-doc sizes pass by hand; rows recompute identical. CI did not run.
For the owner: your rule, newest request first, looked like it sped up jumps; that was true only when the page still had requests out. In the usual jump, from rest, the page asks four images at once, yours first, and your rule serves them backwards while every new arrival triggers a request that goes ahead of yours: your image waits 24 image-times instead of 1. Each request naming its view (or the whole list) fixes this as well; its only cost is that images you scroll past wait a little longer.
