state: done
started: 2026-12-30 18:02 UTC
heartbeat: 2026-12-30 18:05 UTC
by: Aksv3vyU
outputs: claude/list-losses-traced b2dc42c54, PR 1098 (draft into claude/list-under-cubic); docs/queue/LIST-LOSSES-TRACED/page.md

## Resume

2026-12-30 18:04 UTC: Page fixed on claude/list-losses-traced a60749e7e (B1, m1-m4). Next: line doc, comment budget, ledger page copy, the done row's Result scoped, PR 1098 body, ledger.py done.
2026-12-30 18:03 UTC: Claimed; numbers checked from arms.txt and the rows (under_cubic.py, losses.py). Next: edit docs/design/evidence/list-losses-traced.md §1, §4, §5, owner's prose on claude/list-losses-traced; then the ledger page copy and the done row's Result scoped.
2026-12-30 18:02 UTC: claimed. Next: the brief.

## Result

Done. B1 and m1–m4 of docs/queue/LIST-LOSSES-TRACED-REVIEW/findings.md closed on claude/list-losses-traced (b6c0c1483, a60749e7e, b2dc42c54), PR 1098's body updated; the ledger page copied again at b2dc42c54 and LIST-LOSSES-TRACED's Result scoped in place. Nothing rerun.
B1: §4 gains SMALL's three rows from arms.txt (model: r40 T 139, L 136, L+fifo 262, S 162; r150 236, 232, 444, 264; c725 all 625) beside the rows' medians (measured, under_cubic.py over fixed-tip-small.jsonl: r40 T 1 160, L 126; r150 588, 587; c725 240, 240; bytes per byte needed r40 1.078/1.001, r150 1.074/1.000, c725 1.000/1.072), with the line that the model gives neither arm (check.txt has no SMALL line; its bytes are 1.000 in every arm). §5, §6, the owner's prose and the Result now say "never slower than today" of the six gesture cells only, and the list's SMALL wins (time at r40, bytes at r40 and r150) not shown under the spec. §4 names the second change after the predictions (SMALL's stop moved to the first step in 9ed444c56; whether a SMALL stop was read before is not recorded).
m1: BURST c725 stop 30 in §1 (L 867 ms over 5 kept visits, 31 ahead past the stop; T 640.5). m2: SMALL r40's 601 frames for 600 in 6 of 12 L visits (1.002). m3: the model's 64 kB limit named in the rule table. m4: the c725 loss "at a fitted 8 MB send window" in §5, the owner's prose and the Result's first clause.
Fixtures: as the page's §6 (dbts_b1 padded and 600 small frames, three simulated links, cubic-restart, no loss, no phone; the model one visit a cell, send window fitted).
Gate: not run, the same prerequisite as LIST-LOSSES-TRACED's (the WASM client's build; docs/queue/LIST-LOSSES-TRACED-FIX/gate.log); comment budget ok; docs and the line doc only changed.
For the owner: the page now claims only what was shown. The design was never slower than today on the six gesture tests in the simulation; on the many-small-images test, where the list helped most, the simulation does not reproduce today, so whether the design keeps that win is not known yet. The one remaining loss on the fast cellular link depends on a fitted setting. Next: LIST-LOSSES-TRACED-FIX-REVIEW.
