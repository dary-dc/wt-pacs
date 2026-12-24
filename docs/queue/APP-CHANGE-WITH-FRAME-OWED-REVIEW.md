state: done
started: 2026-12-24 05:20 UTC
heartbeat: 2026-12-24 05:26 UTC
by: aSb5EwA6
outputs: claude/work-ledger docs/queue/APP-CHANGE-WITH-FRAME-OWED-REVIEW/findings.md; reviewed claude/app-change-frame-owed d42cd7d06, PR 806

## Plan

Decides: whether PR 806 (`claude/app-change-frame-owed`, d42cd7d06) holds, blind (§Reviews of the measure file); not merged.
1. The page pushed before the first counted run: 8bbbe845c's time against run 51510111210's start (gh api); setup runs marked [setup].
2. The rows are what the page says: each visit's files against the protocol; the verdict script read and rerun on the committed rows.
3. The numbers recomputed from the rows: 6/6 lost, 6/6 exact 1.001x, Compose 56/56 and 1.37-1.49x; HTTP/3's 40/40 from run 51294237620's rows.
4. The claim inside the fixtures: emulator, loopback token bucket, stand-in; no time quoted as a phone's; README cells against the rows.
5. Any arm below its best: the port's driver, Compose's, the shaping.
6. The fix rows appended (TRUNCATED-FRAME-OWED, OLD-SESSION-CLOSED) match the findings; comment budget and line-doc size on a scratch merge.
Output: docs/queue/APP-CHANGE-WITH-FRAME-OWED-REVIEW/findings.md; blockers append a fix row and its review.

## Resume

2026-12-24 05:25 UTC: Read and recomputed: page before run (8bbbe845c 04:05:58, counted run 51510111210 04:33:50), verdict.py reproduces both verdict.jsonl, HTTP/3 rows hold. Found M1 (port's 1.000x bytes paid is the emulator NAT buffering, outside fixture), m's. Next: findings.md, fix row + review appended, done.
2026-12-24 05:20 UTC: claimed. Next: the brief.

## Result

Done 2026-12-24, blind, not merged: PR 806 (`claude/app-change-frame-owed`, d42cd7d06). No blocker: `docs/queue/APP-CHANGE-WITH-FRAME-OWED-REVIEW/findings.md`.
- Page pushed before the counted run (8bbbe845c 04:05:58; run 51510111210 at 884774e2c created 04:33:50; setups marked); the seeded orders reproduce; `verdict.py` rerun on the committed rows reproduces both verdict.jsonl exactly; HTTP/3's 40/40, 0 retried, 0 bad frames recomputed from run 51294237620.
- M1: the port's "1.000×, its bytes paid" at Wi-Fi's loss is the emulator's NAT on the runner reading the relay's writes (the bucket passed 1 264 075 bytes, the page got 262 136); a dead phone link would not carry them: a claim outside the fixture. The lost frame itself stands.
- m1-m6: Compose's cause labelled measured in README (theory on the page); two ranges read off the wrong mark; the dialog in every shot, not some; run 51294237620's rows not on claude/app-options; RN/Flutter cells uneven.
- n1 for OLD-SESSION-CLOSED: `client/native/src/transport.rs` `media(connection.clone(), …)` holds the connection open after the Session is dropped; `Session::close` is never called.
- APP-CHANGE-WITH-FRAME-OWED-FIX (text only, on PR 806) and its review appended.
- Gate on the scratch merge stops at its prerequisites (no WASM build in this container), as for the worker; comment budget and line-doc size pass there. No line doc edited: the review owns no branch.
In plain words: the test was done as promised and its numbers recompute; one sentence says the reader paid for the lost picture's bytes, which is the emulator's own plumbing, not a phone's; a short text fix is queued.
