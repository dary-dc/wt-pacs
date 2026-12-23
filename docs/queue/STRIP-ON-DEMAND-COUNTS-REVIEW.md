state: started
started: 2026-12-23 16:53 UTC
heartbeat: 2026-12-23 16:59 UTC
by: xzrbrD2r
outputs: (none yet)

## Plan

Blind review (writer ptA6yx1H; this session xzrbrD2r wrote none of it) of `claude/strip-on-demand-counts` aea4cd3fa (PR 760).
1. Read the fix (`lab/viewer/check-page.js`) against CI's failure text and the check's judge in `client/viewer/check.mjs`: does
   it wait on the strip's counts, is it no skip or retry, is a real miscount still failed, is there a simpler form.
2. Nothing outside the brief changed: the diff's 7 files.
3. Rerun: `client/viewer/run_check.sh` on the fix; the stand-in (`strip-lag.diff`) before/after and the no-wait mutant, interleaved.
4. Rows: recompute every count in `docs/reviews/strip-check-flake.md` from `rows.tsv`; fixtures and limits named.
5. CI: any run on the commit read. End "ready to merge: branch, commit" or fix rows.

## Resume

2026-12-23 16:59 UTC: findings + rows pushed (docs/queue/STRIP-ON-DEMAND-COUNTS-REVIEW/). No blocker. Next: ledger.py done.
2026-12-23 16:53 UTC: 16:58 UTC: diff read (7 files, fix in lab/viewer/check-page.js only), rows.tsv recomputed: every count in the page's table matches. Next: build, run_check.sh on aea4cd3fa, stand-in arms interleaved (lab/strip-check-flake/interleave.py).
2026-12-23 16:53 UTC: claimed. Next: the brief.

## Result
