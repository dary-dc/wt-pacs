state: done
started: 2026-12-28 01:31 UTC
heartbeat: 2026-12-28 01:41 UTC
by: KLp4Q3Dn
outputs: findings and redial-variant.patch on claude/work-ledger (ff6130cb5); PR 1082 not merged; FIX-3 and FIX-3-REVIEW appended

## Resume

2026-12-28 01:35 UTC: 01:55 UTC: f8992b741 read; bundle byte-identical; shared 81/81, journal 85/85; new clauses fail on dfb9f72c3's page; both mutants redone as the row says. Next: a re-dial's give-back through the new session's counter (downloader's placer), clause variant; then findings
2026-12-28 01:31 UTC: claimed. Next: the brief.

## Result

Not ready to merge: one blocker, B1, goes to PAGE-REDIALS-ON-A-FULL-MEMORY-FIX-3 and its review, both appended to the queue file. Findings: `docs/queue/PAGE-REDIALS-ON-A-FULL-MEMORY-FIX-2-REVIEW/findings.md`.
Read on `claude/page-redials-on-a-full-memory` at `f8992b741` (PR 1082, draft, not merged). FIX-2's own claims hold. The bundle is byte-identical. Shared memory passes 81/81 and the journal 85/85. The new clauses fail on `dfb9f72c3`'s page. Both mutants were redone and fail the clauses the row names. Nothing outside the brief changed.
B1 (*derived*; shown by a clause variant on both links, `redial-variant.patch`): the page counts its held places per dial. The app's memory, though, is shared by every dial. The downloader gives frames back through its newest session (`placer`). After a re-dial, a frame the ended session left held makes the new dial's `full` go unheard, so a slow decode can re-dial again. Giving that frame back then leaves the new count one short. Both variant clauses fail on `f8992b741` and pass on `dfb9f72c3`.
m1: the line doc dropped "draft" before PR 1082.
Fixtures: the contract's fake app over a 256 B ring, on Node 22. Behaviour only. Not run on the emulator, the whole gate not run (no wasm-pack here), CI not read.
In plain words: the last fix made the page track which pieces of the app's memory it is holding, but it tracks them per connection. When the connection is replaced while a picture is still decoding, the new connection does not know the page still holds memory. It can then give up and reconnect again, which is the problem this work set out to remove. The next row counts the memory per app instead of per connection.
