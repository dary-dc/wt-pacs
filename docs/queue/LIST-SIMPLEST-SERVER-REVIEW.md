state: done
started: 2026-12-31 15:02 UTC
heartbeat: 2026-12-31 15:11 UTC
by: 5DZWeCjN
outputs: ledger docs/queue/LIST-SIMPLEST-SERVER-REVIEW/findings.md at 51bf5388eb; fix rows LIST-SIMPLEST-SERVER-FIX(-REVIEW) appended; nothing built

## Plan

Blind review (§Reviews of queue-measure-2026-12-22.md) of `docs/queue/LIST-SIMPLEST-SERVER/page.md` and its `model/` against its brief (queue-list-2026-12-30.md §LIST-SIMPLEST-SERVER) and `LIST-DESIGN/page.md` draft 7 §2.
1. Brief coverage: (1)-(5) each answered; every way in (2) worked through the five orders of events.
2. Reading claims: each quote of `claude/ordered-list` 2b7c5af0da (asks.rs, planner.rs, link.rs, tokio `watch`) checked at its line.
3. Theory: the formulas re-derived by hand; the impossibility claim (no rule from writes, lists, acks avoids both twice and never) checked for a counter-example.
4. Model: rerun grid.sh/stops.py/mem.mjs where the container can; counts recomputed from rows.jsonl; fixtures and limits named.
5. Proposal 3a: its 20-line loop walked through the five orders and one flick; looked for the simpler form.
Ends "holds", or fix rows (with their reviews) appended to the queue file and findings.md under docs/queue/LIST-SIMPLEST-SERVER-REVIEW/.

## Resume

2026-12-31 15:09 UTC: code claims at 2b7c5af0da checked (asks.rs 87 lines, written, UNDER_WAY 2 MiB, L 64 KB, tokio quotes exact); mutant leftout without two lists gives never-come visits; next: findings.md
2026-12-31 15:07 UTC: model rerun: rows.jsonl, grid.txt, stops.txt reproduce byte-identical; 3a twice is 1-5 frames not 1-4 (minor); next: code claims at 2b7c5af0da
2026-12-31 15:06 UTC: page read; model rerun in progress (grid.sh on claude/list-two-gains 6b5bc3e411 + mem.diff, matches mem.mjs); next: reading claims at 2b7c5af0da
2026-12-31 15:02 UTC: plan pushed; next: read page.md, check reading claims at 2b7c5af0da, rerun model
2026-12-31 15:02 UTC: claimed. Next: the brief.

## Result

Blind review of `docs/queue/LIST-SIMPLEST-SERVER/page.md` (ledger `2f1f24df4f`) against its brief, spec draft 7 and `claude/ordered-list` `2b7c5af0da`: `docs/queue/LIST-SIMPLEST-SERVER-REVIEW/findings.md`.
The answer holds. Rerun: `mem.diff` on `claude/list-two-gains` `6b5bc3e411` gives `mem.mjs` byte for byte, and `grid.sh` gives `rows.jsonl`, `grid.txt` and `stops.txt` identical. Every count quoted was recomputed and matches.
Mutant: 3a without the page's two lists leaves frames never written in BURST, SMALL and SMALL-AT-ROWS. With them: 0. The reading claims and the tokio quotes are exact. §1's formula, the scale table and §2.3's argument were redone (derived, theory).
B1: the brief asks for each way's lines, and §4 says the choice rests on them, but none are given, and way 7's are not counted against 3a.
Minors: m1, 3a's twice is 1 to 5 frames (c725 AWAY-BACK-100), not 1 to 4. m2, the c725 2 MB cell disagrees with ⌈B ÷ S⌉. m3, the pseudocode sends a list on landing, against spec §3.2. m4, spec §2.1's line and `asks.rs`'s count are missing from the proposal. m5, the no-fix sentence cites a column that says "never". m6, way 6's "twice" is a wait. m7, 3b's and way 2's never-counts come from the model's ack order; RFC 9000 §13.2 says the list's packet SHOULD carry the ack.
Fix rows appended: LIST-SIMPLEST-SERVER-FIX (the page, in place) and LIST-SIMPLEST-SERVER-FIX-REVIEW. No line doc changed: nothing on a branch.
Fixtures: the model's (dbts_b1 2.14 MB and 50 KB frames, r40 r150 c725 c725q, D 15, L 64 KB), cloud container: orders and bytes, never a reader's time.
For the owner: the page is right that your loop needs one tick per frame of the list in its slot, and that this costs a frame sent twice only when the reader jumps away and back while it is on its way (1 to 5 frames in that gesture, in the model). What it still owes you is how many lines each way costs, so you can weigh that tick against the `forget` field.
