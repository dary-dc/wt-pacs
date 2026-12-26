state: done
started: 2026-12-26 15:29 UTC
heartbeat: 2026-12-26 15:34 UTC
by: puVYUke5
outputs: docs/queue/LIST-GESTURES-TRIAL-REVIEW/findings.md on claude/work-ledger; reviewed claude/list-every-gesture 26339e87c, PR 951; not merged (B1)

## Plan
Decided: a blind review (§Reviews) of LIST-GESTURES-TRIAL (by 6ViPwRaH), `claude/list-every-gesture` 26339e87c, PR 951; not merged.
Checks, in order: (1) §10 pushed before the first counted row (commit times against the rows' first commit); (2) the rows are what §10 says (arms, cells, links, counts, interleaving order seeded);
(3) §11's numbers recomputed from the raw rows with an independent script, not gestures.py alone; (4) each claim inside its fixtures (one container, no phone time);
(5) any arm below its best (N on a server that keeps no list, LA, Sb); (6) the code: `wantOnWire: "newOnly"` test and its mutants rerun, nothing outside the brief changed, simpler form.
Output: `docs/queue/LIST-GESTURES-TRIAL-REVIEW/findings.md` on the ledger; blockers append a fix row and its review; else "ready to merge: branch, commit". Rig not rerun (no claim needs it unless a recompute disagrees).
## Resume

2026-12-26 15:32 UTC: 15:55 UTC: rows recomputed (scratchpad recompute.py: every §11 wait reproduces); B1 found: TURN's second leg starts after 24 is shown, so S's 2.6 s longer wait at 24 lands 15-17 (start->17 shown: W 7.5/9.3 s vs S 10.2/10.7 s); newOnly test rerun, mutants 1-2 fail, a third (landed frame kept in named) survives. Next: §8 in-place check, findings.md, fix rows.
2026-12-26 15:29 UTC: claimed. Next: the brief.

## Result

Done 2026-12-26: blind review of `claude/list-every-gesture` 26339e87c (PR 951). Findings: `docs/queue/LIST-GESTURES-TRIAL-REVIEW/findings.md`, recomputed with `recompute.py` beside it. Not merged; one blocker.
Holds: §10 pushed before the first counted visit (push 12:52:38, first visit 12:52:39 UTC). The rows match §10 (120 + 48 + 16, Williams order, none VOID). Every §11 wait and ratio recomputes from the raw rows with an independent script. §8 is corrected in place. The new-only test passes and fails its two named mutants.
B1 (blocker): the TURN cell turns back only after 24 is shown, so each arm turns at its own time. S waits 2.6–2.8 s longer at 24, and that wait lands 15–17 (measured). From the gesture's start to 17 shown, the whole list is sooner than what ships: 7.5 s against 10.2 s on r40, 9.3 s against 10.7 s on r150. The "r150 turn loss" in §11, §12, `docs/transport/design.md` and the row's Action is not supported by the rows.
Minors: m1 the relay's upstream tally is not reported (S overflowed the thin upstream, W did not); m2 the misread tally is N's rows, not W's; m3 a surviving mutant (a landed frame not forgotten from `named`); m4 4 rounds of a 5-arm Williams square are not balanced; m5 labels.
Fixtures: one 4-core cloud container, headless Chromium, the userspace relay at 20 Mbit/s, dbts_b1, r40/r150, 4 visits a cell; the rig was not rerun; no time is a phone's.
Actions: LIST-GESTURES-TRIAL-FIX (correct from the rows; a pre-registered TURN-CLOCK cell where every arm turns at the same moment) and its review appended. LIST-PROPOSAL now waits on that review. The line doc lives on the trial's branch and is left to the fix row.
For the owner: the run's one bad result for the list, the image you turn back to arriving late, comes from how the test was built, not from the list. The test made each method wait for its image before turning back, and today's method waits longer, so it had more time to fetch the images behind. Measured from when you start moving, the list still gets you to the image you turn back to sooner. A fair test where everyone turns at the same moment is queued before the proposal is written.
