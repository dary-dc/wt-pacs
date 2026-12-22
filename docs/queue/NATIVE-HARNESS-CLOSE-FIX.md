state: done
started: 2026-12-22 14:31 UTC
heartbeat: 2026-12-22 14:52 UTC
by: 4ZQrZsWy
outputs: claude/native-switch-harness 8cf66ed85, draft PR 615

## Plan
Decides: nothing new; ports a known fix. On `claude/native-switch-harness`, `--mode reconnect` closes the old connection before it dials (run.rs:267), so a switch whose old address stays (Wi-Fi appears beside mobile) breaks before it makes.
1. Test first: port NATIVE-SWITCH-EMULATED's test (`a_reconnect_beside_a_live_old_path_lets_the_old_connection_finish`, `Signal::Appears`) to this branch; run it on 33756f7cc and record that it fails.
2. Fix: port 3cf8ed38b's make-before-break (old connection kept on its own endpoint while it owes answers, closed once paid; `still_assigned` decides "old stays" on the OS trigger), adapted to this branch's `Path`/`NetId` binding and cpu rows. Simplest form: same shape as the emulated branch, nothing more.
3. Check: `cargo test -p switch-client` green; the new test fails on two named mutants (close-before-dial restored; old closed at once).
4. CI: a new workflow on this branch only (push to it, contents: read, actions pinned as gate.yml) builds `aarch64-linux-android` with the NDK and prints the binary's sha256; the checksum and run id go in PR 615 and the Result.
5. Line doc, PR 615 body, ledger done.

## Resume

2026-12-22 14:45 UTC: 6b7c7a89a: still_assigned's host test; mutants M1-M4 killed by the new run test, still_assigned true/false killed. Next: CI run (switch-client-android) sha256, gate --quick --no-browser log, PR 615 body, line doc, done
2026-12-22 14:43 UTC: f5433b1d7: fix + close row + CI workflow pushed; cargo test -p switch-client 24 passed, new test 8/8. Next: read CI run of switch-client-android (gh api repos/dary-dc/wt-pacs/actions/runs?branch=claude/native-switch-harness), mutants M1 close-before-dial restored, M2 old closed at once, M3 kept frames asked again; PR 615 body, line doc, done
2026-12-22 14:36 UTC: 4d12ed89b: the test, ported from 3cf8ed38b, fails on 33756f7cc's code (frame 6 owed at the dial not whole before conn=0 closed). Next: port the make-before-break fix into run.rs (adapted to Path/NetId), cargo test -p switch-client (from lab/), mutants, then the CI workflow .github/workflows/switch-client-android.yml (written, uncommitted)
2026-12-22 14:31 UTC: claimed. Next: the brief.

## Result

Done on `claude/native-switch-harness` `8cf66ed85`, draft PR 615 (into `claude/lab-tools`) body updated.
* Fault: at `33756f7cc` `--mode reconnect` closed the old connection before it dialled (`run.rs:267`). Ported `claude/native-switch-emulated` `3cf8ed38b`'s fix: while the old address stays (`still_assigned`), the new connection dials from its own endpoint, the old keeps what it owes at the dial and closes once those frames are whole; the rest is asked on the new one. New rows `keep`, `close`.
* Test first: `a_reconnect_beside_a_live_old_path_lets_the_old_connection_finish`, committed alone at `4d12ed89b`, fails there (frame 6 owed at the dial, conn 0 closed 1 ms later). One change from the ported test: its close time also takes the client's own `close` row, because `closed` alone flaked 3 in 6 (the run can end before the old connection's close event is read).
* Measured, this container (x86_64 loopback, no phone, no emulator): `cargo test -p switch-client` 25 passed; the new test passed 8 of 8 runs in a row.
* Mutants, all killed: close-before-dial restored; old closed at once; kept frames asked again; fill keeps nothing; `still_assigned` always true or always false (its new host test). No test covers the OS trigger passing `still_assigned`, because loopback has no netlink.
* CI: new `.github/workflows/switch-client-android.yml` (push to this branch only, contents: read, pinned actions). It used the runner's NDK 27.3.13750724, where the README's own build used r27c, and Rust 1.97.0. Runs 51086276713 (`6b7c7a89a`) and 51086969229 (`8cf66ed85`) gave the same sha256 `e96136e54dfcdffeef325c09e7991f0885ac90e060b3001fa232a6d6e7a9a5e1`; the binary needs `libandroid.so` and imports `android_setsocknetwork`.
* Not run: an emulator or a phone. `scripts/gate.sh --quick --no-browser` stops at its prerequisite (no WASM build); log `docs/queue/NATIVE-HARNESS-CLOSE-FIX/gate.log`. NATIVE-HARNESS-CLOSE-FIX-REVIEW next.
For the owner: when Wi-Fi appears beside mobile data, the phone test tool no longer drops its old connection before the new one is open. The old connection finishes the pictures it was already sending, then closes. This is the same fix the emulator run needed. The phone build is now made by GitHub with a fixed checksum, so you can check that the program on the phone is this one.
