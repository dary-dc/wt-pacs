state: done
started: 2026-12-23 16:53 UTC
heartbeat: 2026-12-23 16:59 UTC
by: xzrbrD2r
outputs: findings docs/queue/STRIP-ON-DEMAND-COUNTS-REVIEW/; ready to merge claude/strip-on-demand-counts aea4cd3fa (PR 760)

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

No blocker. Ready to merge: `claude/strip-on-demand-counts`, `aea4cd3fa` (PR 760, draft into `claude/release-gather-2`).
Read: 7 files, fix only in `lab/viewer/check-page.js` (waits until the strip shows the judge's own `want` frames ready, 3 s cap as before); judge, client and server unchanged; no skip or retry; nothing simpler found; merges cleanly onto the gather, line doc 12 282 bytes.
Recomputed: every count in `docs/reviews/strip-check-flake.md` matches its `rows.tsv`.
Rerun (measured; one 4-core container, headless Chromium on SwiftShader, the gate's 3-frame HTJ2K series, no load; 400 ms lag stand-in; interleaved, seed 4242, 15 each): before lagged 4 failed (each CI's exact text), after lagged 0, no-wait mutant 15, after real 0. The three `--strip` arms pass on the fix; comment budget ok.
Not run: `run_check.sh` whole (`wasm-pack` absent, not installed); no CI run on the commit (its name matches no trigger).
Minors m1-m4 (page outside a subject's `evidence/`; `asked` = `n` on the 3-frame fixture; comment wording; the one-more mutant survives by design): `docs/queue/STRIP-ON-DEMAND-COUNTS-REVIEW/findings.md`.
For the owner: the fix to the viewer check is right and small: the check now waits for the strip's final count instead of reading an older one, and I made the old failure happen again on purpose and saw the fix stop it. Nothing in the viewer itself changed.
