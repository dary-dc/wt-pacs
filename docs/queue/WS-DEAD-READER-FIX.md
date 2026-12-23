state: done
started: 2026-12-23 20:36 UTC
heartbeat: 2026-12-23 21:35 UTC
by: jF2DfDAp
outputs: claude/ws-dead-reader 8f83250c5, PR 779; claude/ws-dead-reader-run bd9fa1ced (run 51433431063)

## Resume

2026-12-23 21:23 UTC: waiting on run 51433431063 job 'hold clean fix' (started 20:45, ~50 min expected); PR 779 at ae82640de
2026-12-23 21:04 UTC: waiting on run 51433431063 job 'hold clean fix' (started 20:45); PR 779 at ae82640de
2026-12-23 20:54 UTC: still waiting on run 51433431063 (visits job running); PR 779 at ae82640de; next as below
2026-12-23 20:44 UTC: PR 779 draft (claude/ws-dead-reader ae82640de, line doc in); fix row for the nginx path appended (WS-TUNNEL-DEAD-READER-FIX); waiting on run 51433431063 (ws-dead-reader, claude/ws-dead-reader-run): then gh api artifacts 'rows hold clean fix' -> lab/load-by-transport/rows/fix/, summary, §7 dated section, design line
2026-12-23 20:42 UTC: run 51433431063 (workflow ws-dead-reader) on claude/ws-dead-reader-run 68e2b2eb6, page §A4 at 52349e82d; fix claude/ws-dead-reader 399b46138; next: gate (wasm pkg missing: client/transport/wasm/build.sh), then on run end download artifact 'rows hold clean fix', commit rows, §7 rerun section
2026-12-23 20:40 UTC: fix pushed claude/ws-dead-reader 399b46138 (test mutated: killed); next: gate, then run branch claude/ws-dead-reader-run from claude/native-load-run + cherry-pick, plan.json mode for hold clean --arms WS,WT --rounds 6
2026-12-23 20:37 UTC: claimed 20:36; branch claude/ws-dead-reader from release-v0 f893d7743 (not pushed yet); next: TCP_USER_TIMEOUT 30 s on the WS listener in websocket.rs bind(), banner read-back, test, then the vanished cell from claude/native-load-run's lab/load-by-transport
2026-12-23 20:36 UTC: claimed. Next: the brief.

## Result

Done. `TCP_USER_TIMEOUT` 30 s, set once on the WebSocket's listener (`server/src/transport/websocket.rs`), no flag; each accepted socket inherits it (Linux v6.12 `sock_copy` copies the listener's whole socket; nothing on the accept path resets `icsk_user_timeout`). The keep-alive's probe count goes, since the user timeout now decides when a silent peer is dropped. The banner prints `ws_user_timeout_ms=`. PR 779 (draft, into `claude/release-v0`), `claude/ws-dead-reader` at `8f83250c5`.
Test `an_accepted_websocket_socket_carries_the_user_timeout` reads the option back from an accepted socket. With the `setsockopt` removed it fails (None, not 30 s).
Rerun, pre-registered §A4 at `52349e82d`, run 51433431063 on `claude/ws-dead-reader-run` `bd9fa1ced` (rows `lab/load-by-transport/rows/fix/`; one ubuntu-24.04 runner, clean link, N = 16, 6 rounds, nothing saturated). *Measured*: WS vanished places all back in 30.7–31.0 s (before: all held at 120 s). WT 30.0–30.2 s. Killed, reconnect and idle unchanged. F1–F4 hold.
Not run: the full gate. It stops at its prerequisites here (no wasm-pack, and installing it is not a worker's step), and no CI gate runs for a PR into `claude/release-v0`. `cargo test --all-features` and the comment budget pass.
Found: behind nginx the server's peer is nginx, so this fix does not reach a reader there. By nginx's source (*theory*) an idle reader that vanishes holds its place up to 1 h. The fix row WS-TUNNEL-DEAD-READER-FIX and its review are appended.
For the owner: when a reader's network disappeared, the WebSocket door kept that reader's seat for 15 minutes or so. Now it frees the seat after 30 seconds, as the QUIC door already did. This was measured: 31 seconds, every time. Behind nginx the same problem remains, and it has its own row.
