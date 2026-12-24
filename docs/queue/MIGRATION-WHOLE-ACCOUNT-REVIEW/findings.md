# MIGRATION-WHOLE-ACCOUNT-REVIEW: findings (2026-12-24, blind)

Reviewed: `claude/native-transport-decision` at `ff43df61a` (PR 823), `docs/app/decision.md` §1's table and plain words, and
the three evidence files it corrected. Read, not run: code at that commit, quinn-proto 0.11.19 from
`static.crates.io/crates/quinn-proto/quinn-proto-0.11.19.crate` (sha256 `0e750cca55fe…`, the page's own), RFC 9000 from
`www.rfc-editor.org/rfc/rfc9000.txt` (sha256 `f88aae47f8b1…`). Nothing outside the brief changed (5 files, all docs). Merged
in a scratch tree onto `claude/app-options` `3c34c7426`: clean; every line doc within 12 288 bytes.

## Each "kept" and "lost" attacked

| cell | verdict | the line |
| --- | --- | --- |
| asks held, `ASKS_AHEAD` 8; lost by (c)–(e) | holds | `planner.rs:9` `pub const ASKS_AHEAD: usize = 8;`, the channel `server.rs:256`; the client re-asks `owedAsks()` after `connect()` (`downloader.js:665–668`, `726`) |
| frames read ahead; lost by (c)–(e) | **wrong for the bytes** (B1) | below |
| send buffer, `send_window` 8 × 1 250 000 B | holds | quinn-proto `config/transport.rs:379` `send_window: (8 * STREAM_RWND).into()`; the server sets it only under a lab flag (`tuning.rs:101`) |
| admission place kept by a move, under the old address | holds | `admission.rs`: `Admitted { client }` frees the key it was taken under, whatever the connection's address since |
| (c) a second place to the idle timeout; crowded → Retry; full → refused | holds; the reason for 30 s is half given (m2) | `server.rs:137–144`; no address token can skip the Retry: quinn-proto's NEW_TOKEN needs its `bloom` feature (`config/mod.rs:533` `sent: if cfg!(feature = "bloom") { 2 } else { 0 }`), and `Cargo.lock` has no `fastbloom` |
| the sign-in: none | holds | no credential read in `server/src/transport/server.rs`; `--websocket-behind-proxy` names an address, not a reader |
| the series: (c) "re-checked", "a series changed since is refused `series changed`" | **wrong** (B2) | below |
| window, RTT, MTU: (a) kept for IPv4, (b) restarted, RFC 9000 §9.4 | holds; quote exact | RFC 9000 §9.4: "On confirming a peer's ownership of its new address, an endpoint MUST immediately reset the congestion controller and round-trip time estimator for the new path to initial values (see Appendices A.3 and B.3 of [QUIC-RECOVERY]) unless the only change in the peer's address is its port number. Because port-only changes are commonly the result of NAT rebinding or other middlebox activity, the endpoint MAY instead retain its congestion control state and round-trip estimate in those cases"; quinn-proto `connection/mod.rs:3069` and the patch's `to_canonical()`; `paths.rs:129` `mtud: prev.mtud.clone()`; 12 000 B and 333 ms (`transport.rs:384`) |
| wire: packets and asks in flight kept by (a), (b) | holds | RFC 9000 §13.3; `paths.rs:131` `in_flight: InFlight::new()` (the old path's packets are lost and sent again) |
| client: tickets "used only for 0-RTT" | half (m1) | below |
| client: what it is owed, kept by all | holds | `downloader.js:712` "exactly what the records still owe" |
| the wait: (a) and (b) "about one `R`" | **under the page's own source** (B3) | below |

## Blockers

**B1. What a session read ahead is not lost by a reconnect.** A fill's "frame read ahead" is a kernel hint, not a
read: `FillReader::advise` calls `store.advise_ahead` (`read_path.rs:231–233`), which is `posix_fadvise`
(`frame_store.rs:124–132`); tile slots read through the page cache too (`ReadMode` `Auto` or `Pool`, no direct I/O).
The page cache is the host's, shared by every session, so a new session's read of the same bytes finds them unless they
were evicted (*theory*). What a reconnect loses is the dropped session's slot buffers and reads in flight, not the
bytes. The row says "lost … read again from the store", which counts against the reconnect a cost it does not pay.

**B2. No changed series is refused today, at a reconnect or ever.** `series_tree.rs:125–129`: "A v1 bundle carries
no digest, so any digest is a mismatch", so any `?digest=` is refused, and no shipped client sends one (no `digest=` in
`client/`). A re-dial opens by name: `find` compares the file's identity (`file_id`) and opens the new file if it was
replaced, with no refusal. So the row's "a series changed since is refused `series changed` … **a changed file shows
only when rebuilding**", the balance paragraph's "it can fail … on a changed series" and the plain words' "how often …
a changed series would refuse it" describe a check that does not exist. What the code does (*theory*): a move keeps
serving the store it opened (its `Arc<FrameStore>` and file); a reconnect serves whatever file is at the name now,
unchecked by the server, the asks made against the old metadata answered from the new file. Whether the page notices
depends on `cfg.digests` (`downloader.js:851`): read it and say.

**B3. The move's wait is priced under its own source.** The table's last row and the balance give (a) and (b) "about
one `R`" before data flows again, and the plain words "one small packet, about a round trip". *NM* §4, which the row
cites for the rule, derives "**For a frame over one datagram, `[2R, 3R] + X(f)`**: its last byte leaves after
validation at the earliest, `2R` for the server's lost data or a bundled ACK, `3R` for a lost ask whose ACK was not
bundled. `R + X(f)` only for a frame that fits the one datagram (about 1.2 kB), which no fixture's frame does", and its
own §4 table gives a NAT rebinding `[2R, 3R] + X(f)` on this branch. One page of the decision says one `R`, its source
two to three: take *NM*'s, or say why it does not apply. The reconnect's side of the same row is to be checked the
same way (its `R` for the asks is the ask's round trip, before `X`).

## Minors

* m1. Tickets: a TLS ticket also resumes a 1-RTT handshake (no 0-RTT needed), which saves the certificate's bytes and
  no round trip; an address token's use is to skip the Retry, and this build sends none (`bloom` off, above), so on a
  crowded server every reconnect pays the Retry. Say both; the second strengthens the admission row.
* m2. The 30 s: the effective idle timeout is "the minimum of the two advertised values" (RFC 9000 §10.1), quinn's
  30 s and Chromium's measured 30 s alike (`docs/adr/transport-idle-sessions.md`, "It advertises 30 s"); for a native
  client it is the native part's own setting, so a reconnect's double place is a lever there.
* m3. "Every QUIC client … already survives a port-only change": measured for Chromium on a lab relay only; for the rest
  it is *theory* (the rebinding is invisible to the client and handled by the server, RFC 9000 §9). Label it.
* m4. `native-migration.md`'s "the dual-stack server resets every move (a server option; *corrected …*)" keeps the old
  words standing with the correction in brackets; `disk-access.md` §2's model strikes or rewrites the claim.

Not a finding: no verdict on the page is written as the owner's; row 5 reads as a recommendation.
