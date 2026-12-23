state: done
started: 2026-12-23 04:48 UTC
heartbeat: 2026-12-23 06:24 UTC
by: guVX7b6R
outputs: claude/probe-loopback-fix 9f616db92 PR 717; claude/viewer-cells-messages f36508a87 PR 709; claude/probe-loopback-design 5d8a2d61b PR 710

## Resume

2026-12-23 06:08 UTC: waiting on run 51259735160 (c369e52a9)
2026-12-23 05:49 UTC: run 51257331073 failed on a System UI ANR dialog over every load (emulator); driver waits it out c369e52a9; run 1's rows on the ledger; waiting on the new run
2026-12-23 05:43 UTC: waiting on run 51257331073 (d22b7a141); PR body drafted; next: artifact, checksums into the run sheet, rows to ledger, PR, done
2026-12-23 05:34 UTC: run 51251819254 (64b6ab1a4): 6 of 7 loads by tap wrote rows, WebSocket exact to 4 MiB, links 25/25 visits; the default build's links cut at 10 min by the driver's wait (warning on screen). Fixed d22b7a141; run 51257331073 in progress; next: its artifact and checksums into the run sheet, rows to the ledger, probe PR, done
2026-12-23 05:16 UTC: waiting on CI run 51251819254 (the emulator's loads, timed links in both builds); PRs 709, 710 drafts; next: artifact, checksums into the run sheet, probe PR, done
2026-12-23 05:05 UTC: PRs 709 (viewer_cells, into release-v0) and 710 (design line, into app-options) opened as drafts; waiting on CI run 51251819254 (emulator loads); next: its artifact, checksums into the run sheet, the probe PR, done
2026-12-23 05:04 UTC: done: probe d977314a0 (CI run 51251819254: build, tests, ::1 mutant green; emulator loads running), viewer_cells f36508a87, design line 5d8a2d61b on claude/probe-loopback-design; local gate stops at prerequisites (no WASM build; not installed). next: read the run's artifact, checksums into the run sheet, PRs, done
2026-12-23 05:01 UTC: done: probe 4b276a500, 64b6ab1a4 (CI run 51251819254 in progress); viewer_cells messages f36508a87 on claude/viewer-cells-messages (from release-v0, 47 tests, 4 mutants caught); next: design line on claude/probe-loopback-design from claude/app-options, read CI, checksums into the run sheet, line doc, PRs
2026-12-23 04:58 UTC: done: 4b276a500 loopback+preflight, 64b6ab1a4 title bar + workflow android-probe-loopback-fix.yml (CI running on the push); next: read the CI run (gh api repos/dary-dc/wt-pacs/actions/runs?branch=claude/probe-loopback-fix), viewer_cells.py messages on its own branch, design line on a branch from claude/app-options, run-sheet checksums, line doc, PR
2026-12-23 04:56 UTC: done: loopback fix, test, links preflight + smoke (4b276a500); next: title bar (NoActionBar + fitsSystemWindows root), CI workflow building both APKs + emulator tap run, viewer_cells.py messages, docs
2026-12-23 04:50 UTC: branch claude/probe-loopback-fix at app-shell-probe's tip; next: the echo binds EchoServer.HOST 127.0.0.1 and the page dials app.echoUrl; a test under preferIPv6Addresses; the title-bar fix; a CI workflow on this branch builds both apps and taps the buttons on an emulator. Finding: the fix was already eeb73a6e3 on claude/local-link-emulator (PR 618), never on app-shell-probe
2026-12-23 04:48 UTC: claimed. Next: the brief.

## Result

Done. The fix: draft PR 717 (`claude/probe-loopback-fix`, into `claude/app-shell-probe`). The echo binds `127.0.0.1` by number and gives the page its URL. A test dials that URL; CI mutates the bind to `::1` and the test fails. The start screen has no action bar, and its views sit inside the system bars. The timed links open the WebSocket once first; if it cannot open they say so in red and leave it out (tested in the smoke, mutated). Why the emulator missed it, from libcore source: Android's `getLoopbackAddress()` returns `::1`, while the JVM where the unit tests run returns 127.0.0.1. In fact the emulator's setup run did find it, but that fix (`eeb73a6e3`) stayed on `claude/local-link-emulator`, and the phone's APKs were built without it.
CI run 51259735160 (Android 16 x86_64 emulator, WebView 133; behaviour only, no times): all 7 loads started by a tap at the button's place wrote rows. WebSocket echoes were byte-exact from 64 KiB to 4 MiB. Timed links: 25 of 25 visits; on the cleartext-default build the WebSocket was refused (1006) and the red line showed, 20 of 20 visits on the other links. Rows and the new APK checksums are on the ledger; the run sheet's steps 6 and 7 now name them for the next sitting. An earlier run, 51257331073, failed on a System UI "isn't responding" dialog; the emulator driver now waits it out.
Also: PR 709 (`viewer_cells.py`, into `claude/release-v0`) adds plain messages for a report without `steps` and for silent DevTools; 47 tests pass, 4 mutants caught. PR 710 (into `claude/app-options`) adds one rule to `docs/native/design.md`. The iOS probe already binds IPv4 loopback.
Not run: the local gate stops at its prerequisites (no WASM build; nothing installed). Note: `claude/release-v0` already has PR 618's one-line bind, so merging there gives a trivial conflict.
In plain words: the phone test failed its WebSocket checks because the test app was listening on the IPv6 loopback address while the page dialled the IPv4 one. That is fixed, the buttons can be pressed by touch again, and the app now warns on screen at once if the link fails. New builds with checksums are ready for the next phone sitting.
