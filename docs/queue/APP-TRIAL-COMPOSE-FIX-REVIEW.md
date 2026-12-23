state: done
started: 2026-12-23 11:23 UTC
heartbeat: 2026-12-23 11:29 UTC
by: W6tscQgy
outputs: claude/work-ledger 89e438f9f findings; reviewed claude/app-trial-compose 91cd4ac4e, PR 734

## Resume

2026-12-23 11:26 UTC: 11:45: rows = artifacts (12/12 sums both runs, variants.txt differs only by /tmp/ stripped), verdict reproduced 4/4 pass, m1 mutant killed (survives with the check removed), fit.py 0.000/3.754/3.923 reproduced, protocol text unchanged since 2c5b4acd0. Lead: build.log has 'clang: warning: using sysroot for MacOSX but targeting iPhone'. Next: scratch merge onto release-v0 checks, findings.
2026-12-23 11:24 UTC: Claimed 11:25. Reviewing PR 734 at 91cd4ac4e against 3d25f708c (findings B1, m1-m3, n1). Next: runs 51306140395 and 51312043180 read, artifacts against committed rows, verdict mutants, fit.py, scratch merge; findings to docs/queue/APP-TRIAL-COMPOSE-FIX-REVIEW/findings.md in the ledger.
2026-12-23 11:23 UTC: claimed. Next: the brief.

## Result

Blind review of PR 734 (`claude/app-trial-compose` at `91cd4ac4e`), the fix of B1, m1–m3, n1: no blocker. Ready to merge:
`claude/app-trial-compose`, `91cd4ac4e` (not merged; §Merges). Findings: `docs/queue/APP-TRIAL-COMPOSE-FIX-REVIEW/findings.md`.
Held (*measured* here on the CI artifacts of runs 51306140395 and 51312043180): protocol pushed before each run and unchanged;
committed rows equal the artifacts (sums 12/12 each); the screen table (390 × 844 for base, plist, minos; 393 × 852 for the
recorded SDK 18.5) and the verdict (4 of 4 visits pass, C6 0 bytes differ) recompute; `fit.py` 0.000 / 3.754 / 3.923 as the
page says; m1's sample-digest check kills a one-bit mutant that survives without it. Nothing outside the brief changed.
Minors, gathered (no fix row): m1 a new unresolved path in `docs/lines/native.md` (`lab/rn-app/core/`, PR 720's); m2 the
build log's own `clang: warning: using sysroot for 'MacOSX' but targeting 'iPhone'` is a lead (*theory*) on why the link
recorded 15.5, and a sysroot fix may be simpler than the `vtool` rewrite; n1 the lines-written count predates the fix.
Fixtures: one demo series (`dbts_a1`, 56 HTJ2K frames), one iPhone 16 simulator on iOS 18.6, Xcode 16.4, macos-15 runner,
behaviour only. Gate whole not run here (prerequisites absent); its steps by hand on a scratch merge onto release-v0.
In plain words: the fix is right. The iPhone picture was stretched because our build labelled the app as made with an older
toolkit; relabelled, the screenshot equals our drawing exactly, and I checked that from the runs' own files. Small notes only.
Nothing is asked of the owner.
