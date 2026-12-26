# IOS-SHELL-SERVER-LOST-REVIEW: findings (2026-12-26)

Reviewed blind: `claude/ios-shell-server-lost` at `377cef9ac` (PR 989) against its parent
`claude/app-client-without-webtransport` at `c97fdedb3` (the merge base: the merge is a fast-forward).

## The cause, read from the kept logs (*measured*, CI's macOS runner, iOS 18.6 and 26.2 simulators, behaviour only)

* Run 51949416540 (`edb10b233`), `host/served.log`: the series' server (pid 6272) alive and bound to UDP 4433 at all 25
  checkpoints; its only socket is UDP 4433, no TCP listener. `server.out` logs no session after 13:09:20 but its abort
  and, at 13:43, its shutdown signal.
* `host/relay.log`: session 8 opened 1798290558.701, "no QUIC answer in 1s: network 0 goes over TCP" at .967 (1 s after
  `lab/loopback-relay/src/lib.rs` lines 172–186 dial), then sessions 8 to 4 860 `Connection refused (os error 61)`: 4 853
  lines, recounted. The server logged that handshake as "aborted by the peer ... during handshake" at 13:09:20.010,
  1.3 s after the relay's open: the QUIC answer came, late.
* The two runs of the finding (51921662678, 51926435707, rows on the parent) show the same line in their `relay.log`
  (sessions 3 and 8), so the cause read in the third run is the cause of the first two.

## The case fails on the parent (rerun here: Linux cloud container, root, cargo 1.100.1, node 22.24.0)

`lab/viewer-shell/serve_checks.sh`, series-server and loopback-relay built `--release` from `377cef9ac`:

| `serve.sh` | check | result |
| --- | --- | --- |
| the fix | as committed | 8 frames, exit 0 |
| the parent's (`c97fdedb3`) | as committed | 0 frames, closed 1006, exit 1 |
| the fix | the `iptables -I` removed (no drop) | 8 frames over QUIC, exit 1 (no `over TCP`) |
| the parent's | the `"frames":8` clause cut | exit 0: that clause is what fails the parent |

## The macOS run at the fix (run 51957011027, `82a5268fb`; jobs series, relay-falls-to-tcp, ios all success)

Rows recounted: 12 of 12 check visits `exact: 56` of `n: 56`, `errors: 0`; 6 of 6 returns asked frame 28 and painted.
`relay.log`: one miss (session 4), sessions 4 to 20 "over the server's WebSocket". Scope as the page says: one run,
three rounds, simulators, behaviour only.

## Nothing else changed

The diff: a new workflow (`push` to its branch only, `contents: read`, actions pinned), `ios/run.sh` (logging only),
`serve.sh` (`--websocket` on every link; `fallback` keeps `--allow-origin`), `serve_checks.sh`, the evidence page, the
line doc. `scripts/comment_budget.sh` ok; every line doc under 12 288 bytes (`app.md` 9 414). The simpler form: one
flag moved, a flag set removed; the relay's own rule is RELAY-MISS-REMEMBERED.

## Minors (none blocks; for the gathering row)

* m1. `viewer-without-socket.md` §The server lost: "the session before it ended with `rtt_us=4075210`". By the server's
  log that RTT closed at 13:08:05, relay session 4's end; session 7, the one before 8, closed at 13:08:39 with
  `rtt_us=658`. The loaded host (*theory*) still rests on session 4 and on session 8's 1.3 s handshake. The same words
  are in RELAY-MISS-REMEMBERED's brief.
* m2. `android/run.sh`, `ios/lean.sh` and `android/udp_dropped.sh` source the same `serve.sh`: the WebSocket now also
  listens on their `ws`/`port` links. Not rerun (*theory*: the relay's path is the one the iOS run carried;
  `udp_dropped.sh` uses `fallback`, unchanged).

## Gate

`scripts/gate.sh --quick --no-browser` here stops at its prerequisites (no WASM client built; not installed, by rule):
`gate.log` beside this file. CI's gate does not run on a PR into this branch.

ready to merge: claude/ios-shell-server-lost, 377cef9ac
