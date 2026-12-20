state: done
started: 2026-12-20 20:22 UTC
heartbeat: 2026-12-20 20:27 UTC
by: X65Nz72N
outputs: findings in docs/queue/MIGRATION-BY-PLATFORM-REVIEW.md; PR 577 reviewed, not merged

## Plan

Decided by the row: a blind review of PR 577 (`claude/migration-by-platform` 45fa9321e, `connection-migration.md` §6)
against the MIGRATION-BY-PLATFORM brief, its plan and CLAUDE.md; findings here; nothing merged.
1. Read §6 and its diff; list every quote and every source (URL, tag, file).
2. Re-fetch every quote at its named tag or page; a quote that does not match verbatim, or a cell whose source does not
   say what the cell says, is a finding. Re-derive each *derived* cell; an unlabelled inference is a finding.
3. Check the table's coverage against the brief (every platform row, every column, condition, server's duty, source with
   date and version), the restated claim's scope, `design.md`'s moved line, the line doc, public-repo rule (no names).
4. Findings graded B (blocker), M (major), m (minor); the plain-prose explanation for the owner last.
Checked by: each re-fetch recorded with its date and what it returned.

## Findings

Blind review of PR 577 (`claude/migration-by-platform` 45fa9321e, `connection-migration.md` §6, `transport/design.md`,
`lines/codecs.md`) against the MIGRATION-BY-PLATFORM brief and plan. Documents only; nothing run, no gate (no code changed).
**No blocker.** Every quote re-fetched 2026-12-20 20:25-20:55 UTC and found verbatim; every sha256 prefix matched.

**M1 (derived claim refuted by its own cited file).** §6.2 *Cronet*: "Cronet's default for network-change migration is the
`IS_ANDROID` feature default unless set (*derived*, not read through Cronet's start-up)". *Source code*, tag
`160.0.8195.60`, `components/cronet/url_request_context_config.cc` (`1417eaabc543`, the file §6.2 cites), lines 961-965:
"// Explicitly disable network-change migration on Cronet. This is tracked // at crbug.com/1430096."
`quic_context->params()->migrate_sessions_on_network_change_v2 = false;` before the app's experimental options apply.
So Cronet's default is **off**; the same line at `159.0.8154.112`. The table cell ("migrates when the app enables",
"platform default not documented") stands; the sentence must be corrected in place, and HttpEngine's undocumented
default can carry "*theory*: off, if HttpEngine is built from this file (not read)".

**m1 (version scope).** §6 calls `160.0.8195.60` "stable on Android and for Android WebView" and `160.0.8195.45` Windows
and macOS. Google's version-history API, releases serving now (fetched 20:40): Android `160.0.8195.60` at fraction
0.0025, the bulk on `159.0.8154.107` (0.4975), `.109`, `.112`; WebView `160.0.8195.60` at 0.0025, `159.0.8154.107` at
0.995; Windows and macOS `160.0.8195.45` at 0, `159.0.8154.113` at 1. The `versions` list's first entry is 160, which
is not what most users run. Re-read at `159.0.8154.112`: the `IS_ANDROID` default, `migrate_idle_sessions = false`,
`allow_port_migration = true`, six idle-close checks, `OnIPAddressChanged`'s early return, no `migrat` in the
WebTransport client: the same. Relabel the scope "Chromium 159 (bulk of stable) and 160 (0.25% rollout)"; no verdict moves.

**m2 (a label dropped in `design.md`).** The new handover line says "no browser's WebTransport migrates" flat; §6 has
WebKit's as *derived* (not opted in, CFNetwork beneath not readable). The line should keep "(WebKit: derived)".

**n1.** Safari's WebTransport cell does not say where Safari has WebTransport at all: WebKit `a633ccc4`
`UnifiedWebPreferences.yaml` `WebTransportEnabled` defaults to `WebKit::defaultWebTransportEnabled()`, true only when
the OS provides `nw_parameters_create_webtransport_http` and the rest (`WebPreferencesDefaultValues.cpp`).
**n2.** `lines/codecs.md`'s "Last verified" line keeps 2026-12-02 (procedure step 7: the line doc's date).

**Checked and holding.** Chromium (13 files at `160.0.8195.60`, hashes match): `features.cc` quote and defaults;
`web_transport_client.cc` builds `DedicatedWebTransportHttp3Client` for https; the dedicated client's socket in `DoConnect()`
with the `QuicSocketFactory` TODO, 0 `migrat`/`NetworkChange`; idle check `!migrate_idle_session_ && !HasActiveRequestStreams()`
on write error, `MigrateNetworkImmediately`, `MaybeStartProbing`; "Write error for non-migratable session"; `quic_context.h`
three quotes; the trial param `migrate_idle_sessions`; `OnIPAddressChanged` "Do nothing if connection migration is turned
on."; `OnPathDegrading` → `MaybeMigrateToDifferentPortOnPathDegrading`, "Migration disabled by config"; WebView's four files
(no migration override; `quic_idle_connection_timeout_seconds = 300`); Cronet's `@Experimental` idle option quote.
Firefox `FIREFOX_162_0_1_RELEASE` (4 files, hashes match; 162.0.1 is current per product-details): the pref, `VerifyTraffic`
on the link topic, `MakeConnectionPendingAndDontReuse(connUDP)`, `DontReuse()` closing only with no active streams, the
WebTransport `CanReuse()` comment, 0 `migrat` in `Http3Session.cpp` and none called in `neqo_glue/src/lib.rs`; bugs
1910991, 1962425, 1993595, 2054388 states and dates (2054388's 2026-11-17 is its last change; filed 2026-07-12); no other
migration bug in Core Networking, HTTP, HTTP/3 titles. Apple: WWDC22 10078 transcript and both code titles; both
`.handover` reference quotes and "The default value is none, meaning Multipath TCP is disabled."; guideline 2.5.6 and
"Last Updated: October 16, 2026". WebKit `a633ccc4` (3 files, hashes match): the only `multipath` is the metrics field;
the WebTransport session's `nw_parameters_create_webtransport_http` and `nw_connection_group_create`, no handover symbol.
HttpEngine: four quotes, "Last updated 2026-12-17 UTC", no WebTransport in the package. Edge 159.0.4402.72 (December 18,
2026), `QuicAllowed` "Allow QUIC protocol", no migration entry. Samsung Internet notes: 23.0.1.1 (Nov 30, 2023), "Web
engine is upgraded to Chromium 87.4280" at 14.0.1.62 (April 2021). Safari 27.3 features post: no WebTransport, QUIC,
HTTP/3 or migration. RFC 9000 quote; `quic.migration(true)` at `server/src/transport/server.rs:262`; `h3-fetch.md` (S23,
Chrome 158, every switch `died`). Coverage: every platform row and column the brief names; labels on every cell.

## Resume

2026-12-20 20:23 UTC: 20:50 Chromium re-fetched (13 files, sha prefixes match; also at 159.0.8154.112); findings so far: Cronet disables migration by default (url_request_context_config.cc), 160 is a 0.25% rollout not stable bulk; next: Firefox, Apple, WebKit, Android docs, then findings
2026-12-20 20:22 UTC: claimed. Next: the brief.

## Result

Blind review of PR 577 (`claude/migration-by-platform` 45fa9321e), not merged. **No blocker**; findings in this file's §Findings.
Every quote re-fetched 2026-12-20 and verbatim; every sha256 prefix matched (Chromium 13 files, Firefox 4, WebKit 3).
M1: §6.2's *derived* "Cronet's default is the IS_ANDROID feature default" is refuted by the file it cites
(`url_request_context_config.cc` at 160.0.8195.60: "Explicitly disable network-change migration on Cronet"); the table cell stands.
m1: 160.0.8195.60 is a 0.25% rollout, not the stable bulk (159.0.8154.x); re-read at 159.0.8154.112, every decisive fact the same.
m2: `design.md`'s "no browser's WebTransport migrates" drops WebKit's *derived* label. n1 Safari's WebTransport availability
unstated; n2 the line doc's date. No fix row appended (no blocker); M1, m1, m2 are worth a small edit before the owner reads.
Verdict on the claim: holds as §6.4 states it, at Chromium 159-160, Firefox 162.0.1, WebKit a633ccc4; documents only, no device.

For the owner, in plain words: the study is right. A web page's HTTP/3 download keeps going across a Wi-Fi to mobile switch only
in Chrome-family browsers on Android, and only if a download is under way; no browser moves a WebTransport session, so our
viewer always re-dials. One correction: Android's app library (Cronet) has migration switched off unless the app turns it on,
which the study had guessed the other way; it does not change the conclusion that a native app would have to opt in.
