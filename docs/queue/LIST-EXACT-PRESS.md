state: started
started: 2027-01-02 12:57 UTC
heartbeat: 2027-01-02 14:39 UTC
by: 9YrVN7NW
outputs: claude/list-exact-press c7a7a583c4

## Plan

*Decided:* the trial's rig, arms (T, L6, L2), rule and pilot unchanged; only the fixture and the press cells are new; nothing merged.
1. **The pair.** `scripts/demo-series.sh` on the public `dbts_b1` (its exact HTJ2K series and its AV1 view at Q 8), the
   repository's ingest at its pins; if the fetch or the coders' build cannot run here, the same ingest on a generated
   series (`ingest_coded.py` from a written volume), its limits named. Checked by `scripts/pair-check.mjs` and the page
   opening the pair in headless Chromium with the press landing the exact frame (byte-compared with the exact bundle).
2. **The cells.** PRESS (at rest: fill done, the press on the frame in view) and PRESS-FILL (the press during the
   opening fill), added to the rig's `CELLS`; judged: press to the exact frame shown. Each new check mutated.
3. **Theory first:** predictions from the list's theory page, pushed before any counted row.
4. **Run** on r40, c55, c725 only: pilot 2 rounds, the trial's n rule, counted rounds interleaved, rows pushed as they
   land; the host's lateness rule as the trial's. Then the page, the verdict with its scope, plain prose, draft PR.
*Simplest first:* the real ingest on public data; a generated series only if it cannot run (and said so).

## Resume

2027-01-02 14:39 UTC: 14:39: counted rounds 0-5 pushed (c7a7a583c4); round 6 running, ends ~14:50. If killed: drop the partial round, rerun FIRST=6 RUNS=1. Then: analysis, §4, verdict, plain prose, line doc, PR.
2027-01-02 14:20 UTC: 14:20: counted rounds 0-3 pushed (5473a91fc8); rounds 4-6 running, ends ~14:50. If killed: drop the partial round, rerun from it with FIRST=k RUNS=7-k. Then: analysis, §4, verdict, plain prose, line doc, PR.
2027-01-02 14:02 UTC: 14:02: counted rounds 0-1 pushed (64f637e035); rounds 2-6 running (FIRST=0 RUNS=7 via setsid), ends ~15:00. If killed: drop the partial round, rerun from it with FIRST=k RUNS=7-k. Then: analysis, §4, verdict, plain prose, line doc, PR.
2027-01-02 13:48 UTC: 13:48: counted round 0 pushed (7b57904031); rounds 1-6 running (FIRST=0 RUNS=7 via setsid). If killed: drop the partial round, rerun from it with FIRST=k RUNS=7-k. Then: analysis, §4, verdict, plain prose, line doc, PR.
2027-01-02 13:37 UTC: 13:37: pilot pushed (0e8880767c), asks 7 rounds. Counted rounds 0-6 running via setsid against-today.sh (PAIR=scratchpad/pair, FIRST=0 RUNS=7 LINKS=r40,c725,c55) into rows/exact-press.jsonl, ~10 min a round. If killed: drop the partial round's rows, rerun from that round. Then: against_today.py, §4 results, verdict, plain prose, line doc, PR into claude/ordered-list-only-trial.
2027-01-02 13:16 UTC: 13:16: protocol and predictions pushed (27f35b581b; ledger page.md). Pilot rounds 100-101 running via setsid against-today.sh PAIR=scratchpad/pair VIEW=dbts_b1-q8-g8 LINKS=r40,c725,c55 into rows/exact-press-pilot.jsonl. Next: against_today.py --visits, after-pilot paragraph, counted rounds from 0.
2027-01-02 13:05 UTC: 13:25: rig's PRESS and PRESS-FILL cells on --root pushed (c1b30b7443 and next); the pair's exact and q8-g1 built, q8-g8 building; T built, L building. Next: smoke run, theory section, pilot.
2027-01-02 13:00 UTC: 12:57-13:15: plan pushed; building the pair (scripts/demo-series.sh into scratchpad/pair, dbts_b1) and T's server (8f4e57e668 worktree). Next: L's build (this branch, lab-levers), the rig's press cells on --root, theory, pilot.
2027-01-02 12:57 UTC: claimed. Next: the brief.

## Result
