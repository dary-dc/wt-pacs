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

* **The library, as published** (read): `web-transport-ffi` 0.4.0 (0.4.1 came out 2026-12-27, not read or run here), tag `web-transport-ffi-v0.4.0` at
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

## Results, 2026-12-26 (measured, behaviour only)

Run 51989315224 at `c7e52f8b2`, after the protocol's commit `cfed45664`; the raw rows in
[`chosen-quic-webtransport/`](chosen-quic-webtransport/) (`android/`, `ios/`: each visit's record, `verdict.jsonl`,
`order.txt`, `mutants.txt`, the server's log). Run 51988448274 at `19ef16602` stopped before any visit: the macOS runner
lacked GNU `sha256sum` for the server's patched crates (`scripts/patch_crate.sh`), added as the other macOS jobs do.

| | Android 16 emulator (API 36, x86_64) | iOS 26.5 simulator (Xcode 26.6, iPhone 16) |
| --- | --- | --- |
| Sessions opened, fill and asks | 6 of 6, plus the change arm's | 6 of 6 |
| Frames exact (SHA-256 against the `.sbnd`) | 56 of 56 in each of 7 visits | 56 of 56 in each of 6 visits |
| Refusals, failures, a frame twice | none | none |
| Wrong pin | refused 3 of 3: "invalid peer certificate: UnknownIssuer" | refused 3 of 3, the same words |
| The change | the default network moved (100 to 101, Wi-Fi off); frames 28–55 came on **the same session**, no re-dial | not run (the brief: emulator only) |
| The verdict's own check | frame 0's digest altered in `1-fill`: exit 1, that visit `wrong: [0]` | the same |

Every prediction held (1 to 4). The 56 codestreams total 67 812 443 bytes, over six times the 10 MB unread cap, and no
fill stopped: reading each stream as it is accepted is enough (*measured*, both systems). Prediction 5: the move was carried
by quinn without a rebind; the emulator's two networks both leave through its own NAT to the runner, so whether the
server saw a new address is not shown, and a phone's move between two real networks is not tested by it (*scope*).

**What was written, and what for** (580 lines, none of it Rust): the session, `Visit.swift` (129) and `Visit.kt` with
`Arms.kt` (164): one control stream, FoD framing, envelope check, digest; the app shells, `App.swift` and
`MainActivity.kt` (41); the build, `ios/build.sh` and three Gradle files (65): `swiftc` over the package's generated Swift
and its prebuilt simulator library, Gradle over Maven's AAR; the runner, `serve.sh`, `run-android.sh`, `run-ios.sh` and
`verdict.py` (181).

**Worked around:** none in the library. Ours: a second control stream per session was the pilot's defect (above). The
Swift package has no Xcode project; `swiftc` with the XCFramework slice's headers was enough. Kotlin 2.5.0 is needed (the
library: "consumers compile with Kotlin 2.4 or newer"); the repository's other Android trials pin 2.2.21.

**The library's defects met:** none that changed a frame. Seen: the first session of each run, and the change arm's,
ended at the server as "connection lost: closed", without the app's close code (2 of 7 on Android, 1 of 6 on iOS; the
rest "closed by peer: done (code 0)"); our server logs both at INFO, a normal end ([`../../WIRE.md`](../../WIRE.md)
§FoD messages). One compiler warning in the generated Swift (an escaped `protocol`).

**What the app holds:** the Android debug APK 12 623 161 bytes, of which `libweb_transport_ffi.so` 10 786 864 and
JNA's `libjnidispatch.so` 126 912 (x86_64 only); the iOS simulator app 13 180 KiB, its executable 13 487 136 bytes
(unstripped). Sizes of debug and simulator builds, not of a shipped app.

**Verdict, viability only:** `web-transport-ffi` 0.4.0, as published, opens our server's WebTransport unchanged on both
systems, refuses a wrong pin, carries a 56-frame series exact by a fill and by asks, and on the emulator kept its session
across the default network's change. Scope: one emulator image and one simulator runtime on GitHub's runners, loopback
or the emulator's NAT, one series, three rounds, behaviour only; no phone, no time, no real network move, and a library
one day old on Maven with one version (the review's m1), so its upkeep is not shown.

## In plain words, for the owner

A library someone else maintains can be our phone apps' whole connection to the server, with nothing changed on the
server: on an Android emulator and an iPhone simulator, tiny apps using it fetched every picture of the test series
correctly, every time, and refused a server with the wrong certificate. When the emulator's Wi-Fi was turned off midway, the
connection carried on by itself. That makes the "complete rewrite" route possible without our Rust in the app. It does not
yet show how it behaves on a real phone moving between real networks, how fast it is, or whether the library, one day old
in its Android form, will be kept up.
