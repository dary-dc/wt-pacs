state: done
started: 2027-01-02 06:19 UTC
heartbeat: 2027-01-02 06:22 UTC
by: JC6NaT9B
outputs: claude/ordered-list-only-trial, 382e57a91e, PR 1114

## Resume

2027-01-02 06:22 UTC: page corrected at 382e57a91e on claude/ordered-list-only-trial (PR 1114), ledger copy updated; next: ledger.py done
2027-01-02 06:21 UTC: check.py/check.txt pushed to docs/queue/ORDERED-LIST-ONLY-TRIAL-FIX-2/; next: edit docs/transport/evidence/lists-only-against-today.md on claude/ordered-list-only-trial (§4 saturates, table f230 FLICK, pred 2/4/5, §5, Scope), copy to ledger page.md
2027-01-02 06:19 UTC: claimed. Next: the brief.

## Result

Done, no run: `docs/transport/evidence/lists-only-against-today.md` corrected in place (dated notes) on `claude/ordered-list-only-trial` 382e57a91e (PR 1114, draft), ledger copy `docs/queue/ORDERED-LIST-ONLY-TRIAL/page.md` equal but for its provenance line.
B1: §4 *Where the host saturates* names four cells by cell and arm (VOID T, L6, L2 of 10): f140 SMALL (0, 7, 3), f230 SMALL (1, 2, 4), f230 FLICK (1, 0, 3), f140 NORMAL (2, 5, 3) (measured). f230 FLICK: L6 − T −156 ms stands; L2, L2 − T and L6 − L2 "not claimed" in §4's table, prediction 4 and §5; f140 NORMAL not claimed in prediction 5 and §5; Scope names all four.
m1: prediction 2 says FLICK at c725 (L6 and L2 land 3 frames, 2 in one visit each); on JUMPS 2nd and 3rd L6 lands 4 in 2 and 1 visits, L2 never, under the spread (+1 [−74, +108], +1 [−64, +132]).
m2: §5's f140 gains list RETURN 2nd (−17 ms [−27, −10]), "six steps", "17 ms to 0.34 s".
One line beyond the brief's list, same finding: prediction 2's "the same on every other step of those links" now adds "that is claimed (§4)", since f230 FLICK's L6 − L2 is no longer claimed.
Checked: every changed figure from the 1 800 committed rows by this row's `docs/queue/ORDERED-LIST-ONLY-TRIAL-FIX-2/check.py` (output check.txt) and the committed `against_today.py` read; no W figure moves. Links checker: 3 unresolved, the same 3 before the change, in other files; gate not run (docs only).
Fixtures and limits as the trial's: simulated links through one user-space relay, synthetic fixtures, one 4-core container, Chromium headless, ten rounds, no phone.
For the owner: the page now says the test machine was overloaded in four places, not two, and stops claiming the figures there; the window choice is not affected. ORDERED-LIST-ONLY-TRIAL-FIX-2-REVIEW is next.
