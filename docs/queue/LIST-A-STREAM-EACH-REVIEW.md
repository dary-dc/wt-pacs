state: done
started: 2026-12-31 22:51 UTC
heartbeat: 2026-12-31 22:59 UTC
by: tud2S2K4
outputs: docs/queue/LIST-A-STREAM-EACH-REVIEW/findings.md (ledger); fix rows LIST-A-STREAM-EACH-FIX, -FIX-REVIEW

## Plan

Blind (§Reviews in `queue-measure-2026-12-22.md`): I wrote none of LIST-A-STREAM-EACH (by yizxFR3f). Decided: whether its result holds. Read against its brief, its plan and its page.
1. Order: `page.md`'s protocol commit (da55d5ff6b, amended fd9bbe6be6) against the first counted row's commit time.
2. Rows: are they what the page says (arms, seeds, interleaving, cells); recompute every number of the Result and the evidence §3 from `lab/want-message/rows/stream-each.jsonl` with a script of my own.
3. Scope: each claim inside its fixtures (relay, container, headless Chromium, no phone, bbr-bound, 2 MB only); the cut named.
4. Arms: is any arm below its best (today's asks, L, S as built; the retry; the relay's loss up alone).
5. Code: tests rerun, mutants redone, diff against `claude/ordered-list` kept to the brief, the simpler form looked for.
Output: `docs/queue/LIST-A-STREAM-EACH-REVIEW/findings.md` on the ledger; ends "holds" or fix rows appended to `queue-list-2026-12-30.md`. Nothing merged.

## Resume

2026-12-31 22:54 UTC: 23:00: order ok; numbers recomputed (match); found: c725 frame-late tail rests on the one-seed rounds (2/27 vs 0/27 seeded), TWO holds measured from the first list's write, manifest.sha256 not repinned. Next: server test + mutants (cargo running), findings.md, fix rows.
2026-12-31 22:51 UTC: plan pushed. Next: order check, recompute from rows, code check.
2026-12-31 22:51 UTC: claimed. Next: the brief.

## Result

Done 12-31. Blind review of LIST-A-STREAM-EACH (`claude/list-a-stream-each` at `07213739a6`, PR 1112; page at `ea5d9c8359`). Ends: fix rows.
Order: the protocol (`da55d5ff6b`, 18:41) was pushed before the first counted row (19:03). Rows as the page says, but r40 0 % has 4 visits of L, not 3.
Recomputed by the review's own `recount.py`: every held count and hold in §4 matches (13/40 L against 0/40 S over the lossy c725 flicks, 5 of 40 a frame late on L).
Major: the verdict's reader-tail condition rests on the one-seed rounds. On fresh seeds L was held 6/27 against S's 0/27 (p 0.011), so the server-side claim holds. Frame-late stops were 2/27 against 0/27 (p 0.25), so the reader's gain is not shown beyond chance.
Minor: TWO's L holds are 88–116 ms from the second list's own write, not 111–138 (the page measured from the first list's write).
Code: page and server tests rerun and pass (83 server transport tests); my own 7 mutants each fail a test. Blocker for a merge: `manifest.sha256` was not repinned, so the gate's pin step fails. CI did not run.
Simpler form: `sendList` sends an overtaken list as well as the newest, against WIRE.md's "only the newest is sent". `read_lists`' JoinSet is never joined.
Appended: LIST-A-STREAM-EACH-FIX (the pin, newest-only, corrections in place, a pre-registered fresh-seed rerun of FLICK c725 1 % and 3 %, L and S, 24 rounds each) and its review, after LIST-STREAM-EACH-SLOWER-CAUSE-REVIEW.
Pages: `docs/queue/LIST-A-STREAM-EACH-REVIEW/findings.md` with `recount.py` and `recount.txt`. Line doc: not touched, since it is not this row's branch; the fix row owes it.
Owner: nothing to decide now. The stream-per-list proposal stays provisional until the rerun shows whether a reader sees the gain.
