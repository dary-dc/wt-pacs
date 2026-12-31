state: done
started: 2026-12-31 14:40 UTC
heartbeat: 2026-12-31 14:59 UTC
by: q3WpvDJx
outputs: ledger docs/queue/LIST-SIMPLEST-SERVER/page.md at 2f1f24df4f, model rows at cffa1e37c6; nothing built

## Resume

2026-12-31 14:59 UTC: page pushed 2f1f24df4f; next: ledger.py done with the result
2026-12-31 14:55 UTC: model rows pushed cffa1e37c6 (docs/queue/LIST-SIMPLEST-SERVER/model); next: page.md (1)-(5), then the line doc and done
2026-12-31 14:48 UTC: read done; next: model arms none/written/again/acked/leftout on claude/list-two-gains's lab/want-message/model (scratch, not built), then page.md on the ledger
2026-12-31 14:41 UTC: reading: LIST-DESIGN draft 7, LIST-ONLY-MESSAGE, planner.rs/asks.rs/link.rs on claude/ordered-list 2b7c5af0da; next: page.md (1)-(5) on the ledger at docs/queue/LIST-SIMPLEST-SERVER/page.md
2026-12-31 14:40 UTC: claimed. Next: the brief.

## Result

What the server must hold for the list (theory, reading on `claude/ordered-list` 2b7c5af0da, and LIST-TWO-GAINS' model with new arms; nothing built): `docs/queue/LIST-SIMPLEST-SERVER/page.md`, rows in its `model/`.
The owner's loop with no memory is not enough. The page lists what it lacks, frames on their way included, so each list makes the server write those again: up to min(W + S, S + L + R·(m + q + j)) bytes a list (derived). In the model that is 603 frames twice against 10, up to 3.08 bytes per byte needed, and a turn at 1.4 s instead of 0. The page alone cannot fix it: leaving out what it listed loses the stop's frame, and leaving out begun streams still fails on small frames and long queues.
Eight ways weighed through the brief's five orders of events. Written-per-connection never re-sends a lost frame without a message. Cleared at the ack goes twice, or never. A count needs a field in the list and in the frame head.
Theory: no rule that reads only writes, lists and acks can both avoid sending twice and avoid never sending. "Left out and back while on its way" and "landed, lost, two lists" look the same to the server. So a field (`forget`) or a second message is the only way to have both.
Proposal (3a): one mark per entry of the slot's list. An arriving list keeps the marks of the frames it still names, applied as it arrives. The page, on a lost frame, sends the list without it, then with it. Nothing new on the wire, nothing held past the list, a Mutex and a Notify in place of asks.rs.
Model: 0 never; waits as `forget` in all 576 visits; twice only for a frame left out and named again while on its way (AWAY-BACK, 1 to 5 frames of 2 MB; corrected from "1 to 4" 12-31 by LIST-SIMPLEST-SERVER-FIX).
Scale: the state is orders of magnitude under QUIC's own W; the host's network saturates first.
No fix row: no defect found in the build. The spec's four lines are proposed in §5, not edited. No line doc changed: nothing on a branch.
Fixtures: the model's (dbts_b1 2.14 MB and 50 KB frames, r40 r150 c725 c725q, D 15, L 64 KB): orders and bytes, never a reader's time.
For the owner: accept that a frame which leaves the window and comes back while it is still on its way is sent twice (3a, no field), or add `forget` (way 7) to never send twice.
