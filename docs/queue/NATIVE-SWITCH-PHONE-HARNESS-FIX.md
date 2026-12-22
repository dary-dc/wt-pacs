state: done
started: 2026-12-22 01:49 UTC
heartbeat: 2026-12-22 02:00 UTC
by: 71FQEGhy
outputs: claude/native-switch-harness, 33756f7cc, PR 615

## Resume

2026-12-22 01:59 UTC: B1 m1 m2 m3 m5 pushed (06f3d61b1), mutants all killed but one (noted); next: comment budget, gate log, line doc, PR 615 body, done
2026-12-22 01:55 UTC: B1 and m5 pushed (1c7436a18); next: phone.py m1 m2, phone_test m1 m2 m3, mutants, README, line doc
2026-12-22 01:50 UTC: claimed; plan is the brief's; next: B1 cpu rows in run.rs, m1/m2/m3/m5, tests, mutants, README, line doc on claude/native-switch-harness
2026-12-22 01:49 UTC: claimed. Next: the brief.

## Result

Done on `claude/native-switch-harness` `33756f7cc`, draft PR 615 (into `claude/lab-tools`) body updated; the review's B1, m1–m3, m5.
* B1: the client writes a `cpu` row each second from its start, `us=` its user+system time since the last (`getrusage(RUSAGE_SELF)`), read apart from the run so a dial does not delay it.
* m1: Wi-Fi on after every cycle; m2: a cycle without Wi-Fi the default is a `skipped` row, no client run.
* m3: a fake adb whose cellular lags the setting 4 polls, each bound arm's flags asserted; m5: `destination` and `network_of` as functions with host tests.
Measured, this container (x86_64, no phone, no emulator, no NDK): `cargo test -p switch-client` 23 passed; `phone_test.py` 32 ok, 0 FAIL.
The B1, m1, m2 tests fail on `cf055bf29`; m3's and m5's hold behaviour already right there and fail on the review's surviving mutants instead.
Mutants: 13 killed, 1 survived (the `cpu` row stamped at write rather than read, inside the test's 200 ms tolerance); named in PR 615.
Not run: the aarch64-linux-android build (no NDK here), so the Android-only code is still checked only by the original author's build; `scripts/gate.sh --quick --no-browser` stops at its prerequisite (no WASM build), log `docs/queue/NATIVE-SWITCH-PHONE-HARNESS-FIX/gate.log`.
The diff: switch-client's src, phone.py, phone_test.py, its README and docs/lines/native.md only.
For the owner: the tool that will drive the native test on your phone now records how busy the phone's processor is each second, so a slow second caused by the phone itself can be set aside rather than blamed on the network. It also turns Wi-Fi back on after every run and skips, with a note, any run where Wi-Fi did not come back. Still tried only against a pretend phone; it goes to a second review next.
