state: done
started: 2026-12-24 23:21 UTC
heartbeat: 2026-12-24 23:24 UTC
by: DJx6t3GU
outputs: docs/queue/APP-NETWORK-CALLBACK-TIMES-FIX-REVIEW/findings.md on claude/work-ledger; reviewed claude/app-network-callback-times-fix 2d71722db (PR 835), ready to merge, not merged

## Resume

2026-12-24 23:23 UTC: reviewing claude/app-network-callback-times-fix 2d71722db: tests rerun, 17 mutants redone (14 killed, 3 unclaimed survive), rows reread identical; next: gate --quick, merge-onto-release check, findings
2026-12-24 23:21 UTC: claimed. Next: the brief.

## Result

Done, no blocker: ready to merge: `claude/app-network-callback-times-fix`, `2d71722db` (PR 835, a fast-forward of `claude/app-network-callback-times` `33bb68470`).
B1 (a move to no network heard by an `onLost` up to 5 s before the line, kept out of `k`), M1 (the sitting voided when a `clock` row's logcat stamp is not 0 to 5 ms after its `wall_ms`; Android 11's clock source cited; the phone's SDK and logd properties recorded), m1, m2 (`second_line_s`, 0.012 to 0.285 s recomputed) and m3 closed as the findings ask.
Rerun (*measured*, this container): 37 tests ok; 6 of the new ones fail on `33bb68470`'s reader; the committed emulator rows read again give `switches.jsonl` byte-identical and `summary.json` equal (only `second_line_s` added since `33bb68470`). 17 mutants redone: 14 killed, 3 survive (n1).
The page's decision, prediction and table are untouched; five files, all in the brief.
Gate: `--quick` stops at the absent WASM package here (not built); the change's own steps (its test, `phone_net_test.py`, comment budget, line-doc size 11 790 bytes) green. No CI runs on this branch.
Minors n1 to n4 in `docs/queue/APP-NETWORK-CALLBACK-TIMES-FIX-REVIEW/findings.md`: an untested "every switch" in the join's void; a sitting with no `clock` row unchecked; the step check vacuous for a negative `D_os`; PR 830's line doc conflicts with `claude/release-v0` and would be 12 788 bytes, over 12 288, at its merge.
Fixtures: hand-made lines and one emulator run's rows; no phone, no time quoted.
For the owner: the fix does what the review asked. Turning Wi-Fi off with no other network is now counted as heard by the app, and the reader now checks, from the phone's own rows, that Android's log and the app tell time on the same clock. Nothing about the decision changed. Four small gaps remain, none of them affects a number. One is for whoever merges the earlier PR 830: its line doc will need trimming.
