state: started
started: 2026-12-27 03:43 UTC
heartbeat: 2026-12-27 03:48 UTC
by: nZSewjdT
outputs: claude/accept-list-test-under-load 9d7d0a467

## Resume

2026-12-27 03:48 UTC: Mutants redone on 9d7d0a467: list told to a dial with no list= (fails at the 'was told' assert), the planner walking a range from its far end (fails [1,2] vs [2,1]). Next: scripts/gate.sh --brief --log /tmp/wt-ledger/docs/queue/ACCEPT-LIST-TEST-UNDER-LOAD/gate.log, then line doc, draft PR into claude/list-in-the-product, done.
2026-12-27 03:47 UTC: Cause: the test's, not the server's: wtransport 0.7.2's client reads each uni stream's header on its own task, so accept order is not open order. Fix 9d7d0a467 on claude/accept-list-test-under-load sorts by stream id; interleaved under 4 busy cores: fix 20/20, parent 11/20 (ledger dc1124eec). Next: mutants, server suites, gate, draft PR into claude/list-in-the-product.
2026-12-27 03:45 UTC: Reproduced on 13df05f20: 13 of 20 fail under 4 busy cores (raw rows ledger 39a0b8e9e), all on the opening-ask cases, walked [1,2] not [2,1]. Next: read the server's walk to tell test timing from server order; branch claude/accept-list-test-under-load from claude/list-in-the-product.
2026-12-27 03:43 UTC: claimed. Next: the brief.

## Result
