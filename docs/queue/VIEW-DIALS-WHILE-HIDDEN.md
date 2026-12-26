state: done
started: 2026-12-26 17:03 UTC
heartbeat: 2026-12-26 18:26 UTC
by: YTNXYugH
outputs: claude/view-dials-while-hidden 21e1e2193, draft PR 1004; CI 51980770255

## Resume

2026-12-26 18:25 UTC: Results pushed 237adbed7 (PR 1004). Next: line-doc size on merge onto claude/under-page-whole-together, append fix row + review to the queue file, ledger done.
2026-12-26 18:13 UTC: Waiting on CI 51980770255 (draft PR 1004), the hidden visits running. Next: download artifact view-dials-while-hidden-android, commit rows, results, design lines, line doc.
2026-12-26 17:44 UTC: Waiting on CI 51980770255 (draft PR 1004), the hidden visits running. Next: download artifact view-dials-while-hidden-android, commit rows, results, design lines, line doc.
2026-12-26 17:24 UTC: Waiting on CI 51980770255 (draft PR 1004). Next: download artifact view-dials-while-hidden-android, commit rows to docs/native/evidence/view-while-hidden/run-51980770255-481ca70c8/, results section, design lines, line doc.
2026-12-26 17:13 UTC: Prediction pushed e420424a9 (docs/native/evidence/view-while-hidden.md); code 481ca70c8; counted CI run 51980770255 (view-dials-while-hidden.yml) started 17:12. Next: draft PR into claude/under-page-whole-together; wait on the run (gh api repos/dary-dc/wt-pacs/actions/runs/51980770255), download artifact view-dials-while-hidden-android, commit rows to docs/native/evidence/view-while-hidden/, results section, design lines, line doc.
2026-12-26 17:06 UTC: Reading done (whole.rs dials only while frames owed or asks pending; AOSP: home = cached, frozen after 10 s; screen off = top-sleeping, adj 0, not frozen, network cut). Next: page docs/native/evidence/view-while-hidden.md with prediction, pushed before the run; then workflow view-dials-while-hidden.yml on claude/view-dials-while-hidden (arms home, screen-off, each filled and owed).
2026-12-26 17:03 UTC: claimed. Next: the brief.

## Result

Done. Prediction pushed at e420424a9 (docs/native/evidence/view-while-hidden.md), before counted run CI 51980770255 at 481ca70c8; results 237adbed7, line doc 21e1e2193 on claude/view-dials-while-hidden (draft PR 1004 into claude/under-page-whole-together).
Reading (theory): the view dials only while it owes frames (whole.rs serve); AOSP freezes a cached app after 10 s; a top app with the screen off is adj 0, never frozen.
Measured, 4 visits x 3 rounds, 180 s away each: the network cut held (no client datagram reached the server's port after 8 s, 12 of 12). Screen off: never frozen; whole view's session ends at 35.1-35.2 s, no dial; owed view dials every 31 s while hidden (5 failed dials, 2 of 2 owed rounds). Home: frozen only at 70.9-76.0 s, not by 25 s as predicted: the previous-app state (adj 700, AOSP DEFAULT_MAX_PREVIOUS_TIME 60 s) came first, so the session ends hidden at ~36 s and an owed view dials until the freeze (1 failed dial, a second in flight).
Missed: round 1 screen-off-owed was not owed (the fill outran the server's stop). The one server datagram that hidden.py counts against "networkCut" in the owed visits is the stopped server's queued reply at SIGCONT, 1-2 ms before the return's time is taken: the protocol's order.
Action: fix row VIEW-NO-DIAL-HIDDEN and its review appended (717128f80): no dial while hidden, one at the return.
Fixtures: dbts_a1 view series, one Android 36 x86_64 emulator, one ubuntu-24.04 runner; behaviour only, no phone's time, no radio; iOS by its documents (theory). Gate: scripts/gate.sh --quick stops at its prerequisites here (no WASM client); comment budget and line-doc size on the merge pass; CI's gate did not run (the PR is not into claude/release-v0).
For the owner, in plain words: when the app goes to the background, Android cuts its network after 5 seconds. At the home screen it freezes the app only after about 70 seconds. If the view is still waiting for images, it keeps trying to reconnect about every 30 seconds until then, and the phone throws every try away. A view that has everything does not reconnect. The fix, which stops reconnecting while hidden and reconnects on return, is queued with its review. Nothing to decide.
