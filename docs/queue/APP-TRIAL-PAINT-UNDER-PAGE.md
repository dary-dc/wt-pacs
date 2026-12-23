state: done
started: 2026-12-23 17:04 UTC
heartbeat: 2026-12-23 20:10 UTC
by: 7toCYGo2
outputs: claude/app-trial-paint-under-page, b4c042aba, PR 776

## Resume

2026-12-23 19:49 UTC: Setup run 51414067545 (68bdff05b) passed on iOS 18.6 and 26.2, both mutants killed. Counted run 51423143493 at 5faa88027 (3 rounds), protocol at 9f3996188. Next: its artifact rows into docs/native/evidence/paint-under-page/run-51423143493-5faa88027/, the results section, line doc, draft PR into claude/app-trial-no-socket, ledger done.
2026-12-23 19:31 UTC: Setup run 51414067545 (68bdff05b) in its visits for 20+ min, the app no longer ends at once. Next: its verdict and logs; then a counted run.
2026-12-23 19:03 UTC: Setup run 3: the app loaded, the page asked, the layer painted; it aborted on the off-screen reference (an RGBA target under the BGRA pipeline). 68bdff05b paints the reference with a second painter on RGBA; setup run next. Next: read its verdict and logs; then a counted run (no [setup]).
2026-12-23 18:38 UTC: Setup run 2 (b2d4b3ec3) built the app; the app ended at launch on both runtimes (home screen in the shots). cc218ed2a keeps the app's stdout/stderr and crash reports; setup run 51408910793. Next: read out/logs in its artifact, fix the crash.
2026-12-23 18:18 UTC: Setup run 51393912758 (b2d4b3ec3): its visits over an hour, something waits (timeout 150 min). Next: its ios log and artifact; bound each wait.
2026-12-23 17:51 UTC: Setup run 51393912758 (b2d4b3ec3): built, in its visits for 25+ min. Next: its ios log and artifact paint-under-page-ios; fix or start the counted run.
2026-12-23 17:25 UTC: b2d4b3ec3 pushed (setup run 51393912758): the first setup run built the decoders for the simulator, failed at serve.sh for want of the transports' build, now added. Local gate stops at its prerequisites (no WASM pkg in this container); CI is the check. Next: read run 51393912758's ios log; fix; then a counted run (no [setup]).
2026-12-23 17:14 UTC: 9f3996188: the protocol page docs/native/evidence/paint-under-page.md pushed (pre-registered). CI run 51391436782 (setup, 6968ccf5d) in progress, and a run of 9f3996188 queued. Next: read the ios job's log, fix, rerun until the visits run; then the counted run's rows into docs/native/evidence/paint-under-page/.
2026-12-23 17:13 UTC: 6968ccf5d pushed: lab/app-painter, Under.swift, under/ page, decode.sh, under.sh, under_verdict.py, workflow paint-under-page.yml; setup run on CI. Next: protocol page docs/native/evidence/paint-under-page.md pushed before any counted run; fix setup failures (gh api actions/runs?branch=claude/app-trial-paint-under-page).
2026-12-23 17:07 UTC: Branch claude/app-trial-paint-under-page made at 63d2333c8 (claude/app-trial-no-socket). Next: the protocol page docs/native/evidence/paint-under-page.md pushed, then lab/app-painter (Rust staticlib), lab/viewer-shell/ios/Under.swift + under/ page, a workflow paint-under-page.yml (macOS).
2026-12-23 17:04 UTC: claimed. Next: the brief.

## Result

Outcome A (measured, behaviour only): on iPhone 16 simulators, iOS 18.6 and 26.2, 3 rounds each, the viewer's slice controls in a transparent WKWebView kept working over frames the app painted with client/native's painter; no frame entered the page.
Every check passed: 56/56 frames exact by digest; the screen equal to the painter's read-back outside the controls (share 1.0, largest difference 0); controls drawn over the picture; a 24-slice finger scroll = 24 messages, 24 paints, 0 bytes differing from the off-screen paint; a jump = 1 message, 1 paint; one exact repaint on return, nothing shown while away.
Mutants killed: an opaque page (picture through 0.0) and a dropped paint (17-19 paints against 25-28).
Counted: the page's paint left unused 422 lines (paint-worker.js, settle.js, voi.js); added 166 Swift, 248 Rust (lab/app-painter) and 7 in client/native/build.rs.
Fixtures and limits: dbts_a1 (56 frames), the series server on the same macos-15 runner; gestures are dispatched DOM pointer events (UIKit's touch path not exercised); the page holds only the slider and finger-scroll modules, not the full viewer; no time quoted.
Found, not fixed: Painter::paint paints into RGBA whatever its painter's format, so it fails on a BGRA painter; nothing calls it so, and the native path is paused (the owner, 2026-11-15).
Page: docs/native/evidence/paint-under-page.md (protocol 9f3996188, run CI 51423143493 at 5faa88027). Draft PR 776 into claude/app-trial-no-socket. Gate: stops at its prerequisites in this container (no WASM build); comment budget and line-doc size pass.
In plain words: the app can draw the images itself under a see-through page that keeps only the buttons and slider; on two iPhone simulators it worked every time, with one small message per slice scrolled. How it feels on a real phone, and the full viewer in this mode, are not tested yet.
