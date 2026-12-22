state: started
started: 2026-12-22 21:04 UTC
heartbeat: 2026-12-22 21:09 UTC
by: WLNkKUCr
outputs: (none yet)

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
