state: done
started: 2026-12-22 00:10 UTC
heartbeat: 2026-12-22 01:51 UTC
by: fG1cbFx1
outputs: claude/emulator-pilot c2578c37b, draft PR 617 into claude/lab-tools

## Resume

2026-12-22 01:50 UTC: counted run 12 done: fails at check 3 (Wi-Fi back: 10/10 kept vs phone 8/8 died); rows+verdict+line doc pushed b326582f8. Next: gate --quick, draft PR, done
2026-12-22 01:42 UTC: run 12 (fbf355003, android-36 Chrome 133) is in its rounds: the counted run. Next: download its artifact, commit rows to docs/transport/evidence/emulator-network-switch/, verdict
2026-12-22 01:34 UTC: run 11 setup failure: origin admitted but Chrome 113 closes control stream; android-36 (Chrome 133) + --allow-origin pushed. Next: waitrun = counted if it reaches round 0
2026-12-22 01:27 UTC: run 9/10: ERR_METHOD_NOT_SUPPORTED was the server's origin rule; --allow-origin added, android-34 restored. Next: waitrun = counted run if it reaches round 0
2026-12-22 01:26 UTC: run 9 setup failure: android-36 Chrome 133 also ERR_METHOD_NOT_SUPPORTED; checks 1,2 passed again (not counted). Trying android-37.2 with service wait. Next: waitrun
2026-12-22 01:20 UTC: run 8 setup failure: android-37.2 had no connectivity/wifi service; now android-36 + service wait. Next: waitrun
2026-12-22 01:14 UTC: run 7 setup failure: android-34's Chrome 113 gets ERR_METHOD_NOT_SUPPORTED dialling the server; workflow now takes the newest google_apis image. Next: waitrun
2026-12-22 01:07 UTC: run 6 setup failure: page dialled 127.0.0.1 (dev-server.py wrote its own transport file); --transport fix pushed. Next: waitrun
2026-12-22 01:01 UTC: run 5 setup failure: the page never dialled (no session at the server); console capture added. Next: waitrun, read console.jsonl in the artifact
2026-12-22 00:55 UTC: run 4 setup failure before round 0 (evaluate on a tab not yet loaded); handover.py ready() fix pushed. Checks 1,2 passed in that setup run (not counted). Next: waitrun on the new run = counted if it reaches round 0
2026-12-22 00:48 UTC: run 3 setup failure (AVD not found by emulator), ANDROID_AVD_HOME set. Next: bash /tmp/claude-0/waitrun.sh
2026-12-22 00:34 UTC: run 2 setup failure (emulator never reached adb), diagnostics added. Next: bash /tmp/claude-0/waitrun.sh
2026-12-22 00:19 UTC: run 1 setup failure (no libpulse0), fixed 36328bf2f, counts nothing. Next: bash /tmp/claude-0/waitrun.sh on the new run
2026-12-22 00:14 UTC: workflow pushed f9b178485 (page 2bfdad4ae first). Next: read run of android-emulator-switch on claude/emulator-pilot via gh api; fix setup failures (count nothing); counted run = first reaching round 0
2026-12-22 00:13 UTC: page pushed 2bfdad4ae on claude/emulator-pilot (from claude/lab-tools f59e09e95). Next: lab script + workflow .github/workflows/android-emulator-switch.yml, push, read run via gh api
2026-12-22 00:10 UTC: claimed. Next: the brief.

## Result

Pilot fails at check 3. Counted run: workflow run 12 at fbf355003 (page pre-registered at 2bfdad4ae); android-36 image, Chrome 133.0.6943.137, 10 rounds, none void.
(1) two networks, WIFI/wlan0 and CELLULAR/eth0, two addresses: pass. (2) svc wifi off/on moves the default to CELLULAR and back, 3 of 3 each way: pass.
(3) Wi-Fi to mobile: 10 of 10 died, one re-dial each, as the phone (8 of 8). Mobile to Wi-Fi: 10 of 10 kept, no re-dial, no move; the phone's died. Measured: the emulator's cellular network keeps one id through all 13 switches and is never torn down, so the re-dialled session rides it through Wi-Fi's return (derived). What ended the phone's session at the return is not read.
(4) Chrome 133, serverCertificateHashes, no certificate flag; the server needed --allow-origin for the page over adb reverse; android-34's Chrome 113 cannot open a session with this server (11 setup runs listed on the page).
NAT: the server sees every session from the runner's loopback, one port each (22 sessions, one remote each): it hides which network, not a move.
So EMULATOR-SWITCH-ORDER ends "not run, the pilot failed"; LOCAL-LINK-ANDROID-EMULATOR (checks 1 and 4 only) may run, on android-36 / Chrome 133.
Gate: --quick --no-browser stops at prerequisites here (no WASM build); touched tests, comment budget and check_links run by hand.
For the owner: we wanted to know if a free emulator on GitHub's machines could stand in for your phone when testing what happens to a live connection when Wi-Fi drops and comes back. When Wi-Fi drops it behaves like your phone: the connection breaks and the page reconnects once over mobile data, 10 times out of 10. When Wi-Fi comes back it does not: your phone's mobile-data connection ended, the emulator's never does, so the page keeps using mobile data. So the emulator can't be trusted for the Wi-Fi-returns half, and the study that needed both halves won't use it.
