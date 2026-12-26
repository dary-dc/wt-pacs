# NATIVE-CLIENT-LONG-READ-REVIEW: findings (2026-12-26)

Blind review (this session wrote none of the work) of `claude/native-client-long-read` at `c5908dd32` (draft PR 932 into
`claude/release-v0`), against NATIVE-CLIENT-LONG-READ's brief (`docs/queue-measure-2026-12-22.md`) and §Reviews for code.

**Verdict: no blocker.** Ready to merge: `claude/native-client-long-read`, `c5908dd32`. Not merged here (the row says so).

## The claim rerun (*measured*, behaviour only)

Fixture: a cloud container, loopback, `serve` with no flags (the server's defaults, raw QUIC), debug build, one run each.
Times are this container's and say nothing of a phone.

| tree | `a_quiet_session_outlives_the_idle_timeout` |
|---|---|
| `c5908dd32` (the tip) | ok, 35.02 s |
| `c86961e9b` (the test before the line) | FAILED: `the quiet session was lost: Some(TimedOut), Err(write ...` |

## The mutants redone

| mutant on `c5908dd32` | result | reads |
|---|---|---|
| `keep_alive_interval` line taken out | FAILED, `TimedOut` | the row's mutant, reproduced |
| `KEEP_ALIVE` 31 s (above the 30 s idle timeout) | FAILED, `TimedOut` | the test sees an interval that cannot save the session |
| `KEEP_ALIVE` 29 s (just under) | ok | expected: on loopback no ping is lost, so the test cannot tell 15 s from 29 s (m4) |

## Sources rechecked (quinn-proto 0.11.19 as the repository builds it, the patched copy under `target/`)

* `config/transport.rs:376` `max_idle_timeout: Some(VarInt(30_000))`, `:392` `keep_alive_interval: None`: hold.
* `:263–265`, verbatim: "Only one side of any given connection needs keep-alive enabled for the connection to be preserved.
  Must be set lower than the idle_timeout of both peers to be effective.": holds.
* `connection/mod.rs:2003–2008` `reset_keep_alive` sets `Timer::KeepAlive` only once established; its one caller is
  `on_packet_authenticated` (`:1946`); `:1205` the timer sends `self.ping()`. So the ADR's "armed from the last packet
  received, one PING while the peer is silent" holds (*source*).
* The server sets no idle timeout or keep-alive unless its flags are given (`server/src/transport/tuning.rs:87–88`); the
  test's `serve` passes none. RFC 9000 §10.1: "the effective value at an endpoint is computed as the minimum of the two advertised values", so 30 s with the 60 s
  recommended server timeout too: holds.
* The four trial files the theory names exist (`lab/compose-app/.../MainActivity.kt`, `lab/rn-app/App.js`,
  `lab/flutter-app/lib/main.dart`, `client/native/src/view.rs` `sessions`, `redialling`).

## Nothing outside the brief; the simpler form

Seven files. Code: one constant, one line in `connect`, one test; `view.rs`'s doc loses "an idle viewer holds no session",
now false. Docs: the ADR's §The native client (the brief's line), the design row, the line doc, and two evidence files
corrected in place with the old text struck (CLAUDE.md §Docs). No simpler form found: the constant is the whole change; a
setting would be a flag with no second value asked for. `lab/switch-client/` (the network-change arms' client) has its own
QUIC config and is untouched, so those arms' "no keep-alive" scope stays true. The cores of the three trial apps call
`sessions`, so they now ping too, which is what the brief asks.

## Gate

* CI on `c5908dd32`: `gate (product)`, `gate (native)`, `gate (lab)`, `gate-passed`, `parts`, `deploy` all success.
* Here, `scripts/gate.sh --parts native,lab --brief` on `c5908dd32`: one failure,
  `transport::server::tests::a_silent_websocket_peer_is_dropped_at_the_handshake_deadline` (series-server, a 10 s deadline
  test; the branch touches nothing under `server/`); alone it passed 3 of 3. Read as this container's load (*not shown*).
  The product part was not run: its prerequisite needs `wasm-pack`, which this container lacks and a worker does not install.
  Log: `gate.log` beside this file.
* Merged in a scratch tree onto `claude/release-v0` `2c2fc1849`: no conflict; every line doc within 12 288 bytes
  (`docs/lines/native.md` 12 220). The merged tree's `scripts/gate.sh --parts native,lab --brief`: **GATE OK in 232 s**, the server test above passing
  in it; skipped there: the steps needing pydicom/numpy/FFmpeg, netem, the ingest build, lavapipe, Xvfb (`merged-gate.log`).

## Minors (for the gathering row; none blocks)

* **m1** `docs/native/design.md` row 54 still says "no keep-alive: an idle viewer holds no session", and the new row 55 says
  it "replaces the row above". `design.md` is rewritten in place (CLAUDE.md §Docs): row 54 should lose "no keep-alive: an
  idle viewer holds no session" and keep the redial rule, row 55 then needing no "replaces".
* **m2** `docs/lines/native.md` §Merged 12-24, cut for size, lost its two evidence links (`reconnect-only-cases.md`,
  `memory-that-follows-the-device.md`); both are still reached from `docs/native/design.md`.
* **m3** `docs/defaults.md:37` still says the 30 s is "by the ADR; quinn's source not read"; this row read it
  (`config/transport.rs:376`). The client's 15 s keep-alive has no line there either.
* **m4** The test pins "a ping under 30 s" only (29 s passes); that 15 s survives one lost ping is *theory*, and the test
  adds 35 s to the native part (it needs the server's real defaults to say "the server unchanged", which the brief's
  shorter-timeout plan would not). Nothing to do unless the gate's time matters.

## For the owner, in plain words

The phone app's own network code used to let its connection die after 30 seconds of a reader just looking at a picture,
so the next picture waited for a fresh connection. It now sends a tiny "still here" packet every 15 seconds, as Chrome
does, and the connection stays up. I reran the test and broke the fix on purpose three ways; the test catches the ways
that matter. The open cost is the phone's battery: those packets wake its radio while the app is open; that is theory,
to be measured on a phone (KEEP-ALIVE-IDLE-CELL-FIX). Nothing here blocks the merge.
