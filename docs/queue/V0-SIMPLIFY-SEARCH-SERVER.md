# V0-SIMPLIFY-SEARCH-SERVER

state: done
by: promo-V0-SIMPLIFY-SEARCH-SERVER
heartbeat: 12-07 23:43 UTC

Scope: what `origin/claude/release-v0` adds over `origin/main` in `server/` (12 files, +786 -47: admission,
origin check, health probe, `--raw-quic`). Not repeated: `--raw-quic` / the native ALPN (api-v0 D5, N3), the
WebSocket fallback (SIMPLIFY-AUDIT), the lab levers, `fill`/`cancel`/`recycleAtBytes` (client branches).
Method: a static read of the diff, and wtransport 0.7.2's source for S1; nothing built, run or timed (the row arrived 15 min before the credit's end).
Fixtures: none. Proposal only, nothing deleted.

## Candidates

**S1, retracted: the probe's hand-written certificate verifier** (`server/src/bin/series-probe.rs:71-115`).
First proposed as replaceable by wtransport's `ServerHashVerification` (as the test helper `dial_raw` uses), with
the caveat that its date checks were unverified. Checked in wtransport 0.7.2's `src/tls.rs`
(`impl ServerCertVerifier for ServerHashVerification`): besides the hash it refuses a validity period over
`SELF_MAX_VALIDITY` (the browser's two weeks), a key other than ECDSA P-256, and an expired or not-yet-valid leaf.
A supplied 90-day certificate (`server/tests/probe.rs` `write_cert`) would fail the probe and compose would never
mark the server healthy. `TheServersLeaf` is the probe's capability; keep it. Not a candidate.

**S2. The WebSocket `refused` flag** (`server/src/transport/websocket.rs`, the `(mut url, mut refused)` binding,
`refused = true`, and the `Err(_) if refused => return Ok(())` arm; about -4 lines). It exists only so a refused
origin returns `Ok` instead of the handshake error, i.e. so the operator log has the one `warn` and not also the
caller's warn line. Capability check: `a_page_from_another_origin_is_refused_on_both_wires` (the 403 is unchanged
either way). What it costs: a second log line per refused page. Traced: without the arm the handshake's error reaches `serve`'s `warn!("WebSocket session ended")` (`websocket.rs:120-121`), a second warn per refused page.
Severity: nit; take only if a doubled log line is acceptable.

**S3. The dev server's schema-1 visit reports** (`server/dev-server.py:87`, `[12]` to `2`, and the schema-1 half
of `test_visit_reports_of_schema_1_and_2_kept_and_no_other`; about -1 line net, the test shrinks). The client
sends one schema (`client/viewer/visit-report.js:62`, `SCHEMA`); schema 1 is admitted only for a page loaded
before the step to 2. On the local dev server a reload ends that. Capability check: the same test with 1 moved to
the refused list. The deploy's nginx filter (`deploy/nginx/wt-pacs.conf.template:16`, `deploy/README.md:672`)
carries the same `[12]`; outside this row's `server/` scope, and there the old pages may live longer, so it is the
deploy's call. Severity: nit; take after V0 is deployed for a while, or not at all.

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
* **`parse_origin`'s default-port refusal and IPv6 parsing** (`origin.rs`): the refusal stops an operator writing
  `https://host:443`, which no browser sends and so would admit nobody, silently. Keep.

## Resume

Done. Read: the whole `server/` diff (server.rs, websocket.rs, admission.rs, origin.rs, series-probe.rs,
dev-server.py, lib.rs, mod.rs, Cargo.toml, README.md); `tests/probe.rs` by its test names only. Net: two small
candidates (S2, S3, both nit), one retracted (S1), five checked and kept. The release's server additions are
front-door code that each carry a capability; no sizeable deletion is in them.
