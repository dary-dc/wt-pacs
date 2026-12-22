state: done
started: 2026-12-22 21:04 UTC
heartbeat: 2026-12-22 21:13 UTC
by: WLNkKUCr
outputs: docs/queue/STALL-FROM-OLDEST-ASK-REVIEW/findings.md on claude/work-ledger; PR #668 not merged

## Plan
Blind review (§Reviews) of PR #668, `claude/stall-from-oldest-ask` 5992f7db2 against the brief of STALL-FROM-OLDEST-ASK (incl. M1 and WASTE-CLIENT-REVIEW M2).
1. Code: read the downloader diff for (a), (b), M2; look for the simpler form; nothing outside the brief changed.
2. Tests: rerun the two rig clauses on the fix and on release 524e57ed0; redo the mutants of (a) and (b) and one of M2's.
3. Measurement: protocol commit 42725e747 precedes every rows commit; rows match the page; recompute dry, radio, slow, dark from the jsonl; claims inside fixtures; the release arm's 3 dark start failures (arm below its best?).
4. Lab changes (page.js client= fix, run.mjs) read for effect on earlier rows.
5. Gate --quick on the branch. Verdict: "ready to merge: branch, commit" or fix rows appended with their reviews.
Findings to docs/queue/STALL-FROM-OLDEST-ASK-REVIEW/findings.md.

## Resume

2026-12-22 21:09 UTC: 2026-12-22 21:09 UTC: both clauses fail on release 524e57ed0, pass on 5992f7db2 (dispatch 757/757); mutants A1 (owedSince per ask) and B1 (no give-back) each killed; A2 (owedSince never cleared) running; next: rows recomputed, then findings.md
2026-12-22 21:04 UTC: claimed. Next: the brief.

## Result

Done: not ready to merge, one docs blocker. Findings: docs/queue/STALL-FROM-OLDEST-ASK-REVIEW/findings.md. Reviewed `claude/stall-from-oldest-ask` 5992f7db2 (PR #668), blind.
Code right, smallest form found: both new rig clauses fail on release 524e57ed0 and pass here (dispatch 757/757, TS client, headless Chromium); mutants undoing (a) and (b) each killed.
Rows recomputed from the jsonl: every number in the page's table matches; protocol 42725e747 pushed before the first counted row; arms interleaved by round.
B1 (blocks): the owner paragraph gives "the old one failed to start in 3 of 7" as the release's behaviour; its own Misses say the cause was not investigated. Both runs: release hung silently at the start in 5 of 11, built 0 of 11 but 1 of 11 failed outright; the release arm's worker.js is hand-made and uncommitted.
m1: mutant "owedSince never cleared" survives (a reader pausing > stallMs is re-dialled at once on the next ask); a probe clause that kills it is in the findings.
m2 (theory), m3 (the rule's cells never provoked (b)'s risk) noted, nothing to fix.
Appended: STALL-FROM-OLDEST-ASK-FIX (B1, m1) and its review; START-UNDER-BLACKOUT (a viewer opened on a dark path hangs or fails without retry) and its review.
Gate not run: its prerequisites stop on the missing WASM client build (no wasm-pack here); no CI run on 5992f7db2. Line doc not touched (the PR branch is not this row's).
In plain words for the owner: the fix does what it says, finding a dead network in 3 s instead of 6.4 s while someone is reading, and its tests prove it. The one write-up sentence blaming the old version for failing to start is not proven: the cause is unknown, and it may be the test rig. That wording gets corrected before merging, and the start hang gets a row of its own.
