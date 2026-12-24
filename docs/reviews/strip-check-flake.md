# The viewer check's on-demand strip claim failed once in CI: a stale title, not a miscount

2026-12-23, on `claude/release-gather-2` `9b067f95b`; fix on `claude/strip-on-demand-counts`.

**The failure.** CI's gate (run 51365013808, job *gate (product)*, on a merge that changes no viewer or downloader code)
failed `client/viewer/check.mjs --strip --preset on-demand`, client ts: 3 of 3 frames received and exact, readbacks
`0:0 1:0 2:0 2:0`, and the strip read, verbatim:

> `the strip: {"text":"1 ready to show · 0 on this device · 0 on the way · 2 not asked for · of 3","counts":"1 memory 0 cache 0 coming 2 not asked",...}`

The check wants `3 ready to show · … · 0 not asked for · of 3`: frame 0 and the two frames the on-demand steps ask.

**Cause (derived from the log and the code, then reproduced by a stand-in).** The text is the strip as it stands once
frame 0 is shown and before the steps ask frames 1 and 2. The controller held all three frames when the strip was read:
the readbacks, run just before, read frames 0, 1 and 2 back, and nothing evicts on a 3-frame series. So the controller's
`strip()` was right and the page's line had not caught up. The line polls the view worker once an animation frame
(`client/viewer/strip.js`, `runStrip`); `lab/viewer/check-page.js`'s `stripShown` waited only until the title read
`· 0 on the way`, which the title from before the steps already reads, so it returned at once with it.

**Fix.** `stripShown` waits, up to its 3 s as before, until the title shows every frame the check wants ready (the asked
frames on demand, the series otherwise). The judge in `check.mjs` is unchanged: a strip that never catches up, or counts
wrong, still fails it. No skip and no retry.

**Fixtures and limits.** The gate's own fixture: one 3-frame HTJ2K series of `client/contract/frames/grey-16.j2c`,
packed as `client/viewer/run_check.sh` packs it; one 4-core cloud container, no GPU; headless Chromium 159.0.8154.112
(Playwright 1.63.0) on SwiftShader; loopback. "Load" is six busy shell loops on the 4 cores. The lag stand-in delays the
strip's poll by 400 ms (`lab/strip-check-flake/strip-lag.diff`): it isolates the cause and lacks the real line's pace;
it says nothing about how often CI's runner lags. CI's runner was not rerun here. Arms interleaved in a seeded order
(`lab/strip-check-flake/interleave.py`). Raw rows: `lab/strip-check-flake/rows.tsv`, one a run.

| set | arm (check, strip) | runs | failed | measured |
|---|---|---|---|---|
| repeat under load, `9b067f95b` | before, real | 120 | 0 | the brief's stop rule: not reproduced on the real line |
| stand-in, seed 20261223 | before, lagged | 10 | 3 | each the CI string, verbatim |
| | after, lagged | 10 | 0 | |
| | after waiting for one frame more, lagged | 10 | 0 | the wait times out at 3 s; the judge then sees the caught-up strip and passes: the wait decides nothing |
| stand-in, seed 1223 | before, lagged | 20 | 7 | each the CI string |
| | after, lagged | 20 | 0 | |
| | no wait at all, lagged | 20 | 20 | the mutant: the claim fails without the fix's wait |
| real line under load, seed 2312 | before, real | 60 | 0 | |
| | after, real | 60 | 0 | the fix costs nothing where the line is not late |

**Verdict, scope as above.** The CI failure was the check reading the strip before its counts caught up; the strip's
counts are right. The fixed check passed every run, lagged or not (0 of 30 lagged, 0 of 60 real); the old one failed
10 of 30 lagged with CI's exact text. The real line's lag was not reproduced in this container (0 of 180 before), so
how often CI met it is not measured.

**For the owner, in plain words.** One automatic check of the viewer's frame strip failed once in CI although the viewer
was right. The check looked at the strip's text a moment too early, saw an older version of it, and mistook that for the
final count. It now waits until the strip shows every frame it expects, and still fails if the strip never gets there.
Nothing in the viewer changed.
