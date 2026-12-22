state: done
started: 2026-12-22 02:06 UTC
heartbeat: 2026-12-22 03:03 UTC
by: juCyfaLJ
outputs: claude/emulator-pilot 183f9c832, PR 617 (draft, not merged)

## Resume

2026-12-22 02:54 UTC: Run 16 (50956507934, 96af735fa) in its cell since 02:47. Next: download artifact, if rounds ran it is the counted re-check: rows into docs/transport/evidence/emulator-network-switch/2026-12-22-recheck/, results+verdict.
2026-12-22 02:43 UTC: Runs 13-15 setup (Chromium 162 refuses DevTools /json/new). 96af735fa: tabs by VIEW intent (tested, mutated); run 16 = 50956507934 96af735fa. If it fails before round 0, next run keeps Chrome 133 at pace 1000 (pre-registered on the page): set BROWSER=com.android.chrome and drop the install in the workflow.
2026-12-22 02:31 UTC: Run 50953193505 setup: a notification-permission prompt blocks DevTools' new tab (screen). 56a4ae65c grants it; run 50954736429 56a4ae65c. Next: read it; if round 0 reached it is the counted re-check: rows into 2026-12-22-recheck/, results+verdict.
2026-12-22 02:22 UTC: Run 50951432465 (170800c4e) a setup run: Chromium 162.0.8232.0 installs, DevTools /json/new answers 500, no round; mobile_data_always_on reads 1. 1f8a4951d adds the diagnosis; run 50953193505 1f8a4951d. Next: read its driver.log/screen.png, fix, rerun until round 0; then rows into 2026-12-22-recheck/, results and verdict.
2026-12-22 02:11 UTC: 170800c4e pushed (watch/rounds tested, 5 mutants killed; Chromium r1779747; pace 1000; m3). Local gate stops at prerequisites (no WASM build in container). Re-check = workflow run 50951432465. Next: wait for it (gh api repos/dary-dc/wt-pacs/actions/runs/50951432465), download artifact emulator-switch into docs/transport/evidence/emulator-network-switch/2026-12-22-recheck/, results+verdict on page.
2026-12-22 02:09 UTC: 3b1bd42ab: page corrected (B1 three differences, m2, n1), re-check pre-registered, m1 dumps committed. Next: watch/rounds in emulator_networks.py + tests, Chromium r1779747 in the workflow, pace 1000, m3; push triggers the run; rows into 2026-12-22-recheck/.
2026-12-22 02:06 UTC: claimed. Next: the brief.

## Result

Done 12-22. `claude/emulator-pilot` 183f9c832, PR 617 (draft, into `claude/lab-tools`, not merged).
B1: page corrected in place (Chrome 133 vs 158, 30 s vs 60 s rounds, `mobile_data_always_on` unread) in Limits, "Why the return differs" and check 3's "unchanged" line; re-check pre-registered at 3b1bd42ab before any run.
Re-check (*measured*, run 16 at 96af735fa; runs 13-15 setup, listed): Chromium 162.0.8232.0 (snapshot `AndroidDesktop_x64` r1779747, sourced, SHA-256 kept), `--pace 1000` (the phone's 60 s), 10 rounds: Wi-Fi lost 10/10 `died`, return 10/10 `kept`, as predicted. `mobile_data_always_on` read `1` and cellular id 101 in all 397 readings: never torn down. Kept as found, by AOSP's source (default on), decided before the run.
Verdict: fail at check 3 stands for two browsers and both paces; the event-order study is not run on the emulator; checks 1 and 4 pass (the in-app study may run).
m1: run 12's masked dumps committed. m2: `distinct_ipv4` stated as the tool's. m3: the job is red with no round (runs 13-15 show it). n1 said. New code: `emulator_networks.py watch/rounds`, `devtools.open_tab` intent fallback, tested; 9 mutants killed.
Fixtures: one GitHub ubuntu-24.04 runner, `android-36` google_apis x86_64, Chromium snapshot (not Google Chrome); no time quoted. Local gate stops at its prerequisites (no WASM build here) and no CI gate runs on this branch: comment budget, links (3 unresolved, as before) and the Python tests run here, green.
In plain words: the emulator, unlike the phone, keeps a session alive when Wi-Fi comes back, and that is not because of an old browser or short rounds; it keeps mobile data switched on beside Wi-Fi. So it cannot stand in for the phone on what happens at a network switch. Whether the phone turns mobile data off when Wi-Fi returns was not read, since nothing here ran on a phone.
