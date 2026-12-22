state: done
started: 2026-12-22 01:21 UTC
heartbeat: 2026-12-22 01:36 UTC
by: rvYMiLnf
outputs: claude/native-switch-harness cf055bf29, draft PR 615

## Resume

2026-12-22 01:35 UTC: PR 615 draft open; line doc updated; gate --quick --no-browser running (log docs/queue/NATIVE-SWITCH-PHONE-HARNESS/gate.log); next: commit the log, ledger.py done
2026-12-22 01:31 UTC: phone.py + phone_test.py pushed (23 checks, mutants named); aarch64 build links libandroid; next: README §The phone, evidence page native-switch-harness.md, comment budget, PR
2026-12-22 01:28 UTC: cca75ddd6: client --network/--standby/--switch, rule events, tests pass; next: harness lab/switch-client/phone.py + fake-adb test, cross-compile (NDK at /tmp/ndk), evidence page docs/native/evidence/native-switch-harness.md
2026-12-22 01:24 UTC: Reading done; next: client --network/--standby (android_setsocknetwork, SO_MARK), --switch WHEN=CMD; harness lab/switch-client/phone.py with fake adb; NDK r27c downloading to /tmp/ndk
2026-12-22 01:21 UTC: claimed. Next: the brief.

## Result

Built on claude/native-switch-harness (cf055bf29), draft PR 615 into claude/lab-tools, unreviewed. The client gets --network (binds a socket with android_setsocknetwork), --standby (mobile kept up), --switch (runs the Wi-Fi command at a time or at a frame's first byte, on the client's own clock), and it now hears rule events. phone.py sets and settles mobile_data_always_on, runs the four conditions in seeded blocks and each round's four arms in a seeded order, reads netIds from dumpsys, reruns a fill that missed its switch once, and restores the phone on every exit.
Checked (measured here): cargo test -p switch-client 19/19; phone_test.py 24/24 against a fake adb; 12 mutants killed (5 Rust, 7 Python); the aarch64-linux-android release build (NDK r27c) links libandroid.so and imports android_setsocknetwork.
Not run: on an emulator (EMULATOR-PILOT had not passed) or a phone; cells.sh (no iproute2 here); scripts/gate.sh stopped at its prerequisite (no WASM build, wasm-pack absent), log docs/queue/NATIVE-SWITCH-PHONE-HARNESS/gate.log. Link check: the base's 3 unresolved links only. Comment budget: ok.
Theory, not checked on a phone: the client reads the default network's netId from netd's mark on a connected probe (sourced, README §The phone). The Wi-Fi that comes back has a new netId, so the move when Wi-Fi returns relies on this. A mark of 0 falls back to the address.
Not built (outside the brief's list): logcat -b events lines; the CLI's CPU time per second. Cellular presence is read before each cycle, not at the switch.
For the owner: the phone can now run the native-client comparison with one command. The tool switches Wi-Fi off and on, flips the keep-mobile-up setting, and binds each socket to a chosen network. It always puts the phone's settings back. It has only been tried against a simulated phone, so the first real sitting must check the interventions (I5–I8) before any timed round counts.
