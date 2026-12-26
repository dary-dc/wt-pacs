# REWRITE-WITH-CHOSEN-QUIC-REVIEW: findings (2026-12-26)

Reviewed: `claude/rewrite-with-chosen-quic` at `b9daee6d2` (PR 1008, by CL9NomFW), blind (this session wrote none of it).
Read only, 2026-12-26: every library re-read at its own repository at the commit the page pins (clones, grep of each quote),
Apple's documentation JSON (nine pages and the Network index), Chromium's gitiles at `6814d8080`, Google Maven, Maven Central,
Android's HttpEngine reference, pub.dev, learn.microsoft.com, Node's `doc/api/quic.md`, the npm registry. Nothing built or run.

**Verdict: no blocker.** Every iPhone, Android, WebTransport and migration cell holds at the library's own page. The
library-by-toolkit table and the two pairings rest on no cell that fails. Merged onto `claude/app-docs-gather` 863b412e6
in a scratch tree: no conflict, `docs/lines/app.md` 12 279 bytes (under 12 288), `check_links.py` 4 unresolved (the same
lines on the base), personal-path hit pre-existing (a runner log). The rest of the gate stops at its prerequisites here
(`transport_wasm_bg.wasm` missing): `gate.log`. CI did not run.

Confirmed (source, verbatim, at the pinned commit), among others: MsQuic `docs/Release.md`:34 "best-effort basis with no
support guarantee", `build.yml` `plat: [android, linux]` and `plat: [macos, ios]`; quiche README:392 and :351, `stable.yml`
`quiche_ios`, `lib.rs`:7421 "Connection migration can only be initiated by the client."; Google QUICHE README:35 "Linux
platforms", `quic_spdy_session.h` drafts 02, 07, 17, `WebTransportOnlyClient`; ngtcp2 no iOS job, nghttp3 Extended CONNECT
only, "Only client can initiate migration."; LSQUIC `LSQUIC_WEBTRANSPORT` "OFF", server only; picoquic `picowt_connect`,
`0x2b603742`, `picoquic_probe_new_path`; quinn "tested on Linux, macOS and Windows", `rust.yml` Android emulator job,
`rebind`; noq "android, iOS and wasm", `open_path`; `web-transport-ffi` "iOS 16 or later", "`minSdk` 24", the 10 MB quote,
the pin quote, `ClientConfig` with no socket, rebind or 0-RTT; kwik `migrate(Duration)`; flupke draft-13 "still
experimental"; Apple: `NWProtocolQUIC` iOS 15.0, `QUIC` and `certificateValidator(_:)` iOS 26.0, QUIC options with no
controller, move or 0-RTT, no WebTransport anywhere in the Network index, the two 404s, Safari 26.4 "Added support for
WebTransport."; Cronet README "dropped its best-effort iOS implementation as of version M108", `api.txt` no WebTransport,
`enableDefaultNetworkMigration`, `bindToNetwork`, `enableTlsZeroRtt`, `addPublicKeyPins`; the AAR's 13 956 135 bytes.

## Minors (none blocks; for the gathering row)

* m1 **Wrong:** §The answer 2 "two months old on Maven (one version)". Maven Central's `dev.moq:web-transport`
  `maven-metadata.xml` lists `0.4.0` only, `lastUpdated 20261225020755`: one day old, one version. (crates.io goes back to
  0.2.0, 2026-09-27.) Younger than the page says, so the verdict is unchanged.
* m2 **Left out:** `moq-dev/web-transport` `README.md`:63: "Mobile emulators are out of scope; Android and iOS are only
  cross-compiled by those release builds." Belongs beside "documented on both phones": no phone run exists, which pairing 1
  would be the first to make.
* m3 LSQUIC "tested on … iOS - ARM" joins a nested list (`- iOS` / `  - ARM`, README:179–182) into one quote; its migration
  cell's source, `docs/internals.rst`:2668–2677, is not in L5.
* m4 picoquic "draft-02 setting": the source says "Chrome compatibility: SETTINGS_ENABLE_WEBTRANSPORT from older draft"
  (`h3zero.h`:241); the draft is our reading of the value.
* m5 Google QUICHE: "by default, WebTransport is not enabled" (`quic_spdy_session.h`:152); draft 17 is outside the default set.
* m6 `web-transport-ffi` controllers are `Default`, `Throughput` ("Use CUBIC") and `LowLatency` ("Use BBR"), not by those names.
* m7 Line pointers: Google QUICHE README L14 not L13; ngtcp2 L6285–6286 for `ngtcp2_conn_initiate_migration` (L6260 is
  the immediate variant); swift-network-evolution's SPI quote L10; noq's emulator job `ci.yml` L267, L214 is build only.
* m8 quiche's Android cell could cite its own CI job `android_ndk_lts` (`stable.yml`:317–331).
* m9 `rk_quic` describes itself as "so a Dart process can serve browser clients directly": server-shaped, a weak example of
  a phone client's C layer (§2 table).
* m10 **Survey:** tquic, xquic and mvfst, already in `docs/native/quic.md` §1–§2, are absent with no reason. tquic's
  `rust.yml` has `build_ios` and `build_android` jobs and a C API; its last tag `v1.6.0` 2025-02-25, 16 commits since, the
  last 2026-10-08. None gives WebTransport to our draft-02 server, so the pairings do not move.
* m11 Network.framework migration "none on the QUIC options" (sourced, right) is not reconciled with
  `docs/native/quic.md`'s "automatic Wi-Fi ↔ cellular migration" for the same framework; one of the two wants a sentence.

No fix row: all are wording, pointers or survey gaps with no verdict moved (§Rules of this file, line docs and wording).
