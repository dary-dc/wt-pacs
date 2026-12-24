state: done
started: 2026-12-24 20:56 UTC
heartbeat: 2026-12-24 21:11 UTC
by: DAT97HvR
outputs: claude/native-first-version-phone-arm e57be3345, PR 829; ledger bba1fdb54, 7c9d7b245

## Resume

2026-12-24 21:09 UTC: e57be3345 pushed (line doc trimmed to 12282 B); draft PR 829 into claude/native-shared-switch-parts. Gate: full gate stops at prerequisites (no wasm-pack: WASM client unbuilt, not installed); running --no-browser --parts lab,native. Next: gate log to ledger, done.
2026-12-24 21:06 UTC: 8625b0d2f pushed: §5.3 names build 09deceb9c (CI 51666172183, sha256 23bf891b…303a), line doc. Fake-adb Sitting 3 run: 72 cycles exit 0; phone_rows (PR 745) reads them. Next: gate --brief to /tmp/wt-ledger/docs/queue/NATIVE-FIRST-VERSION-PHONE-ARM/gate.log, PR, done.
2026-12-24 21:00 UTC: 09deceb9c pushed: drift test (mutated: fails on plain-reconnect in either file), CI workflow switch-client-android-first-version.yml. Next: read its run's sha256 (gh api actions/workflows/switch-client-android-first-version.yml/runs), phone_rows.py (PR 745) on make-before-break rows in scratch, Sitting 3 vs fake adb, evidence note in native-migration.md §5.3, line doc, PR.
2026-12-24 20:58 UTC: branch claude/native-first-version-phone-arm at e7f5e5df7. Found: D1 (--mode reconnect --trigger os) already is first_version.py's make-before-break arm (old_stays since f5433b1d7). Next: a drift test in phone_test.py, a CI build workflow on this branch, phone_rows.py (PR 745) on D1's make-before-break rows, Sitting 3 vs fake adb.
2026-12-24 20:56 UTC: claimed. Next: the brief.

## Result

Done 2026-12-24. claude/native-first-version-phone-arm e57be3345, draft PR 829 into claude/native-shared-switch-parts.
Found (stated from the code): D1 (`--mode reconnect --trigger os`) already is the first version's make-before-break. While the old address stays, the old connection finishes what it owes (since f5433b1d7), and the reader keeps asking on it during the dial (since 8dc203456). So the brief's "D1 is a plain reconnect" does not hold, and no arm F is added. D1 keeps the meaning native-migration.md §5.3 registered (its Wi-Fi-appears rule already names make-before-break), so M3 needs no re-registration.
The gap was the build: B6 (8cf66ed85, CI 51086969229) predates 8dc203456, and its reader stops asking during the dial. The new build is 09deceb9c, CI run 51666172183, aarch64 ELF with SHA-256 23bf891b90e4a115dfc351f4550039bc27f254facc19f6d887456474f383303a. It comes from a new workflow on this branch, whose paths add client/native/**, which the old workflow leaves out. It is named in §5.3, and the B6 line of the PHONE-SHORT-SITTING page is marked superseded (ledger 7c9d7b245).
Test: phone_test.py checks that D1 and E-os have the same flags as first_version.py's make-before-break and move arms on the OS's signal. Mutated: plain-reconnect in either file makes it fail.
phone_rows.py (PR 745, dbc208b45) reads a hand-made make-before-break D1 cycle right: frame 21 asked on the old connection after Wi-Fi's return, a 160 ms wait. This is a scratch check, not committed, because PR 745 is not this branch (mbb_check.py in the row's dir).
Sitting 3's command with --arms D1,E-os against the fake adb: 72 cycles, 12 per arm and condition, all exit 0, D1's flags passed through, phone_rows reads every cycle. The client is a stub, so this is harness behaviour only and no wait from it counts.
Gate: the full gate stops at prerequisites (wasm-pack is absent, so the WASM client is unbuilt; nothing was installed). `--no-browser --parts lab,native` passed (it skips steps that need root, lavapipe or the ingest build). I ran phone_test.py, the comment budget and the line-doc size by hand: all ok (native.md is 12 282 B).
Fixtures and limits: nothing ran on a phone or the lab host. Emulation and stub behaviour only.
For the owner, in plain words: the phone test was already going to try the reconnect we plan to ship, but with an old build that stops asking for pictures while it makes the new connection. A fresh build from today's code fixes that, so the evening's test now measures what we would build.
