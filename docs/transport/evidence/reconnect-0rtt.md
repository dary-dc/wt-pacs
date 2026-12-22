# What could 0-RTT or session resumption take off a reconnect?

How much of a reconnect after a network change 0-RTT, TLS session resumption or an address-validation token (NEW_TOKEN)
could remove, for which clients, and what this server would change to allow it. Written 2026-12-21 from sources and
code only: nothing built, nothing run; corrected the same day after its blind review (a crowded server's Retry,
§(a)), and after the correction's review (the `wire.rs` range; the browser's 3 on a crowded server, token or not;
"every client that holds no address token"). Every claim is labelled **source** (quoted or read at a named version),
**theory** (reasoned from sources) or **derived** (arithmetic on measured terms); nothing here is measured.

The terms (`R`, `S`, `D`, `a`, `X(B)`, `F`, `f`) and the arms are `network-change.md` §4's, on
`claude/network-change-theory` (PR 576, at `3045b36c5`); the native client's arms (D1, D0) are
`docs/native/evidence/native-migration.md` §4's on `claude/native-migration-theory` (PR 582).

## Sources

Fetched 2026-12-21, sha256 of the fetched file (first 12 hex digits):

| source | where | sha256 |
| --- | --- | --- |
| RFC 9000 (QUIC) | rfc-editor.org `rfc9000.txt` | `f88aae47f8b1` |
| RFC 9001 (QUIC-TLS) | `rfc9001.txt` | `3bbaecdf5afd` |
| RFC 8446 (TLS 1.3) | `rfc8446.txt` | `47871bc8820a` |
| RFC 9114 (HTTP/3) | `rfc9114.txt` | `6b84555c88ee` |
| RFC 8470 (HTTP early data) | `rfc8470.txt` | `483c316c2b5d` |
| draft-ietf-webtrans-http3-17, 2 November 2026, the current revision by the datatracker on 2026-12-21 | ietf.org archive | `795eee1c2805` |
| Chromium `159.0.8154.59` (the tag PR 577 read): `net/quic/dedicated_web_transport_http3_client.cc` | googlesource | `13f494746974` |
| the same tag: `net/quic/quic_context.cc`, `quic_session_pool.cc`, `quic_chromium_client_session.cc` | googlesource | `5bf388311d45`, `1ea765b9c160`, `829f8af76ce4` |
| QUICHE at the tag's `quiche_revision` `ac027f3065b8`: `quiche/quic/core/tls_client_handshaker.cc` | googlesource | `2e6c60e4c69a` |
| quinn 0.11.11, quinn-proto 0.11.19, rustls 0.23.46, wtransport 0.7.2 (the versions `Cargo.lock` pins) | crates.io `.crate` files | `0c1a41e437b6`, `0e750cca55fe`, `48e13bd8c0e9`, `b4273ce3157a` |

## (a) What each mechanism saves on a new connection

**Resumption alone saves no round trip on QUIC** (*theory* from the sources). TLS runs inside QUIC's one-round-trip
handshake whether or not a PSK is offered; RFC 8446 §2.2: "the key derived from the initial handshake is used to
bootstrap the cryptographic state instead of a full handshake". What it removes is the server's `Certificate` and
`CertificateVerify` from the first flight (RFC 8446 Figure 3; §2.2: "As the server is authenticating via a PSK, it does
not send a Certificate or a CertificateVerify message."). That matters to time
only when a full first flight would exceed the anti-amplification budget below, which costs the server one more round
trip; a pinned ECDSA certificate of a few hundred bytes (`docs/WIRE.md` §The raw QUIC mapping: "≤ 14 days, the
browser's rule") fits in it (*theory*, the flight's size not read).

**0-RTT saves one round trip for a request that may ride it.** RFC 9001 §4.6: "The 0-RTT feature in QUIC allows a
client to send application data before the handshake is complete. This is made possible by reusing negotiated
parameters from a previous connection." RFC 8446 §2.3: "TLS 1.3 allows clients to send data on the first flight
(\"early data\")." The server says it will take it in the ticket: RFC 9001 §4.6.1, "the max_early_data_size parameter
is repurposed to hold a sentinel value 0xffffffff to indicate that the server is willing to accept QUIC 0-RTT data. To
indicate that the server does not accept 0-RTT data, the early_data extension is omitted from the NewSessionTicket."

**The server's answer before the handshake ends is capped at three times what it received.** RFC 9000 §8.1: "Prior
to validating the client address, servers MUST NOT send more than three times as many bytes as the number of bytes they
have received." quinn enforces it: `!self.validated && self.total_recvd * 3 < self.total_sent + bytes_to_send`
(`quinn-proto/src/connection/paths.rs:160`). The client's address is validated when its Handshake flight arrives, one
round trip after its first flight (§8.1: "Once an endpoint has successfully processed a Handshake packet from the
peer, it can consider the peer address to have been validated."). So 0-RTT brings forward at most `A = 3C − H` bytes
of the answer, `C` the bytes of the client's first flight and `H` the server's resumed handshake flight (*theory*;
with one 1 200 B Initial datagram carrying the ask, `A` is about 3.2–3.4 KB, the flight sizes estimated, not read).

**A NEW_TOKEN lifts that cap, on the address it was issued to.** RFC 9000 §8.1.3: "Address validation is especially
important with 0-RTT because a server potentially sends a significant amount of data to a client in response to 0-RTT
data." A token saves no round trip by itself unless the server would otherwise answer with a Retry; RFC 9000 §8.1.3:
"Including a token might allow the server to validate the client address without an additional round trip."
(*Corrected 2026-12-21*: this page said this server never retries. It does, once it is crowded.) **A crowded server
retries a dial from an address it has not validated** (*source*): `if !incoming.remote_address_validated() &&
sessions.admission.crowded(peer.ip()) { incoming.retry()` (`server/src/transport/server.rs:129–131`), `crowded` being
half of either bound taken (`admission.rs:54–58`; by default 128 sessions in all, or 8 from one address), as
`docs/WIRE.md` §How many sessions a server admits says: "Once half of either bound is taken, a dial whose address quinn
has not validated is answered with `Incoming::retry`". There a dial pays one round trip more, and a token valid for its
IP saves that round trip, with or without 0-RTT: quinn marks such a dial validated (`validated: true`,
`quinn-proto/src/token.rs:186`, read through `Incoming::remote_address_validated`, `endpoint.rs:1212–1213`), so it is not
retried. quinn's server checks the token against the client's IP: `if ip != remote_address.ip() { return Ok(unvalidated); }`
(`quinn-proto/src/token.rs:166`), and quinn's client keeps tokens by server name only, two per server
(`TokenMemoryCache`, "Defaults to a maximum of 256 servers and 2 tokens per server", `token_memory_cache.rs:42`). After
a network change the client's IP is new, so a token issued on the old path validates nothing (*source* for each step;
the consequence *theory*).

**The WebTransport session request may not ride 0-RTT.** draft-ietf-webtrans-http3-17 §3.2: "Clients cannot initiate
WebTransport sessions in 0-RTT packets, as the CONNECT method is not considered safe (see Section 10.9 of [HTTP3])."
So for a browser's WebTransport reconnect, 0-RTT could carry at most the HTTP/3 control and QPACK streams, never the
session: the floor stays one round trip for the handshake and one for the CONNECT (*theory*).

| new connection | round trips to the first byte of an answer | label |
| --- | --- | --- |
| full handshake, then a request | 2 (`R` handshake, `R` request) | theory |
| resumed (PSK), then a request | 2: no certificate in the server's flight, the same round trips | theory |
| 0-RTT request, answer ≤ `A` | 1 | theory |
| 0-RTT request, answer > `A`, no valid token | 1 for the first `A` bytes; the rest leaves when the client's Handshake flight arrives, as without 0-RTT | theory |
| 0-RTT request with a token valid for this IP | 1, no cap | theory |
| **crowded server** (half a bound taken), no token: full handshake, then a request | 3: the Retry's `R` first | theory, the Retry *source* |
| crowded, a token valid for this IP, no 0-RTT | 2: no Retry | theory |
| crowded, no token, 0-RTT request | 2, no cap: the client resends its 0-RTT after the Retry, and the retried Initial's token validates the address | theory |
| crowded, a token valid for this IP, 0-RTT request | 1, no cap | theory |
| WebTransport (draft-17) | 2 at best (3 on a crowded server, token or not: Chromium's WebTransport client drops every NEW_TOKEN, §(b)): the CONNECT may not ride 0-RTT | source |

The crowded 0-RTT rows rest on (*source*): RFC 9000 §17.2.5.3, "A client MAY attempt 0-RTT after receiving a Retry
packet by sending 0-RTT packets to the connection ID provided by the server."; quinn's client does, "Retransmit all
0-RTT data" (`quinn-proto/src/connection/mod.rs:2527`); a retried Initial's token sets `validated: true`
(`token.rs:162`), and a validated dial starts its connection with `path_validated` (`endpoint.rs:664`), so the `3×` cap
of RFC 9000 §8.1 does not apply. That quinn's server takes the resent 0-RTT on the retried connection is *theory*: the
path was not read end to end.

## (b) What the clients do

**Chromium's WebTransport client neither resumes nor sends 0-RTT** (*source*, `159.0.8154.59`). Each
`DedicatedWebTransportHttp3Client` builds its own crypto configuration with no session cache:
`crypto_config_(CreateProofVerifier(anonymization_key_, context, parameters), /* session_cache */ nullptr)`
(`dedicated_web_transport_http3_client.cc:516–518`); `ConfigureQuicCryptoClientConfig` adds only key logging and
certificate compression (`quic_context.cc:102–109`). QUICHE's handshaker looks a session up only when there is a cache
("`if (session_cache_) { cached_state_ = session_cache_->Lookup(`", `tls_client_handshaker.cc:151–152`), stores none
without one ("No session cache, not inserting a session", `:727–729`) and drops a NEW_TOKEN without one (`:547`). And
the client sends the CONNECT only after the server's SETTINGS arrive: `OnSettingsReceived` → `DoLoop` →
`DoConnectComplete` → `DoSendRequest` (`:934–940`, `:893–903`, `:984`). So a Chromium WebTransport reconnect is a full
handshake and a CONNECT, every time.

**Chromium's HTTP/3 `fetch()` pool does not send 0-RTT on the first connection after a switch** (*source*; that it
resumes and sends 0-RTT on later connections is *theory*: the pool's session cache and its 0-RTT send were not read,
only the confirmation rule below). On Android, with migration on, a new default network clears the pool's memory that QUIC works:
`if (params_.migrate_sessions_on_network_change_v2) { set_has_quic_ever_worked_on_current_network(false); }`
(`quic_session_pool.cc:1629–1631`, in `OnNetworkMadeDefault`), and the next session then waits for the handshake:
"Wait for handshake confirmation before allowing streams to be created if either this session or the pool require
confirmation.", then `if (!has_quic_ever_worked_on_current_network_) { require_confirmation = true;` (`:2587–2590`); a
session that requires confirmation activates on `ENCRYPTION_ZERO_RTT` only "`!require_confirmation_ &&`"
(`quic_chromium_client_session.cc:1644`, `:1925`). It is set back to true when a job on the new network completes
(`quic_session_pool.cc:1903`). So the GET that follows a switch pays the full two round trips.

**quinn's client can send 0-RTT when the application lets it** (*source*, quinn 0.11.11, quinn-proto 0.11.19, rustls
0.23.46). The rustls client keeps tickets in memory by default ("Create an in-memory session store resumption with up
to 256 server names", `rustls/src/client/client_conn.rs:530`); quinn's own constructor turns early data on
(`config.enable_early_data = true;`, `quinn-proto/src/crypto/rustls.rs:351`), but a configuration wrapped with
`TryFrom` must set it: "If `enable_early_data` is not set to true, then sending 0-RTT data will not be possible on
outgoing connections." (`:280–281`). The application then calls `Connecting::into_0rtt()`, which "Convert[s] into a
0-RTT or 0.5-RTT connection at the cost of weakened security" (`quinn/src/connection.rs:82`) and fails when no ticket
is held. Our clients today: the paused native client builds a new rustls configuration on every dial, without early
data, and awaits the handshake (`client/native/src/transport.rs:65–74`), so it neither resumes nor sends 0-RTT;
wtransport 0.7.2's client has no `into_0rtt` call anywhere in the crate; the switch client on
`claude/native-migration-cli` (PR 585, not merged) has a `zero_rtt` option that sets `enable_early_data` and calls
`into_0rtt` (`lab/switch-client/src/wire.rs:28–49` at `b55334fea`).

**This server accepts no 0-RTT and sends no NEW_TOKEN** (*source*, re-read from `docs/native/evidence/native-migration.md`'s finding, PR 582 at `18a08d1a4`):
wtransport's `build_default_tls_config` (`tls.rs:635–657`) leaves rustls's `max_early_data_size: 0`
(`rustls/src/server/builder.rs:121`), and quinn-proto is built without `bloom` (no `fastbloom` in `Cargo.lock`), so
"If the `bloom` feature is enabled (which it is by default), defaults to 2. Otherwise, defaults to 0."
(`quinn-proto/src/config/mod.rs:516–517`). It does issue tickets (`send_tls13_tickets: 2`, `builder.rs:123`, into a
256-entry `ServerSessionMemoryCache`, `:113`), so a resuming client already skips the certificate today.

## (c) Replay: what may be answered from 0-RTT

The rule (*source*): RFC 9114 §10.9, "The anti-replay mitigations in [HTTP-REPLAY] MUST be applied when using HTTP/3
with 0-RTT."; RFC 8470 §3: "The primary risk associated with using early data is in the actions a server takes when
processing a request; processing a duplicated request might result in duplicated effects and side effects." and "The
server can choose to delay processing of early data until after the TLS handshake completes". RFC 8446 §2.3 on what
0-RTT data lacks: "This data is not forward secret" and "There are no guarantees of non-replay between connections."

What already limits a replay here (*source*): rustls accepts early data only with stateful resumption ("We also
require stateful resumption.", `rustls/src/server/tls13.rs:670–671`) and looks the ticket up with `take`
(`session_storage.take(ticket)`, `:131–133`), so a ticket opens 0-RTT once per server process, RFC 8446 §8.1's
single-use tickets. A replay can still reach a second server process that holds its own store, or a restarted one
that rejects it (*theory*). A replayed flight cannot finish the handshake, so its answer stays under the `3×` cap of
what the replayer sent (*theory*, §8.1 above); on a crowded server a replay from an address not validated gets only a
Retry, and no 0-RTT of it is read (*theory*, from §(a)'s Retry).

Each request of `docs/WIRE.md`, if it arrived in 0-RTT on the native ALPN (`wt-pacs/1`), the only path that could
accept it (the WebTransport session may not start in 0-RTT, §(a)):

| request | state it changes | in 0-RTT | why (*theory* unless marked) |
| --- | --- | --- | --- |
| `request_frame` | none: a read | safe to answer | a replay costs a disk read and up to `3×` its bytes on the wire, then dies with the handshake |
| `stream_frames` | none: a read; starts a fill | safe to answer | as above; the fill's reads run ahead of its sends only as far as the send path's read-ahead, the bound not read for this page |
| `end_stream` | ends the running fill of the same connection | safe | a replay has no fill to end: 0-RTT data "cannot be duplicated within a connection" (RFC 8446 §2.3, *source*) |
| `end_session` | ends the same connection | safe | as above |
| a session slot | counts against `--max-sessions` and the per-address bound (`WIRE.md` §How many sessions a server admits) | no change | admission runs at `Incoming`, before any 0-RTT is read; below half a bound a replay takes a slot until its handshake times out, as a spoofed Initial does today; past half it is answered with a Retry and takes none (`server.rs:129–131`, *source*) |
| the WebTransport CONNECT (`h3`) | opens a session | refuse: wait for the handshake | draft-17 §3.2 (*source*); wtransport already awaits the handshake (`IncomingSessionFuture::with_quic_connecting` → `quic_connecting.await?`, `wtransport/src/endpoint.rs:607–610`), RFC 8470's second technique |
| anything carrying a credential (none today; `docs/adr/serving-by-uid.md` §9 item 6) | — | refuse: wait for the handshake | replayable and not forward secret (RFC 8446 §2.3) |

## (d) What this server would change (a design, nothing built)

All in `build_endpoint` and `handle_incoming` (`server/src/transport/server.rs:277–337`), against quinn 0.11.11,
quinn-proto 0.11.19, rustls 0.23.46, wtransport 0.7.2:

1. **Offer 0-RTT in the ticket:** `tls.max_early_data_size = u32::MAX;` on the rustls `ServerConfig` that
   `build_default_tls_config` returns, before `QuicServerConfig::try_from(tls)` (quinn's rule: "If
   `max_early_data_size` is not set to `u32::MAX`, the server will not be able to accept incoming 0-RTT data. QUIC
   prohibits `max_early_data_size` values other than 0 or `u32::MAX`.", `quinn-proto/src/crypto/rustls.rs:435–436`).
   Keep resumption stateful (the default `session_storage`, no `ticketer`): rustls issues no early-data allowance on a
   stateless ticket ("early_data with stateless resumption is not allowed", `tls13.rs:1371`). Size
   `session_storage = ServerSessionMemoryCache::new(n)` to two tickets per client a day (`send_tls13_tickets: 2`; a
   stateful ticket lives "`24 * 60 * 60`" s, `:1359`): the default 256 holds 128 clients.
2. **Answer 0-RTT on the native ALPN only:** in `handle_incoming`'s `NATIVE_ALPN` branch, `connecting.into_0rtt()`
   in place of `connecting.await` (for a server it "will always return `Ok`", `quinn/src/connection.rs:112–113`), so
   `serve_raw` reads the control stream while the handshake finishes. Without it the server reads a 0-RTT ask only
   when the client's Finished arrives, a full round trip after the ask arrived, and the answer leaves when it would
   have without 0-RTT: no saving (*theory*; quinn's server raises `Event::Connected` at the handshake's end,
   `quinn-proto/src/connection/mod.rs:2610–2615`). The `h3` and probe branches keep awaiting the handshake (§(c)).
   The ticket's early-data allowance covers every ALPN; a 0-RTT `h3` flight would wait, as today (§(c)).
3. **Send address tokens:** enable quinn-proto's `bloom` feature (it adds `fastbloom`), giving `ValidationTokenConfig`
   its default `BloomTokenLog` and `sent` of 2. A token counts only for a client that reconnects from an IP it was
   issued to (§(a)); after a switch that is a network it used before, and only if its client keeps a token per network
   (quinn's store keys by server name; a client can install its own `TokenStore` through `ClientConfig::token_store`,
   `config/mod.rs:609`). There it lifts `A` below half a bound and, past half, spares the Retry's round trip with or
   without 0-RTT (§(a), *theory*); the crowded server's Retry stays as `WIRE.md` has it.
4. **The client's half** (a lab client, nothing here): one `quinn::ClientConfig` kept across dials, so its ticket
   store survives; `enable_early_data = true`; `into_0rtt()` with the owed asks written before awaiting
   `ZeroRttAccepted`; on rejection the asks sent again (RFC 9001 §4.6.2: "The client therefore MUST reset the state of
   all streams").

What it does not change: the browser (no cache, §(b)), a restart (the store is in memory), several servers behind one
name (each its own store, so 0-RTT falls back to a full handshake on any other).

## (e) The predicted saving per arm (`network-change.md` §4)

Let `T0` be the saving of a reconnect against today's, `A` the 0.5-RTT budget of §(a), `F` the waiting frame's bytes:

* below half of either admission bound (§(a)): `T0 = R` when the answer fits (`F ≤ A`) or the client holds a token
  valid for its new IP; `0 ≤ T0 < R` otherwise, near 0 when `F ≫ A`: the first `A` bytes arrive a round trip early, the
  rest when they would have (*theory*);
* past half a bound, where today's reconnect from a new IP pays the Retry's `R`: `T0 = R` for any `F` (the Retry's
  token validates the address, so `A` no longer caps the answer), and `T0 = 2R` with a token valid for the new IP
  (*theory*). A token without 0-RTT saves `R` there.

| arm | `T0` | Wi-Fi lost (new path mobile, `R` 49–111 ms) | mobile to Wi-Fi (`R` 33–48 ms) |
| --- | --- | --- | --- |
| WebTransport as it is / dialling at once (Chromium) | 0: no session cache, and the CONNECT may not ride 0-RTT (§(a), §(b)) | 0 (*source*) | 0 (*source*) |
| HTTP/3 `fetch()` (Chromium, Android), a closed GET | 0 on the first connection after a switch (confirmation required, §(b)) | 0 (*source*) | 0 (*source*) |
| native QUIC reconnecting (quinn, with §(d)), below half a bound | `R` if `F ≤ A` or a token for the new IP; else `< R`, ≈ 0 | ≈ 0 for the phone's frames: the first waiting frame took 2.2–3.3 slow-start rounds from 12 000 B, so `F` > 12 000 B ≫ `A` ≈ 3.3 KB (*derived*); 49–111 ms with a valid token (*derived*) | ≈ 0; 33–48 ms with a valid token (*derived*) |
| native QUIC reconnecting (quinn, with §(d)), past half a bound | `R` for any `F`; `2R` with a token for the new IP | 49–111 ms; 98–222 ms with a valid token (*derived*) | 33–48 ms; 66–96 ms with a valid token (*derived*) |
| native QUIC reconnecting, dialled on the OS event, nothing asked | 0: the dial ends before the next ask | 0 (*theory*) | 0 (*theory*) |
| native QUIC migrating | not a new connection: 0 | 0 | 0 |

`R` and the first frame's slow-start rounds are the 2026-12-10 phone rows as `network-change.md` §5 splits them
(*measured* there; here only their arithmetic). Against the native reconnect's band (the lab page's 1.6–2.7 s less
0.05–0.17 s, 1.43–2.65 s, `network-change.md` §4), one `R` is 1.8–7.8 % of the wait, so 2–8 %; that band is an upper
bound on the wait, so the share is at least that (*derived*). The band was measured on a server below half a bound; a
crowded server's wait carries one `R` more and was not measured, so its savings are given in `R` only. One `R` would
also close most of the "at least one `R`" gap that §4 puts between native reconnecting and native migrating (*theory*).

## Fixtures and limits

* No measurement: every number is a source, a derivation or an estimate, labelled. `A` rests on estimated flight sizes
  (one 1 200 B client datagram, a resumed server flight of a few hundred bytes), not read from a capture.
* `R`, the first frame's rounds and the bands are one phone, one home link, one evening (2026-12-10), split by
  `network-change.md` §5 (PR 576, not merged); the native bands there are upper bounds.
* Chromium read at one tag, `159.0.8154.59`, as PR 577 read it; other channels may differ. The HTTP/3 `fetch()` path
  was read only for the confirmation rule, not end to end; this server serves no HTTP/3 GET.
* quinn, rustls and wtransport read at the versions `Cargo.lock` pins; a version bump re-opens (b) and (d).
* The crowded rows assume the admission defaults (256 in all, 16 an address, `admission.rs:8–9`); `--max-sessions`
  and the per-address bound move the point at which they start. No crowded server was run for this page.
* The replay table's costs (disk reads, a slot until the handshake's timeout) are theory; the fill's read-ahead
  bound under a replay was not read.

## For the owner, in plain words

When the phone changes network, the browser has to open a brand-new connection, and that takes two round trips
before it can ask for a picture again: one to set up encryption, one to open the WebTransport session. "0-RTT" is a
trick where a client that talked to the server before sends its question together with the very first packet, saving
one round trip. It does not help the browser at all: Chromium's WebTransport code keeps no memory of earlier
connections, so it cannot use the trick, and the WebTransport standard forbids opening a session that way anyway.
For a native app using quinn, the trick is possible once the server is changed in two small places (allow early data
in its tickets; start answering before the handshake finishes, on the native protocol only). But the server may only
send about three times what it has received from an address it has not verified yet, roughly 3 KB, and our pictures
are bigger than that, so most of the picture still arrives when it would have. Only a client that already holds an
"address token" for the new network gets the full saving, one round trip, 49–111 ms on the phone's mobile link,
at least 2–8 % of a reconnect's wait. That is while the server is quiet. Once half of its places are taken (128
sessions, or 8 from one address, by default), it makes every client that holds no address token from it prove its address first,
which costs one more round trip; a phone that has just changed network is such a client. There 0-RTT saves a full
round trip whatever the picture's size, an address token saves another, and the two together save two (98–222 ms on
the mobile link); the browser still gets none of it. Replay is not a danger for us, because every request we have only
reads. In short: 0-RTT changes nothing for the browser; for a native reconnect it is worth little on a quiet server
and one or two round trips on a busy one, which is not by itself a reason to prefer reconnecting over migrating.
