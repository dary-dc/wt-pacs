state: done
started: 2026-12-24 16:15 UTC
heartbeat: 2026-12-24 16:46 UTC
by: fzf5vso5
outputs: reviewed claude/redial-fill-once 108296801 (PR 822); merged tree claude/release-redial-fill-once-review 06c42fd83, CI 51623536206 green; findings docs/queue/REDIAL-FILL-ONCE-REVIEW/findings.md

## Plan

Decides: whether claude/redial-fill-once (PR 822, 108296801) is ready to merge into claude/release-v0, or which fix rows it needs.
Code: rerun the new test on the branch and on c5089e005 (fails there); redo both mutants (no fill issued; the release's hunk) and one of my own;
read the 6-line hunk against the dial's other callers for a lost fill or a simpler form; check nothing outside the brief changed (diff stat).
Measurement: protocol commit 462e0f0d6 precedes the rows (932aaa36a) and the summary commit; rows match the page's schema; recompute
medians and intervals from rows-1224.jsonl and diagnostic-99.jsonl; claims inside the fixtures (20 Mbit/s, 60 ms, 100 000 B frames, Chromium);
is either arm below its best. Rerun a short interleaved pass if the harness builds here. Gate on the merged tree (scratch merge onto release-v0),
naming any step this container cannot run. Ends "ready to merge: branch, commit" or blocker fix rows; minors in findings.

## Resume

2026-12-24 16:31 UTC: 16:31 (the two lines above carry wrong times: 16:47 and 16:52 were about 16:24 and 16:27.) CI run 51623536206 on 06c42fd83: deploy, parts, lab, native green; product running. Next: its end, then ledger.py done.
2026-12-24 16:21 UTC: 16:52 findings.md pushed (no blocker; m1-m3). Waiting on CI gate run 51623536206 on 06c42fd83; then ledger.py done with ready to merge: claude/redial-fill-once, 108296801.
2026-12-24 16:20 UTC: 16:47 Merged tree 06c42fd83 (release-v0 c5089e005 + 108296801) pushed to claude/release-redial-fill-once-review for CI's gate; local gate stops at WASM prereq; by hand on it: comment budget, line-doc sizes, downloader test x3, consumer, cache, controller green; links 3 unresolved, same 3 on release-v0. Next: wait CI gate run on 06c42fd83 (gh api repos/dary-dc/wt-pacs/actions/runs?head_sha=06c42fd83825c7c02bda95263427fe48c47bc839), write findings, ledger.py done.
2026-12-24 16:18 UTC: 16:31 Numbers recomputed from rows-1224 and diagnostic-99 (REL 1.292 [1.125,1.750], FIX 1.062 [1.000,1.292]; extras 7 [3,18] vs 1.5 [0,7]); protocol 462e0f0d6 before rows 932aaa36a; dfabd2a27 adds only a field. Next: gate on scratch merge /tmp/wt-merge (release-v0 c5089e005 + 108296801, merge 276fe9778): scripts/gate.sh --brief --log /tmp/wt-ledger/docs/queue/REDIAL-FILL-ONCE-REVIEW/gate.log
2026-12-24 16:17 UTC: 16:24 Test reruns: passes on 108296801, fails on release downloader (13x 48-63, groups of 8, both dials); mutant no-issueFill fails; mutant unconditional issueFill survives the suite (pre-existing condition, minor). Next: measurement recompute, gate on merged tree in scratch worktree /tmp/wt-merge.
2026-12-24 16:15 UTC: claimed. Next: the brief.

## Result

No blocker. ready to merge: claude/redial-fill-once, 108296801 (draft PR 822 into claude/release-v0).
Code (measured, this container): the new test passes on the branch and fails 4 checks on the release's downloader (run 48-63 issued 13 times, groups of 8, behind the first dial and behind a re-dial); the no-fill mutant fails. The hunk reviewed: the fill is issued once inside the shared dial, nothing else changes order, no simpler form found. Nothing outside the brief changed.
Measurement: the protocol 462e0f0d6 was pushed before the rows 932aaa36a; dfabd2a27 only adds a row field. REL 1.292x [1.125, 1.750] and FIX 1.062x [1.000, 1.292] recomputed from rows-1224 (20 of 20 kept, interleaved by seed); the diagnostic rows show REL repeating frames in 4 of 4 tries and FIX in 0 of 4. Fixture: one cell, 20 Mbit/s and 60 ms, 100 000 B frames, Chromium headless. Not rerun here.
Gate: the merged tree 06c42fd83 (pushed to claude/release-redial-fill-once-review) is green in CI run 51623536206, all five jobs. Locally the gate stops at the WASM prerequisite. By hand it was green, except for 3 unresolved links that the release has too.
Minors, none blocks (docs/queue/REDIAL-FILL-ONCE-REVIEW/findings.md): m1, no test holds the `if (!opening)` guard (the unconditional mutant survives); m2, a stray blank line in the test; m3, design.md's "0 of 4 against 4 of 4" comes from the uncounted diagnostic run.
For the owner: the fix is small and correct. When the connection is reopening and the reader steps, the old code asked the server for the same frames once per step; the new code asks once. The test proves it, and CI's full gate passes on the release with the fix merged in. Today's viewer rarely takes this path, so the gain is mostly insurance. In the measured cell the extra data fell from about 29% to about 6%. That 6% is frames the reader had already scrolled past, a separate cost.
