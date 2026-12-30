state: done
started: 2026-12-30 18:10 UTC
heartbeat: 2026-12-30 18:11 UTC
by: qw8s7ntf
outputs: docs/queue/LIST-FINISH-OR-CANCEL-FIX-REVIEW/findings.md at 353fc15672 on claude/work-ledger; reviewed claude/list-finish-or-cancel b309ed7152, PR 1099, not merged

## Resume

2026-12-30 18:10 UTC: claimed; reviewing a3f56f996a..b309ed7152 (one file, docs/design/evidence/list-finish-or-cancel.md). Next: recompute added numbers from lab/want-message/model/*.txt and rows
2026-12-30 18:10 UTC: claimed. Next: the brief.

## Result

Holds, 12-30. B1 and m1–m5 of `docs/queue/LIST-FINISH-OR-CANCEL-REVIEW/findings.md` are closed by the findings' words, in `docs/design/evidence/list-finish-or-cancel.md` on `claude/list-finish-or-cancel` b309ed7152 (PR 1099, draft, not merged). The ledger page is that file byte for byte.
Each added number was recomputed from `finish-500k.txt` and `finish-rows.txt` (model rows):
- FLICK r40 −221 ms and JUMPS r40 −122 ms.
- r150 saves only −58 and −35 ms.
- No 0.5 MB cell is slower than S (21 of 21 checked).
- Cancel sends more bytes a byte than S on 13 of 21 cells, at most 1.225.
- Most held: pause 4.40–6.00 MB against S's 0.85–1.09 MB.
- SMALL moves at most 32 ms.
- Memory is ×4–8 S's 2.5–2.8 MB.
Nothing else changed: one file, no model, rows or code touched, nothing rerun.
Two wording minors, no fix row (`docs/queue/LIST-FINISH-OR-CANCEL-FIX-REVIEW/findings.md`):
- n1: "pause 1.000 on every cell" is S's own 1.179–1.185 on TURN-CLOCK.
- n2: "×4–7 the memory" is FLICK and BURST; the paying jump (JUMPS r40) is ×2.1.
Limits as the page's: the model, one frame size a run, three simulated links, no loss, `cubic-restart`. No gate run (docs-only change, not merged); line doc not touched (no output branch).
Owner: whether the 0.5 MB pause case is worth a mixed-size model run (the page's open item).
