state: done
started: 2026-12-28 01:14 UTC
heartbeat: 2026-12-28 01:29 UTC
by: 5aHofhUN
outputs: claude/page-redials-on-a-full-memory, f8992b741, PR 1082

## Resume

2026-12-28 01:25 UTC: code 6c092c731, docs 712a8eba3 pushed; next: scripts/gate.sh --brief --log /tmp/wt-ledger/docs/queue/PAGE-REDIALS-ON-A-FULL-MEMORY-FIX-2/gate.log, line-doc size on the merged target, done
2026-12-28 01:24 UTC: page fix + 3 clauses pushed 6c092c731 (fail on dfb9f72c3, both mutants done); next: carrier cargo test, the evidence page's sentence, gate, line doc, done
2026-12-28 01:14 UTC: claimed. Next: the brief.

## Result

B1 closed on `claude/page-redials-on-a-full-memory` (PR 1082, draft, not merged): code `6c092c731`, page `712a8eba3`, line doc `f8992b741`.
`portLink` counts the places it delivered and has not given back (`held`); `full` sets the hold only while it is above zero, and the give-back that brings it to zero ends it. An unwanted frame's or an ended session's give-back is not counted. Removes: a hold with nothing held. The fake app models only the app's places, so it is unchanged.
Checks (contract, Node, both app links): three new clauses. A `full` after an unwanted frame's `at` (the carrier's order) leaves the session going quiet. One of two held places given back keeps the hold. The last one ends it. The first and second fail on `dfb9f72c3`'s page. The count ignored fails both `full` clauses. Any give-back ending the hold fails the one-of-two clause. The four earlier clauses and the carrier's 20 tests pass. Shared 81/81, journal 85/85; ts, ws, port and scheme links pass.
The evidence page's "Before, a `full` with the page holding nothing…" is corrected in place and dated 12-28: that sentence was still true at `dfb9f72c3`. No rerun: only when the stall watch may fire changed (*derived*).
Gate: stopped at its prerequisites (no wasm-pack, no WASM client in this container, nothing installed). Its other client and repo steps were run by hand, with the log on the ledger. The browser, ingest and deploy steps were not run. CI did not run.
Fixtures: the contract's fake app over a 256 B ring, on Node; behaviour only; not run on an emulator.
In plain words: the page now treats "the app waits for you" as true only while it really holds some of the app's memory. So if the connection dies just after a frame nobody wanted, the page sees it in 3 s instead of waiting for the network's long timeout (*derived*).
