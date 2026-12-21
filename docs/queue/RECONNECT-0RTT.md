state: started
started: 2026-12-21 17:04 UTC
heartbeat: 2026-12-21 17:08 UTC
by: VrS2RWs2
outputs: (none yet)

## Plan

Decided: documents only, `docs/transport/evidence/reconnect-0rtt.md` on `claude/reconnect-0rtt` from `claude/release-v0`.
(a) Theory from RFC 9000 §8.1/§19.7, RFC 9001 §4.6, RFC 8446 §2.3/§4.6.1/§8/E.5 and draft-ietf-webtrans-http3 (current revision), quoted
verbatim with the fetch date: round trips saved by resumption alone (none on QUIC: TLS is inside the 1-RTT handshake), by 0-RTT
(the request rides the first flight) and by NEW_TOKEN (skips a Retry, and lifts the 3x anti-amplification limit).
(b) Code by tag: Chromium at PR 577's tag (net/quic session cache, WebTransport's 0-RTT gate); quinn-proto at the version
`server/Cargo.lock` pins (client `into_0rtt`, session cache). Options simplest first: read the source; where it does not settle it, say so.
(c) Replay: each request of `docs/WIRE.md` classed safe / unsafe in 0-RTT, with the rule that decides it.
(d) The server design by quinn/rustls option name and version (`max_early_data_size`, `send_half_rtt_data`, ticketer,
`ServerConfig` token options), nothing built.
(e) Saving per arm of `network-change.md` §4 as a formula in R, a band from the 2026-12-10 rows, labelled derived.
Rules out: a measured claim, a code change. Checked by: quotes verbatim and dated, code by tag and file, RECONNECT-0RTT-REVIEW (blind).

## Resume

2026-12-21 17:08 UTC: 17:45 UTC: sources read (RFCs, draft-17, Chromium 159.0.8154.59 + quiche ac027f30, quinn 0.11.11/quinn-proto 0.11.19/rustls 0.23.46/wtransport 0.7.2). Next: write docs/transport/evidence/reconnect-0rtt.md on claude/reconnect-0rtt, push, PR.
2026-12-21 17:05 UTC: 17:20 UTC: plan pushed; Chromium 159.0.8154.59 read (dedicated WT client: session_cache nullptr, CONNECT after SETTINGS). Next: quinn 0.11.11/quinn-proto 0.11.19/rustls 0.23.46 client and server, RFC quotes, WIRE.md replay, write docs/transport/evidence/reconnect-0rtt.md on claude/reconnect-0rtt.
2026-12-21 17:04 UTC: claimed. Next: the brief.

## Result
