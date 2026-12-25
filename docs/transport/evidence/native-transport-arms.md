# Our own QUIC against the standard clients of HTTP/3, HTTP/2 and WebSocket, beside the page's WebTransport

*Pre-registered 2026-12-25 by the session that builds and runs it (the brief's, no other session at hand); its review
is blind (§8). **The protocol; what is measured is in §11 alone.** Every prediction is **theory** (arithmetic marked
**derived**); a number from a run cites its file. This page is pushed before the first counted row, and the run cites
the commit that holds it. An amendment goes in before a counted row or not at all. Amended 2026-12-25, before any
counted row, after the smoke (runs 51818801866 and 51820548735, not counted): when each arm re-asks the fill's remainder
(§5), and a native client holds its connection until the driver has read the server's sockets; after the pilot (run
51825288622), bytes as the relay counts them (§6).*

## 1 · The decision

**Does our own transport earn its code in an app, or would a standard client of a standard protocol do as well?** The
direction under study keeps the page whole and makes the transport native (the owner, 2026-12-25); the native part is
smaller if the system's or a common library's client can carry the frames.

| outcome, per lossy link form (§4) | what it leads to |
| --- | --- |
| **A.** On at least one of F, J, G, **every** standard arm (NH3, NH2, NWS) is `worse` than NQ in both runs | our own QUIC earns its code on that form: it beats the best standard client by more than the bar (`aa_rule.py`, 5 %) on a metric a reader meets |
| **B-X.** A standard arm X is `tie` or `better` than NQ on F, J **and** G, in both runs | a standard client of X's protocol does as well on that form: the app could carry the frames on the system's or a common library's X client (§3 names which, on which phone), with less of ours to keep |
| **C.** Anything else | not decided on that form; the cells are named |

Across forms: A on any lossy form keeps our QUIC for that form, scoped to it; B-X on every lossy form says X's standard
client ties ours on this rig. **NQS** (§5) is not a standard arm: it is our wire with the HTTP arms' abort, and is read
beside A and B as what our QUIC could do at an ask with a client change. Its verdicts never make an outcome.

**The network change is not decided here.** "Or does at a network change what none of them does" (the brief) needs a
change of network; on a Linux runner this page has none. §3 says from sources what each platform's client promises at
a change, and §12 measures it on the Android emulator.

**The page's WebTransport** (WT, the browser's) runs in the same rounds on the same runner: the bar to be at least as
good as. Its comparison is reported (§8, the second reading), and makes no outcome.

## 2 · What is on file, and is not repeated

* [`exact-frames-under-loss.md`](exact-frames-under-loss.md) §11 (2026-12-22, Chrome 158, the same forms, relay and
  series): the browser's arms. On every lossy form WT ties H3 on F and beats H2 and WS at 150 ms; **every `fetch` arm
  beats WT on J, ×0.30–0.55**, because an ask on WebTransport waits behind what the fill had already written, which an
  HTTP abort throws away (*theory* there); G mixed. Its rows are this page's comparison for the browser's H2, H3 and WS
  arms and are not redone: a row from another machine is never set beside one of this run (§9).
* The same page: **quinn's `bbr` overflows the relay's 100 ms queue at 150 ms on every visit** (about half its packets
  dropped at the queue), the kernel's `bbr` about 3 %. Every QUIC arm here is served by quinn's `bbr`, every TCP arm by
  the kernel's, so the same confound holds and is named in every TCP cell.
* [`../../WIRE.md`](../../WIRE.md) §The raw QUIC mapping and §An ask during a fill: the raw QUIC session is served by
  the WebTransport path's code; an ask ends the running fill, and the client re-asks the rest.
* [`../../client/evidence/native-client-wire-parity.md`](../../client/evidence/native-client-wire-parity.md): a cold
  fill's first frame over raw QUIC ties WebTransport's (+0.6 and +1.1 ms at 20 and 50 Mbit/s, inside the A/A).
* [`connection-migration.md`](connection-migration.md), [`migration-mechanics.md`](migration-mechanics.md),
  [`apple-network-change.md`](apple-network-change.md): what each stack does at a change of network (§3 quotes them).

## 3 · The standard clients on the phones, from sources (theory)

| phone | client | HTTP/3 | HTTP/2 | WebSocket | at a change of network, as documented |
| --- | --- | --- | --- | --- | --- |
| Android 14+ | **HttpEngine** (`android.net.http`, API 34) | yes | yes | no class for it (`connection-migration.md`: "The package's classes (`HttpEngine`, `UrlRequest`, `BidirectionalStream`, …) include no WebTransport") | `setDefaultNetworkMigration`: "If enabled, active QUIC connections will be migrated onto the new network when the platform indicates that the default network is changing."; the default is "platform default value", not stated (*document*, quoted in `connection-migration.md`) |
| Android | **Cronet** (the same stack as a library) | yes | yes | no | the same options; "// Explicitly disable network-change migration on Cronet." (`url_request_context_config.cc`, tag `160.0.8195.60`, *source code*, quoted there) |
| Android | **OkHttp** (`square/okhttp` README, master, read 2026-12-25) | **no**: its list of specifications names "HTTP/1.1 - RFC 9112", "HTTP/2 - RFC 9113", "Websockets - RFC 6455", and no HTTP/3 | yes | yes | "OkHttp perseveres when the network is troublesome: it will silently recover from common connection problems." A recovery is a new connection (*theory*: no migration over TCP) |
| iOS | **URLSession** | yes (WWDC22 10078's code, "Enable connection migration on URLSessionConfiguration for HTTP/3") | yes | `URLSessionWebSocketTask`, "A URL session task that communicates over the WebSockets protocol standard.", iOS 13.0 (Apple's reference, read 2026-12-25) | `multipathServiceType = .handover`: "Using connection migration eliminates those stalls." (WWDC22, quoted in `connection-migration.md`); for TCP, Multipath TCP, which "requires the destination server to have Multipath TCP enabled" (`candidate-discovery.md`); whether `URLSessionWebSocketTask` honours it is *not found* there |
| iOS | **Network.framework** | QUIC (`NWProtocolQUIC`) | — | yes | `NWParameters.MultipathServiceType.handover`: "Enable multipath, but only use other interfaces when the primary interface is lost." |

**What the Linux arms stand for (theory).** HttpEngine and Cronet are Chromium's network stack, the one that carried the
browser's H2 and H3 arms on file; without the renderer, the worker and their copies, a native app on them would be
nearer this page's NH3 and NH2 at the wire than the browser's arms are, if the stack and not the page made the
difference. No Rust client here is Cronet's, OkHttp's or URLSession's: NH3, NH2 and NWS are **common libraries of the
protocol** (hyperium `h3`, `h2`, tungstenite), each set as §5 says, against the same servers. A tie here says the
protocol and a standard library do as well on this rig; which platform client does as well on a phone is the row of
§10's question.

## 4 · Link forms

[`exact-frames-under-loss.md`](exact-frames-under-loss.md) §4, unchanged: the relay `lab/scripts/link_impair.py --tun`,
20 Mbit/s each way, a 100 ms tail-drop queue, loss each way; `c40`, `c150` (clean: the brief's clean form, the run's
control), `r1-*`, `r3-*` (iid 1 and 3 %), `b1-*`, `b3-*` (bursty, mean run 4), at 40 and 150 ms RTT. One relay
process a visit.

## 5 · Arms, each at its best

One runner a form, one series, the same envelopes. The servers are those of the page on file: the release's
series-server with this branch's `lab-get` path (`8b550fc82`, ported), and the web image's nginx 1.29.8. Every native
client is `lab/native-arms` (`lab/htj2k-transports/README.md` §Native arms), grants **6 MB a stream and 15 MB a
connection** (Chromium's QUIC defaults, which `client/native` grants), pins the certificate by its SHA-256, and runs on
the driver's two cores.

| arm | client | server | why this is its best |
| --- | --- | --- | --- |
| **NQ** (reference) | raw QUIC on `wt-pacs/1`: `stream_frames 0..15` on the control stream, a server uni a frame; at a jump `request_frame 40`, and the fill's remainder re-asked on frame 40's head, from its first frame with no byte yet | `--raw-quic`, defaults (`bbr`, one uni a frame, asks ranked above the fill) | the product's wire and server as they ship, without the browser |
| **NQ′** | NQ again | the same | the A/A arm |
| **NQS** | NQ, and an ask stops (`STOP_SENDING`) every media stream open before it and any opened after it but the asked frame's, until the next fill; the remainder re-asked on frame 40's last byte from its first frame not whole | the same | our wire with the HTTP arms' abort: what the server had written for the fill is not sent. Not a standard arm (§1) |
| **NH3** | hyperium `h3` 0.0.8 on quinn, the fill shape of `fetch-session.ts`: one ranged `GET` of the fill; a jump aborts it (the request stream dropped, so `STOP_SENDING`), `GET`s frame 40, and on 40's last byte `GET`s the rest from the first byte not received | the `lab-get` path: HTTP/3 on its own quinn endpoint from the same `TransportTuning`, so `bbr` | the fill shape measured fastest for an ask during a fill (§2); the server's own controller |
| **NH2** | the `h2` crate 0.4 over tokio-rustls, TLS 1.3, `TCP_NODELAY`, the stream window 6 MB and the connection window 15 MB; the fill shape | nginx, HTTP/2, TLS 1.3, `tcp_nodelay on`, kernel `bbr`, `tcp_notsent_lowat` 16384 (as §5 on file) | a stock server tuned for priorities; the client's windows the browser's QUIC ones (*not read*: Chromium's HTTP/2 windows) |
| **NWS** | tungstenite 0.28 over tokio-rustls, `TCP_NODELAY`; FoD as text messages, envelopes as binary messages; the remainder re-asked on 40's head from its first frame with no byte yet | `--websocket`, kernel `bbr` and `tcp_notsent_lowat` as NH2 | the product's own fallback without the browser |
| **WT**, **WT′** | the page, the release's downloader in headless Chrome, as on file | as NQ but for `--raw-quic`, not given | the bar; its own A/A |

**When the remainder is re-asked.** The downloader re-asks the fill on the asked frame's head; the page's HTTP carrier
(`fetch-session.ts`) hands a frame over only whole, so on file the browser's H2 and H3 re-asked on frame 40's last byte,
and WT and WS on its head. Each native arm does as its browser counterpart: NQ and NWS on the head; NH3, NH2 and NQS on
the last byte. *Measured in the smoke, not counted*: re-asked on the head, the HTTP arms' rest shared the link with
frame 40, and their J at `c40` was ≈ 1.77 s against the browser's 0.95–1.00 s on file.

**Not an arm, and why.** OkHttp, HttpEngine, Cronet and URLSession do not run on Linux runners in this build (§3, §10);
stock nginx over HTTP/3 (its sender cannot be set, `exact-frames-under-loss.md` §5); a second QUIC controller.

## 6 · Cells and metrics

[`exact-frames-under-loss.md`](exact-frames-under-loss.md) §6's visits and metrics, unchanged: **plain** (frames 0–15,
34.3 MB) and **jump** (frame 40 asked when frame 4 lands). *t₀* is the client's start, the dial included; a time ends at
a frame's last byte. **F** (the fill), **J** (the jump), **G** (the largest wait between in-order completions) decide;
F0, JF, G99 inform. Added here, informing only:

* **BR** and **BRJ**, bytes sent per byte needed: the relay's `server->client` offered bytes (IP packets) over the
  frames' envelopes, every arm alike. *Amended after the pilot, before any counted row*: the page said B and BJ as
  [`sent-bytes.md`](sent-bytes.md) defines them, which need the server's telemetry build for the QUIC arms; this run's
  server has none, so B and BJ exist for the TCP arms only and are not read.
* **CPU**, plain visits: the client process's user and system time over the visit plus the server process's
  (`clientCpuMs + server.cpuMs`, ms). A native arm only: a browser's processes are not counted. *Theory*: this is a
  Linux x86 runner's, never a phone's.

## 7 · Predictions (theory), and what refutes each

Ratios are the arm's to NQ in the same round; < 1 is faster. A prediction **holds** when the median ratio lies in its
band, else it is a **miss**. NQ′ ties NQ everywhere.

**NQ's own times (derived).** NQ is WT's server path with another client: F ≈ 14.5 s at 40 ms and ≈ 15 s at 150 ms; J
as WT's on file, 1.8–2.2 s at 40 ms and 3.1–3.9 s at 150 ms, since what J waits behind is the server's written fill
(§2), not the browser.

| arm | F | G | J | why (theory) |
| --- | --- | --- | --- | --- |
| WT | ×0.97–1.05 | ×0.9–1.2 | ×0.9–1.15 | the same server and sender; the browser adds its hops and a worker, milliseconds against seconds |
| NQS | ×0.97–1.03 | ×0.95–1.10 | ×0.3–0.6 | the stop throws away what was written, as an HTTP abort does; the remainder then waits for 40 |
| NH3 | ×0.97–1.03 | ×0.95–1.5 at 150 ms, ×0.9–1.1 at 40 ms | ×0.3–0.6 | as the browser's H3 to WT on file: the same quinn sender; one fill stream waited longer at 150 ms there |
| NH2 | ×1.0–1.06 at 40 ms, ×1.04–1.25 at 150 ms | ×0.65–1.0 at 150 ms, ×0.9–1.2 at 40 ms | ×0.3–0.6 | as the browser's H2 to WT: the kernel's sender meets the queue unlike quinn's (§2) |
| NWS | as NH2 | as NH2 | ×0.45–1.0 | as the browser's WS to WT: the server reads an ask between frames |

**So the lean (theory): outcome C on every lossy form.** No A, since NH3 and NH2 beat NQ on J; no B-NH3, if NH3's G is
`worse` at 150 ms as the browser's H3 was; at 40 ms **B-NH3 is possible**, if its G ties there. **What refutes the
lean**: any standard arm `tie` or `better` on F, J and G on a 150 ms lossy form (a B there), or NQ `better` than every
standard arm on a decision metric (an A); NQS's J outside ×0.3–0.6 (the ask's wait is then not what the fill had
written); WT's J outside ×0.9–1.15 (the browser, not the server, would then make the page's J).

**CPU (theory, a runner's).** The TCP arms leave acknowledgement, segmentation and retransmission to the kernel, which
the process times do not count, so NH2 and NWS below NQ, ×0.5–0.9; NH3 against NQ ×0.9–1.2 (the same quinn on both
ends, HTTP/3's framing). Reported, not decided.

## 8 · The rule, fixed before any row

**Checks**, as [`exact-frames-under-loss.md`](exact-frames-under-loss.md) §8, each with a mutant that must fire on a
runner before any counted row (plan mode `mutants`, the form `b3-150`, one round):

1. **The controller**: `congestion=bbr` on the banner's `transport=` (and `lab_get=` for NH3); `ss -tin` reads `bbr`
   on the server's sockets every NH2 and NWS visit. Mutant `cubic` on NH2 and NWS.
2. **The loss, each way**: as on file. Mutants `ge-r-100` and `one-direction-log` on NQ.
3. **The protocol**: every native visit records the ALPN its client negotiated (`wt-pacs/1`, `h3`, `h2`) or
   `websocket`, and NWS's server socket the upgrade; otherwise `VOID`. A native client cannot fall back, so this check
   has no mutant here; on file it had `no-force-quic`.
4. **The jump took effect**, for every arm whose jump aborts or stops the fill (NQS, NH3, NH2): frame 40 lands before
   every fill frame owed at the ask but the one then in flight. Mutant `ask-after-fill`: the client holds its ask until
   the fill is whole.
5. **The bytes**: every frame of a native visit equal, byte for byte, to its envelope in `series.bin`; a browser
   visit's decoded samples against the series' XXH3-64 as on file. Mutant `digest`: one byte of frame 0's expected
   envelope flipped, on every native arm.

**Order.** Per form, a Williams square over the eight arms (`lab/order.mjs`), **eight rounds a run, one period**; in
each round the arms' plain visits, then their jump visits, in the square's order; 10 s idle between visits; a relay a
visit with its seed from form, run, round, arm and kind. **Two runs** a form, each one job on its own runner.

**Pilot.** Two rounds a form, not counted: the visit timeouts, three times the slowest arm's pilot median per kind,
written to `lab/htj2k-transports/native-timeouts.json`; check 2 pooled. A visit at the limit is a `TIMEOUT` at the
limit; a link failure is `failed`, counted as a `TIMEOUT` (on file, the build's reading).

**The verdicts.** `lab/htj2k-transports/summary.py --ref NQ` over both runs' rows: `aa_rule.py` at `--bar 0.05`, run 2
as `--confirm`, NQ′ the A/A, per form and metric (F, J, G; F0, JF, B, BJ and CPU inform). The outcome of §1 from F, J
and G. **The second reading**, the bar: `summary.py` with WT and WT′ as reference over the same rows, each native
arm's verdict against the page's WebTransport.

**Where the host saturates.** As on file: a visit whose busiest core passes 95 % over the visit is `VOID`; a form over
25 % `VOID` is read strict and round-paired. Nothing is claimed past 20 Mbit/s or the runner's four cores.

## 9 · Fixtures and limits, set now

* **Series**: `dbts_b1`, HTJ2K lossless through the ingest, frames 0–15 (34 277 351 B of codestream) and 40 (2 123 432 B),
  as on file (`lab/htj2k-transports/fixture.sh`); the run takes the cached series and refuses other sizes.
* **Runner**: GitHub-hosted `ubuntu-24.04`, 4 vCPU; a form is one machine and **nothing is compared across machines**,
  so no ratio here is set beside one on file, and no time here is a phone's.
* **Link**: the relay's model only, 20 Mbit/s, a 100 ms tail-drop queue; quinn's `bbr` overflows it at 150 ms (§2).
* **Clients**: Rust libraries on Linux, none of them a phone's platform client (§3); the browser is Chrome as the runner
  ships it (158 on file), headless.
* **Not covered**: a change of network (§12 has it, on the emulator), a phone's radio, other series, many viewers on one server, a CDN.

## 10 · For the owner, in plain words (before the run)

An app that keeps our page and makes only the transport native has to choose what that transport is: our own QUIC,
which we wrote and must keep, or a standard protocol whose client the phone already has. This run puts our QUIC client,
and clients of HTTP/3, HTTP/2 and WebSocket from common libraries, side by side on the same lossy links, with the
page's own WebTransport in the same rounds as the bar. If a standard client is as fast on the fill, the jump and the
longest wait, the app can lean on it and keep less of ours. Theory expects no clean answer: the HTTP clients should win
the jump because they can throw away what the server had queued, and lose the fill at long round trips. A variant of
our own client that does the same throwing away is in the run, to tell the transport from the shape of the ask. What
happens when the phone changes network is not measured here: the platform's clients make different promises (above),
and a row on the Android emulator is owed for that.

## 11 · Results, 2026-12-25 (measured)

Run by the session that wrote the page (no other at hand), as amended before any counted row (rows cite `c373b0d79`).
**Fixtures**: `dbts_b1` frames 0–15 and 40 as §9; two runs, each form one job on its own GitHub-hosted `ubuntu-24.04`
runner, the 20 jobs at once; headless Chrome 158.0.8127.88 for WT and WT′; eight counted rounds of the eight arms a
form and run, **2 560 visits**, runner run 51828616413 at `c0fd18e78`. Rows: `lab/htj2k-transports/rows/native/counted/`
(`FORM-run-N.jsonl`, the runner's checkout prefix cut from the banner's series path); `summary.md` is
`summary.py --ref NQ`'s output, `summary-wt.md` the second reading's, `aa/` and `aa-wt/` `aa_rule.py`'s inputs, all
recomputable (`python3 lab/htj2k-transports/summary.py --ref NQ OUT rows/native/counted/*.jsonl`). Pilot: run
51825288622, `rows/native/pilot/`, not counted. Smoke and mutants: runs 51818801866, 51820548735 (the harness faults
§5's amendment names) and 51823178945.

**Interventions.** Every mutant fired on a runner before any counted row (run 51823178945): `cubic` check 1 on NH2 and
NWS, `ge-r-100` and `one-direction-log` check 2 on NQ, `ask-after-fill` check 4 on NQS, NH3 and NH2, `digest` check 5
on the five native arms. In the counted rows: every TCP visit read `bbr`; every native visit spoke its arm's ALPN;
check 4 never stopped a run; every frame delivered was exact. **2 `VOID`** (NWS at `b3-150`, one a run: a timed-out
visit's socket gone before it was read), **5 `TIMEOUT`**, all TCP and all 150 ms but one: NH2 three (`b3-150`,
`b1-150`, `b3-40`), NWS two (`b3-150`); in the pilot one NH2 jump at `b3-150` lost 93 s before frame 40 landed and
nginx then closed the connection (*theory*: TCP's retransmission timeout backing off through a burst, then nginx's
`send_timeout`, 60 s by default). No QUIC visit timed out.

**Where the host saturates.** Not reached: the busiest core over a visit at most 0.32 (median 0.09); over one second
1.00 at least once, inside no visit's 95 % rule; relay guard p99 at most 0.80 ms. The link, 20 Mbit/s, binds every
cell. Nothing is claimed past 20 Mbit/s, four cores, Linux, or Chrome 158.

**Median ratios to NQ, run 1 / run 2, and `aa_rule.py --confirm` verdicts** (`W` worse, `B` better, `T` tie, `n` not
conclusive). From `summary.md`:

| form | F: NH3 · NH2 · NWS | G: NH3 · NH2 · NWS | J: NH3 · NH2 · NWS | J: NQS | outcome |
| --- | --- | --- | --- | --- | --- |
| `b3-150` | 1.00 T · 1.10 W · 1.11 W | 0.85/1.09 n · 0.80/0.86 n · 0.74/0.85 B | 0.35 B · 0.33 B · 0.47/0.49 B | 0.53/0.55 B | C |
| `r3-150` | 1.00 T · 1.10/1.13 W · 1.10/1.11 W | 1.12/1.06 n · 0.83/0.89 n · 0.80/0.82 B | 0.36/0.42 B · 0.32/0.37 B · 0.47/0.54 B | 0.50/0.64 B | C |
| `b1-150` | 1.00 T · 1.07 W · 1.08/1.09 W | 1.13/0.93 n · 0.89/0.77 n · 0.92/0.77 B | 0.36/0.37 B · 0.31/0.33 B · 0.46/0.53 B | 0.55/0.60 B | C |
| `r1-150` | 1.00 T · 1.07/1.08 W · 1.08/1.09 W | 0.98/1.07 n · 0.86/0.90 n · 0.87/0.92 n | 0.42 B · 0.36/0.38 B · 0.54/0.56 B | 0.57/0.64 B | C |
| `c150` | 1.00/1.01 T · 1.05 W · 1.06 W | 0.99/1.11 n · 0.94/0.99 n · 0.97/1.01 n | 0.42/0.45 B · 0.38/0.39 B · 0.63/0.65 B | 0.71/0.73 B | (control) |
| `b3-40` | 1.00 T · 1.05 W · 1.05 W | 0.96/1.01 n · 1.11/1.16 n · 1.12/1.16 n | 0.53/0.54 B · 0.52/0.53 B · 0.97 n | 0.62 B | C |
| `r3-40` | 1.00 T · 1.04/1.05 T · 1.04/1.05 T | 0.95/1.01 n · 1.14 W · 1.13/1.15 W | 0.52/0.54 B · 0.52/0.60 B · 0.94/0.95 n | 0.59/0.61 B | C |
| `b1-40` | 1.00 T · 1.02 W · 1.02 W | 1.04/1.01 n · 1.16 W · 1.16 W | 0.55 B · 0.53/0.54 B · 0.98/0.99 T | 0.60 B | C |
| `r1-40` | 1.00 T · 1.02 W · 1.02 W | 0.98 n · 1.15/1.18 n · 1.12/1.14 n | 0.52/0.53 B · 0.50/0.53 B · 0.95/0.96 T | 0.59/0.63 B | C |
| `c40` | 1.00 T · 1.01 W · 1.02 W | 1.01/1.02 T · 1.19 W · 1.19 W | 0.55 B · 0.53 B · 0.99 B | 0.60/0.61 B | (control: B-NH3) |

**Outcome C on every lossy form** (§1): not A, since no metric has every standard arm `worse` (NH3 ties F everywhere
and is never `worse` on G; NH3 and NH2 are `better` on J everywhere); not B for any arm, since NH2 and NWS are `worse`
on F on every lossy form but `r3-40`, and NH3's G is `not conclusive` on every lossy form. On the clean `c40` control
NH3 meets B (F and G `tie`, J `better`); that form decides nothing (§1). The cells, by metric:

* **F, the fill: our QUIC ties hyperium's HTTP/3 on quinn and beats the TCP arms.** NH3 ×0.995–1.007 everywhere; NH2
  and NWS ×1.02–1.05 at 40 ms and ×1.05–1.13 at 150 ms, as the browser's H2 and WS were against WT on file. The same
  confound holds: at 150 ms only the quinn senders overflow the relay's queue (below), so part or all of the TCP arms'
  loss there may be the senders' (*theory*, as on file).
* **J, the jump: every standard HTTP client beats our QUIC by about half or more**: NH3 ×0.35–0.55, NH2 ×0.31–0.60;
  NWS ×0.46–0.65 at 150 ms and ×0.94–0.99 at 40 ms. NQ's J is 1.8–1.9 s at 40 ms and 2.8–3.7 s at 150 ms; NH2's and
  NH3's 0.95–1.37 s. **NQS**, our wire with the fill's streams stopped at the ask, closes most of the gap but not all:
  ×0.50–0.73 (1.08–1.15 s at 40 ms, 1.9–2.0 s at 150 ms): of the time NQ trails NH3 (medians, 0.8 s at 40 ms, 1.6–2.4 s
  at 150 ms), the stop removes between half (`c150`) and seven eighths (`c40`). So that part of NQ's slower jump is what
  the server had written for the fill (*measured* by NQS's intervention), not the transport; what keeps NQS behind
  NH3, 0.1–0.8 s, is *not measured* (*theory*: frames the server opened before it read the ask, stopped only when
  their streams reached the client, and the remainder re-asked whole). The page's own client stopping the fill's streams at a jump is
  already a design under review, `a-jump-during-a-fill.md` on `claude/jump-wait` (PR 632); this run adds nothing to do
  but its number on our wire without the browser.
* **G, the longest wait: not decided on any lossy form.** The TCP arms' G is `better` than NQ's at three bursty and
  random 150 ms forms for NWS (×0.74–0.92) and `worse` at 40 ms (×1.11–1.19, `worse` at `r3-40`, `b1-40` and `c40`); NH3
  against NQ ×0.85–1.13, `not conclusive`: NQ′'s own spread is that wide.
* **JF**: after a jump the HTTP arms finish the series 3–18 % sooner (`better` at 40 ms and at `c150`), NQS 7–8 % at
  40 ms, a tie at 150 ms.
* **BR, bytes offered per byte needed**: at 150 ms every quinn-sent arm offers the relay about twice what the TCP arms
  do (NH2 and NWS ×0.51–0.54 of NQ; NH3 and NQS tie NQ); at 40 ms all ×0.99–1.00. This is the excess of
  [`sent-bytes.md`](sent-bytes.md), on file and decided as our sender's; nothing new is to be done here.
* **CPU over a plain visit, client + server, ms** (a runner's, never a phone's): NQ 330 + 330 at `b3-40` to 513 + 860
  at `b3-150`; NH3 the same (×0.98–1.01, `tie`); NWS's client 89–246 and server 85–130; NH2's client 90–216 and its
  server **not counted** (nginx's worker runs under a wrapper whose process time is read, so 0): NH2's `better` on CPU is
  the client's alone and is not read. The kernel's TCP is not in any process's time (§7).

**The bar, the page's WebTransport** (`summary-wt.md`, the same rows, WT and WT′ as reference): NQ ties WT on F on
every form but `b1-40` (`worse`, ×1.006–1.012); NQ's G and J against WT are `not conclusive` on every lossy form
(J `better` at `c150`, ×0.86–0.88); NQ finishes the series after a jump sooner than WT (JF ×0.87–0.97, `better` on 9 of
10 forms). Every native standard arm is `better` than WT on J on every form but NWS at 40 ms. So without the browser
our QUIC is at least as good as the page's WebTransport here, and the standard HTTP clients jump faster than both.

**Against §7's predictions** (median ratios, each run): WT's F holds (×0.986–1.003); WT's G misses at `b1-150` run 1
(×1.28), `r1-150` run 2 (×1.28), `c150` run 2 (×1.22), `b3-40` (×1.23–1.25), `r3-40` run 1 (×1.26) and `b1-40`
(×1.28–1.52); WT's J misses at `r3-150` run 1 (×0.84), `c150` run 1 (×1.16), `b3-40` run 2 (×1.21), `r3-40` run 1
(×1.19) and `b1-40` run 1 (×1.30). NQS's F holds; its G misses in five cells (×0.86–0.95, and ×1.19 at `c150` run 2),
as wide as NQ′'s own spread; its J misses in 13 of 20 cells, all above the band (×0.60–0.73: `r3-150` and `r1-150` run
2, `c150`, `b3-40`, `b1-40`, `c40`, and `r3-40` and `r1-40` run 1). NH3's F and J hold everywhere; its G misses at
`b3-150` run 1 (×0.85) and `b1-150` run 2 (×0.93). NH2's F, G and J hold everywhere. NWS's F and J hold; its G holds
but at `c150` run 2 (×1.01). CPU misses low for NWS and NH2 (×0.06–0.63 against ×0.5–0.9), for the reasons above.
**The page's lean (C on every lossy form) holds.** One of §7's refuting conditions is met in part: NQS's J lies above
×0.6 in 13 cells, so not all of the ask's wait on our wire is what the fill had written (above).

**Verdict, with its scope.** On this rig (20 Mbit/s, the relay's queue, Linux runners, Rust libraries, one series),
our own QUIC does not beat the best standard client by the bar on any metric a reader meets, and no standard client
ties it on all three: HTTP/3 ties our fill and jumps in half the time; HTTP/2 and WebSocket fill 2–13 % slower. Most of
our slower jump is the fill the server had written, which our wire can stop as HTTP does (NQS). Nothing is said about a
change of network (§10's row), a phone, or a platform's own client.

**For the owner, in plain words.** We raced our own QUIC client against standard clients of HTTP/3, HTTP/2 and
WebSocket from common libraries, and against the page's own WebTransport, on the same lossy links, 2 560 visits. On
filling a series, our QUIC and HTTP/3 are equal and the TCP-based two are a little slower, more so at long round
trips. On jumping to a far frame during a fill, HTTP/3 and HTTP/2 get there in about half our time, because cancelling
an HTTP request throws away what the server had already queued, and our wire does not. When we taught our client to
cancel the same way, it got most of the way there. Without the browser our client is at least as fast as the page's
WebTransport. So the run does not say our transport earns its code on speed alone, nor that a standard client can
replace it: HTTP/3 is as good on the fill and better on the jump here, which makes a standard HTTP/3 client (HttpEngine
on Android, URLSession on the iPhone) a real candidate, but what decides it is the network change, which this run does
not measure and the next row does. Two things are worth doing either way: let a jump cancel what the fill had queued
on our wire, and keep in mind that the TCP clients' numbers at long round trips are partly our sender's overflow, not
TCP's.

## 12 · At a change of network: the platform's own clients on the Android emulator

*Pre-registered 2026-12-25 by the session that builds and runs it (its queue row's brief, §10's owed row), pushed
before any run; its review is blind. Behaviour and the reader's added wait only: **no time here is a phone's**. An
amendment goes in before a counted row or not at all. Labels as above: **theory**, **derived**, **measured**. Amended
2026-12-25, before any counted row, after the pilots (runs 51849905653, 51852236329, 51854238416, not counted): the
switch-client logs no digest, so check 2 reads its frames by length; the mutant runs in the counted job, before the
counted rounds, under its own label.*

### 12.1 The decision

| outcome | what it leads to |
| --- | --- |
| **L-X.** A platform client X carries the fill across Wi-Fi lost with mobile kept (§12.5) with no more added wait than our raw QUIC | the app can lean on X at a change too, on Android: our own transport's code at a change is not what keeps it |
| **O.** No platform arm does | our own transport's code at a change is earned, on Android, on this rig |

"Our raw QUIC" is the better of `lab/switch-client`'s **reconnect** and **migrate** (§12.3), the product's wire. Not
decided here: the iPhone, a phone's radio, a change with no other network up (`http3-switch.md` §No cellular network
up at the drop), Wi-Fi coming back.

### 12.2 What is on file, and is not redone

* [`emulator-network-switch.md`](emulator-network-switch.md): the image's two networks (Wi-Fi and cellular, two
  addresses), `svc wifi disable` moving the default to cellular and back, and what the emulator's NAT hides: every
  packet reaches the runner from its loopback, each socket from its own port. Its tools are reused
  (`lab/session-survival/emulator_networks.py`) and its checks are not rerun.
* [`http3-switch.md`](http3-switch.md): Chromium's own HTTP/3 `fetch` carried 20 of 20 Wi-Fi drops, its connection
  moved at the server each time, with cellular up; Chromium's source on when it migrates (quoted there). HttpEngine is
  that stack as a platform API (§3); whether the platform's build does what the browser's did is the question here.
* [`redial-after-a-drop.md`](redial-after-a-drop.md): the page's re-dial after a drop; not an arm here.
* §3 of this page: what each client's documentation promises at a change, quoted.

### 12.3 Arms

One emulator, one app, one server process and nginx on the runner, the emulator reaching them at `10.0.2.2`.

| arm | client, and how it is set | server | at a change, as documented |
| --- | --- | --- | --- |
| **HE3** | HttpEngine, `setEnableQuic(true)`, `addQuicHint` for the server's GET port, `ConnectionMigrationOptions` with `setDefaultNetworkMigration(MIGRATION_OPTION_ENABLED)`, the rest unspecified | the `lab-get` path (HTTP/3, quinn, migration on) | "If enabled, active QUIC connections will be migrated onto the new network when the platform indicates that the default network is changing." (`ConnectionMigrationOptions.Builder`, developer.android.com, read 2026-12-25) |
| **HE3-off** | HE3 with `MIGRATION_OPTION_DISABLED`: the control | the same | — |
| **HE2** | HttpEngine, `setEnableQuic(false)`, HTTP/2 over TLS | nginx, as §5's NH2 | none for TCP |
| **OK2** | OkHttp 5.5.1, its defaults (`retryOnConnectionFailure` true), HTTP/2 over TLS | nginx | "Set this to false to avoid retrying requests when doing so is destructive. In this case the calling application should do its own recovery of connectivity failures." (`OkHttpClient.kt`, master, read 2026-12-25): what it retries is a connect, not a body under way |
| **OKWS** | OkHttp 5.5.1's `WebSocket`; FoD as text, envelopes as binary, as §5's NWS | `--websocket` | as OK2 |
| **NQR** | `switch-client --mode reconnect --trigger os --ask fill`, bound to the default network's `netId`, cellular as `--standby` (its README §The phone) | `--raw-quic` | ours: a new connection from a new socket on the new network |
| **NQM** | the same with `--mode migrate` | the same | ours: the connection moved to a new socket (quinn's `rebind_abstract`) |

**The app's recovery, every app arm alike.** A platform client that surfaces an error mid-fill leaves the fill to the
app (OkHttp's own words above). Each app arm then re-asks what it is still owed **at once**, and after each failed ask
again 500 ms later, until the visit's limit (120 s): the HTTP arms a `Range` from the first byte not yet received, OKWS
a new socket and `stream_frames` from its first frame not yet whole. This is what the switch-client's reconnect does
for our wire. The app watches no network callback to time its re-ask (logged only, `network` rows); HE3's migration is
the engine's own.

**The fill.** `dbts_b1` frames 0–15 (34 277 351 B), the fixture of §9: one `GET` of their bytes for the HTTP arms
(the page's `fetch-session.ts` shape), one `stream_frames 0..15` for OKWS, NQR and NQM. The client finds each frame's
end from its envelope's head.

### 12.4 Visits and the switch

* **Kinds.** `plain`: the fill, no change. `switch`: Wi-Fi off (`svc wifi disable`) when the client's row for frame
  8's first byte reaches the driver; Wi-Fi back after the visit, and the next visit only once `dumpsys connectivity`
  shows Wi-Fi the default and a cellular network up (at most 60 s, then 5 s more), else that visit is `void`.
* **Mobile kept.** `mobile_data_always_on` 1, read back before the first visit; a `switch` visit with no cellular
  network up at its start is `void`.
* **The link.** The runner's loopback, the server's ports only (UDP and TCP 4433, UDP 4434, TCP 8443), shaped to
  20 Mbit/s by `tc` (`htb`, a 250 000 B `bfifo`, 100 ms at that rate), so that a fill lasts about 14 s and the switch
  lands inside it (*derived*: 34.3 MB × 8 / 20 Mbit/s = 13.7 s). The emulator's own NAT is the rest of the path.
* **Order.** A round runs every arm's `plain` and `switch` once, the 14 visits in a fresh order from the seed; **10
  counted rounds**, so 10 switches an arm. Each visit starts a fresh process (the app force-stopped; a new
  `switch-client`).
* **The wire, read apart from the client.** `tcpdump` on the runner's loopback for each visit, the server's ports:
  per visit, the client's ports and the QUIC Initial packets (a long header of type Initial, client to server) or TCP
  `SYN`s from each. A QUIC visit **moved** when one port sent Initials and more than one port carried its packets;
  **re-dialled** when two or more ports sent Initials. A TCP visit's connections are its `SYN`s' ports.

### 12.5 Metrics and the rule, fixed before any row

Per visit, on the client's own clock from its start: **F**, the fill's last byte; per `switch` visit, its **end**
(`carried`: whole with no error surfaced to the client; `recovered`: whole after at least one re-ask or new
connection; `failed`: not whole at 120 s) and **A**, the added wait: F minus the median F of the same arm's `plain`
visits in the run. **G** (the largest wait between two frames' last bytes) informs.

**Checks, each read from the arm's own log.** (1) The protocol: HE3's responses `h3` (HttpEngine's
`getNegotiatedProtocol`), HE2's and OK2's `h2`, OKWS's upgrade `101`, the switch-client's handshake on `wt-pacs/1`; a
visit that spoke another is `void`. (2) Every frame's bytes equal `series.bin`'s (a digest each). (3) Migration: HE3's
`switch` visits must show **moved** on the wire in at least 9 of 10, and NQM's its `move` row; HE3-off's and the TCP
arms' cannot move. (4) **The mutant**: `--mutate migration-off` builds HE3 with `MIGRATION_OPTION_DISABLED` while its
rows still name it HE3; check 3 must fail on it in a run of its own. If the mutant's visits also show `moved`, the page
says this switch cannot tell migration on from off, and HE3's migration is not claimed.

**The rule.** Arm X **does as well** when (a) at least 9 of its 10 counted `switch` visits end `carried` or
`recovered`, none `void` beyond 2, and (b) its median A is at most the better of NQR's and NQM's median A plus
**0.5 s** (a bar set now, not derived: a tenth of the 5 s the downloader's first dial allows). An arm that meets
(a) only is reported with its A, and makes no L. **L-X** when a platform arm (HE3, HE2, OK2, OKWS) does as well;
**O** when none does. HE3-off makes no outcome: it is the control for check 3 and the size of what migration saves.

**Predictions (theory).** HE3 `carried` and moved in every switch, A near 0 (the stack that moved in `http3-switch.md`,
cellular up); HE3-off `recovered` by the app's re-ask on a new connection, A of the order of a dial and a request
(milliseconds on the emulator) unless Chromium waits on the dead path: then up to its 10 s wait for a network
(`http3-switch.md`'s source); HE2, OK2 and OKWS `recovered`, their sockets on Wi-Fi ended when the address goes
(*theory*: Android ends a lost network's sockets; not read here), A of a TCP and TLS dial and the re-ask; NQM `carried`
with one `move`, NQR `recovered` with one new connection. A refutes: HE3 needing the app's re-ask or showing a new
connection, or a TCP arm carrying with no error.

**Fixtures and limits, set now.** GitHub's `ubuntu-24.04` runner with KVM, 4 vCPU; the Android 16 image
(`system-images;android-36;google_apis;x86_64`), HttpEngine as that image's Tethering module ships it (its version
recorded); OkHttp 5.5.1; the release's series-server with the `lab-get` path; nginx 1.29.8 (§5). The emulator's radio
has no latency of its own and both networks reach the same loopback, so A here is the clients' own logic and the dial
on a ~1 ms path, never a phone's wait. The switch-client runs as the shell user, not as an app. The test CA is put in
the image's system store (an app's own store would leave HttpEngine's QUIC refusing an unknown root: *theory*,
Chromium's `ProofVerifierChromium`, as `http3-switch.md` quotes the force-QUIC exemption). The switch is the driver's,
reading the client's rows: it lands a few tens of ms after frame 8's first byte, the same way for every arm. One
emulator, one series, one direction (Wi-Fi lost, cellular up).

### 12.6 Results, 2026-12-25 (measured)

Run by the session that wrote §12 (no other at hand), as amended before any counted row. **Fixtures**: one GitHub
`ubuntu-24.04` runner with KVM, 4 vCPU; the Android 16 emulator image (`sdk_gphone64_x86_64`, build
`BE2A.250530.026.F3`, API 36); HttpEngine `133.0.6876.3` (the image's, from the app's `start` row); OkHttp 5.5.1; the
series-server with the `lab-get` path at this branch's tip and nginx 1.29.8; `dbts_b1` frames 0–15; the loopback shaped
to 20 Mbit/s; `mobile_data_always_on` 1, Wi-Fi (`wlan0`) and cellular (`eth0`) up before every switch. Run 51855914214
at `1d974a23a`: the mutant's 6 visits, then **10 counted rounds, 140 visits, 0 `void`**, every switch command exiting 0.
Rows: `lab/native-transport-change/rows/counted/` (`visits-mutant-counted.jsonl`, `read-…` and `summary.md` from
`summary.py`, recomputable). Pilots, not counted: runs 51849905653 and 51854238416, `rows/pilot-1/`, `rows/pilot-3/`.

**Checks.** (1) Every visit spoke its arm's protocol: HE3 and HE3-off `h3`, HE2 and OK2 `h2`, OKWS `101`, the
switch-client its handshake. (2) Every frame of every visit exact (digests for the app's arms, lengths for ours).
(3) **HE3 moved in 5 of 10 counted switches, so check 3 fails** (it asked 9); NQM moved in 10 of 10, its `move` row
and the wire agreeing; HE3-off re-dialled 10 of 10. (4) **The mutant fired**: built with migration disabled and named
HE3, 0 of 3 moved (3 re-dialled), where the same arm unmutated moved 3 of 3 in the rounds beside it. So this switch
tells migration on from off, and HE3's 5 of 10 is HttpEngine's own.

| arm | plain F, median s | switch: carried · recovered · failed | A, median (range) s | G in a switch visit, median s | the wire at the switch |
| --- | --- | --- | --- | --- | --- |
| **NQM** (ours, migrate) | 14.60 | 10 · 0 · 0 | **−0.04** (−0.14 to 1.36) | 1.01 | moved 10 |
| NQR (ours, reconnect) | 14.48 | 0 · 10 · 0 | 23.85 (23.63 to 24.05) | 24.50 | re-dialled 10 |
| **HE3** | 15.48 | 5 · 5 · 0 | **0.38** (−0.29 to 0.78) | 2.01 | moved 5, re-dialled 5 |
| HE3-off (control) | 15.32 | 0 · 10 · 0 | 0.38 (−0.12 to 14.65) | 1.71 | re-dialled 10 |
| HE2 | 14.86 | 0 · 10 · 0 | 0.66 (0.33 to 1.15) | 2.04 | 2 or 3 TCP connections |
| OK2 | 15.03 | 0 · 10 · 0 | 0.72 (−0.21 to 1.18) | 2.10 | 2 TCP connections |
| OKWS | 14.79 | 0 · 10 · 0 | 0.89 (0.39 to 1.39) | 2.14 | 2 TCP connections |

**By the rule: L-HE3.** Ours at its better is NQM, median A −0.04 s, so the bar is 0.46 s; HE3 ended whole 10 of 10
with a median A of 0.38 s, inside it by 0.08 s. HE2 (0.66), OK2 (0.72) and OKWS (0.89) end whole 10 of 10 and miss the
bar. **What carried HE3 is not its migration alone**: in the 5 switches where it did not move, HttpEngine failed the
request within 10 ms of the app's `onLost` (4 × `ERR_NETWORK_CHANGED`, 1 × `ERR_QUIC_PROTOCOL_ERROR`) and the app's
re-ask on a new connection finished the fill; why it moved in only half is *not measured* (*theory*, `http3-switch.md`'s
source: Chromium closes rather than moves when its migration attempt fails). HE3-off, the same engine with migration
disabled and the same re-ask, has the same median A, 0.38 s, and one switch of ten where the engine noticed only after
14 s (pilot 3 had another). So on this rig migration saved nothing at the median and removed a rare long wait.

**What the reader meets at the switch (informing, G).** Ours moved without a stall beyond a frame's own time (G 1.01 s
against 0.86 s a frame at 20 Mbit/s, *derived*: 2.14 MB × 8 / 20 Mbit/s); every platform arm, moved or re-asked, left
a longest wait of 1.7–2.1 s, about one second more. A is the whole fill's added time and hides part of that second,
since a re-ask's new connection then fills at the same rate.

**Our reconnect lost to its implementation (re-checked once, as the rules ask).** NQR's 24 s is the switch-client's
own: in 10 of 10 switches its `change` came from the route while Wi-Fi's address was still listed, so it made before it
broke, kept frame 8 on the old connection (`keep conn=0 frames=[8]`), and that connection only gave it up at quinn's
30 s idle timeout (`closed … timed out`), 10 of 10. That is the make-before-break of `lab/switch-client` README's
§Run, which fits Wi-Fi appearing and not Wi-Fi lost; it does not move the outcome, which takes ours at its better.

**Where the host saturates.** Not read: the run takes no CPU rows. The shaped link binds every fill (plain F 14.5–15.5 s
against 13.7 s at 20 Mbit/s, *derived*); nothing is claimed past it.

**Verdict, with its scope.** On one Android 16 emulator, Wi-Fi lost with cellular up, a ~1 ms path and 20 Mbit/s:
HttpEngine's HTTP/3, with migration on and an app that re-asks what is owed after an error, carried every fill with an
added wait within 0.5 s of our raw QUIC's migration, so by the pre-registered rule the app could lean on it at a change
too (L-HE3). Its own migration carried 5 of 10; our migration carried 10 of 10 with about a second less of the reader's
longest wait. The TCP clients (HttpEngine's and OkHttp's HTTP/2, OkHttp's WebSocket) all recover by the app's re-ask,
0.2–0.4 s more added wait than the bar allows. Nothing here is a phone's time, an iPhone's client, a change with no
other network up, or Wi-Fi's return.

**For the owner, in plain words.** We turned Wi-Fi off in the middle of a download on an Android emulator, ten times
for each client, with mobile data up. Every client finished every download, but most only because our test app asked
again for what was missing; Android's own HTTP/3 client moved its connection to mobile data by itself in only half the
cases. Our own QUIC moved every time, and the reader's longest pause was about a second shorter than with any of the
standard clients. Measured by the extra time to finish the download, Android's HTTP/3 client came within half a
second of ours, just inside the line we set beforehand, so by our own rule an app could rely on it at a network
change, as long as the app re-asks after an error. The TCP-based clients (HTTP/2 and WebSocket) were a little slower
than that line. Our reconnecting variant was slow for a reason in our own test tool, not in QUIC, and is worth a fix
if that variant is kept. The emulator has no real radio, so none of these times is a phone's; a phone run would say
whether the half-second margin and the one-second pause hold.
