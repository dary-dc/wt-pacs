state: done
started: 2026-12-25 21:39 UTC
heartbeat: 2026-12-25 21:51 UTC
by: W75L2qHt
outputs: claude/native-client-long-read c5908dd32, PR 932

## Resume

2026-12-25 21:48 UTC: 2da062ec5 docs, then the 180 s run passed, line doc. Next: gate --brief --log /tmp/wt-ledger/docs/queue/NATIVE-CLIENT-LONG-READ/gate.log, draft PR into claude/release-v0, done
2026-12-25 21:44 UTC: c86961e9b test fails today (TimedOut at 35 s); 94f267117 KEEP_ALIVE 15 s in connect, test passes. Next: ADR §The native client, docs/native/design.md row 54 (reverses 'no keep-alive' of idle-session-redial), line doc, gate, draft PR into claude/release-v0
2026-12-25 21:40 UTC: branch claude/native-client-long-read at f238db911 (release-v0). Next: failing test in client/native/src/transport.rs tests (server default idle, 35 s quiet, then ask), then KEEP_ALIVE in connect, ADR line, quinn quoted
2026-12-25 21:39 UTC: claimed. Next: the brief.

## Result

Done. `claude/native-client-long-read` `c5908dd32`, draft PR 932 into `claude/release-v0`.
Decides: the client holds its session through a read of several minutes with the server unchanged, so the keep-alive ships in the client. `KEEP_ALIVE` is 15 s in `connect`: half the 30 s idle timeout both ends default to (the smaller of the two), and Chromium's own interval.
Test `a_quiet_session_outlives_the_idle_timeout` (server defaults, 35 s quiet, then one ask) fails on `c86961e9b` with `TimedOut`, which is the mutant with the line taken out. It passes on `94f267117`. A one-off with 180 s quiet passed too (*measured*, behaviour only).
*Source* (quinn-proto 0.11.19): `Timer::KeepAlive` is armed only in `on_packet_authenticated` and sends one PING. "Only one side ... needs keep-alive enabled"; it "Must be set lower than the idle_timeout of both peers".
Phone cost is *theory*: a ping every 15 s wakes the radio while the app is open. The session should end when the app leaves the screen. Where each trial would do that is in the ADR's §The native client (a third word in `view.rs` `sessions`, sent by Compose's `onStop`, RN's AppState, Flutter's lifecycle and the window's occlusion). Not built. KEEP-ALIVE-IDLE-CELL-FIX measures the phone.
Docs: ADR §The native client. `docs/native/design.md` gets a Decided row that replaces the 12-24 "no keep-alive" (the redial stays). `reconnect-only-cases.md` §1–§3: the pause claims are corrected in place. Line doc native.md is 12 220 B.
Fixtures and limits: one cloud container, loopback, debug build. No NAT, no radio, no phone time.
Gate: `--quick --no-browser --parts native`, OK in 40 s. It skipped decode, painter and window (no ingest build, lavapipe or numpy). The product part did not run: the WASM client is not built here and nothing was installed. CI did not run.
For the owner: the desktop and phone app used to lose the connection when a reader looked at one image for more than 30 seconds. The next new image then waited for a fresh connection. Now the app sends a tiny "still here" packet every 15 seconds, the way Chrome already does, so the connection stays open while the app is in use. On a phone that packet costs some battery. The sensible next step is to stop it when the app goes to the background. That step is described but not built.
Owner decision: this reverses the 12-24 "no keep-alive" verdict (a tie there, not a loss); accept or keep the redial-only rule.
