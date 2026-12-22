state: done
started: 2026-12-22 14:51 UTC
heartbeat: 2026-12-22 14:55 UTC
by: noeaapxf
outputs: docs/queue/EMULATOR-DATA-OFF-REVIEW/findings.md, 487964b66; fix rows appended; PR 626 not merged

## Plan

Decides: whether PR 626 (`claude/emulator-data-off` at 5630adad8) is ready to merge into `claude/emulator-pilot`, or which fix rows it needs.
Checks, by §Reviews, for each of its two pages (data-off; switch order):
1. Pre-registration: the page's commit is an ancestor of the run's commit, and the run started after the page was pushed (commit times vs run created_at by `gh api`).
2. Rows are what the page says: count, arms, seed order, fields; the workflow and harness code match the page's protocol.
3. Recompute every number in the results from the raw rows with a short script.
4. Claims stay inside the fixtures (one runner, emulator, behaviour only, no times as a phone's); derived vs measured labels.
5. Any arm below its best (the harness built to favour one arm, a missed setting).
6. Code: nothing outside the brief changed (diff against claude/emulator-pilot), the simpler form, comment budget.
Output: findings in `docs/queue/EMULATOR-DATA-OFF-REVIEW/findings.md`; ends "ready to merge: branch, commit" or fix rows appended. Not merged.

## Resume

2026-12-22 14:53 UTC: 2026-12-22 14:53 UTC: order.jsonl and the seed order reproduce; B1 found: every recycle dial at the return (24) followed a change naming cellular, so the page's (2) 'names wifi' reading and the owner line are unsupported. Next: (1) Wi-Fi lost by named type, data-off numbers, tests+mutants, comment budget; findings.md.
2026-12-22 14:51 UTC: 2026-12-22 14:51 UTC: pre-registration checked (both pages pushed before their runs, by the activity API). Next: recompute both results from rows on origin/claude/emulator-data-off 5630adad8; review the code diff vs claude/emulator-pilot; findings in docs/queue/EMULATOR-DATA-OFF-REVIEW/findings.md.
2026-12-22 14:51 UTC: claimed. Next: the brief.

## Result

Done: not ready to merge; one blocker. Reviewed claude/emulator-data-off at 5630adad8 (PR 626), blind; every count recomputed from the committed rows.
Holds: both pages pushed before their runs (activity API: data-off page 13:15:31, its run 13:15:45; switch-order page 13:46:26, its run 13:46:36); the seed's arm order and order.jsonl reproduce from the rows; data-off 10 of 10 died each way, setting 0 in all 399 readings; (1) change before closed 20 of 20 each way; (2) as pre-registered 17 of 20; 32 lab tests and the comment budget pass; the workflow keeps the file's CI rules.
B1: question (2)'s reading is not in the rows. All 24 recycle dials after Wi-Fi's return came on a change naming cellular, none on one naming wifi. The 3 misses were among the 4 earliest dials. So the derived "20 of 20 on the change naming wifi" and "wait for the notice that names Wi-Fi" are withdrawn: (2) stays not shown, 17 of 20.
Minors m1 to m4: the clock pairing behind "re-dial between the readings" (2 of 10 inside its error); three failed first re-dials at Wi-Fi lost behind "one re-dial each"; two test gaps found by mutants; the data-off page silent on the later run's one kept return.
Fix rows appended: EMULATOR-DATA-OFF-FIX (pages corrected in place, no run) and its review. Findings: docs/queue/EMULATOR-DATA-OFF-REVIEW/findings.md.
No line doc changed: a blind review pushes nothing to the reviewed branch.
For the owner: the emulator re-check is sound. It drops the connection at each switch like your phone, and the page hears "network changed" first. The claim that reconnecting early works if the page waits for the notice naming Wi-Fi is not supported. Every reconnect started on a notice saying "cellular", and the three that went over mobile data were just the earliest. A doc correction fixes it, with no rerun.
