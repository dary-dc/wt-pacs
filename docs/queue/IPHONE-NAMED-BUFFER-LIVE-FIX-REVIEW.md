state: done
started: 2026-12-27 20:16 UTC
heartbeat: 2026-12-27 20:19 UTC
by: DusdGV95
outputs: claude/work-ledger a2c8c324b (findings); reviewed claude/iphone-named-buffer-live 160eeb6ed, PR 1074

## Plan

Decided: a blind review of `claude/iphone-named-buffer-live` at `160eeb6ed` (PR 1074) against the fix's brief and the review's findings; nothing merged.
Checks, each from the source, not the fix's Result: (1) `git diff 0b08523fe..160eeb6ed -- lab/` shows the frame built once and no other change in the scheme arm (bar the stale mutant); (2) the amendment's commit time before run 52163219143's creation (gh api), the run's head the rows name; (3) the table, P7, P8 recomputed from the committed `rows.jsonl`; (4) the `stale` rows read A/A/A where predicted, and the mutant is the one m2 asked; (5) B1's words against `WKUserContentController.mm` and `SharedMemoryCocoa.mm` at both tags, raw from WebKit's public repository; m1's `Version.xcconfig` quote; (6) `git grep` for `3.00` and `0.4` across `docs/app`, `docs/native`, `docs/client` on the branch.
Outcome: "ready to merge: branch, commit", or a blocker's fix row and its review appended to the queue file.

## Resume

2026-12-27 20:17 UTC: checks 1-4 hold (frame once, no other scheme change; amendment 41f25f202 ancestor of run 52163219143 head 79a59ef93, created 19:57:22; table recomputed from rows, ratios from rounded figures off by <=0.2 (minor); stale A/A/A); next: B1 against WebKit tags, m1 xcconfig, grep 3.00 copies
2026-12-27 20:16 UTC: claimed. Next: the brief.

## Result

No blocker: ready to merge: claude/iphone-named-buffer-live, 160eeb6ed (PR 1074, draft into `claude/app-docs-gather`; not merged).
Checked from the sources, not the fix's Result: in `lab/` only the frame moved to one value built at start and the `stale` mutant added (`Doors.swift:35,133,170,202`, `run.sh`); the page and the workflow did not change.
Amendment `41f25f202` is the parent of run 52163219143's head `79a59ef93` (run created 19:57:22 UTC), the only run after it; the committed rows are byte for byte the run's artifact.
Table, P7 and P8 recomputed from `rows.jsonl` (*measured*, iOS 27.2 simulator, one `xcode-27` runner, five rounds, 16 MiB an arm, 1 ms clock): scheme 1.12, `live` `loop16` 1.19 ms a MiB, rounds overlapping; P7 holds by one clock step, P8 refuted. `stale` reads A, A, A as predicted.
B1's words checked against `WKUserContentController.mm` and `SharedMemoryCocoa.mm` at `WebKit-7625.2.8.10.7` and `WebKit-7626.1.17.10.8`; m1's `Version.xcconfig` lines found. Every 3.00 and 0.4× left in `docs/app`, `docs/native`, `docs/client` and `docs/lines` is a quote of the old words.
Minors, wording only, for the gathering row: m1, the × copy column divides rounded figures (5.9 where the rows give 6.0); m2, `ways-into-an-app.md:924` gives no alignment rule. Both in `docs/queue/IPHONE-NAMED-BUFFER-LIVE-FIX-REVIEW/findings.md`.
Gate not run here (a review; nothing changed on the branch); CI ran no check on `160eeb6ed`. Line doc not touched: the branch is not this row's.
For the owner: the fix holds. Once the test app stops rebuilding each picture, the shared memory and the app's present way take the same time on the simulator, and the new pages say so everywhere. A shared region has to start and end on page boundaries. You can merge it whenever you like; nothing else needs a decision.
