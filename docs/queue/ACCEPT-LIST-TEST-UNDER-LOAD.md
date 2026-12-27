state: done
started: 2026-12-27 03:43 UTC
heartbeat: 2026-12-27 03:50 UTC
by: nZSewjdT
outputs: claude/accept-list-test-under-load, 8c7253d6f, PR 1055

## Resume

2026-12-27 03:48 UTC: Mutants redone on 9d7d0a467: list told to a dial with no list= (fails at the 'was told' assert), the planner walking a range from its far end (fails [1,2] vs [2,1]). Next: scripts/gate.sh --brief --log /tmp/wt-ledger/docs/queue/ACCEPT-LIST-TEST-UNDER-LOAD/gate.log, then line doc, draft PR into claude/list-in-the-product, done.
2026-12-27 03:47 UTC: Cause: the test's, not the server's: wtransport 0.7.2's client reads each uni stream's header on its own task, so accept order is not open order. Fix 9d7d0a467 on claude/accept-list-test-under-load sorts by stream id; interleaved under 4 busy cores: fix 20/20, parent 11/20 (ledger dc1124eec). Next: mutants, server suites, gate, draft PR into claude/list-in-the-product.
2026-12-27 03:45 UTC: Reproduced on 13df05f20: 13 of 20 fail under 4 busy cores (raw rows ledger 39a0b8e9e), all on the opening-ask cases, walked [1,2] not [2,1]. Next: read the server's walk to tell test timing from server order; branch claude/accept-list-test-under-load from claude/list-in-the-product.
2026-12-27 03:43 UTC: claimed. Next: the brief.

## Result

**The test's timing, not the server's answer**: the server's accept and its walk order are right, so LIST-UNDER-CUBIC-ON-FIXED-TIP's code is unchanged.
Reproduced on `13df05f20`: 13 of 20 runs failed under four busy cores, all on the opening-ask cases: `assertion left == right failed: ?ask=fill:0-0&list=1: the want was not walked in its order` (left `[1, 2]`, right `[2, 1]`).
Cause (sourced): wtransport 0.7.2's client `accept_uni` (`src/driver/mod.rs`) spawns a task per uni stream to read its header, so streams opened in order can be accepted out of it. The test took accept order for the server's order.
Fix `9d7d0a467`: the test sorts the walked frames by QUIC stream id, which is the server's open order. No sleep, retry or skip.
Measured, parent and fix interleaved, 20 each, one 4-core cloud container with four busy-loop burners: fix 20/20, parent 11/20. These are container times, not a phone's.
Mutants redone: `list` told to a dial with no `list=` fails; the planner walking a range from its far end fails.
Server suites green (220 passed, 4 ignored); comment budget ok. `scripts/gate.sh` stops at its prerequisites: no `wasm-pack` here, not installed by this row. CI did not run.
Raw rows and gate log: `docs/queue/ACCEPT-LIST-TEST-UNDER-LOAD/`. Draft PR 1055 into `claude/list-in-the-product`, line doc updated (`8c7253d6f`).
For the owner: the server always sent the frames in the order asked. The test's client library sometimes handed them over in a different order when the machine was busy. The test now checks the order the server sent them in.
