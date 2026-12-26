# Does a WebTransport library we did not write carry a series from our server on both phones?

*Protocol written 2026-12-26 by one session before the first counted run, and pushed before it (the commit that adds this
page). It runs [`rewrite-with-chosen-quic.md`](rewrite-with-chosen-quic.md) §3 pairing 1 as that page states it. Labels:
**source** (the library's or a standard's words, quoted), **read** (code or a build file at the commit named),
**measured** (a run below), **theory**. Behaviour only: no time from an emulator or a simulator is quoted.*

**Decides:** whether `web-transport-ffi` (moq-dev/web-transport, its Swift and Kotlin packages, quinn under UniFFI) opens
our server's WebTransport unchanged and carries a series exact from an app holding no Rust of ours, on both systems.

| Outcome | Leads to |
| --- | --- |
| Opens on both, wrong pin refused, every frame exact | the complete rewrite needs no change to the server; its cost is the library's fixed levers (below) |
| Refused on one system (settings, `:protocol`, the pin) | that system needs pairing 2 (`wt-pacs/1`) or a server change, named by the refusal |
| A wrong pin accepted | the library cannot guard the session as the page does: not viable as is |
| A frame not exact, or a fill that stops | a defect, ours or the library's, named before any verdict |

## What is run

* **The library, as published** (read): `web-transport-ffi` 0.4.0, tag `web-transport-ffi-v0.4.0` at
  `a33cd830f4545c04b50dc7f23e583d4302622bfd`. iOS: the release's `web-transport-ffi-0.4.0-swift.tar.gz` (SHA-256
  `264b6a41d8603b99e5af425cb2272bc985a23928da9b40a570595d5700ce0293`), its generated Swift compiled with the app and its
  prebuilt simulator library linked. Android: Maven's `dev.moq:web-transport:0.4.0` (the AAR's SHA-256
  `07cd44d3613a16011d0ed1910098912c0f3e72aec75192661d6fa21f2aeb21b7`), JNA from its POM. No Rust of ours in either app:
  `lab/chosen-quic-webtransport/` holds Swift, Kotlin, Gradle and shell only.
* **The server, as it ships:** `series-server --series dbts_a1.sbnd` built from this branch, no `--raw-quic`, a fresh
  P-256 certificate per run; the app pins the banner's `cert_sha256=` as raw bytes (the library: "The pin is the raw
  SHA-256 digest, not a hex string"). On the macOS runner the server is built after `lab/safari-session/macos_build.py`
  (its three Linux-only calls replaced), `--no-default-features`.
* **The series:** `dbts_a1` (`scripts/demo-series.sh demo dbts_a1`), 56 frames of 12-bit HTJ2K.
* **The app** (one file of session code per system, `Visit.swift`, `Visit.kt`): one control stream a session, FoD
  messages as [`../../WIRE.md`](../../WIRE.md) frames them, every media stream read as it is accepted, each envelope
  checked (`envelope_len` + 4 = the stream's bytes), the codestream's SHA-256 recorded with the envelope's index.
  `verdict.py` hashes each codestream from the `.sbnd` the server served and compares.
* **Arms**, three rounds, each round's order drawn from seed 20261226 (`serve.sh` `visits`), the order kept in
  `order.txt`: **fill** (`stream_frames` 0–55), **asks** (56 `request_frame` in an order drawn from the same seed),
  **wrong-pin** (the pin's first byte with its low bit flipped; must fail). Then once on the emulator, **change**: frames
  0–27 by a fill, then the runner turns the emulator's Wi-Fi off (`svc wifi disable`), and frames 28–55 are asked on the
  same session; if it is lost, one re-dial asks the missing frames by `request_frame`. Wi-Fi back on 20 s later.
* **Machines:** GitHub's `ubuntu-24.04` with the `android-36` `google_apis` x86_64 image on KVM; `macos-26` with its newest
  Xcode and iOS runtime, an iPhone 16 simulator. `.github/workflows/chosen-quic-webtransport.yml`.

## Predictions, and what refutes them

1. **Opens on both** (*theory*, from the library's quinn under `web-transport-quinn` and our wtransport 0.7.2's draft-02
   settings, [`../../native/quic.md`](../../native/quic.md) §4). Refuted by any refused session in a fill or asks arm.
2. **The wrong pin is refused at the handshake** (*source*: "Accepted SHA-256 fingerprints of the DER server
   certificate"). Refuted by a wrong-pin session that opens.
3. **56 of 56 exact in every fill and asks visit.** Refuted by one frame missing, twice, or not equal.
4. **The 10 MB unread cap is crossed in flight and never stops a fill** (*derived*: dbts_a1 is larger than 10 MB, and the
   app reads every stream as it comes). Refuted by a fill not complete within 120 s.
5. **The change** (*theory*): the library exposes no rebind ("not exposed: one shared socket per address family"), so a
   move is either carried by quinn on its own (the OS routes the same socket out the new network, our quinn server
   accepts the peer's new address) or lost, and then a re-dial. No outcome refutes the page; the page says which was seen.

## Pilot, not counted (2026-12-26, this container)

The Kotlin session code (`Visit.kt`, `Arms.kt`) against Maven's JVM variant (`dev.moq:web-transport-jvm:0.4.0`, its
`linux-x86-64` library), on loopback, a synthetic series of 56 random frames (62.6 MB), one round: fill, asks 56 of 56
exact, the wrong pin refused ("invalid peer certificate: UnknownIssuer"), the change arm with no network change carried
on one session. It caught one defect of ours before any run: a second control stream per session, which our server never
reads (it accepts one bidirectional stream a session, `server/src/transport/server.rs`, read), so the session idled out
after QUIC's 30 s; the app now opens one per session. A
loopback JVM is not a phone: nothing of it enters the verdict.

## Results

*To be written from the run's artifact.*
