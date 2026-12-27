state: done
started: 2026-12-27 03:18 UTC
heartbeat: 2026-12-27 04:30 UTC
by: QcKNvpeQ
outputs: claude/view-no-dial-hidden f9c22fb12, PR 1053, CI 52050157120

## Resume

2026-12-27 04:22 UTC: 2026-12-27 04:22 UTC: CI 52050157120 still in the hidden visits (PR 1053, 41ca5098a); container restarted, nothing lost (all pushed). Next: when completed, artifact view-no-dial-hidden-android into docs/native/evidence/view-while-hidden/run-52050157120-41ca5098a/, results, verdict, line doc.
2026-12-27 04:02 UTC: 2026-12-27 04:02 UTC: CI 52050157120 android job in the hidden visits since ~03:50 (PR 1053, 41ca5098a). Next: when completed, artifact view-no-dial-hidden-android into docs/native/evidence/view-while-hidden/run-52050157120-41ca5098a/, results, verdict, line doc.
2026-12-27 03:49 UTC: 2026-12-27 03:49 UTC: CI 52050157120 still running (PR 1053, 41ca5098a). Next: when completed, artifact view-no-dial-hidden-android into docs/native/evidence/view-while-hidden/run-52050157120-41ca5098a/, results, verdict, line doc.
2026-12-27 03:34 UTC: 2026-12-27 03:34 UTC: CI 52050157120 running (PR 1053, 41ca5098a). Next: when completed, gh run artifact view-no-dial-hidden-android into docs/native/evidence/view-while-hidden/run-52050157120-41ca5098a/, results, verdict, line doc.
2026-12-27 03:23 UTC: 2026-12-27 03:58 UTC: draft PR 1053 into claude/view-dials-while-hidden; CI 52050157120 running. Next: wait on it, then rows, results, verdict, line doc.
2026-12-27 03:23 UTC: 2026-12-27 03:55 UTC: fix pushed 41ca5098a; CI 52050157120 running (view-no-dial-hidden.yml). Next: wait on it (gh api actions/runs/52050157120), download artifact view-no-dial-hidden-android into docs/native/evidence/view-while-hidden/run-52050157120-41ca5098a/, results + verdict in the page, line doc, PR into claude/view-dials-while-hidden.
2026-12-27 03:22 UTC: 2026-12-27 03:45 UTC: prediction pushed 3b9d62f2b on claude/view-no-dial-hidden (docs/native/evidence/view-while-hidden.md §The fix). Next: push the fix (whole.rs shown check, shown-unchecked.patch, whole.sh arm, hidden.py dial starts, workflow view-no-dial-hidden.yml) to start CI, wait on the run, commit rows.
2026-12-27 03:18 UTC: claimed. Next: the brief.

## Result

Done. The view's loop dials only while the app is shown (`whole.rs` `serve`). Leaving aborts the dials in flight and the return dials with no wait. Each dial is noted as begun, and `hidden.py` counts dials by their start (review m2, m3). On `claude/view-no-dial-hidden` f9c22fb12, draft PR 1053 into `claude/view-dials-while-hidden`; not merged.
Prediction pushed at 3b9d62f2b before the only counted run (CI 52050157120 at 41ca5098a). Rows are in `docs/native/evidence/view-while-hidden/run-52050157120-41ca5098a/`, and hidden.py reruns on them byte for byte.
Measured, 15 of 15 visits as predicted (3 rounds, seeded order, 180 s away):
- Owed visits on the fix: 0 dials begun while hidden. The return's dial begins at 0.05–0.08 s with the screen off and 0.44–0.59 s at home, where the process thaws first, and the fill is whole.
- Whole visits: unchanged.
- The mutant (shown check removed, `shown-unchecked.patch`) begins 5 dials while hidden, 31 s apart.
- No client datagram reached the server's port after the cut in any visit, so plan (2), closing the open session when hidden, is not built.
`dial-awaited.patch` was regenerated so that it applies on the fix.
Gate: `scripts/gate.sh --quick --no-browser` stops at its prerequisites here (no WASM client build; log docs/queue/VIEW-NO-DIAL-HIDDEN/gate.log). The comment budget and the line-doc size pass on the merge onto `claude/under-page-whole-together`. CI's gate did not run (PR not into `claude/release-v0`).
Fixtures: the demo's dbts_a1, one Android 36 x86_64 emulator, one ubuntu-24.04 runner. Behaviour only, no phone's time; iOS not run.
For the owner, in plain words: the app no longer keeps trying to reconnect while it is in the background. When it comes back it reconnects at once, and the missing images arrive within about a second. Turning the fix off brings the background retries straight back, so the test catches it. VIEW-NO-DIAL-HIDDEN-REVIEW is next. Nothing to decide.
