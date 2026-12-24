state: done
started: 2026-12-24 03:01 UTC
heartbeat: 2026-12-24 03:15 UTC
by: pet4hxFu
outputs: claude/work-ledger c4558ae04 findings; PR 799 reviewed at dad9fa091, not merged

## Resume

2026-12-24 03:06 UTC: 03:15 reviewing PR 799 at dad9fa091: tests rerun green; release fails new test as stated; F1 found (promise relaxed for g8 down after the fix: 1153 split places against 30a0ae86c's promise). Next: mutants, simpler form, scope, findings.md in docs/queue/NEARBY-STRIP-AGAINST-DESIGN-REVIEW/.
2026-12-24 03:01 UTC: claimed. Next: the brief.

## Result

Done 2026-12-24: PR 799 (`claude/nearby-strip-design` `dad9fa091`) not ready to merge; findings `docs/queue/NEARBY-STRIP-AGAINST-DESIGN-REVIEW/findings.md`.
Rerun (derived, node 22 stand-in, no cache/link/paint): the four test files pass; the new window test fails on the release `8d8f81d40` with the page's counts; `window-in-frames.jsonl` reproduced byte for byte; five mutants redone, killed.
B1: the promise was relaxed after the fix (`30a0ae86c` asked 3:1 at every group length; the fix's commit made g > 1 reading down promise one frame ahead). Against the promise written first the fix leaves g 8 split at 1 153 places; the page says "written first" and "every place matches".
M1: `controller.test.mjs`'s g 4 scripted session re-recorded from the fix's own output, so its "unchanged against 55da266aa" claim checks nothing at g 4.
Minors: m1 `windowOf`'s `toward <= 0` clause changes none of 9 588 places (mutant survives); m2 design.md's Decided line still says 3:1 and held groups, its G 8 measurement on the old window; m3 the pass test weakened to fewer than g re-sent (disclosed).
The fix for (a), the over-window floor and (c) reading up stands. Appended NEARBY-STRIP-AGAINST-DESIGN-FIX and its review (work-ledger `c4558ae04`). No line doc changed: the output branch is not this row's.
Owner: whether reading down in groups may hold 7 to 14 ahead of 15 rather than 3:1, stated as design.
