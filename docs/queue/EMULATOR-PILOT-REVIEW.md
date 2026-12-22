state: done
started: 2026-12-22 01:54 UTC
heartbeat: 2026-12-22 01:59 UTC
by: mj8rhRUa
outputs: findings docs/queue/EMULATOR-PILOT-REVIEW/findings.md (076b3253a); PR 617 not merged; EMULATOR-PILOT-FIX appended

## Plan

Decides: whether EMULATOR-PILOT's verdict (fail at check 3) stands, so EMULATOR-SWITCH-ORDER and LOCAL-LINK-ANDROID-EMULATOR end "not run" or may start.
Checks, §Reviews for a measurement, against PR 617 (`claude/emulator-pilot` c2578c37b into `claude/lab-tools`):
1. The page (`docs/transport/evidence/emulator-network-switch.md`) pushed before the first counted run: its commit vs the counted run's commit and time (CI run list).
2. The rows are what the page says: the counted run's artifact vs the committed rows (sha), the workflow's commit = the run's head.
3. Recompute checks 1-4 from the rows (networks.json, default-switch.jsonl, handover.jsonl, path.jsonl, browser.txt).
4. The claim inside the fixtures (emulator image, Chrome version, runner, one address via NAT); no time quoted as a phone's.
5. Arm below its best: was check 3's fail the emulator's behaviour or the setup's (the image change from the pre-registered android-34, the origin rule, the drive of Wi-Fi back)?
6. Code: the new tests rerun and mutated once each; nothing outside the brief changed.
Ends "ready to merge: branch, commit" or fix rows.

## Resume

2026-12-22 01:57 UTC: 02:20 UTC: rows = run 12's artifact (byte-equal but server.log's colour codes), recomputed; page pushed 2bfdad4ae before run 12; tests rerun, 4 mutants killed. Open: Chrome 133 vs the phone's version, the 30 s round vs the phone's 60 s. Next: findings file, fix rows
2026-12-22 01:54 UTC: claimed. Next: the brief.

## Result

One blocker, not merged. Blind review of PR 617 (`claude/emulator-pilot` c2578c37b): `docs/queue/EMULATOR-PILOT-REVIEW/findings.md`.
Holds: page pushed at 2bfdad4ae before run 1 and the counted run 12 (fbf355003); run 11, green in CI, never reached round 0; committed rows byte-equal to run 12's artifact (server.log's colour codes stripped); checks recomputed: 10/10 died to mobile, 10/10 kept back to Wi-Fi, 22 sessions from 127.0.0.1, Chrome 133.0.6943.137; 20 tests pass, 4 mutants killed; links and comment budget as on the base.
B1: check 3's fail closes the emulator without re-checking it for its build. Unnamed differences from the phone: Chrome 133 vs the phone's 158; 30 s rounds vs the phone protocol's 60 s (the mobile session watched ~10.7 s after Wi-Fi's return, measured, vs ~39 s; the phone re-dialled 6.5 s after it); `mobile_data_always_on` unread. m1 connectivity dumps not committed; m2 distinct_ipv4 not recomputable; m3 the job is green when the cell fails.
Appended EMULATOR-PILOT-FIX (page corrected, one pre-registered re-check at the phone's pace, newest installable Chrome, the setting read) and its review; EMULATOR-SWITCH-ORDER now also needs EMULATOR-PILOT-FIX-REVIEW. LOCAL-LINK-ANDROID-EMULATOR may start (checks 1 and 4 confirmed). No line doc changed: a review has no output branch.
Gate not run here (the pilot's container stopped at the WASM prerequisite); its touched tests, links and budget run by hand.
For the owner: the pilot's numbers are real and match the raw files: in this emulator the connection breaks when Wi-Fi drops, as on your phone, but survives when Wi-Fi comes back, unlike your phone. Before we give up on the emulator, though, it was run with a much older Chrome (133 against your 158), with rounds half as long as on your phone, and without reading a setting that keeps mobile data on. Any of those could explain the difference, so one more emulator run fixing them is queued before the order-of-events study decides.
