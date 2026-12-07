# V0-SIMPLIFY-SEARCH-SERVER

state: done
by: promo-V0-SIMPLIFY-SEARCH-SERVER
heartbeat: 12-07 23:50 UTC

Scope: what `origin/claude/release-v0` adds over `origin/main` in `server/` (12 files, +786 -47: admission,
origin check, health probe, `--raw-quic`). Not repeated: `--raw-quic` / the native ALPN (api-v0 D5, N3), the
WebSocket fallback (SIMPLIFY-AUDIT), the lab levers, `fill`/`cancel`/`recycleAtBytes` (client branches).
Method: a static read of the diff; nothing built, run or timed (the row arrived 15 min before the credit's end).
Fixtures: none. Proposal only, nothing deleted.

## Candidates

**S1. The probe's hand-written certificate verifier** (`server/src/bin/series-probe.rs:71-115` and five of
its `rustls` imports, lines 5-8; about -45 lines, +3). `TheServersLeaf` implements rustls' `ServerCertVerifier`
to trust exactly one leaf. wtransport already ships that check: `build_default_tls_config(empty roots,
Some(ServerHashVerification::new([leaf.hash()])))`, which the server's own test helper `dial_raw`
(`server/src/transport/server.rs`, tests) uses for the same pin. `leaf` is already a `wtransport::tls::Certificate`
(line 42), so `hash()` is at hand; the TLS 1.3-only builder and ring provider (lines 43-49) go with it.
Capability check: `server/tests/probe.rs`, all five tests, in particular `the_probe_trusts_only_the_given_certificate`
(another live cert fails) and the 90-day certificate of `write_cert` (the probe must not apply the browser's
two-week rule). Unverified here: that `ServerHashVerification` compares the hash only and checks no validity
period (from memory of wtransport's `tls.rs`; read it or run the five tests before adopting). Severity: minor.

**S2. The WebSocket `refused` flag** (`server/src/transport/websocket.rs`, the `(mut url, mut refused)` binding,
`refused = true`, and the `Err(_) if refused => return Ok(())` arm; about -4 lines). It exists only so a refused
origin returns `Ok` instead of the handshake error, i.e. so the operator log has the one `warn` and not also the
caller's error line. Capability check: `a_page_from_another_origin_is_refused_on_both_wires` (the 403 is unchanged
either way). What it costs: a second log line per refused page. Plausible, not traced to the caller's log call.
Severity: nit; take only if a doubled log line is acceptable.

## Checked, not candidates (each would lose a capability)

* **A probe without `PROBE_ALPN`** (dial any ALPN, count the server's `no_application_protocol` close as alive):
  would remove the server's probe branch and the const, but the server rejects ALPN on the ClientHello, before
  its Certificate (RFC 7301 §3.2 with TLS 1.3), so the probe would no longer prove the served certificate, and
  `a_probe_is_not_logged` would fail. Keep.
* **`Admission::crowded` and the Retry** (`server.rs`, the `remote_address_validated` branch): the only defence
  against spoofed-source Initials holding the bound; `silent_initials_do_not_lock_out_an_honest_dial` is its
  check. Keep.
* **`client_of`'s IPv6 /64 grouping** (`admission.rs`): without it one host rotating its 2^64 addresses escapes
  `--max-sessions-per-address`. Keep.
* **`AdmissionLimits` as flags**: two flags, the tests set them; hard-coding would make the tests unreachable. Keep.

## Resume

Done within the read. Unread: `origin.rs` (115) and `tests/probe.rs` past its test names; the `dev-server.py`
change. Nothing owed unless the coordinator wants S1 built and its five tests run.
