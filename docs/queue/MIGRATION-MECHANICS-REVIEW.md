state: done
started: 2026-12-21 14:32 UTC
heartbeat: 2026-12-21 14:37 UTC
by: gD17qQcM
outputs: claude/work-ledger f01de5ce0 (findings in this status file); reviewed claude/migration-mechanics ea5173268, PR 579, not merged

## Plan

Decided by the brief: a blind review of `docs/transport/evidence/migration-mechanics.md` on `claude/migration-mechanics` (PR 579);
findings graded B, M, m here; nothing merged, nothing run.
1. Coverage: every mechanism of the brief's (a), every implementation row and column of (b), (c) per platform.
2. Every quote re-fetched today (RFCs, drafts, vendor pages); verbatim or not, and does it say what it is cited for.
3. Every source-code cell re-read at its named tag and file (subagents in parallel, one per group of stacks, given the
   cells only, not my conclusions); "not found" re-grepped.
4. Every *derived* label re-derived (notably the quinn port-only window claim, read in quinn-proto 0.11.18).
5. Rules: labels, no transport recommendation, no private names, CLAUDE.md comment/doc rules, the pointer in quic-compared.md.
Checked by: each finding with its source and the fix it asks; B blocks the owner's reading, M misleads, m minor.

## Findings

Reviewed: `docs/transport/evidence/migration-mechanics.md` on `claude/migration-mechanics` at `ea5173268` (PR 579), with its
pointers in `docs/native/quic-compared.md` and `docs/transport/design.md`. Read 2026-12-21: every document quote re-fetched;
every source cell re-read at its named tag (Chromium `160.0.8195.60` with QUICHE `848d07c2`; quinn 0.11.11, quinn-proto
0.11.18/0.11.19, quinn-udp 0.5.15/0.5.16, wtransport 0.7.2, web-transport-quinn 0.14.0; quiche 0.30.2; s2n-quic v1.93.0;
neqo v0.37.0; msquic v2.6.5; ngtcp2 v1.27.0, nghttp3 v1.20.0; quic-go v0.67.0, webtransport-go v0.14.0; nginx
release-1.31.11). Every tag exists, matches its commit prefix and is the newest release that day. All six standards'
sha256 prefixes match; RFC 10069 exists (November 2026; `0x3e` in §6 Table 2; the draft's last revision 21, 2026-11-07).
Nothing was run. Grades: B blocks the owner's reading, M misleads a reader on a cell or a conclusion's wording, m minor.

**No B.** Every conclusion of the short answer, §4 and the plain prose survives the corrections below.

**Derived labels re-derived.** (1) The dual-stack claim holds, from source only: quinn-udp 0.5.15 `unix.rs` `decode_recv`
(`AF_INET6` → `SocketAddr::V6`, no unmapping; the only `to_ipv4_mapped` is on the send side), quinn `endpoint.rs` passes the
address unchanged, quinn-proto `handle_event` compares `remote != self.path.remote`, and `migrate()`'s `remote.is_ipv4()` is
false for `::ffff:a.b.c.d`, so `PathData::new` resets; no `to_canonical` anywhere in quinn or quinn-proto. The product itself
corroborates it: `claude/release-v0` `server/src/transport/admission.rs` `client_of` calls `peer.to_canonical()` for "an IPv4
address seen through a dual-stack socket". (2) The admission row holds at `0318beb2d` (`admit(peer.ip())`, `Admitted { admission,
client }`, bounds 256 and 16, crowded at half, idle timeout quinn's 30 s default as `max_idle_timeout_ms` is `None`).
(3) "Rides the connection" for wtransport, web-transport-quinn, neqo-http3 and webtransport-go holds.

**M1. Chromium's "probe first" is not on by default on Android** (§3 QUICHE row, column 2). The probe of an alternate network
on path degrading (`quic_chromium_client_session.cc:3602`) returns early at `:3557` `if (!migrate_session_early_v2_)`, and
`net/quic/quic_context.h:182` reads "bool migrate_sessions_early_v2 = false;" (Chrome turns it on only by a field-trial
parameter). What is on by default: the probe back to the default network (`:3155`, `OnNetworkMadeDefault`) and, on every OS,
a probe-validated port change on the same network on path degrading (`quic_context.h:191` "bool allow_port_migration = true;").
§4's rows already say "moves at the loss, not before", so no conclusion moves; the cell, and §4's desktop row ("no migration"
→ no network-change migration; port migration on path degrading is on), need it. Also missed: `migrate_idle_sessions = false`
(`:188`): a session migrates only with a request open, which §4's "with a request open" should cite; multi-port QUIC (`MPQC`,
`quic_connection.cc:684–692`), a probe-first standby path, client opt-in, not RFC 10069.

**M2. Apple's `.handover` quote is Network.framework's, applied to URLSession too** (§3 and §4 Apple rows, the plain prose).
"Enable multipath, but only use other interfaces when the primary interface is lost." is `NWParameters.MultipathServiceType.handover`;
`URLSessionConfiguration.MultipathServiceType.handover` reads "A Multipath TCP service that provides seamless handover between
Wi-Fi and cellular in order to preserve the connection." Neither page names QUIC or HTTP/3 (WWDC22 10078's code turns on
`.handover` for both). Name the page per framework, and mark URLSession HTTP/3's "after the loss, not before" *derived* from
the Network.framework text, or narrow it to Network.framework.

**M3. The short answer and §2 count the benefits differently.** (1) says "of the owner's five benefits, three are the
transport's alone" (frame, asks, per-session state), one the server's, two the client's (six); §2's last paragraph says "Two of
the five are bought only by migration: the half-received frame and a port-only change", leaving out the asks that §2's own
table says a re-dial asks again, and calls the session state and admission place the server's design. One count, the owner's
five items named as the brief lists them, in both places.

**Minor.**
* m1 quinn: "Allows the endpoint's address to be updated live, affecting all active connections" is the doc of
  `Endpoint::rebind_abstract` (`quinn/src/endpoint.rs:249`); `rebind` (`:243`) reads "Switch to a new UDP socket". The 3× check
  is `!self.validated && self.total_recvd * 3 < …` (`paths.rs:160`). §4's "quinn 0.11.18" is quinn-proto 0.11.18; and
  `claude/release-v0`, which ships, locks quinn-proto 0.11.19 and quinn-udp 0.5.16 (`migrate()` and `decode_recv` unchanged).
* m2 neqo: `cid.rs:293` writes a NEW_CONNECTION_ID frame; the new path's ID is `self.cids.next()` (`connection/mod.rs:2066`).
  3× is at `path.rs:1213`. A new path's RTT is primed from the old (`prime_rtt`, `path.rs:107–109`), not initial; the window is
  reset. The server sends a preferred address only when the app sets `PreferredAddressConfig::Address`.
* m3 Cloudflare quiche: `set_active_path` is private; `migrate()` moves at once, so probe-first is the app's sequence
  (`probe_path`, wait for `PathEvent::Validated`, `migrate`). The amplification factor is configurable
  (`set_max_amplification_factor`, "The default value is `3`."). The "Retransmit their frames instead." resend (`lib.rs:9500–9502`)
  is server-side only (`migrated_away = is_server`, `path.rs:968`); the Streams paragraph should say so.
* m4 s2n-quic: client "no" is *derived* (an RFC citation in server code plus `debug_assert!`, no client API), not a source statement.
* m5 nginx: `ngx_event_quic.c:304` is `ctp->active_connection_id_limit = 2;`, a placeholder for the client's limit; the 2 nginx
  advertises is `quic_active_connection_id_limit`'s default (`ngx_http_v3_module.c:249–251`); `NGX_QUIC_MAX_SERVER_IDS` is in
  `ngx_event_quic_connid.c:12`. The `quic_bpf` quote stops mid-sentence at "reloads" ("…and during live upgrade.") without "…".
* m6 Cronet's switch is `ConnectionMigrationOptions.Builder.enableDefaultNetworkMigration(boolean)` (`ConnectionMigrationOptions.java:128`),
  not `setEnableDefaultNetworkMigration`; its alternate-network probe is `enablePathDegradationMigration` (`:145`). HttpEngine's
  `setDefaultNetworkMigration(int)` is on `android.net.http.ConnectionMigrationOptions.Builder`, its default
  `MIGRATION_OPTION_UNSPECIFIED`, "platform default value will be used." (`ConnectionMigrationOptions`, 2026-12-17).
* m7 Standards cites: "If the recipient has no unused connection IDs…" is RFC 9000 §9.3; RFC 9312's "they should be prepared for
  the migration to fail" is §4.7, not §4.3.
* m8 Missed: msquic's client rebind (`QUIC_PARAM_CONN_LOCAL_ADDRESS`) edits the path in place and never resets congestion or RTT,
  so a client's network move keeps its old window (against §1's "the exception never applies to it" for an msquic sender);
  ngtcp2 keeps the window on a port-only change only for a peer's move, its own moves reset (`ngtcp2_conn.c:14476`, `:6519`).
* m9 webtransport-go v0.14.0's `go.mod` pins quic-go v0.66.0, the row's quic-go is v0.67.0 (an app requiring v0.67.0 lifts it).
* m10 Plain prose: "three of the eleven clients read do: quinn, this server's own, neqo and quic-go" reads as four; "quinn (this
  server's own), neqo and quic-go".

**Coverage.** Every mechanism of (a), every row and column of (b) and (c) is present; the deploy notes name no server but
nginx. No transport recommendation; no private names. The line doc on the output branch is not touched (not this row's branch).

## Resume

2026-12-21 14:36 UTC: 15:05 UTC: four of five readers back (notes in session scratch: no blocker so far, several M/m); Chromium reader running. Next: ## Findings here, then done
2026-12-21 14:34 UTC: 14:55 UTC: repository claims read (admission, dual-stack bind, Cargo.lock: release-v0 has quinn-proto 0.11.19/quinn-udp 0.5.16); five readers running. Next: their reports into ## Findings, then done
2026-12-21 14:34 UTC: 14:45 UTC: five readers running (Chromium; quinn; quiche/s2n/neqo; msquic/ngtcp2/quic-go/nginx; documents); meanwhile repository claims. Next: findings into ## Findings here
2026-12-21 14:33 UTC: 14:40 UTC: plan pushed; reading ea5173268's migration-mechanics.md; next: quotes re-fetched and code cells re-read by parallel readers, findings here
2026-12-21 14:32 UTC: claimed. Next: the brief.

## Result

Done: blind review of `docs/transport/evidence/migration-mechanics.md` on `claude/migration-mechanics` at `ea5173268` (PR 579); not merged, nothing run; findings in §Findings above.
Re-read 2026-12-21: every document quote re-fetched (all verbatim, all six standards' hashes match, RFC 10069 exists); every source cell at its tag (13 stacks, all tags newest that day); the derived labels re-derived.
No blocker. The dual-stack finding holds from source (quinn-udp keeps IPv4 peers as mapped IPv6; quinn-proto resets on every change it sees as IPv6), corroborated by the product's own `admission.rs` `client_of`.
M1: Chromium's alternate-network probe is off by default (`migrate_sessions_early_v2 = false`, `quic_context.h:182`), not "on in Chromium on Android"; on by default are the probe back to the default network and a port change on path degrading. No conclusion moves.
M2: the Apple `.handover` quote is Network.framework's; URLSession's page says "seamless handover", so URLSession HTTP/3's "after the loss" is derived.
M3: the short answer and §2 count the owner's five benefits differently.
m1-m10: wrong line or symbol cites (quinn `rebind`, neqo `cid.rs`, nginx `:304`, Cronet's method name, HttpEngine's class, two RFC sections), a truncated quote, scope notes (quiche resend server-side, s2n client "no" derived), missed facts (msquic's client rebind keeps its window; Chromium multi-port; idle sessions do not migrate).
For the owner, in plain words: the study is sound. What it says a moved connection keeps, and that no browser moves a WebTransport session, both hold. Our server as it listens today never keeps full speed when only the port changes, and that holds too. The fixes are wording and citations. One overstatement is worth knowing: Chrome on Android does not try a new network before the old one fails unless a field trial turns that on. A short fix round on PR 579 would close M1-M3 before MIGRATING-CLIENT-DESIGN cites the study. Whether to have one is the owner's or the coordinator's call.
