state: done
started: 2026-12-25 19:58 UTC
heartbeat: 2026-12-25 20:50 UTC
by: csNRGqZi
outputs: claude/under-page-whole-fix, ba2b8b87c, draft PR 920

## Resume

2026-12-25 20:31 UTC: Android rows committed (CI 51840469224): change passed x3 (wait <0.5 s), unwired killed; one on-demand step 2 shows (harness start race); next: iOS job's result, then results section, design 4, line doc, PR
2026-12-25 20:13 UTC: Fix pushed at 2d284cedd; CI 51840469224 running (gate.sh stopped at prerequisites here, log on the ledger); next: rows to docs/native/evidence/under-page-whole/android-fix-run-51840469224-2d284cedd/, results, design 4's line, line doc, draft PR into claude/under-page-whole
2026-12-25 20:02 UTC: Pushed 3fd6ed061 (protocol) and 2d284cedd (fix, unwired mutant, workflow under-page-whole-fix.yml); next: wait for its CI run, then commit rows to docs/native/evidence/under-page-whole/android-fix-run-<id>/, results, design line, line doc, draft PR into claude/under-page-whole
2026-12-25 19:59 UTC: Branch claude/under-page-whole-fix at origin/claude/under-page-whole e26cc3de0; next: Ask::NetworkChanged in whole.rs, Android onAvailable / iOS NWPathMonitor wired through the existing message call, an 'unwired' mutant visit, a workflow for this branch
2026-12-25 19:58 UTC: claimed. Next: the brief.

## Result

Done. The app passes the system's news of a new default network (Android onAvailable, iOS NWPathMonitor) to its view as the message `network`, over the existing message call; whole.rs closes its sessions and dials again at once for what is owed (fill, on-demand asks, and now lossless asks); the retry flag is removed.
Measured (behaviour only; CI 51840469224 at 2d284cedd; one Android 36 emulator, loopback servers, protocol pushed at 3fd6ed061 first): Wi-Fi off in a fill, longest wait between frames 224 / 178 / 459 ms in 3 rounds (30.0 s before), fill whole at 2.4-2.7 s, nothing failed; mutant `unwired` killed (30 005 ms).
iOS 18.6 / 26.2 simulators: 12/12 trials passed, 4 mutants killed; the network change is not exercised there (the simulator's network cannot change).
Minor (harness, not the fix): on-demand round 3's step counted two shows, the page's start-up `exactOnView` inside the step window (drive.js's settle rule), for the gathering row.
Gate: scripts/gate.sh stopped at its prerequisites in this container (no WASM client built; log on the ledger); CI's gate did not run on the PR. docs/lines/release.md is over its size on the target already.
For the owner: when the phone's network changes mid-load, the app now reconnects as soon as the phone says so instead of waiting 30 seconds; on the emulator the pause fell to under half a second. iPhone has the same fix, built but not yet shown working on a network change.
