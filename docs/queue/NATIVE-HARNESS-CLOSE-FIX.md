state: started
started: 2026-12-22 14:31 UTC
heartbeat: 2026-12-22 14:45 UTC
by: 4ZQrZsWy
outputs: claude/native-switch-harness 6b7c7a89a, PR 615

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
