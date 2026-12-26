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

## Results

*To be written from the run's artifact.*
