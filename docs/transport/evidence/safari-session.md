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
the advice is dropped. *(Corrected 2026-12-25: this said "Nothing in `server/src/transport/` changes"; since the
WebSocket listener's `TCP_USER_TIMEOUT` (Linux-only in `socket2`), the job also drops that one call, so on macOS the
WebSocket keeps the OS's own give-up; the WebTransport and raw QUIC paths are untouched.)* The substitution is in the job, never committed to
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

* Setup, not counted: run `50933750360` at `66317728d`, both jobs failed building `patched/quinn-proto` (macOS's
  `sha256sum` has no `--status`); `1506813e1` puts GNU coreutils and sed first on the runner's path.
* **Counted**: run `50935132395` at `1506813e1`, 2026-12-22 00:30–00:33 UTC, both jobs through every round. This page
  was pushed at `2a2c320e9`, before it. Raw rows: [`lab/safari-session/rows/`](../../../lab/safari-session/rows/), one
  folder a runner (`rows.jsonl` a row a round, `where.txt`, `server.log`, the viewer's screenshots). `server.log` and
  `where.txt` are the artifact's with its ANSI colour codes stripped; the rest are byte-identical to it.
* The seeded order put the three `wt` rounds first (orders 1 to 3) on both runners, as registered: shuffled, not
  alternating. Behaviour only, so no verdict moves; the rerun below alternates.

## Results (*measured*, behaviour only)

Both runners: Safari 27.2, arm64. `macos-15`: macOS 15.8.3 (24H241), Safari build 20625.2.8.18.4. `macos-26`: macOS
26.7.3 (25G342), Safari build 21625.2.8.18.4. In every round `typeof WebTransport` was `"function"` and
`isSecureContext` true; every dial was `ready`.

| runner | arm | rounds | frame 0 exact | all 40 frames exact | a stall: frame, bytes delivered before it |
| --- | --- | --- | --- | --- | --- |
| `macos-15` | `wt` | 3 | 3 | 0 | 3 of 3: frame 7, 7 340 032 B (7 MiB), every round |
| `macos-15` | `ws` | 3 | 3 | 3 | none |
| `macos-26` | `wt` | 3 | 3 | 2 | 1 of 3: frame 23, 24 117 248 B (23 MiB) |
| `macos-26` | `ws` | 3 | 3 | 3 | none |

A stall is the client's own `FrameTimeoutError`, "no byte for 15000 ms"; no frame delivered was ever inexact. The
server's `session path` line agrees (its `sent=` field; `datagrams_tx` differs by at most 4): a full 40 MiB session
sent 29 413–29 438 datagrams, each `macos-15` `wt` session 5 158–5 160 (`datagrams_tx` 5 160–5 164) and the `macos-26`
stall 17 102, none lost; the peer closed each stalled session when the round ended. *Derived* from those counts (about
735 datagrams a MiB): the server stopped at about 7.0 MiB on `macos-15` and 23.3 MiB on `macos-26`, so the bytes
stopped at the sender, not in transit.

Where the server waited, from its close line (*measured*, `server.log`): every stalled `macos-15` session, the three
rounds and the viewer's three, ends `session closed by peer err=open uni: connection locally closed`, after
`misses=8` (frame 7 read from the store); the `macos-26` stall ends `err=write frame: connection lost: closed`. The
product opens **one unidirectional stream a frame** (`server/src/transport/link.rs:132`, `connection.open_uni()` in
`Media::send`), and `open uni` is the context of its first await (`link.rs:165`), which in wtransport 0.7.2 is
quinn's wait for the peer's stream credit (*derived* from their source by the blind review). So on `macos-15` the
server sent frames 0 to 6 whole and waited to **open** frame 7's stream: Safari did not raise the server's
unidirectional stream limit (*derived*; counting wtransport's control stream, the 9th server uni stream). On
`macos-26` it waited **writing**: a byte credit, the stream's or the connection's (*theory*, the connection's, since
22 earlier 1 MiB streams passed).

**The viewer** (one load a client a runner): with the default client and with `?client=ws` its status line ended
`error: frame <n>: <number>` on both runners, the fixture not decoding, as expected; P5 is not decided by it. The
server's log shows what the page did on `macos-15` with the default client: three WebTransport sessions in turn,
each sending 5 151–5 163 datagrams before the page closed it, so the page took the stall as a dead session and
re-dialled ([`../../ARCHITECTURE.md`](../../ARCHITECTURE.md) §Recycling before the stall), as built.

## Verdict, with its scope

* **P1, P2, P3 hold**: Safari 27.2 on macOS 15.8.3 and on macOS 26.7.3 opens our WebTransport session with a
  certificate it trusts, without a hash, and delivers frame 0 exact in 6 of 6 rounds; the WebSocket fallback delivers
  all 40 MiB exact in 6 of 6. T9's first cell is answered for those two, on loopback.
* **P4, mixed**: a stall appears on both, but not as predicted, and not on one axis. On macOS 15 every session stops
  after **7 frames**, the server waiting to open the 8th frame's stream (*measured* close line; stream credit,
  *derived*); with 1 MiB frames that is also 7 MiB, so these rows cannot say whether the bound is the frame count or
  the bytes. On macOS 26 it stopped once in three, after 23 frames, the server blocked writing (a byte credit,
  *derived*). The same Safari version behaves differently on the two systems. *Theory, not tested here*: the QUIC
  stack under Safari is the system's, so the macOS version, not Safari's, decides; and a fixed count is the shape of a
  credit never refilled (bug 319818, which does not say which credit).
* **What follows**: `recycleAtBytes: 16 MiB` would not have prevented any stall seen here. If macOS 15's bound is a
  stream count, a session stalls after about 7 frames whatever their size, and no byte threshold prevents it: frames
  of a few hundred KB would stall near 2 MiB; a recycle by frames a session would. If it is bytes, under 7 MiB would.
  The rerun below decided it: **frames** (7 frames of 128 KiB, 896 KiB, stalled the same way). Whether to turn
  recycling on for WebKit, and after how many frames, is the owner's decision.
* **Scope**: two GitHub-hosted macOS runners, one Safari version, loopback (no loss, about 1–3 ms), 3 rounds an arm a
  runner, one frame size (1 MiB), frames asked one at a time on one session (not the fill), the server built with
  pool reads in place of Linux's (§The server on macOS). Nothing here is an iPhone's or iOS's: the stall on an
  iPhone stays open.

### Corrected 2026-12-22 (after the blind review)

| Retracted | What is true |
| --- | --- |
| "Our media rides one stream, so a stream's credit and the connection's cannot be told apart" | the product opens one stream a frame; the server's close lines tell the two stalls apart: macOS 15 waits for stream credit, macOS 26 for byte credit (*derived*, §Results) |
| "On macOS 15 the session stops at the same byte count every time, near 7 MiB" | it stops after 7 frames, which with 1 MiB frames is also 7 MiB: frames and bytes confounded until the rerun |
| "on macOS 15 it would have to sit under 7 MiB" | the bound is 7 frames a session whatever their size (§Rerun, *measured*): no byte threshold prevents it; a recycle by frames does |

## In plain words

We drove the real Safari on two of GitHub's Mac machines against our own server on the same machine. Safari opens
our connection and gets a picture back byte for byte, both on the newer and the older macOS, and the slower
WebSocket backup works every time. But on the older macOS (15) every WebTransport connection froze after 7 pictures
(7 MB here, each picture 1 MB), every time, and on the newer one (26) one connection in three froze after 23 MB. Our
server sends each picture on its own lane, and on macOS 15 Safari stopped granting new lanes after 7; on macOS 26 it
stopped granting room on the lanes it had. A big study is far more than 7 pictures, so on those Macs today's viewer
would freeze, wait, reconnect and carry on, again and again. The "reconnect before 16 MB" safety valve we built would
come too late for macOS 15, and a second run with pictures one eighth the size froze after 7 pictures again: the limit
there is a number of pictures, not of bytes, so no byte-sized valve helps. Reconnecting every 6 pictures, or using the
WebSocket backup on that macOS, would; that choice is the owner's. Nothing here was run on an iPhone.

## Rerun 2026-12-22: frames or bytes (pre-registered before its run)

Pre-registered 2026-12-22 by the session that runs it, pushed before its first counted run (the result cites both
commits). The protocol above holds but for what this section changes.

**Decides**: is the macOS 15 stall bound by frames (streams) a session or by bytes, and so in which unit a WebKit recycle
should count (the owner's question: frames or bytes a session).

**Changes from §Protocol**: frames of **128 KiB** (40 a session, 5 MiB, under the 7 MiB seen), same SHAKE-256 bytes cut
to that size; arms **alternating**, `wt` first (`wt ws wt ws wt ws`), 3 rounds each, both runners; no viewer load. Same
workflow (`.github/workflows/safari-session.yml` at `f9b459403`, not carried into the release), same server build, same certificate path. Raw rows: `lab/safari-session/rows/frame-128k/<runner>/`.

**Predictions** (*theory*):

| # | prediction | from | refuted by |
| --- | --- | --- | --- |
| R1 | count-bound: on `macos-15` every `wt` round stalls at frame 7 (896 KiB delivered), the server's close line `open uni` | 7 frames each time, waiting for stream credit (§Results) | any `macos-15` `wt` round delivering all 40 frames |
| R2 | byte-bound: on `macos-15` no `wt` round stalls over 40 frames (5 MiB < 7 MiB) | the same 7 MiB read as bytes | any `macos-15` `wt` round stalling |
| R3 | `ws` all 40 exact in every round on both runners | §Results | any `ws` round not exact |

R1 and R2 exclude each other; the rows decide. `macos-26`'s one stall was at write (byte credit), so no stall there is
expected at 5 MiB; a stall at frame 23 there would say its bound counts streams too.

**Outcomes and what each leads to**:

* **R1 holds**: the unit is frames (streams) a session: a WebKit recycle on macOS 15 counts frames, under 7 a session,
  whatever their size; `recycleAtBytes` cannot prevent it. The owner's question becomes "recycle after how many frames,
  and is a session that short worth WebTransport there".
* **R2 holds**: the unit is bytes: a recycle under 7 MiB a session prevents it; the original verdict's number stands.
* **Neither** (a stall at another frame, or mixed rounds): reported as is, the unit undecided, no recycle recommended.

**Runs**: the first run on each runner that completes every round counts; failures before the first round are setup.

### Rerun: runs

* **Counted**: run `50955671007` at `1e8540f01`, 2026-12-22 02:37–02:42 UTC, both jobs through every round, the first
  run of this section (no setup run). This section was pushed at `61faa8148`, before it. Raw rows:
  [`lab/safari-session/rows/frame-128k/`](../../../lab/safari-session/rows/frame-128k/), one folder a runner, `server.log`
  and `where.txt` with the artifact's ANSI colour codes stripped.

### Rerun: results (*measured*, behaviour only)

Same machines as §Results: Safari 27.2 on macOS 15.8.3 (build 20625.2.8.18.4) and 26.7.3 (21625.2.8.18.4); every dial
`ready`, `typeof WebTransport` `"function"`, `isSecureContext` true. Order as registered, `wt ws wt ws wt ws`.

| runner | arm | rounds | all 40 frames exact | a stall: frame, bytes delivered before it | the server's close line |
| --- | --- | --- | --- | --- | --- |
| `macos-15` | `wt` | 3 | 0 | 3 of 3: frame 7, 917 504 B (7 × 128 KiB), every round | `open uni: connection locally closed`, after `misses=8`, 3 of 3 |
| `macos-15` | `ws` | 3 | 3 | none | — |
| `macos-26` | `wt` | 3 | 3 | none | `stream reset by peer` at the round's end, 3 of 3 |
| `macos-26` | `ws` | 3 | 3 | none | — |

A stall is again the client's `FrameTimeoutError`, "no byte for 15000 ms"; no delivered frame was inexact. The stalled
`macos-15` sessions `sent=` 655–657 datagrams (`datagrams_tx` 656–660), the full `macos-26` ones 3 691–3 706.

### Rerun: verdict, with its scope

* **R1 holds, R2 refuted; R3 holds.** On macOS 15 the stall comes after **7 frames a session whatever their size**:
  7 MiB at 1 MiB frames, 896 KiB at 128 KiB frames, the server waiting each time to open the 8th frame's stream. The
  unit is frames (streams) a session, not bytes (*measured* count; stream credit *derived*, §Results).
* **What follows**: on macOS 15 no `recycleAtBytes` prevents it; a WebKit recycle there would count frames, under 7 a
  session, so at 6 frames a session a 200-frame series takes 34 sessions in turn (*derived*). The owner's question becomes
  whether to recycle after how many frames, or to send WebKit on macOS 15 the WebSocket. macOS 26 did not stall in
  3 of 3 at 5 MiB, consistent with its one earlier stall being byte-bound (one stall, so not established).
* **Scope**: as §Verdict's, at one more frame size (128 KiB); two runners, one Safari version, loopback, 3 rounds an
  arm a runner. Nothing about an iPhone or iOS.
