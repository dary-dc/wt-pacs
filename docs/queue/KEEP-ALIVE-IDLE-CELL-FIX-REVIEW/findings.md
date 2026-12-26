# KEEP-ALIVE-IDLE-CELL-FIX-REVIEW: findings

Blind review, 2026-12-26, of `claude/keep-alive-idle-cell` at `bbac7615d` (draft PR 917 into `claude/release-v0`)
against KEEP-ALIVE-IDLE-CELL-FIX's brief (`docs/queue-measure-2026-12-22.md`) and its plan. The reviewer wrote none of it.
Labels: *source* (a line quoted), *measured* (a run, rows cited), *derived*, *theory*.

**Verdict: no blocker. Ready to merge: `claude/keep-alive-idle-cell`, `bbac7615d`.** Four minors, for the minors' row;
m1 is acted on now (one clause added to NATIVE-IDLE-PHONE-TOOLS's plan).

## 1. Each client's ping claim, traced

* **Chromium pings every 15 s while a stream is open.** *Source*, `google/quiche` `211fce416`, fetched 2026-12-26:
  `quic/core/quic_ping_manager.cc` `UpdateDeadlines`: "// Clients send 15s PINGs to avoid NATs from timing out." then
  `keep_alive_deadline_ = now + keep_alive_timeout_;`, reached only past `if (!should_keep_alive) { ... return; }` and
  for `Perspective::IS_CLIENT`; `quic_ping_manager.h`: `QuicTime::Delta keep_alive_timeout_ =
  QuicTime::Delta::FromSeconds(kPingTimeoutSecs);`; `quic_constants.h`: `inline constexpr int64_t kPingTimeoutSecs = 15;  // 15 secs.`;
  `quic/core/http/quic_spdy_session.cc`: `return GetNumActiveStreams() + pending_streams_size() > 0;`. All four as the
  page quotes them.
* **The link from QUICHE to Chrome's WebTransport (m2: the page does not cite it).** *Source*, `chromium/chromium` main,
  fetched 2026-12-26: `net/quic/dedicated_web_transport_http3_client.cc`, the WebTransport client's own connection,
  `connection->set_keep_alive_ping_timeout(quic::QuicTime::Delta::FromMicroseconds(quic_context_->params()->ping_timeout.InMicroseconds()));`,
  its session `class DedicatedWebTransportHttp3ClientSession : public quic::QuicSpdyClientSession`; `net/quic/quic_context.h`:
  "// Specifies the keep-alive ping timeout used while a session has open streams." `base::TimeDelta ping_timeout =
  base::Seconds(quic::kPingTimeoutSecs);`. *Derived:* Chrome's WebTransport takes QUICHE's 15 s by default and the
  spdy session's stream rule, so the page's derivation holds; the value is a Chrome parameter a configuration can change,
  which is the ADR's "Do not lean on the 15 s".
* **The native client does not ping.** *Source*, `client/native/src/transport.rs` at `bbac7615d`: `let mut transport =
  quinn::TransportConfig::default();`, then only the two receive windows; quinn-proto 0.11.19 (the `Cargo.lock` pin)
  `config/transport.rs`: `max_idle_timeout: Some(VarInt(30_000)),`, `keep_alive_interval: None,`.
* **quinn's keep-alive waits on what it receives.** *Source*, quinn-proto 0.11.19 `connection/mod.rs`:
  `fn on_packet_authenticated` calls `self.reset_keep_alive(now);` (line 1946). The page's "moot for Chromium" holds.
* **Safari**: said not known. Correct.

## 2. The Chromium hold, recomputed and rerun

The six committed rows give the ADR's table exactly (45 s 3 of 3 alive, 180 s 2 of 2, the 5 s control dead at 4 009 ms).
`lab/scripts/idle_hold.mjs` read: alive means frame 1 arrived after the silence on the same session; the server sends
nothing idle (no timer in `server/src` outside tests). *Measured* here, behaviour only (one cloud container, loopback,
headless Chromium 159.0.8154.112, `series-server` built at `bbac7615d`, `us_cine_smoke`, one session a row, in this order):

| server idle timeout | hold | alive | closed at |
| --- | --- | --- | --- |
| 10 s | 45 s | no | 9 060 ms |
| 30 s (no flag) | 45 s | yes | — |
| 20 s | 45 s | yes | — |
| 30 s (no flag) | 180 s | yes | — |
| 10 s | 45 s | no | 9 011 ms |

Rows: `chromium-hold-rerun-2026-12-26.jsonl` beside this file. *Derived*, behaviour only: Chromium sends something
more often than every 20 s and less often than every 10 s while silent, which brackets QUICHE's 15 s; the tool reads a
death at a timeout between the control's 5 s and the deployed 30 s. Both dead rows close about 1 s before the server's
timeout (4.0 s at 5 s, 9.0–9.1 s at 10 s), Chromium's side; not traced, it changes no claim.
m4: the brief asked the hold "by §CI machines" if a runner could give it; it ran in a container and says so. Behaviour
needs no runner, so no action.

## 3. The cell's arms reach a client that redials

Both arms run the Compose app's core, which spawns `native_client::view::sessions` (`lab/compose-app/core/src/lib.rs`
line 130); `sessions` dials again only "once the want, which names frames not held, is not empty: an idle viewer holds no
session". The idle visit (`Visit.kt`, kind `idle`) asks frame 0 alone and then `next(mid)`. Arm **b**'s one line is
`idle-session-redial.yml`'s `sed` after `transport.receive_window(...)` in `connect`, which both `dial` and
`dial_bounded` reach, guarded by `grep -q keep_alive_interval`. So **a** redials on the ask and **b** never ends. Yes.
The page was rewritten before any run (no rows under it); its decision, outcomes, predictions and rule agree.

* **m1 (acted on).** §5 says the APKs are built "as `.github/workflows/idle-session-redial.yml` builds them, for arm64",
  but that workflow builds `x86_64-linux-android` only. The arm64 recipe exists in `app-shell-phone-cell.yml` (its
  `decoders-arm64.sh` and `arm64-v8a:aarch64` loop). It is a fourth need of §5; added to NATIVE-IDLE-PHONE-TOOLS's plan.
* **m3.** §4 **b**: "a ping each way every 10 s" — quinn's keep-alive is the client's PING, answered by the server's ACK,
  not a second PING (the server's flag is unset); and "30–63 s of the 60 ... capped by the idle" exceeds its own cap.
  *Derived:* with a 10 s interval and a 5–10.5 s tail the band is 30–60 s; at the top the radio never idles.

## 4. Nothing outside the brief; the tree

The diff against `claude/release-v0` is the page, its rows, `idle_hold.mjs`, an ADR section, one design line and the
line doc; cell K and `hS` were added and removed on the branch (no trace left in `lab/phone/`). The ledger page's §10,
§17 and plain words are corrected in place, dated (`a315ac21e`). Merged onto `claude/release-v0` `2c2fc1849` in a
scratch tree: no conflict, every line doc under 12 288 bytes, comment budget ok. CI on `bbac7615d`: gate (lab), gate
(product), deploy, parts, gate-passed, all success. The full gate was not run here.
The worker's own minor stands: `--keep-alive-interval-ms`'s help, "A browser has no such knob, so this is the only
lever", is too strong given Chromium's ping.
