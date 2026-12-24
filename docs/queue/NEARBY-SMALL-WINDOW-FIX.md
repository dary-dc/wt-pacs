state: started
started: 2026-12-24 04:02 UTC
heartbeat: 2026-12-24 04:17 UTC
by: hZN6kYp8
outputs: (none yet)

## Resume

2026-12-24 04:17 UTC: (1)+(2) done a3d2fcd91: fix (want set at once, serveWant after live) + two re-dial tests (fail on 2ef69c294 / kill M1 no-serve-after-dial), burst test removed. Next: page Read-in-the-code corrected; then (3) pre-register exact series over serve.sh 4 Mbit/s windows 4,16 ts x2, push, run.
2026-12-24 04:07 UTC: B1 reproduced: new test 'a want held by a re-dial asks no acknowledged frame again' (window.test.mjs, drop() lever) fails on 2ef69c294 (frame 16 twice). Trying fix: want set at once, serving after live(). Next: commit test+fix on claude/nearby-small-window, mutants, page, then (2) burst test, (3) rerun.
2026-12-24 04:02 UTC: claimed. Next: the brief.

## Result
