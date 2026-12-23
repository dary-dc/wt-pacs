state: done
started: 2026-12-23 15:54 UTC
heartbeat: 2026-12-23 16:30 UTC
by: ptA6yx1H
outputs: claude/strip-on-demand-counts aea4cd3fa, PR 760 (draft into claude/release-gather-2)

## Resume

2026-12-23 16:19 UTC: Fix 133ada950 + evidence docs/reviews/strip-check-flake.md 5484c6063 pushed. Next: gate --quick, PR into claude/release-gather-2, release line doc row, done.
2026-12-23 16:09 UTC: Fix pushed (lab/viewer/check-page.js stripShown waits for asked frames ready). 0/120 under load on 9b067f95b; 400 ms strip-lag stand-in reproduces CI string 3/10 before, 0/10 after. Next: interleaved runs (scratch /tmp/claude-0/s/inter.py), evidence file, PR.
2026-12-23 15:55 UTC: Claimed; branch claude/strip-on-demand-counts at 9b067f95b (not pushed yet). Theory: lab/viewer/check-page.js stripShown waits for '· 0 on the way', which the stale post-frame-0 title already satisfies. Next: build, repeat the on-demand --strip arm under load until fail or 120.
2026-12-23 15:54 UTC: claimed. Next: the brief.

## Result

Cause: the check read the strip before its counts caught up; the strip's counts are right. CI's text is the strip before the on-demand steps; the readbacks just before had read all 3 frames back. `lab/viewer/check-page.js` `stripShown` waited only for "· 0 on the way", which that stale title already reads.
Fix (133ada950): `stripShown` waits, up to its 3 s as before, until the title shows every wanted frame ready; the judge in `check.mjs` is unchanged; no skip, no retry.
Measured (one 4-core container, headless Chromium 159 on SwiftShader, the gate's 3-frame HTJ2K fixture; interleaved, seeded):
* `9b067f95b` under load (6 busy loops): 0 of 120 failed, not reproduced on the real line.
* 400 ms strip-lag stand-in: before 10 of 30 failed with CI's exact text, after 0 of 30; mutant without the wait 20 of 20; mutant waiting for one frame more 0 of 10 (the wait times out and the judge decides).
* Real line under load: before 0 of 60, after 0 of 60.
How often CI's runner meets the lag is not measured (no CI run of this branch: its name matches no gate trigger).
Evidence `docs/reviews/strip-check-flake.md`, raw rows `lab/strip-check-flake/rows.tsv`; release line doc row added (12 282 bytes; merged onto the gather, every line doc within size).
Gate: `client/viewer/run_check.sh` green; `scripts/gate.sh --quick` stops at `check_links.py` on 3 missing pages that are equally missing on `9b067f95b`, so the gate's later steps did not run here.
For the owner: one viewer check failed once because it looked at the strip's text a moment too early; it now waits for the final count and still fails if that never comes. The viewer itself did not change.
