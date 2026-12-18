state: done
started: 2026-12-18 18:00 UTC
heartbeat: 2026-12-18 18:06 UTC
by: UmfBux3a
outputs: not merged; findings docs/queue/WINDOW-SHARE-REVIEW/ (ledger 6207044b6); WINDOW-SHARE-FIX rows appended

## Plan
Decided: a blind merging review of PR 573 (`claude/window-share` 1f31db5b9) into `claude/release-v0` (ff3cecef8); the G 8 STOP leg is decided a tie (WINDOW-SHARE.md §Decision).
1. Read the diff against the brief: `wantOrder` share 3:1 in whole groups, direction kept through a stop and a one-step rock, a side that ends gives its share, held groups first after a turn (beyond the brief), one named constant.
2. Re-read the timed rows from `lab/window-share/rows/share.jsonl` with my own script (not summary.mjs): medians per arm, cell, leg; the rule; compare with summary.txt and §15.
3. Check the tests: run them, mutate the share and the direction rule once each myself.
4. Merge `--no-ff` into a local `claude/release-v0`, resolving `docs/lines/release.md` (both sides, <= 12 288 bytes), add the decision to ask-model.md §15; gate --brief on the merged tree.
5. No blocker: push, read CI green, done. A blocker: no merge, append -FIX rows, done blocked-free with findings.

## Resume

2026-12-18 18:02 UTC: 18:20 reading the diff: a backward jump (slider, Home, cine wrap) is taken as a one-step turn, held groups first keep the old window two steps (sim in session). Next: raw rows re-read, tests, mutants, then blocker decision.
2026-12-18 18:00 UTC: claimed. Next: the brief.

## Result

Not merged: one blocker (B1), findings in docs/queue/WINDOW-SHARE-REVIEW/findings.md; WINDOW-SHARE-FIX and WINDOW-SHARE-FIX-REVIEW appended to docs/queue-release-fixes-2026-12-18.md.
B1: show() takes any step against the direction as a one-step turn, so after a jump back (the slider, Home, the cine loop's wrap) the next two wants keep the old place's window first. Derived by replaying show()/want() over the branch's own wantOrder (sim.mjs, jump.txt): g 1, window 15, a jump from 26 to 5 decodes 5 plus the old 22..35, and only moves at 7; the release asks 0..14 at the jump. Not in any timed cell, so not measured. Fix: a turn is a step of one frame.
Timed rows re-read apart from summary.mjs (legs.py, legs.txt): 300 visits, none void, medians match summary.txt within 1 ms. The one leg past the rule is the same (g 8 STOP forward, P 1812, A/A 1894, B 1998 ms, x1.103); I agree with the Decision: a tie, no blocker by itself.
Checked, no finding: the 3:1 share in whole groups, one behind from three groups, a side that ends giving its share; tests pass; my three mutants (share, direction rule, held groups) each caught.
m1: the Decision is not yet in ask-model.md §15 (the fix adds it). The line doc was not touched: nothing merged.
Fixtures and limits: one DBT volume, the LTE relay, W 15, software decode, ten visits an arm; B1's numbers are derived on a 60-frame series, not timed.
In plain words: the new window rule is right for reading, and its one slow number is noise, as decided. But it treats a jump backwards like a one-frame wobble, so after dragging the slider back or pressing Home it holds on to the old place for two steps and the next frames have to be fetched while you wait. A small fix in one line of the controller, then a second review merges it.
