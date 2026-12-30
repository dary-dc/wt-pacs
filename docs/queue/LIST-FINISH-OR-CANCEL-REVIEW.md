state: blocked
started: 2026-12-30 17:54 UTC
heartbeat: 2026-12-30 17:59 UTC
by: 7t7gpG9e
outputs: docs/queue/LIST-FINISH-OR-CANCEL-REVIEW/findings.md (ledger ac0290fc3); fix rows ac0290fc3; PR 1099 reviewed, not merged

## Resume

2026-12-30 17:54 UTC: claimed 17:55; reviewing PR 1099 (claude/list-finish-or-cancel a3f56f996) and the ledger page blind by §Reviews. Next: findings in docs/queue/LIST-FINISH-OR-CANCEL-REVIEW/findings.md
2026-12-30 17:54 UTC: claimed. Next: the brief.

## Result

Blocked by one blocker. Fix rows are appended. Findings: docs/queue/LIST-FINISH-OR-CANCEL-REVIEW/findings.md.
Reviewed blind: claude/list-finish-or-cancel a3f56f996 (PR 1099) and the ledger page. The predictions (3df52648f) were pushed before the rows (b9da22a24). Rerun here, the model at 3df52648f gives the three .jsonl and the re-check rows byte for byte, and finish.py gives the .txt. T and S equal arms.jsonl on 42 of 42 cells. Every number in §4 and every theory cell was recomputed. The quinn-proto 0.11.19 quotes were read in the crate itself.
B1: §3's rule is "≥ 100 ms on a gesture on a link and frame size, no other cell over 20 ms". At 0.5 MB, pause meets it (model): r40 FLICK −221 ms and JUMPS −122 ms, no 0.5 MB cell slower, 1.000 bytes a byte. Its cost is memory: 4.4–6.0 MB held against 0.85–1.09 MB. The page says "neither passes" only by counting pause's 2 MB losses against it, and never says it reads the rule across sizes. It also does not weigh a pause gated on frame size. The owner's prose says "under a fifth" where the gain is 0.221 s.
Minors m1–m5: pumpFramedStream is in frame-session.ts; SMALL moves 32 ms, not under 30; pause still loses RUN at quinn's real 10 MB window (+493/+589); two more forms of the losers, run here, both fail at 2 MB (review-arms.patch); 840 MB/s is a saturation point, not a read rate.
Fix rows: LIST-FINISH-OR-CANCEL-FIX and -FIX-REVIEW (due 12-30 18:00). No other row needed this review. Not merged; line doc not touched (the fix row updates it). Gate not run: nothing built here.
For the owner: the simulation and its numbers check out. At 2 MB, finishing a frame the reader has left is right: both other ways lose somewhere else. But the test's own rule also asked about smaller frames. For 0.5 MB images on a 20 Mbit/s link, pausing would make a flick about 0.2 s faster and lose nothing, at the price of roughly six times the server memory a reader holds. The page must say this, then decide.
