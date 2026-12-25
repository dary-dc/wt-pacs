state: done
started: 2026-12-25 15:40 UTC
heartbeat: 2026-12-25 15:43 UTC
by: tfMaK7hR
outputs: review of claude/browser-notice 334b563c9, PR 887; findings docs/queue/BROWSER-NOTICE-REVIEW/findings.md

## Plan

Blind review of PR 887 (`claude/browser-notice` 334b563c9 into `claude/release-v0`) against the BROWSER-NOTICE brief.
1. Diff read: only the notice, one engine definition shared with `client/viewer/telemetry.js`, both pages, tests, line doc.
2. Claims rerun: the six user-agent tests (Chrome, Edge, Samsung Internet, Firefox, Safari, Chrome on iOS); iOS text says no Chrome.
3. Mutants redone: break detection, the iOS branch, the dismissal memory; each test must fail.
4. Screenshots read: no control or picture part covered at phone width; nothing delays the first picture.
5. Simpler form looked for. Gate on the branch; CI on PR 887 read.
Ends "ready to merge: branch, commit" or fix rows appended.

## Resume

2026-12-25 15:41 UTC: diff read; screen and telemetry tests pass on 334b563c9; 12 mutants redone, all killed (/tmp script, to be saved). Next: screenshots, gate, CI on PR 887, findings.
2026-12-25 15:40 UTC: claimed. Next: the brief.

## Result

Done, blind review of draft PR 887 (`claude/browser-notice` 334b563c9 into `claude/release-v0`): no blocker.
Claims rerun: the six user agents the brief names give the right words or none; screen and telemetry tests pass.
12 mutants written by this review, all killed; screenshots read: nothing covered, the picture starts below the notice.
Gate: stops at prerequisites here (WASM client not built; not installed by a worker); by hand on 334b563c9 the comment
budget, line-doc size, 12 viewer unit tests and type-check pass; links: the same 3 unresolved as on release-v0 851d5130c.
CI did not run on 334b563c9.
Minors: m1 the notice would show inside an iOS app's web view; m2 iPads in desktop mode now reported as ios in visit
reports; m3 lab runs in Playwright's Firefox/WebKit get the notice (theory); m4 the viewer's room for it has no test.
Findings: `docs/queue/BROWSER-NOTICE-REVIEW/findings.md`.
ready to merge: claude/browser-notice, 334b563c9
