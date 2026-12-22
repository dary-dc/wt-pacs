# Does Safari open our session and deliver one exact frame, and does the 16 MB stall appear?

The question: T9 of [`../design.md`](../design.md) — does WebKit negotiate our WebTransport session, and what the page does
when it cannot; and whether the stall WebKit bug 319818 reports shows on Safari for macOS. Asked by the measure queue of
2026-12-22; this page pre-registered 2026-12-22, before the first counted run, by the session that runs it (the queue's
rule: the page pushed first, its commit cited in the result). *Theory* and *measured* are labelled throughout.

## Sources (read 2026-12-22, quoted verbatim)

WebKit, *WebKit Features for Safari 26.4* (24 March 2026): "Safari 26.4 adds support for WebTransport, a modern API for
low-latency, bidirectional communication between clients and servers." and "When the underlying network environment
doesn't support QUIC, WebTransport can run over HTTP/2 and TCP as a fallback with the same API." It says nothing of
`serverCertificateHashes` or of flow control.

WebKit bug 319818, *[WebTransport] Flow control never refills*, status NEW, reported 2026-07-20: "After a short period
of time, the WebTransport connection on Safari will deadlock because it hits flow control limits." No comment says it
is fixed (read 2026-12-22).

Apple, *Requirements for trusted certificates in iOS 13 and macOS 10.15*: "TLS server certificates must present the DNS
name of the server in the Subject Alternative Name extension"; "TLS server certificates must contain an
ExtendedKeyUsage (EKU) extension containing the id-kp-serverAuth OID."; "TLS server certificates must have a validity
period of 825 days or fewer"; "TLS server certificates and issuing CAs must use a hash algorithm from the SHA-2 family
in the signature algorithm." The certificate below meets each; a local root is trusted with `security
add-trusted-cert -d -r trustRoot -k /Library/Keychains/System.keychain`, which Safari's trust evaluation reads.

## Protocol

**Decides**: T9's first cell, "one Safari session and one frame". Its second, the stall on an iPhone, is not decided
here: no claim for an iPhone from any outcome.

**Machine** (*behaviour only*, no time quoted as a phone's or a link's): GitHub's standard macOS runners, `macos-15` and
`macos-26` as separate jobs; each names its macOS and Safari version in its rows. Safari itself, driven by
`safaridriver` over W3C WebDriver (no Playwright: Playwright's WebKit is not Safari). The product's server
(`series-server`, `--websocket`) and the dev static host on the same machine, on `127.0.0.1`.

**The server on macOS.** `server/` reads with Linux's `preadv2(RWF_NOWAIT)` and advises with `posix_fadvise`, neither of
which macOS has. The job replaces those two function bodies before building (`lab/safari-session/macos_build.py`):
the non-blocking read answers "not resident", so every read takes the blocking pool path the server already has, and
the advice is dropped. Nothing in `server/src/transport/` changes. The substitution is in the job, never committed to
`server/`.

**Certificate**: a P-256 root made on the runner, trusted as above; a leaf it signs, SAN `IP:127.0.0.1` and
`DNS:localhost`, EKU serverAuth, 10 days, SHA-256. The client dials with no certificate hash, so the browser's own trust
decides, as a deployment with a public certificate does ([`../../devices.md`](../../devices.md) §4).

**Fixture**: a synthetic series of 40 frames of 1 MiB each (40 MiB), each frame's bytes SHAKE-256 of `safari-session/<i>`,
packed by `pack-series`. Not an image: the bytes are checked, nothing decodes. Its limits: one frame size, loopback,
no loss, a runner's CPU.

**Arms**: `wt` (`client/transport/ts/dist/session.js`, WebTransport) and `ws` (`dist/ws-session.js`, the WebSocket
fallback), 3 rounds each, in an order shuffled with seed 22 (Python's `random.Random(22)`), each round a fresh Safari
WebDriver session and one transport session. In each round the page records `typeof WebTransport` and
`isSecureContext`, dials, asks frame 0 and checks its SHA-256 (**the one frame**), then asks frames 1 to 39 one at a
time on the same session, each checked. A frame not delivered within the client's own 15 s frame timeout, or any
error, ends the round: the row records the frame, the error and the bytes delivered on that session before it.

**The page when it cannot**: the product viewer (`/`) opened in Safari with the default client and with `?client=ws`,
its status line read after 20 s and a screenshot kept. The fixture does not decode, so a decode error there is expected
and is not a finding; what is recorded is whether the transport reached the frames or which error the page shows.

## Predictions (*theory*)

| # | prediction | from | refuted by |
| --- | --- | --- | --- |
| P1 | `typeof WebTransport` is `"function"` on a Safari ≥ 26.4 | the 26.4 post | `"undefined"` there |
| P2 | `wt` dials and frame 0 is exact in every round | P1, a trusted certificate | any `wt` round failing at dial or at frame 0 |
| P3 | `ws` dials and every frame is exact in every round | the same envelopes over TLS + TCP | any `ws` round not exact |
| P4 | `wt` stalls: a frame times out with at most about 16 MB delivered on the session | bug 319818, open | every `wt` round delivering all 40 MiB exact |
| P5 | the viewer with the default client reaches the frames on `wt` (the error, if any, is the decode's) | P2 | a transport error on the status line |

## Outcomes and what each leads to

* **P1 and P2 hold**: Safari for macOS negotiates our session; T9's first cell is answered for that Safari and that
  macOS, and no Safari-specific opening path is needed there.
* **P1 fails, or P2 fails at dial**: the page on that Safari needs the WebSocket; T6's fallback question gains a
  measured case; the error recorded says which (API absent, certificate, origin).
* **P4 holds** (a stall near 16 MB): `recycleAtBytes` for WebKit becomes a candidate default, the owner's to decide,
  with the stall observed on macOS only.
* **P4 fails** (no stall over 40 MiB): no stall on this Safari for macOS on loopback; the bug stays open and an
  iPhone stays unmeasured, so nothing about iOS changes.

## Runs

Runs that fail before the first round (the build, the certificate, the driver) are setup and listed here, not counted.
The first run on each runner that completes every round is the counted run.
