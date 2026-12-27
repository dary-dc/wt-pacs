# Does each phone's best-documented QUIC reach the server's `wt-pacs/1` path with the certificate checked?

*Protocol written 2026-12-26 by one session before the first counted run, and pushed before it (the commit that adds this
page). It runs [`rewrite-with-chosen-quic.md`](rewrite-with-chosen-quic.md) §3 pairing 2 as that page states it. Labels:
**source** (a library's, a platform's or a standard's words, quoted), **read** (code or a build file at the version named),
**measured** (a run below; the pilot is measured but not counted), **theory**. Behaviour only: no time from an emulator or a
simulator is quoted.*

**Decides:** whether Apple's Network framework on the iPhone and Cloudflare quiche's C API on Android each reach the
server's raw QUIC path (`--raw-quic`, ALPN `wt-pacs/1`, [`../../WIRE.md`](../../WIRE.md) §The raw QUIC mapping) with the
server's certificate checked, carry a series exact, and so whether `--raw-quic` could become a shipped path.

| Outcome | Leads to |
| --- | --- |
| Both open, both wrong certificates refused, every frame exact | the iPhone carries no QUIC of ours and Android a C library; `--raw-quic` becomes a candidate shipped path, at the server costs named in the Results |
| One system refused (ALPN, transport parameters, the check) | that system needs pairing 1 (WebTransport) or a change, named by the refusal |
| A wrong certificate accepted | that check cannot guard the session: not viable as written |
| A frame not exact, or a fill that stops | a defect, ours or the library's, named before any verdict |

## What is run

* **iOS: Network.framework, the system's own** (no library in the app). `NWProtocolQUIC.Options(alpn: ["wt-pacs/1"])`
  under an `NWMultiplexGroup`; the control stream is `NWConnection(from: group)`; every server stream arrives through the
  group's `newConnectionHandler` and is read to its end. The check is `sec_protocol_options_set_verify_block`: the leaf's
  SHA-256 (its DER, `SecTrustCopyCertificateChain`) must equal the pin, and the system's trust is not asked, the same check
  a page makes through `serverCertificateHashes`. `lab/chosen-quic-raw/ios/`.
* **Android: quiche 0.30.2's C API** (crates.io's `quiche-0.30.2.crate`, SHA-256
  `33a0ad317bb10dfd300574a429f47c9b8e887fe26912721d86b0e0affe31b488`), built for `x86_64-linux-android` (API 24) with
  `--features ffi` and its BoringSSL, linked statically with our C (`jni/conn.c`, the connection loop over a UDP socket;
  `jni/jni.c`, the JNI) into one `libquicvisit.so`. The check is quiche's own: `quiche_config_verify_peer(config, true)`
  and `quiche_config_load_verify_locations_from_file` with the server's own certificate as the only root, server name
  `localhost`; after the handshake the app also hashes `quiche_conn_peer_cert` and records it. Kotlin holds the asks, the
  envelope check and the record (`Visit.kt`).
* **The server:** `series-server --raw-quic --series dbts_a1.sbnd`, built from this branch, unchanged; two of it, each with a
  fresh P-256 certificate (`serve.sh`): **product** on 4433, the profile of `server/scripts/gen_dev_cert.sh`
  (`basicConstraints=critical,CA:FALSE`, `keyUsage=critical,digitalSignature`, `extendedKeyUsage=serverAuth`); **rooted**
  on 4434, the same without `keyUsage`. A third, **other**, is made the same way and never served. On the macOS runner the
  server is built after `lab/safari-session/macos_build.py`, `--no-default-features`.
* **The series:** `dbts_a1` (`scripts/demo-series.sh demo dbts_a1`), 56 frames of 12-bit HTJ2K.
* **Each visit** opens one control stream, sends FoD messages as [`../../WIRE.md`](../../WIRE.md) frames them, reads every
  media stream, checks each envelope (`envelope_len` + 4 = the stream's bytes) and records the codestream's SHA-256 by the
  envelope's index. `verdict.py` hashes each codestream of the `.sbnd` served and compares, and compares each opened
  session's leaf hash with its server's; `mutants.sh` alters one frame's digest, then one leaf hash, and the verdict must
  fail on each.
* **Arms**, three rounds, each round's order drawn from seed 20261226 (`serve.sh` `visits`), kept in `order.txt`:
  **fill** (`stream_frames` 0–55), **asks** (56 `request_frame` in an order drawn from the same seed), **wrong-cert** (iOS:
  the pin is the other certificate's hash; Android: the other certificate is the only root; must fail). iOS dials
  product; Android dials rooted, and adds **product-cert** (product's certificate as its own root, against product; an
  observation, not counted). Then once on the emulator, **change**: frames 0–27 by a fill; the runner turns Wi-Fi off
  (`svc wifi disable`); the app binds a new socket to the new default network (`Network.bindSocket`), calls
  `quiche_conn_migrate_source` to it, and asks 28–55 on the same connection; if any is lost, one re-dial asks it. The runner
  records the source addresses of the datagrams reaching the server (`tcpdump` on the runner's loopback, `saw.py`): what
  the server saw.
* **Machines:** GitHub's `ubuntu-24.04` with the `android-36` `google_apis` x86_64 image on KVM; `macos-26` with its newest
  Xcode and iOS runtime, an iPhone 16 simulator. `.github/workflows/chosen-quic-raw.yml`.

## Predictions, and what refutes them

1. **iOS opens on the product's certificate, the check by its hash alone** (*theory*: the verify block's answer replaces
   the system's evaluation). Refuted by a refused handshake in a fill or asks visit.
2. **Both wrong certificates are refused in the handshake.** Refuted by a wrong-cert session that opens.
3. **Android opens against rooted, and the leaf is the server's** (*measured* in the pilot below). Refuted by any refused
   fill or asks session, or a leaf hash not the server's.
4. **56 of 56 exact in every fill and asks visit, on both.** Refuted by one frame missing, twice, or not equal.
5. **quiche refuses the product's certificate as its own root** (*measured* in the pilot: TLS alert 48, `unknown_ca`, as
   local error 0x130), against the brief's *theory* that it is accepted. *Theory* for why: BoringSSL takes the root as the
   leaf's issuer, and an issuer whose `keyUsage` lacks `keyCertSign` does not issue. Refuted by a product-cert session
   that opens.
6. **The change is carried on one connection** (*theory*, from the pilot's loopback move): `migrate_source` returns 0, the
   rest arrives on the new socket, and the server sees a new source address after Wi-Fi goes off. No outcome refutes the
   page; it says what was seen.

## Pilot, not counted (2026-12-26, this container)

`conn.c` with a C driver in place of Kotlin, against `series-server --raw-quic` on loopback, quiche 0.30.2 built for the
container's Linux: the fixture `us_cine_smoke` (3 frames) and a synthetic series of 56 random frames (30.0 MB), one visit
each. Rooted: a fill of 28 then 28 `request_frame` asks, 56 of 56 byte-equal to the bundle; the other certificate as root
refused, local error 0x130. The product's certificate as its own root refused, 0x130; the same without `keyUsage`, or with
`keyCertSign` added, opened. It caught two defects of ours before any run: `quiche_conn_migrate_source` answered
`QUICHE_ERR_OUT_OF_IDENTIFIERS` (−18) with three spare server ids, because quiche needs a spare id of ours at the server too
(*source*, its doc comment: "there should be enough Connection IDs at both sides"); `conn.c` now offers them
(`quiche_conn_new_scid`) once the handshake ends, and the loopback move then carried the second half on the new socket. A
loopback Linux is not a phone: nothing of it enters the verdict.

## Amended before run 52000444565 (`374d013ae`, 2026-12-26, this session)

Run 51996103093 (`0bf8dd51a`, counted, below) showed the iOS asks riding stream 4 while the server reads stream 0. Four
**probes**, one visit each before the counted rounds and not counted, try other ways onto stream 0: `probe-plain` (an
`NWConnection` alone, which by *theory* is one connection's first stream), `probe-group-send` (the group's
own `send`), `probe-before-start` (`NWConnection(from:)` before the group starts), `probe-plain-then-group` (a plain
connection, then a group to the same server, to see whether the framework shares one QUIC connection). Each records the
stream ids it saw and any frame held; the server's log says what it sent. The dial waits 30 s, not 10 s (the first
visit's cold handshake took longer than 10 s). Nothing else changed.

## Amended again, before the next run (2026-12-26, this session)

Run 52000444565 left one way untried: a fifth probe, `probe-extract-before-start` (the group's `extract()` before it
starts). The emulator's capture now appends (`>>`): in run 52000444565 tcpdump's own writes overwrote the runner's
`--- wifi off` marker, so that run's split before and after is lost. The next run's Android rows are a rerun, reported
in a dated section; its iOS rounds repeat the counted ones unchanged.

## Amended for NetworkConnection, before its run (2026-12-27, a later session)

A blind review found the iOS verdict rests on the API tried (`NWConnectionGroup`, a plain `NWConnection`), not on the one
made for this: iOS 26's `NetworkConnection<QUIC>`. Apple's reference (*source*,
developer.apple.com/documentation/network/networkconnection, iOS 26.0), quoted verbatim: `openStream(directionality:)`
"Initiate a new data stream over QUIC. When invoked with no parameters, the default stream type will be bidirectional.";
`inboundStreams(_:)` "Handle inbound streams and provide a closure on which callback handlers will be executed. When the
NetworkConnection<QUIC> state moves to ready, the internal listener is registered with the system and can receive
incoming streams on the multiplexing instance."; `QUIC.TLS.certificateValidator(_:)` "Set a block to provide custom
verification of the peer's credentials during the TLS handshake."

**Decision:** three more iOS arms on `NetworkConnection(to:) { QUIC(alpn: ["wt-pacs/1"]) }` (`ios/Connection.swift`), the
same transport parameters, the same check and pin through `certificateValidator`: **connection-fill**,
**connection-asks**, **connection-wrong-cert**, as fill, asks and wrong-cert. `inboundStreams` is called first (it
starts the connection, so no server stream arrives unheard); after `ready`, the control stream is the first
`openStream(directionality: .bidirectional)`; each server stream is read by its envelope's length. They join the seeded
order beside the group's arms, which stay, so the two APIs interleave on one runner (`run-ios.sh`, three rounds of six).
The app records the control stream's id and every inbound stream's id. `mutants.sh` now alters the first
connection-fill visit and reads that visit's own line (ok before, not ok after), since the group's visits fail the run
for missing frames whatever is altered. The server is unchanged.

**Prediction** (*theory*): the first `openStream` is stream 0, and 56 of 56 frames arrive exact in every connection-fill
and connection-asks visit; connection-wrong-cert is refused in the handshake (the server: "error 46"). **Refuted by:** a
control stream id other than 0, any frame missing, twice or not equal, or a wrong-pin session that opens. If the arms
carry the series, the iOS verdict and the server's change 1 below are corrected in place; if not, the stream ids and the
refusal are recorded and the verdict stands with its scope widened to both APIs.

## Results

*Measured, behaviour only, on GitHub's runners (§What is run). Raw rows: [`chosen-quic-raw/`](chosen-quic-raw/), one
folder per run and system, each with its `order.txt`, `visit.json` (the certificates and pins), the app's record per
visit, the servers' logs and `verdict.jsonl`; no private key kept.* Runs: 51992028755 (`171d60f64`, iOS only, cancelled
at its visits), 51996103093 (`0bf8dd51a`, iOS), 52000444565 (`374d013ae`, both, the four probes), 52003489333
(`475fd1ff1`, both, the fifth probe and the capture fix: a rerun). Every counted visit ran; none is missing.

**Android, quiche: viable on the emulator** (run 52000444565, and its rerun 52003489333 identically):

| Arm | Visits each run | Seen |
| --- | --- | --- |
| fill | 3 | 56 of 56 exact, the leaf's hash the rooted server's, closed `done` by the app |
| asks | 3 | 56 of 56 exact, the same |
| wrong-cert | 3 | refused in the handshake, local error 0x130 (`unknown_ca`); the server: "error 48" |
| product-cert | 3 | refused the same: quiche does not take `gen_dev_cert.sh`'s certificate as its own root |
| change | 1 | Wi-Fi off, the default network 100 (Wi-Fi) → 101 (cellular); a socket bound to 101 by `Network.bindSocket`, `quiche_conn_migrate_source` 0, frames 28–55 on the same connection, 56 of 56 exact, no re-dial |

What the server saw in the change (the rerun, `saw.py` on the runner's loopback): datagrams from one source port before
the runner turned Wi-Fi off (6 413, none after) and from a second only after it (1 572, none before); the session ended
`closed by peer: done`. Run 52000444565's capture lost its marker (above) but shows the same two sources. `mutants.sh`:
one frame's digest altered, and one leaf hash altered, each made the verdict fail (exit 1), in every run. On iOS the same two mutants also failed the verdict, but for the frames already missing, not for what they altered
(`run-*-ios/mutants.txt`): they prove nothing there.

**iOS, `NWConnectionGroup`: the check holds, no frame reaches the app** (runs 51996103093, 52000444565 and 52003489333,
3 rounds each, and run 51992028755's one round before it was cancelled: 20 fill and asks visits, 10 wrong-cert):

| Arm | Seen |
| --- | --- |
| fill, asks | the handshake opens under `wt-pacs/1` and the verify block sees the product's leaf (its hash the pin) in every visit but run 51996103093's first, whose handshake had not ended within the 10 s it then waited (30 s since); 0 of 56 frames: the asks ride stream 4 and the server waits on stream 0 until QUIC's 30 s idle end |
| wrong-cert | refused in all 10: the group never becomes ready; the server: "error 46" (`certificate_unknown`) |

The probes, one visit each in two runs, alike in both: **`probe-plain`** gets stream 0, and the server reads its fill and
sends (each time 14 reads begun; 11 769 to 13 526 datagrams sent, with `probe-plain-then-group`'s plain connection), but an `NWConnection` alone offers no handler for the server's
unidirectional streams (*read*: none in its API), so nothing reaches the app and the connection times out;
**`probe-group-send`**'s `send` completes and the server never sees a control stream; **`probe-before-start`** and
**`probe-extract-before-start`** give no stream before the group starts; **`probe-plain-then-group`** makes two QUIC
connections (two sessions at the server), not one. Every stream the group opens, `NWConnection(from:)` or `extract()`,
is stream 4 or later: the group's own first connection holds stream 0 and sends nothing on it (its summary: "Outbound
unidirectional/bidirectional streams: 0/2").

**Predictions:** 1 (iOS opens) held for the handshake and failed for the session: refuted as a whole. 2 held on both. 3
held. 4 held on Android and was refuted on iOS (0 of 56, every visit). 5 held: the brief's *theory* that quiche takes the
product's certificate as its own root is refuted. 6 held.

**What each part is for.** iOS: `Visit.swift`, one file: the QUIC options and the verify block (the hash check), the
group and its handlers, the envelope check. Android: `jni/conn.c`, the connection over quiche's C API (the UDP loop, the
streams, spare ids, `migrate_source`); `jni/jni.c`, one JNI call per `conn.h` function; `Visit.kt`, the asks, the
envelope check, the move (`ConnectivityManager`, `Network.bindSocket`) and the record; `build-native.sh`, quiche and
BoringSSL for the NDK.

**Worked around, and the defects met.** Ours, each fixed before a counted visit it would have touched: the move's spare
ids (the pilot); bash 3.2's empty arrays (run 51990385059); the capture's marker. The library's build: BoringSSL's
configure failed under the NDK's API wrapper, bindgen under NDK 30 needs a versioned target, and `boring-sys` 5.7.2 names
`ErrLib` by searching bindgen's output as rustfmt lays it out, so a toolchain without rustfmt fails to compile it
(reproduced here on Rust 1.97.0); `build-native.sh` sets cargo-ndk's environment, the versioned target and rustfmt.
Network.framework: no documented way to write the connection's first bidirectional stream and also take the server's
streams.

**Viability only.** Android over quiche: viable for `wt-pacs/1` as the server stands, with a certificate quiche takes as a
root. iOS over Network.framework: not viable as the server stands; viable *by theory* if the server accepted the
client's control stream as the first bidirectional stream that carries bytes, not stream 0. Nothing here is a time.

**What turning `--raw-quic` on for phones would ask of the server** (named, not done; *read* from
`server/src/transport/server.rs` unless marked):

1. The control stream taken where Network.framework puts it: the first client bidirectional stream that carries bytes,
   not the first by id (`serve_raw` calls `accept_bi` once). Without it the iPhone cannot use this path.
2. A certificate both clients check: quiche's root check refuses the dev profile (`keyUsage` without `keyCertSign`); a
   certificate without `keyUsage` passed. A CA-issued certificate needs quiche given the roots, which Android keeps in
   its own store rather than a file for native code (*theory*).
3. A series name: a raw session names none, so under `--root` it is refused (`under_root_a_raw_session_is_refused_as_a_bad_series_name`).
4. Admission by origin: the raw branch skips `origins.admit`, which the WebTransport branch applies; the per-address
   admission bound applies to both.
5. The path on in the shipped configuration and in the gate, beside WebTransport: two protocol paths to keep (`../../WIRE.md` §The raw QUIC mapping: "a second protocol path no shipped client uses").

## Fixtures and limits

`dbts_a1` only (56 frames); one Android image (`android-36` `google_apis` x86_64, emulator 37.3.10.0), one iOS runtime
(iOS 26.5 on Xcode 26.6, an iPhone 16 simulator); the server on the same runner, over loopback (the emulator's NAT on
Android). The move is the emulator's Wi-Fi turned off with its cellular network up: one move, no real radio, no loss of
the path. The certificates are fresh per run, two days long. Neither system's QUIC is the phone's for times or
for its radio's behaviour; the simulator's QUIC is the Mac's Network framework (*theory*: the same code as iOS's, not
checked). The Android library is 23.4 MB unstripped in the debug APK, 2.9 MB stripped (*measured* here, this
container's build with the same NDK); not a release size.

## In plain words, for the owner

On Android, Cloudflare's quiche, a C library, carries a series from our server's raw QUIC path exactly, refuses the
wrong certificate, and moves a connection from Wi-Fi to the cellular network without losing it. It needs our C and
JNI glue (456 lines) and a certificate it accepts as a root: our development certificate is refused as it is
made today. On the iPhone, Apple's own QUIC checks the certificate the way the browser does and connects, but it puts
our asks on a stream the server does not read, and no documented way of using it puts them on the stream the server
does; so not one frame arrived. Making the iPhone work would ask the server to read the control stream wherever it
first appears; that and the other changes above are named for your decision, none made. The WebTransport trial beside this
one is the route meant to need no server change; its own page says whether it does.
