state: done
started: 2026-12-22 02:01 UTC
heartbeat: 2026-12-22 05:14 UTC
by: oMC7bDz8
outputs: claude/local-link-emulator 40105b1a1, draft PR 618

## Resume

2026-12-22 05:14 UTC: results at 29aa477f9; gate --quick --no-browser running; next: gate log to ledger, PR body, done
2026-12-22 05:13 UTC: counted run 50971992653 green, rows at cae942264; next: Results section, line doc, done
2026-12-22 04:56 UTC: counted run 50971992653: stock arm done, snapshot arm running; next: artifact rows, Results
2026-12-22 04:36 UTC: counted run 50971992653 at eeb73a6e3 running (timed links); line doc drafted locally; next: artifact rows into docs/native/evidence/app-shell-emulator/2026-12-22/, Results
2026-12-22 04:26 UTC: setup run 7: every load rows; echo listened on ::1 only, fixed (binds 127.0.0.1); counted run 50971992653 eeb73a6e3 started (timed links on, ~70 min); next: download artifact app-shell-emulator, commit rows under docs/native/evidence/app-shell-emulator/2026-12-22/, write Results
2026-12-22 04:15 UTC: setup run 6: buttons hidden under the action bar, WebSocket 1006 everywhere (suspect the echo binds ::1); driver fixed at 060ca50fd; setup run 7 50970365854; next: read it, then LINKS '' for the counted run
2026-12-22 03:59 UTC: setup run 6 50959532793 in the snapshot arm; next: read rows (artifact app-shell-emulator), then LINKS '' for the counted run
2026-12-22 03:40 UTC: setup run 6 50959532793 (android-36) still in the stock arm after 30 min; next: read rows, then LINKS '' for the counted run
2026-12-22 03:23 UTC: setup run 6 50959532793 (android-36) past install, loads running; next: read rows, then LINKS '' for the counted run
2026-12-22 03:03 UTC: setup run 5: snapshot WebView 162 became provider; android-37.2 system_server restart loop; image now android-36 at addd19838; setup run 6 50959532793 running; next: read it, then LINKS '' for the counted run
2026-12-22 02:52 UTC: setup run 4: stock WebView 149.0.7827.5; system services died at the first am start; memory 4096 + service wait at d61a7673f; setup run 5 50957892609 running; next: read it, then LINKS '' for the counted run
2026-12-22 02:41 UTC: setup run 3: install found no space; -partition-size 8192 at aaef67d1b; setup run 4 50956252876 running; next: read its rows, then LINKS '' for the counted run
2026-12-22 02:31 UTC: setup run 2 (50953118124): Maven Central 429; mirror init script at e8cbd5833; setup run 3 50954681063 running; next: read run 3 rows (python3 /tmp summ), then LINKS '' for the counted run
2026-12-22 02:21 UTC: setup run 1 (50951250440): APKs built, install hit the package service before it was up; fixed at bfe319943; setup run 2 50953118124 running; draft PR 618 into claude/app-shell-probe; next: read run 2, then LINKS '' for the counted run
2026-12-22 02:10 UTC: page pushed at 83950d003 (docs/native/evidence/app-shell-emulator.md); setup run 50951250440 in CI; next: read it, fix, then LINKS '' for the counted run; wait with: until run completes (gh api repos/dary-dc/wt-pacs/actions/runs/<id>)
2026-12-22 02:09 UTC: 0d6a44552: driver emulator_run.py and workflow android-emulator-app-shell.yml pushed; setup run 1 (no timed links) in CI; next: the page docs/native/evidence/app-shell-emulator.md pushed before the counted run (LINKS '' in the workflow)
2026-12-22 02:07 UTC: m1 closed at d9d6dce71 on claude/local-link-emulator (smoke exit 0; stamps-lost and one-frame-shift mutants exit 1); next: the page (decision, predictions) pushed, then the emulator workflow
2026-12-22 02:01 UTC: claimed. Next: the brief.

## Result

Done 2026-12-22: the app shell probe's functional checks on an Android 16 x86_64 emulator in CI, behaviour only. Page pushed at 83950d003 before the counted run 50971992653 (eeb73a6e3). Rows are in docs/native/evidence/app-shell-emulator/2026-12-22/ on claude/local-link-emulator (40105b1a1, draft PR 618 into claude/app-shell-probe).
Two WebViews were run: the image's 133.0.6943.137 and Chromium snapshot 1779747's 162.0.8232.0, made the provider.
Measured: I0, I1, I3, I4, W1, W2 (refused on API 36), W3, S1 and M1 all hold. The /dip/ page is isolated, with shared memory and Atomics.wait, only on WebView 162 with the allowlist.
Measured: the local links' 25 of 25 visits (stock) and 30 of 30 (snapshot) completed, each with 170 stamps.
Measured: S1t is refuted on both WebViews. All of /held/ reaches the reader within 10 ms; only the end waits 2 s.
m1 closed: the smoke now fails on lost or shifted stamps (both mutants exit 1).
Probe defects found in setup: the echo listened on ::1 only, so every WebSocket failed. Fixed: it binds 127.0.0.1, confirmed in /proc/net.
Also found: from targetSdk 35 the action bar covers the first two buttons. Not fixed; the phone run needs that fix first.
Not shown: Android 17 (its image restarted its system server in a loop on the runner), a store WebView, any time.
Gate: --quick --no-browser stops at its prerequisites here (no WASM client build). Comment budget, links and smoke are green.
Owner, in plain words: inside an Android app, a current web view gives our viewer the shared memory it can use. All three ways for the app to hand pictures to the page work. The test app needed two fixes before the phone session: one is made, and the hidden buttons are still to fix. No decision asked.
