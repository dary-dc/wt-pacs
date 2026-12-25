state: done
started: 2026-12-25 21:36 UTC
heartbeat: 2026-12-25 21:55 UTC
by: YdC6RjpP
outputs: claude/native-change-on-apple-send-error, 963d6ff31, PR 934

## Resume

2026-12-25 21:55 UTC: results pushed; next: scratch merge onto claude/native-change-on-apple + line-doc size, draft PR, done
2026-12-25 21:53 UTC: waiting on CI run 51852222729 (f15e61609); gate --quick stops at its prerequisites here (no WASM pkg, no wasm32 target: not installed, named); next: rows into lab/native-change-on-apple/rows/send-error-macos-{15,26}/, results section, line doc, PR into claude/native-change-on-apple
2026-12-25 21:42 UTC: page section pre-registered at 61b20bb91; code+workflow at f15e61609, CI run 51852222729 started; next: wait on it (gh api repos/dary-dc/wt-pacs/actions/runs/51852222729), gate --quick, download artifacts into lab/native-change-on-apple/rows/send-error-macos-{15,26}/, results section
2026-12-25 21:38 UTC: branch claude/native-change-on-apple-send-error made at 4c498a1b2; next: the page's pre-registered section, then --watch (route -n monitor) + run.rs test + a new workflow file, then the CI run
2026-12-25 21:36 UTC: claimed. Next: the brief.

## Result

Done. Draft PR 934 (`claude/native-change-on-apple-send-error` at `963d6ff31`, into `claude/native-change-on-apple`). Pre-registered at `61b20bb91`; CI run 51852222729 at `f15e61609`, macos-15 and macos-26, 28 rounds each, seed 1225, none voided.
Measured: controls 12/12 `done` 64/64, 1.024. Under `loss` on `--trigger stall`: migrate 6/6 and reconnect 6/6 `done` 64/64 at 1.025 bytes in per byte needed, migrate on one connection, reconnect on two, one change each, on the failed send. The check under `os` acted on nothing (17/64, timeout). The path monitor stayed silent again.
The cut's clock (the M1 finding): `route -n monitor` through `--watch` gave `RTM_DELADDR` in all 16 `loss` rounds of each runner, 23–68 ms into the `ifconfig` command. The failed send came within one pace of it, the act under 1 ms after that, the next frame whole 1.4–7 ms later (two 71 ms rounds waited for the next paced ask). No arm-to-arm time difference on loopback.
Code: `--watch` (logged lines, never acted on); tests for a monitor word on a changed source making one change (m1) and for a watch line moving nothing, both mutants killed; switch-client 30 tests pass.
Verdict (fixture: loopback, a deleted `feth` address, macOS not iOS): migrate on the failed send, reconnect its fallback.
Not run: `scripts/gate.sh` here stops at its prerequisites (no WASM package or wasm32 target, not installed); CI's gate did not run (the PR is not into the release).
For the owner: when the test Mac's address vanishes, the system refuses our app's next packet. Reacting to that refusal, both of our ways delivered every image whole with no extra data. Moving the existing connection (migrate) needs one connection instead of two, so build it first. This is not an iPhone, and a Wi-Fi that goes quiet without losing its address was not tested.
