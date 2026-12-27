# Does a server restarted on the same port end the sessions its predecessor held?

A server killed and started again at once on the same port and key file: does the client learn the old session is
gone, and when? First asked of the native client on an app branch (`claude/under-page-whole-restart-unheard`,
`adeaf2ea9`, where this page's sources, cause and emulator run are written in full); this copy carries the fix to the
release and asks the same of the release's page in Chromium.

## Sources (read 2026-12-26, quoted verbatim)

quinn-proto 0.11.19, `src/config/mod.rs`, `EndpointConfig`'s `Default`, which the server used:

```rust
        let mut reset_key = [0; 64];
        rand::rng().fill_bytes(&mut reset_key);
```

`src/cid_generator.rs`, `HashedConnectionIdGenerator::new`: "Create a generator with a random key"; `from_key`:

```rust
    /// Allows [`validate`](ConnectionIdGenerator::validate) to recognize a consistent set of
    /// connection IDs across restarts
```

`src/endpoint.rs`: a short-header packet whose connection ID fails `validate` is dropped (`debug!("dropping packet with
invalid CID")`); only past that check "Send a stateless reset if possible."

RFC 9000 §10.3.2: "An endpoint that loses state can use the same method to generate a valid stateless reset token."

## The cause and the fix

*Theory, from the sources:* each server process drew its own connection-ID key and reset key, so a restarted process
drops the old session's packets as `invalid CID` and sends nothing. `server/src/transport/server.rs`
`endpoint_config_from` derives both from the TLS private key by HMAC-SHA256, each under its own label; no new setting.
*Limit:* a new key file at the restart (a certificate minted at each start, or renewed with a new key) gives new keys,
as before.

## The restart test (*measured*, behaviour only, 2026-12-26)

`client/native` `a_restarted_server_resets_its_predecessors_session` on `claude/release-v0` plus the fix: the server
on `us_cine_smoke` on loopback in its own runtime, one frame filled, the runtime dropped (nothing sent), a second server
on the same port and key file; the held session must end as a reset within 5 s. This container, one run each: the fix
passes; the mutant `EndpointConfig::default()` (both keys per process again) fails, the session still open at 5 s.

## 2026-12-26: the release's page in Chromium

### Protocol (pre-registered 2026-12-26 by SERVER-RESTART-RESET-ON-RELEASE's session, before the counted run)

*Decides* whether the fix is offered to the release for browsers too. Outcomes: the page waits without the fix and not
with it → offered for browsers; the page notices as early without it → the PR says it serves the native client only,
and the owner decides whether it goes in now; the page waits even with it → the page says why, and a fix row follows.

*Fixture:* the release's page (`client/viewer`, the TypeScript client) from `claude/server-restart-reset`, headless
Chromium 159.0.8154.112 (Playwright's, SwiftShader), `server/dev-server.py`, and the release's `series-server` built
twice from this branch: `keyed` (the fix) and `per-process` (`EndpointConfig::default()` in `build_endpoint`, as
before the fix). One container, 4 cores, loopback. The series: 24 frames of the `g2048` HTJ2K fixture
(`lab/scripts/gen_htj2k_fixtures.sh g2048`, 2048×2048, 16-bit, 157 MB packed), large enough that a fill lasts seconds.
A fresh certificate and key per visit, kept for the restart. ICMP port-unreachable is dropped on `lo` for the whole
run (`iptables -A OUTPUT -o lo -p icmp --icmp-type port-unreachable -j DROP`): without it, the page's first packet to the
dead port in the 7 ms gap comes back as `ECONNREFUSED` and Chromium closes the session at 1 ms in either arm (pilot,
not counted), which a path with a round trip does not give.

*Harness:* `lab/server-restart/page.mjs`, 3 rounds, both states × both arms in one seeded order (seed 26); each visit
`SIGKILL`s the server and starts the same binary again on the same port and files once it has exited.

* `fill`: `?preset=whole-series`, killed once 2 frames are received; read the session's close and the fill whole
  (all 24 received), from the kill.
* `rest`: `?preset=on-demand`, frame 1 received, 5 s idle, killed; 1 s after the restart a step (ArrowRight) asks
  frame 2; read the step's wait (to `received 2`) and the session's close.

The close and its reason come from Chromium's net log (`QUIC_SESSION_CLOSED`, kept as `closes.json`; the log itself
deleted), the received count from the page's `#status`, the restarted server's `sending stateless reset` and
`dropping packet with invalid CID` counted from its debug log.

*Predictions* (theory, after a one-round pilot that is not counted): `rest`: `keyed` resets at the step's ask, the
step within 1 s; `per-process` drops the ask, and the step waits for the downloader's stall watchdog (3 s,
`client/transport/downloader.js` `deadlines.stallMs`) and a re-dial, about 3–4 s. `fill`: both arms whole within about
the same time, since the stall watchdog re-dials `per-process` at about 3 s and `keyed`'s reset waits for a client
packet that reaches the new server (about 3 s in the pilot). *Refuted* if `rest` `keyed` steps no faster than
`per-process`, or if `fill` `keyed` is whole more than 1 s before `per-process` in the medians.

### Results (*measured*, behaviour and order; times only between the arms interleaved here)

Run at `7e4d6690f` (the protocol pushed in that commit, before the run), seed 26, 12 visits, no miss. Rows, each
visit's `#status` changes, its net log closes and both servers' logs:
[`server-restart/chromium-2026-12-26/`](server-restart/chromium-2026-12-26/) (`rows.jsonl`). Milliseconds from the kill;
the restarted server was up 6–10 ms after it in every visit.

| state | arm | the reader's wait (`rest`: the step; `fill`: whole) | the old session closed, as Chromium logged it | restarted server |
| --- | --- | --- | --- | --- |
| `rest` | `keyed` | 423, 428, 525 | 1012–1013, `Received stateless reset.` (at the step's ask) | 1 reset sent each |
| `rest` | `per-process` | 3473, 3475, 3486 | 6015, `WebTransportState::ERROR reached but the connection still open` | 8–9 `invalid CID`, no reset |
| `fill` | `keyed` | 2546, 2972, 5826 | 27, 55, 3006, `Received stateless reset.` | 1 reset sent each |
| `fill` | `per-process` | 5920, 6032, 10479 | 5022–5036, the same `ERROR` | 44–73 `invalid CID`, no reset |

* **At rest**, the fix ends the old session at the step's own ask, and the frame arrives in about half a second. Without
  it the ask is dropped and the step waits for the downloader's 3 s stall watchdog and a re-dial: 3.5 s, 3 of 3.
* **In a fill**, the fix's reset came at 27 and 55 ms in two rounds and the fill was whole at 2.5–3.0 s; without it, the
  watchdog's re-dial at about 3 s and whole at 5.9–6.0 s. The prediction that both arms fill alike is **refuted**:
  `keyed`'s median is 3.1 s earlier.
* **Where the fix waits too:** `fill` `keyed` round 2 had its reset only at 3006 ms, the watchdog's moment, and was whole
  at 5.8 s, as `per-process` is. *Derived:* the client's packets after the kill fell in the 9 ms before the new process
  bound, dropped with the ICMP, and nothing more reached the new server until the watchdog acted. This is the case the
  native client's review found (no client packet after the restart), and the page's bound on it is the watchdog's 3 s.
* *Not explained:* `fill` `per-process` round 2's last five frames arrived about 1 s apart, whole at 10.5 s.

**Verdict** (scope: headless Chromium 159 on loopback in one 4-core container, the release's page and TypeScript
client, a `SIGKILL` and an immediate restart on the same port and key file, ICMP unreachable dropped; behaviour and
order, no phone's or network's time): the page waits without the fix and not with it, in 5 of 6 rounds. Without it, a
restart costs a reader the stall watchdog's 3 s at their next step, and about 3 s of a fill. With it, a step waits
about half a second. In one fill round it waited 3 s, because no packet reached the new server sooner. The fix is
offered to the release for browsers as well as for the native client.

*For the owner, in plain words:* when the server restarts, the viewer in a browser used to notice only through its own
3-second "nothing heard" timer, so a reader's next click waited about 3.5 seconds and a download in progress lost about
3 seconds. With the server's connection keys taken from its certificate key, the restarted server tells the browser at
once that the old connection is over, and the next click shows its frame in about half a second. In one of three
downloads the browser sent nothing to the new server in time, and it still waited the 3 seconds. This holds while the
certificate's key file stays the same across the restart.
