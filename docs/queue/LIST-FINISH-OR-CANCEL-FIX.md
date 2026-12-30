state: done
started: 2026-12-30 18:04 UTC
heartbeat: 2026-12-30 18:07 UTC
by: Qh1zPt4H
outputs: claude/list-finish-or-cancel b309ed7152, PR 1099 (draft into claude/list-losses-traced); docs/queue/LIST-FINISH-OR-CANCEL/page.md

## Resume

2026-12-30 18:07 UTC: b309ed7152 on claude/list-finish-or-cancel (B1, m1-m5), page copied to the ledger at b833d30f92. Next: ledger.py done
2026-12-30 18:05 UTC: 18:10 UTC: read findings, page and finish-500k.txt; on claude/list-finish-or-cancel a3f56f996. Next: edit docs/design/evidence/list-finish-or-cancel.md §5 (B1 both readings), §4 m2-m4, §1 m1 m5, owner prose; copy to the ledger page
2026-12-30 18:04 UTC: claimed. Next: the brief.

## Result

Done 12-30. B1 and m1–m5 of `docs/queue/LIST-FINISH-OR-CANCEL-REVIEW/findings.md` closed in `docs/design/evidence/list-finish-or-cancel.md` on `claude/list-finish-or-cancel` b309ed7152 (PR 1099 updated by the push); the ledger page `docs/queue/LIST-FINISH-OR-CANCEL/page.md` copied again. Nothing rerun.
B1: §5 now says how §3's rule reads "no other cell". Per frame size (its words): pause passes at 0.5 MB, r40 FLICK −221 and JUMPS −122 ms, no 0.5 MB cell slower, 1.000 bytes a byte, most held 4.40–6.00 MB against S's 0.85–1.09 (×4–7); cancel ties on stops at up to 1.225 bytes a byte; the tie-break's halves disagree (pause bytes, cancel code), pause by bytes; r150 saves only 58 and 35 ms. Across sizes (one rule a server): neither passes. A pause gated on frame size: derived at one size, not tried where sizes mix (needs a mixed-size fixture in the model, predictions first).
Verdict: finish stays as the one rule; the 0.5 MB pause case is named, judged not worth building now (one slow link, mixed sizes untested, how common unknown), the owner's to overrule. Owner prose ("under a fifth" removed) and the proposed §8 item 1 follow.
m1 `frame-session.ts` 191; m2 SMALL at most 32 ms; m3 the 10 MB default line (+493, +589 ms) and the ×4–8 base 2.5–2.8 MB; m4 the reviewer's two arms cited as theirs, not pre-registered, not rerun; m5 840 MB/s labelled the 64-in-flight saturation, 2.6 ms a floor.
Limits: the model's (one visit, no loss, fitted send window, `cubic-restart`), frame sizes constant per run, three simulated links. Gate --quick --no-browser stopped at prerequisites (no WASM build in the container); line doc unchanged (already 12-30, at its 12 288-byte limit).
Owner: whether the 0.5 MB pause case is worth a mixed-size model run.
