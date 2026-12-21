# RECONNECT-0RTT-REVIEW: findings on PR 588

Read: `claude/reconnect-0rtt` at `b532f31fb` (`docs/transport/evidence/reconnect-0rtt.md`, `docs/transport/design.md`,
`docs/lines/transport.md`), blind, 2026-12-21 17:12–17:18 UTC. Documents only; nothing built or run; not merged; the gate
not run (no code changed, nothing merges).

## What was re-checked, and held

* **Sources re-fetched 2026-12-21**: RFC 9000, 9001, 8446, 9114, 8470 (rfc-editor.org), draft-ietf-webtrans-http3-17
  (ietf.org archive, dated 2 November 2026, still the newest on the datatracker), the five Chromium files at
  `159.0.8154.59` and QUICHE's `tls_client_handshaker.cc` at `ac027f3065b8` (the tag's `DEPS` `quiche_revision`), and the
  `.crate` files of quinn 0.11.11, quinn-proto 0.11.19, rustls 0.23.46, wtransport 0.7.2 (the versions `Cargo.lock` at the
  branch's tip pins; no `fastbloom` in it). **Every sha256 prefix in the Sources table matches.**
* **All 15 quotes from the RFCs and the draft are verbatim** (whitespace and page breaks normalised) and sit in the section
  cited, but n1.
* **Every code citation re-read at its version and line**: `paths.rs:160`, `token.rs:166`, `token_memory_cache.rs:42`,
  `config/mod.rs:516–517` and `:609`, `crypto/rustls.rs:280–281`, `:351`, `:435–436`, quinn `connection.rs:82`, `:112–113`,
  quinn-proto `connection/mod.rs:2610–2615`, rustls `server/builder.rs:113/121/123`, `server/tls13.rs:131–133`, `:670–671`,
  `:1359`, `:1371`, wtransport `tls.rs:635–657`, `endpoint.rs:607–610` (no `into_0rtt` in the crate), Chromium
  `dedicated_web_transport_http3_client.cc:516–518`, `:893–903`, `:934–940`, `:984`, `quic_context.cc:102–109`,
  `quic_session_pool.cc:1629–1631` (in `OnNetworkMadeDefault`), `:2587–2590`, `:1903`,
  `quic_chromium_client_session.cc:1644`, `:1925`, QUICHE `:151–152`, `:546–547`, `:727–729`; the native client
  `client/native/src/transport.rs:65–74`; `lab/switch-client/src/wire.rs:26–47` on `claude/native-migration-cli`. All say
  what the page says, but m4 (an off-by-one).
* Also checked: with confirmation required, a TLS session's callback runs at `OnTlsHandshakeComplete`
  (`quic_chromium_client_session.cc:1861–1867`, the client's 1-RTT keys), not at `HANDSHAKE_DONE`, so the closed GET's
  2 R holds. `SetDefaultEncryptionLevel` (`:1840–1850`) would release a confirming session on `ENCRYPTION_ZERO_RTT`, but
  QUICHE's TLS handshaker at `ac027f3065b8` never calls it (no match in `tls_client_handshaker.cc`): the page's reading
  of `:1925` stands.
* **(e)'s terms** recomputed from `network-change.md` at `3045b36c5`: `R` 49–111 ms (Wi-Fi lost) and 33–48 ms (mobile to
  Wi-Fi), 2.2–3.3 slow-start rounds from 12 000 B, the native band "at least 0.05–0.17 s under the lab page" — all as quoted;
  the percentage is m1.

## Blocker

**B1. "this server never does [a Retry]" is false.** §(a) (the NEW_TOKEN paragraph) cites `handle_incoming`'s
`incoming.accept()` (`server.rs:320`), but the accept loop before it retries: `if !incoming.remote_address_validated() &&
sessions.admission.crowded(peer.ip()) { incoming.retry()… }` (`server/src/transport/server.rs:129–131`), `crowded` being
"Half of either bound is taken" (`admission.rs:54–58`: 128 sessions in all or 8 from one address by default), as
`docs/WIRE.md` §How many sessions a server admits says ("Once half of either bound is taken, a dial whose address quinn has
not validated is answered with `Incoming::retry`") and `docs/transport/design.md`'s admission line ("a crowded server's
retry"). What it moves (*theory*, from the sources above):
* (a): past half a bound a token valid for the client's IP saves a whole `R` (no Retry), with or without 0-RTT; the table
  lacks the crowded rows.
* (e): past half a bound a reconnect from a new IP pays the Retry's `R` today; with 0-RTT the client resends its 0-RTT
  after the Retry (quinn-proto `connection/mod.rs:2527`, "Retransmit all 0-RTT data"; RFC 9000 §17.2.5.3 "A client MAY
  attempt 0-RTT after receiving a Retry packet") and the retried Initial's token validates the address, so `A` no longer
  caps the answer: `T0 = R` for any `F`, and `2R` with a token for the IP. The "≈ 0 for the phone's frames" row holds only
  below half the bound.
* (c): the session-slot row ("a replay takes a slot until its handshake times out, as a spoofed Initial does today") holds
  only below half the bound; past it an unvalidated replay gets a Retry and no slot.
* (d) 3 and the plain-words section inherit it.
*Fix:* correct the sentence, add the crowded case to (a)'s table, (c)'s row, (e)'s formula and table, (d) 3 and the
owner's section; re-check `design.md`'s added line.

## Minor

* **m1.** "a valid token's `R` is 2–7 % of the wait": from the stated terms, `R` 49–111 ms over 1.6–2.7 s less 0.05–0.17 s
  (1.43–2.65 s) is 1.8–7.8 %, so 2–8 %; and since the native band is an upper bound, the share is *at least* that.
* **m2.** A queue-row name in `docs/` (CLAUDE.md §Names): §(b) "re-read from NATIVE-MIGRATION-THEORY's finding". Name
  the evidence file instead (`docs/native/evidence/native-migration.md`, PR 582).
* **m3.** `design.md`'s new line ("saves a native reconnect one round trip only with an address token for its new IP")
  drops §(e)'s other case (`F ≤ A`) and, after B1, the crowded server.
* **m4.** rustls `client/client_conn.rs:531`: the quoted doc line is `:530`.
* **m5.** "Chromium's HTTP/3 `fetch()` pool does resume and send 0-RTT" is labelled *source* but no line read shows the
  pool's session cache or a 0-RTT send (the limits say only the confirmation rule was read). Cite it or label it.

## Nits

* **n1.** RFC 8470 §3 item 2 reads "The server can choose to delay processing of early data until after the TLS handshake
  completes."; the page quotes it with a lower-case "the".
* **n2.** "RFC 8446 Figure 4's resumed flight carries neither": Figure 4 is the 0-RTT flow; resumption is Figure 3, and §2.2
  says it in words: "As the server is authenticating via a PSK, it does not send a Certificate or a CertificateVerify
  message."
* **n3.** (d) 2: "a full round trip after the client sent it": the ask arrives at 0.5 R and is read at 1.5 R, a round
  trip after it *arrives*; the conclusion stands.
* **n4.** `quic_session_attempt.cc` is in the Sources table and cited nowhere in the text.
