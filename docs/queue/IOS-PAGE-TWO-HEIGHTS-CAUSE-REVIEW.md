state: done
started: 2026-12-27 05:59 UTC
heartbeat: 2026-12-27 06:10 UTC
by: JTQxX6tP
outputs: claude/work-ledger 635de3342 (findings); reviewed claude/ios-page-heights 520e2c68f, PR 1056, not merged

## Plan
Decided: whether PR 1056 (claude/ios-page-heights 520e2c68f) is ready to merge into claude/page-whole-iphone, or which fix rows it needs.
Checks, each ruling a blocker in or out: (1) both protocols (fe9b87de3, bca89c382) pushed before their counted runs' start (commit times vs the runs' created_at);
(2) the rows in lab/page-whole/rows/ match the runs' workflow artifacts byte for byte (re-downloaded); (3) every number in §Two heights recomputed from the rows;
(4) the cause's notes (resize before the listener, after await connectView(); double safe area) read against the code at f00b4c807 / the parent;
(5) the fix's diff: only what the brief names, the simplest form (what it removes), the mutants are the parents and each fails its prediction (redone from the rows; a local mutant of the viewer's ResizeObserver against the viewer's tests);
(6) the claim inside its fixtures (simulator, behaviour only); (7) gate parts this container can run; line-doc size on the merged tree.

## Resume

2026-12-27 06:06 UTC: 06:35 UTC: likely blocker: in headless Chromium at 390x760 the fixed viewer.js (83f93b4a3) ends its check with 'uncaught: ResizeObserver loop completed with undelivered notifications', 3 of 3; parent 3 of 3 exact. Next: confirm with client/viewer/check.mjs (default and --phones), fix vs parent interleaved, then findings + fix rows
2026-12-27 06:02 UTC: 06:20 UTC: protocols pushed before both runs (ancestors of the runs' heads); both artifacts re-downloaded, identical to the committed rows; every table number recomputed but one ('100 to 400 ms after load' does not recompute: 63-702 ms after DOMContentLoaded); viewer.js at 956fa267d: listener after await connectView() confirmed. Next: gate on the branch, a local mutant of the ResizeObserver line, findings
2026-12-27 05:59 UTC: claimed. Next: the brief.

## Result

Done, not ready to merge: one blocker, B1. Findings are in docs/queue/IOS-PAGE-TWO-HEIGHTS-CAUSE-REVIEW/findings.md, with the rows and the script beside them.
What holds. Both protocols were pushed before their counted runs (ancestors of the runs' heads 52038135017 and 52040445224). Both artifacts were downloaded again and are byte-identical to the committed rows. Every number in the table recomputes except m1 and m2. The code read at 956fa267d is right: the resize listener comes after `await connectView()`. The page's mechanism was redone in headless Chromium: with a late CSS-only change, the parent keeps the stale size 3 of 3 and the fix follows it 3 of 3.
B1 (measured). The canvas's ResizeObserver breaks the viewer's own page check in Chromium. client/viewer/check.mjs, --cine and --phones, ts client, the gate's grey-16 series: the fix fails 4 of 4 with "uncaught: ResizeObserver loop completed with undelivered notifications", and the parent passes 4 of 4. Nothing ran this check, because the row's gate ran only lab and native and CI runs no gate on this PR.
Minors: m1, "100 to 400 ms after load" does not recompute (it is 63 to 702 ms); m2, a count wording; m3, a derived claim left unlabelled; m4, one redundant resize at start; m5, a DPR-only change (theory).
Fix rows appended: IOS-PAGE-TWO-HEIGHTS-FIX and IOS-PAGE-TWO-HEIGHTS-FIX-REVIEW.
Not run here: the gate's product part (the WASM transport needs wasm-pack, absent), and nothing on iOS.
In plain words: the cause is right, and both fixes do what they say on the iPhone simulator. But the page's fix makes the browser report a harmless-looking layout warning. The viewer's own test treats it as a failure, so the test now fails on a computer's Chrome. The fix needs another form before it can merge.
Owner: none.
