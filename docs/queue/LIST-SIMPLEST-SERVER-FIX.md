state: done
started: 2026-12-31 15:13 UTC
heartbeat: 2026-12-31 15:17 UTC
by: XSkhtyZf
outputs: ledger docs/queue/LIST-SIMPLEST-SERVER/page.md at d38a9b7c19; nothing built

## Resume

2026-12-31 15:13 UTC: taken 15:14; reading findings and code at claude/ordered-list 2b7c5af0da; next: edit page.md in /tmp/wt-ledger for B1, m1-m7
2026-12-31 15:13 UTC: claimed. Next: the brief.

## Result

B1 and m1–m7 of LIST-SIMPLEST-SERVER-REVIEW corrected in place in `docs/queue/LIST-SIMPLEST-SERVER/page.md` (ledger d38a9b7c19), with a dated note; answer and proposal 3a unchanged; `model/` untouched, no rerun needed.
B1: §2.1 gains a lines column (server / page, about, by function at `claude/ordered-list` `2b7c5af0da`; read where code exists, theory where it would be written; the slot and `list_frames` left out as common): 0 ≈2/0; 1 (build) 7/6 read, plus `request_frame`'s paths shared with the keep part; 2 ≈13/≈2; 3a ≈7/≈3 (and `landedHere`'s 6 go); 3b ≈16/≈3; 7 ≈14/≈11; 4–6 theory only, not counted. §5 and For the owner restate the choice: way 7 is about 15 lines and one wire field more than 3a, for no twice in AWAY-BACK.
m1: 1 to 5 frames (rows: c725 AWAY-BACK-100 `leftout` twice = 5), also in LIST-SIMPLEST-SERVER's Result. m2: c725 cell ≤ 2 frames. m3: the pseudocode's page sends lists as today, not at landing. m4: proposed spec lines for §2 rule 1 ("not marked written") and §4 (`asks.rs` 86 lines before its tests, read). m5: the no-fix sentence cites `request_frame`. m6: way 6 has no twice, a wait. m7: never-come counts of 2 and 3b labelled as the model's ack order; RFC 9000 §13.2 quoted, checked against the RFC text.
Fixtures: one commit read, the existing model rows; nothing built, no phone, browser or lab host. No line doc changed (ledger-only row, as its parent).
For the owner: the page now says what each way costs in code. Keeping your loop with a tick per listed frame is about 10 lines and drops 6 on the page; `forget` is about 25 and a new field, and buys only that a frame jumped away from and back to mid-flight is not sent twice.
