state: done
started: 2026-12-30 21:54 UTC
heartbeat: 2026-12-30 21:56 UTC
by: j3FTRRLb
outputs: claude/work-ledger 5b22f2dfed, docs/queue/LIST-ONLY-MESSAGE/page.md, no PR

## Resume

2026-12-30 21:56 UTC: page corrected on the ledger (B1, m1-m3); next: line doc, done
2026-12-30 21:55 UTC: page corrected at 8098d4be9f+1 (B1, m1-m3); next: line doc, done
2026-12-30 21:54 UTC: claimed. Next: the brief.

## Result

Done 12-30. `docs/queue/LIST-ONLY-MESSAGE/page.md` corrected in place, with a dated note at its head; the answer and proposal C′ unchanged.
* B1: row C, §3's page row and §4 say the page keeps `landedHere` as its only state for `forget` (named once when in it and wanted back, leaves it then; enters again on landing); the "forgotten and not landed again" set struck (read: `downloader.js` l. 255–256, 611–615 at `claude/ordered-list` `36a13101a6`).
* m1: §1's table gains the exact decoder's loss (`replace` → `fail(i, reason, true)`, l. 790–793; the controller's `#wait` and `#askExactAhead`, `controller.js` l. 424, 467–470), needing `forget` under C′; the "rows 2 to 4" count moved to 2 to 5.
* m2: §2 *Others found* and §4 name `client/contract/` (`clauses.ts`, `refusals.html`, `ask-during-fill.html`; gate step `scripts/gate.sh` l. 217) and `client/telemetry/wrap-session.ts`.
* m3: row C and *For the owner* say `forget` restores the `again` field removed 12-30 (`docs/WIRE.md` l. 269) under the once-after-landing rule, and why it no longer doubles.
Fixtures: reading only, the code at one commit; nothing built or run, no claim measured. A diff of the page against `a0ee8ac1b2` shows only these (+22 −8).
For the owner: the page now says plainly that to know when to tell the server "forget this frame", the page keeps its record of frames received on this connection, as it does today, and nothing more. It also lists the lossless decoder dying as one more case, names the transport's test contract and a telemetry wrapper among what must move, and says "forget" is the field taken out today, back with a rule that stops it sending frames twice. The blind review LIST-ONLY-MESSAGE-FIX-REVIEW is next.
