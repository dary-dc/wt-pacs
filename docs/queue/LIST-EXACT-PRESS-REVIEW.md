state: done
started: 2027-01-02 14:56 UTC
heartbeat: 2027-01-02 15:01 UTC
by: XenZDi9q
outputs: claude/work-ledger docs/queue/LIST-EXACT-PRESS-REVIEW/ at 33e1207610, no PR; PR 1122 not merged

## Plan

*Decided:* blind review of LIST-EXACT-PRESS (PR 1122, `claude/list-exact-press` 15b5d0e30f) by §Reviews of `queue-measure-2026-12-22.md`; no rerun of the 2-hour rig unless a check needs it; nothing merged.
1. **Order:** the protocol and predictions' commit (27f35b581b) precedes every counted row's commit; the pilot's n rule applied as written.
2. **Rows = page:** counts, arms, links, rounds, VOID and exact tallies recomputed from `rows/exact-press*.jsonl` by a script of my own, not `against_today.py`.
3. **Numbers:** medians and the paired differences with their intervals recomputed; the r40 derived claim (one more view frame, 0.45 MB) checked from the rows.
4. **Scope:** every claim in the evidence page and Result stays inside one series, frame 0, simulated links, one container; arms at their best (T, L6, L2 builds and pins as the trial's).
5. **Code:** the rig's new cells and `against_today.py` diff read; the new checks mutated (the exact-frame check, the press timing) and seen to fail.
6. **Rules:** design.md line moved, old figures greps (§A new figure), the owner's *links that count*, fix rows for any defect found.
Ends "holds" or fix rows.

## Resume

2027-01-02 14:59 UTC: 15:25: order, rows, numbers recomputed independently (match); 3 analysis mutants seen; scratch merge onto claude/ordered-list-only-trial clean, comment budget ok, line docs under bound, gate stops at prerequisites (no WASM). Next: findings file, result, done.
2027-01-02 14:56 UTC: claimed. Next: the brief.

## Result

**Done 2027-01-02: holds.** No blocker and no fix row. LIST-EXACT-PRESS (draft PR 1122, `claude/list-exact-press` at `15b5d0e30f`) was not merged. Findings: `docs/queue/LIST-EXACT-PRESS-REVIEW/findings.md`, with the reviewer's own recompute scripts beside it.
* The page came before the rows: the protocol and predictions were pushed at `27f35b581b` (13:15 UTC) and the first counted row at `7b57904031` (13:48); §1 to §3 are unchanged after that. The pilot's n = 7 was recomputed (c55 PRESS-FILL L6 − L2).
* The rows match the page: 126 visits, 2 VOID (both c725), 124 of 124 presses ended *✓ Lossless*, and the flags are as stated. The medians, the paired differences, their intervals and the frames ahead all recompute from the rows to the ms. `against_today.py` reproduces `exact-press.txt` byte for byte.
* Three mutants of the reader were run, and each one showed in the output. The rig's label check was read but not mutated, because that needs the browser rig. A scratch merge onto `claude/ordered-list-only-trial` is clean, the comment budget and the line docs are ok, and `gate.sh --quick --no-browser` stops at its prerequisites because there is no WASM build in this container. CI did not run.
* Minors: m1 to m5, for the row that gathers minors. Main one, m1 (derived): §5 and the plain words say lists let the frames under way finish first. The rows show otherwise: that frame lands after the exact frame in every arm (+112 ms in T, +23 ms in L2, +26 ms in L6, at r40), and with lists about 0.09 s more of it goes out first. The others: m2, a failed press is not listed in the reader's failed tally (no counted row has one); m3, `lists-only-against-today.md` still says the press is not measured; m4, the row's mutants were not recorded; m5, the r40 W finding reaches the owner through LIST-DECISION-PAGE.
* Fixtures: one public DBT series (`dbts_b1`), frame 0 only, simulated r40, c725 and c55 through one relay, one 4-core container, no phone.
For the owner: the test was done correctly and its numbers hold. A press on a loaded picture is as fast with lists as today. A press during loading on a slow link waits 0.1 to 0.18 s longer. One sentence explaining why needs rewording; no number changes.
