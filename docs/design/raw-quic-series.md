# How the app's relay names its series: a proposal

*Written 2026-12-26 for the owner's approval; read, not run. Code read at `claude/release-v0` `2c2fc1849`; `wtransport`
0.7.2 as `scripts/patch_crate.sh` builds it, `quinn-proto` 0.11.19, `rustls` 0.23.46 (the lock's). Every claim is labelled
**source** (quoted or read at a line), **measured** (with its fixture), **derived** or **theory**.*

**The decision.** The smallest server change that lets the app's relay open a series under `--root`, which the
deployment runs. **Recommended: none.** The relay dials the server's WebTransport from its own Rust, with the page's
address as the session's path, exactly as a browser does; `--raw-quic` stays off. The cost is a few bytes per frame and
nothing measurable in time (below). The raw QUIC path then has no planned user, which is the owner's to settle (§4).

## 1. What the server does today, by line

* **WebTransport** (`server/src/transport/server.rs`, `handle_incoming`, 381–452). The handshake's ALPN is read (383–389).
  The session request then brings the `Origin` and the `:authority`, checked first (402–406, the rule of
  `docs/WIRE.md` §Which pages may dial), and the **path with its query**, the session's address (407). From the
  address: the series (`store_for`, 408, refusals 1 to 5 of §Refusing a series), the exact series (`?exact=`, 409),
  the opening ask (`?ask=fill:A-B`, 421). A refusal is an accepted session closed with the code and reason (414–415).
* **Raw QUIC** (`wt-pacs/1`, offered only under `--raw-quic`, 332–334). The handshake alone; `serve_raw` (456–471)
  calls `store_for("")`, so under `--root` every raw session is closed code 1, `bad series name` (test
  `under_root_a_raw_session_is_refused_as_a_bad_series_name`). It reads no exact series and no opening ask.
* **No token exists.** The only thing a session shows is its `Origin`, and `docs/WIRE.md` says of it: "It is not
  authentication: any program that is not a browser can send whatever `Origin` it likes, or none." Who may open a
  series is not designed (`docs/adr/serving-by-uid.md` §9 item 6). So each way below is judged by where a future
  token would ride, not by a check that exists.
* **No 0-RTT.** The server's TLS configuration is `wtransport`'s `build_default_tls_config` (`tls.rs:635–658`), which
  leaves `max_early_data_size` at rustls's default; rustls: "Early data is disabled if
  [`ServerConfig::max_early_data_size`] is zero (the default)" (`server_conn.rs:724`); quinn: "If `max_early_data_size`
  is not set to `u32::MAX`, the server will not be able to accept incoming 0-RTT data" (`crypto/rustls.rs:435`).
  `docs/ARCHITECTURE.md` §Early SETTINGS: "early data stays off". No way below is exposed to replay today.

## 2. The ways, simplest first

| | server lines | a proxy or balancer in front | what the page and the records keep | 0-RTT's replay, if turned on | how it is refused |
| --- | --- | --- | --- | --- | --- |
| **(a) WebTransport from the relay's Rust** | **0**; `--raw-quic` stays off; the relay's dial and stream types move to `wtransport` | the same as a browser's session: ALPN `h3`, the path inside HTTP/3 | everything: the page's address whole (series, `digest`, `exact`, `ask`), logged by the server as a browser's is | the CONNECT is an HTTP request: RFC 8470's rules, the server's to apply | the same close codes 1 to 5; a Rust client reads them (§3) |
| (b) the first message on a raw stream | about 20 (theory): a FoD message holding the address, read in `serve_raw` before `store_for`, its exact and ask; `--raw-quic` on in the deployment; the raw path's ~40 lines kept; the relay's write of the opening ask becomes the address message | ALPN `wt-pacs/1`; an HTTP/3 proxy has no route for it | the same, if the message carries the address whole | the first message replayable; the read is idempotent, the admission place is not | the same close codes |
| (c) HTTP/3 with a plain request | hundreds (theory): an HTTP/3 request handler and a new mapping of the frames | the path, as for (a) | the address | RFC 8470, as (a) | an HTTP status, which a page cannot read through the relay without a mapping of its own |
| (d) the name at the handshake (ALPN or SNI) | a patched rustls server choice (theory) | the name itself, in the clear | the name only, no query | n/a | the handshake fails, no code |

**(d) is ruled out on a sourced hard constraint: the series' name would travel readable by anyone on the path.** RFC
9001 §5.2: "Initial packets apply the packet protection process, but use a secret derived from the Destination
Connection ID field from the client's first Initial packet"; §7: "Initial packets are not protected with a secret key".
The ClientHello, with its ALPN and SNI, rides those packets (*derived*), and a coded UID names a patient's study.

**(c) is ruled out by its cost, not a hard constraint.** RFC 9114 §6.1: "All client-initiated bidirectional streams are
used for HTTP requests and responses." A plain request cannot be followed by the server's own frame streams, so the
frames would ride a response body (one stream for the whole series, unlike the product's stream per frame) or need an
extension, which is WebTransport (a).

**(b) is what `docs/app/decision.md` §7 proposed** ("on raw QUIC as the first message, one new FoD message holding that
string as the page wrote it"). It works, at about 20 server lines and a second protocol path kept in the deployment.
It is the fallback if (a) were found to cost something that matters.

## 3. What (a) costs, weighed as fairly as the others

* **Time: a tie, measured on one shared stream; per frame, theory.** `docs/client/evidence/native-client-wire-parity.md` (run 2026-10-28) put a Rust
  WebTransport client (`lab/window-harness`, `wtransport` 0.7) against the raw client on one server: fill time raw ÷
  WebTransport 1.0004 at 20 Mbit and 1.0023 at 50; a cold fill's first frame +0.6 and +1.1 ms, inside both arms' A/A
  ranges. *Fixtures:* one 4-vCPU container, a shaped relay at 80 ms round trip, 20 and 50 Mbit, one series of 24 frames
  of 500–630 kB (13.2 MB), `stream_mode=shared` (one stream for the series), no decode; nothing claimed past ~150 Mbit,
  on a phone, or on loss. The product sends a stream per frame (`docs/WIRE.md`, since 2026-12-11), and per-frame was
  not measured: its tie is *theory* (one 3-byte header read and one stream hand-off per frame against an 80 ms round
  trip); test 4 below, or a per-frame rerun of the parity rig, measures it.
* **Why it ties (source).** `wtransport`'s client waits for the server's SETTINGS before its CONNECT
  (`endpoint.rs:306`, `driver.accept_settings().await`), and this server sends them in its handshake flight (the
  patch of `docs/ARCHITECTURE.md` §Early SETTINGS), so the CONNECT with `?ask=` rides the client's first 1-RTT flight,
  the flight a raw client's first message rides. Against a server without that patch the CONNECT would wait one
  more round trip (*theory*); the relay dials only ours.
* **Bytes as sent per byte needed (derived).** Each server stream carries a 3-byte header (`0x54` is a 2-byte varint,
  the session id `0` one byte; `docs/WIRE.md` §The raw QUIC mapping), so a 20 kB frame costs 1.00015×, a 500 kB frame
  1.000006×. Once a session: SETTINGS both ways and the CONNECT and its 200, of the order of 300 bytes (*theory*, not
  counted on the wire): 1.00002× over the 13.2 MB series above, about 1.015× over a single 20 kB frame.
* **Per byte, the same code (source).** After the header, `wtransport`'s `RecvStream` is a newtype over quinn's
  (`stream.rs:125`, `driver/streams/mod.rs:157`), so the relay's reads cost what they cost on raw QUIC.
* **What the app ships.** The relay already links `wtransport` 0.7 (`lab/loopback-relay/Cargo.toml`); its HTTP/3
  client and `wtransport-proto` come with the dial. The size added is **not measured**: the follow-up's first check.
* **What it ties the app to.** The patched HTTP/3 layer stays while the app uses it. `docs/app/decision.md` §7 removes
  that layer only "at the web viewer's retirement", and the owner keeps the web viewer as the way back, so nothing is
  lost now; if that day comes, (b) is built then, not before (CLAUDE.md: "Do not build for a future that may not arrive").
* **What the relay sheds (read).** It passes the page's address on and parses nothing: its own `ask_in_address` read
  and its write of the opening ask go (`main.rs:94–116`), and so does its address lookup (`wtransport` takes the
  URL). It sends no `Origin` (`wtransport`'s `connect` adds only the headers given: `wtransport-proto` 0.7.2's `SessionRequest::new`, `session.rs:131–158`, writes
  `:method :scheme :protocol :authority :path` and no other), so the server
  admits it as "not a browser" under the default rule, with no `--allow-origin` for the app.
* **The same in every way, so not weighed:** the server's real certificate verified through the system's roots
  rather than a pinned hash (the relay's `client_config`, `main.rs:71–88`, pins today), connection migration (QUIC's),
  and the relay turning a close code into the page's WebSocket close `4000 + code` (`docs/WIRE.md` §Refusing a series).

## 4. Recommendation and its tests

**(a): no server change is owed.** The work moves to the relay (the lab's step 2 of the app's order of work on
`claude/page-kept-whole` at `e97022228`, `docs/app/evidence/page-kept-whole.md` §6), and its step 1, "the server answers raw QUIC",
becomes "the relay dials WebTransport". Tests, each mutated:

1. `the_relay_opens_the_series_its_page_names`: under `--root` with default flags, a page's
   `/<Study>/<Series>?ask=fill:0-N` through the relay, every frame the bundle's. *Mutant:* the relay drops the path;
   the session closes code 1.
2. `a_refused_series_reaches_the_page_by_its_code`: `TOMG/TOMH` through the relay reaches the page as close 4002,
   `series not found`. *Mutant:* the relay closes 1006.
3. `the_relay_is_admitted_with_no_origin_setting`: the default origin rule admits it. *Mutant:* the relay forwards the
   page's local origin; 403.
4. The check of step 1 as written there: the relay on a runner against the deployed image, every frame exact; and the
   relay's size, with and without the WebTransport dial.

**What it leaves to the owner.** With (a) the raw QUIC path (`--raw-quic`, `NATIVE_ALPN`, `serve_raw` and the `Raw`
arms of `QuicSession` and `QuicSend`, about 40 server lines, counted roughly, and `client/native`'s ALPN) has no planned user.
Removing it is a removal of a protocol path, which waits for the owner's yes; this page does not queue it.
