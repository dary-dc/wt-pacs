**No blocker. ready to merge: claude/accept-list-test-under-load, 8c7253d6f** (PR 1055, into `claude/list-in-the-product`; not merged).
Measured, interleaved, 20 each, one 4-core cloud container with four busy-loop burners: parent `13df05f20` 11 of 20 fail (`[1, 2]` vs `[2, 1]`), fix 20 of 20 pass. Container times, not a phone's.
Cause sourced: wtransport 0.7.2 `src/driver/mod.rs` `accept_uni` spawns a task per uni stream to read its header. Read: the server opens a walk's streams in order in one loop, so the stream id is its walk order.
Mutants redone: `list` told without the dial's offer fails; the walk from its far end (`walk_step`) fails; the walk's priority reversed survives this test but fails `link.rs`'s own.
Nothing beyond the cause: product code unchanged; the line doc's rewordings were forced by its 12 288-byte cap (the parent's file is exactly that).
Server suites green (220 passed, 4 ignored). `scripts/gate.sh` stops at its prerequisites (no `wasm-pack` here, not installed); no CI ran.
Minors: m1, 4 of 11 failures were on `?list=default`, not only on the opening-ask cases the row's Result names; m2, the doc's "range from its far end" mutant is `walk_step`'s, `range()`'s survives.
Findings, rows, mutant logs and gate log: `docs/queue/ACCEPT-LIST-TEST-UNDER-LOAD-REVIEW/`.
For the owner: the fix is right. The server always sent the frames in the order asked; the test's client library sometimes handed them over out of order on a busy machine, and the test now reads the order the server sent them in. Nothing in the server changed.
