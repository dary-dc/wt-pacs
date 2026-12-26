# The wire: one carrier, asks first, and the server's read

Four decisions about how a frame's bytes travel from the server's disk to the browser, one screen each: **why
WebTransport is the one wire** (§1), **why the reader's asks go before the bulk** (§2), **what the links do to it**
(§3), and **how the server reads a frame** (§4). Written 2026-12-02 by row DESIGN-PAGES-WIRE from pushed results
only; nothing was run for it. Every number keeps its label: **measured** (a row timed it), **derived** (computed from
measured inputs), **theory** (from a model or a source, untested here), **source** (quoted). Fixtures and limits
close the page (§5). Words are the [glossary](../glossary.md)'s; the map of all decisions is [`README.md`](README.md). Corrected 2026-12-02 by DESIGN-PAGES-FIX against the state of 15:10 UTC.
What is sent (the AV1 view, the exact series, the resolution preview) is [`delivery.md`](delivery.md); what the
browser does with it, [`client.md`](client.md).

## 1 · WebTransport is the one wire

**What it is.** One page opens one WebTransport session (HTTP/3 over QUIC, on UDP) to one server process. Every
frame of the series travels on **a stream of its own**, a frame asked by name ranked above the fill's (since 12-02,
[`stream-shape.md`](../adr/stream-shape.md) §Asks first), each as an envelope: its length, its index, its stored coded
bytes unchanged ([`WIRE.md`](../WIRE.md)). The reader's asks go up a separate control stream. A WebSocket (TCP)
carrying the same bytes is built and off; `?client=ws` on the page's URL picks it, to compare the two on one link
(PR 464, merged 12-02).

**The mechanism** ([`transport/design.md`](../transport/design.md) §What it is):

```mermaid
flowchart LR
  subgraph browser
    D["downloader worker<br/>one record per owed frame"]
  end
  subgraph server["series server, one UDP port"]
    E["quinn endpoint<br/>cubic-restart, GSO 24 a send"]
    P["planner<br/>asks in hand, the fill between them"]
    R["read path"]
  end
  D -- "control stream: asks, a fill" --> E --> P --> R
  R -- "frame bytes, whole" --> P
  P -- "a stream a frame, asks first: envelope per frame" --> D
  D -. "?client=ws: the same bytes over TCP + TLS (built, off)" .-> E
```

**Why QUIC, and what it does not buy us** ([QUIC against TCP, sources](https://github.com/dary-dc/wt-pacs/blob/3d7e59c163cf68088ab66d7aad86c9d2b68a552d/docs/queue/QUIC-TCP-SOURCES/notes.md), read 2026-12-02):

| | WebTransport (QUIC) | WebSocket (TCP) | for us |
| --- | --- | --- | --- |
| ready to ask | in Chromium **2.1–2.5** round trips with early SETTINGS on, 3.0 without (**measured**, [`ARCHITECTURE.md`](../ARCHITECTURE.md) §The session open); the native client 2.12 (§Other clients) | 3: TCP, TLS 1.3, Upgrade (**derived**) | one round trip a session to QUIC, and on every re-dial |
| a lost packet | holds its own frame's stream (to 12-02, every later frame: they shared one) | holds every later byte | a **tie** on the shared stream: frame gap p99 1 368 ms on QUIC against 1 522 on TCP at 1 % loss, same controller (**measured**) |
| CPU a byte | server CPU about 2× TLS/TCP's after Google's optimizations (**source**, Langley et al., SIGCOMM 2017) | kernel and card offloads | Chromium's receive ~9.8 ms CPU a MB (**measured**, cloud rig) |
| throughput | ties below ~500–600 Mbit/s; up to 45.2 % slower at 1 Gbit/s on desktops (**source**, Zhang et al. 2024) | — | our phone's QUIC moved ≥ ~490 Mbit/s (**derived** from its 1.74 s exact fill) |
| phone moves Wi-Fi → cellular | Chrome's WebTransport has no migration code (**source**, read) | the connection dies | **both end the session**; the downloader re-dials |
| 0-RTT resume | never: 0 PSKs offered in 216 Chrome dials (**measured**) | not read for Chrome | neither |
| networks that block UDP | does not connect: 3–5 % of networks, 2016 studies (**source**) | connects | the WebSocket's reason to exist: reach, not speed |

**Alternatives, and why not in this release.** The WebSocket by default: it is predicted to tie below ~500 Mbit/s and costs
a round trip at the start (**theory**), and it needs a real certificate where the development one is pinned by hash.
HTTP/3 `fetch` a frame at a time: the same QUIC stack in Chromium, untested here. One stream a frame: lost **5.76×**
more time at 250 KB on a real path, from quinn's retransmit order, when the streams are not ranked (**measured**,
[`stream-shape.md`](../adr/stream-shape.md)); ranked, with asks first, it is the shape since 12-02 (§Asks first there).
A race of both carriers: built, reached by no page, removed 2026-12-22 for the WebSocket after a failed dial or a silent session ([`../transport/evidence/websocket-fallback.md`](../transport/evidence/websocket-fallback.md)).

**Timed since, 12-02** (**measured**, `dbts_b1-q8-g8`, 11 rounds a profile against an A/A, the cloud stand-in on a
userspace packet relay, [WS-VS-WT-CELLS](https://github.com/dary-dc/wt-pacs/blob/e1f56458408749b092ebdc3298a5e54042adfd4c/docs/queue/WS-VS-WT-CELLS.md)):
at 90 Mbit/s and 2 ms the WebSocket's fill and scroll tie WebTransport's; at 20 Mbit/s, 40 ms and 1 % loss its first
picture ties (777 against 830 ms), not the round trip later P7 predicts, and its fill is not conclusive.

**Open.** Nothing above 90 Mbit/s and nothing on a real link is timed for the carrier; that is P7 (link profiles,
below), later. Safari's WebTransport is unmeasured; iOS stalls a session after 16 MB (**source**, WebKit bug
319818, open); Safari on macOS 15 stalls after 7 frames a session (`docs/transport/evidence/safari-session.md`), so the
client's byte trigger `recycleAtBytes`, which re-dialled ahead of 16 MB, was removed 2026-12-25.

**"Isn't QUIC faster than TCP?"** Not for our traffic (**theory**, from the sources
above). QUIC's two usual wins, a lost
packet holding only its own stream and a connection surviving a network change, are ones our page did not get: our
frames shared one stream until the release adopted ranked streams, 12-11 (now each has its own; its loss tail is not measured), and Chrome's WebTransport
does not migrate. What it does win is about one round trip at the
start; what it costs is processor time on both ends. So we keep it, measure the WebSocket against it later, and
keep the WebSocket for networks that block UDP.

## 2 · The reader's asks go before the bulk

**What it is.** The client alone decides the order frames come in; the server serves asks in the order they arrive
and never reorders by a rule of its own ([`reject-server-ordering.md`](../adr/reject-server-ordering.md)). A *fill*
(`stream_frames`) is one contiguous run of frames still wanted; an *ask* (`request_frame`) is one frame the reader
needs now. **An ask ends the running fill**: the asked frame is served next, and once its envelope's head lands the
downloader asks again for the rest ([`WIRE.md`](../WIRE.md) §An ask during a fill). In the browser, one decode queue
with two priorities puts asked frames before fill frames ([`ARCHITECTURE.md`](../ARCHITECTURE.md) §The downloader).
The session's first ask rides in its URL (`?ask=`), so the first frame starts before the control stream opens.

**The mechanism:**

```mermaid
sequenceDiagram
  participant C as downloader
  participant S as server (planner)
  C->>S: open session, ?ask=fill:0-49 in the URL
  S-->>C: frames 0, 1, 2 … (the fill)
  Note over C: the reader jumps to 30
  C->>S: request_frame 30
  Note over S: the fill ends, 30 is next,<br/>behind what quinn already holds
  S-->>C: … then frame 30
  C->>S: stream_frames: what is still owed
  S-->>C: the rest of the fill
```

**The numbers.**

* The frames a reader needs first arrive in **0.30–0.68** of the time of a plain sequential fill for HTJ2K, in every
  pair, for **two round trips** on the whole fill (+72–113 ms over 40 ms on tomosynthesis); AV1's within 0.05 of it,
  but "AV1's ratio is the larger at 4× on 50 Mbit (0.51–0.77)", where its decode is the clock (**measured**, 5–50
  Mbit/s emulated, [`av1/README.md`](../av1/README.md) §The order frames are asked in).
* The ask in the URL: **−1.06 round trips** to a fill's first frame at 1×, −1.52 at 4× (**measured**, 40–160 ms,
  [`ARCHITECTURE.md`](../ARCHITECTURE.md) §The opening ask).
* **What an ask waits behind**: the fill already written to quinn, up to Chromium's 6 MiB stream credit, so
  W ≈ 6 MiB ÷ *G* + one round trip. The drain alone: **2.8 s at 18 Mbit/s, 0.49 at 103, 0.23 at 218, 0.08 at 600**
  (**derived**, [`link-conditions.md`](../transport/link-conditions.md) item 9; 600 from link profiles §2). Checked on
  the relay at 103 Mbit/s and 46 ms: 537 ms against the formula's 0.54 s (**measured**, `link-conditions.md`). That
  drain is the asks-first rule's one real cost on a slow link. *Since 12-02 the ask's stream outranks that fill
  ([`stream-shape.md`](../adr/stream-shape.md) §Asks first): a jump during a fill ×0.49–0.57 on LTE, ×0.15–0.26 on
  the lossy link (**measured**, cloud stand-in, `dbts_b1`).*
* A group already on the wire is no longer asked again from its keyframe when the want moves (PR 453, merged):
  34 against 58 frames sent, 0.7 against 11.4 s waited (**measured**, stand-in, [`client.md`](client.md) §3).

**Alternatives.** One server queue in which an ask moves its frame to the front, with a send window that follows the
congestion window: an ask in **×0.32–0.90** of today's time, better in 25 of 28 cells, the fill worse in two: **+45
ms** (strict +54) and +14 ms (round-paired only) (**measured**, [`ask-during-a-fill.md`](../client/evidence/ask-during-a-fill.md));
a lab flag, off, the owner's call open. Every frame on its own stream, asks ranked above the fill (PR 473): built
and timed 12-02, **not merged** by its rule written before the run: behind an 800 ms router queue at 18 Mbit/s the rest
of the download after a jump took ×1.06–1.12 as long (**measured**, `dbts_b1`, a userspace relay, one container,
[the review](https://github.com/dary-dc/wt-pacs/blob/3d10e1fa7028397543bb957b1bbecfbfb6ce068f/docs/queue/RELEASE-ASKS-FIRST-FIX-REVIEW.md));
a draft for a later queue. Paced asks with no fill (the drain bounded by a few frames, not 6 MiB): untested in a browser. The server
choosing the order: rejected, it cannot know where the reader is going.

**Open.** Window v0 ([`client.md`](client.md) §3) changes *what* is asked (whole groups ahead of the scroll, nothing
already passed), not this rule. The drain on a real phone link is derived, not measured.

**"Why does the client decide the order, not the server?"** Because only the client
knows where the reader is looking and where they are scrolling. The server keeps one rule, serve in order, so it
stays simple and cheap per session; the price is that a jump waits for what is already in flight, about half a
second at a typical cellular rate (**derived**).

## 3 · What the links do to the wire

**What it is.** The target links are characterized in theory only (**theory**), from published measurements
([`link-profiles.md`](https://github.com/dary-dc/wt-pacs/blob/1d237ba9513e444f75a8d687a82b6e789f40b44a/docs/transport/link-profiles.md),
on `claude/link-profiles-map`, not yet in the release). For the wire, a link is mostly one number, the goodput one
session gets, plus its round trip; the loss a radio leaves surfaces mostly as delay, because the radio retransmits.

| profile | goodput p10 · p50 · p90 | round trip | the carrier, predicted (**theory**) |
| --- | --- | --- | --- |
| home Wi-Fi | 40 · 218 · 468 Mbit/s, world (**source**, Ookla tiles 2026 Q3) | 5 · 10 · 26 ms idle; 116 · 251 · 526 loaded | a tie; WebTransport first by a round trip |
| LTE and all cellular | 18 · 103 · 309, world (**source**, same) | 27 · 38 · 51 ms idle (LTE); 405 · 825 · 1 879 loaded | a tie; +38 ms at the start for the WebSocket (**derived**) |
| 5G sub-6, mid-band | median 218 Mbit/s, driving (**source**, Rochman et al.) | varies by operator and cloud (**source**) | a tie |
| 5G mmWave | median 1 467 Mbit/s, 8 parallel TCP flows (**source**, Narayanan et al.) | radio ~28 ms; loss p99 1.2 % | the WebSocket ahead only where the browser's network thread is at a full core |
| hospital Wi-Fi, wired LAN | no measurement found; LAN ~940 Mbit/s **assumed** | — | as home Wi-Fi; LAN as mmWave |
| a network blocking UDP | — | — | only the WebSocket connects |

**The mechanism** (**theory**). Below ~500 Mbit/s the carrier binds nothing; the decoders or the link's bytes do, which is the
delivery page's matter ([`delivery.md`](delivery.md) §1). An exact frame asked after a silence is round trips more
than bytes: slow start from Cubic's 12 000 B initial window, 0.04–0.53 s across the profiles (**derived**, under Cubic;
`bbr`, the default since 2026-12-11, starts at 240 000 B and is not derived here; *scoped 2026-12-25*).

**Alternatives.** The congestion controller is `cubic-restart` by default, `bbr` an option (*superseded 2026-12-11*: `bbr` is the
default, `cubic-restart` an option, [`transport/design.md`](../transport/design.md) §Decided): BBR filled in 0.11–0.12
of Cubic's time under 1 % random loss on the lab's relay, but on the phone's Wi-Fi the loss was congestive and
`cubic-restart` faster in 9 of 10 pairs (**measured**, [`transport/design.md`](../transport/design.md) §Open). A
32-packet initial window: −28 to −33 % on a fresh session's first ask (**measured**), kept an opt-in. Both are next
week's link work (Amendment 2).

**Open.** Nothing here is measured on a real 5G link, a hospital Wi-Fi or a handover. Eight predictions are written
before any run (link profiles §7); P7 is the carrier's: `?client=ws` against WebTransport with the same controller,
below 500 Mbit/s, fill within ±5 %, WebTransport's first picture earlier by one round trip ± 30 %.

**"Will it hold on 5G?"** The wire is predicted to (**theory**): 5G's median sits above
the line where the phone's decoder, not the link, sets the pace. What is not known is one session's goodput on a
real cell (mmWave's published median is eight flows at once) and the delay a loaded cell adds; P6 predicts a single
session on mmWave lands far below that median.

## 4 · How the server reads a frame

**What it is.** Each series is one file on the server's disk; a frame is a byte range in it. The server reads that
range and hands the frame to quinn **whole**, from a buffer pool, with no second copy ([`disk-access.md`](../adr/disk-access.md) §1).

**The mechanism:**

```mermaid
flowchart TD
  A["the planner needs frame n"] --> H{"in the OS page cache?<br/>preadv2(RWF_NOWAIT)"}
  H -- "yes" --> I["served inline,<br/>no thread hop"]
  H -- "no, a fill" --> F["one pooled pread;<br/>the kernel told the next 4 MiB"]
  H -- "no, an ask" --> U["io_uring ring,<br/>4 reads at once"]
  I --> Q["frame buffer → quinn, whole"]
  F --> Q
  U --> Q
```

**The numbers** (**measured**, cloud hosts and a workstation, `disk-access.md` §2):

* A cached frame: **60.9 µs** against 152.3 µs on the path it replaced (2.5×).
* A miss through the ring against the thread pool, **host-dependent**: on the sandbox **−56 / −70 / −75 %** CPU at
  depth 1 / 4 / 16; on the workstation a tie at depth 1, the pool the cheaper (311 against 326 µs CPU an ask); in the
  agent container the pool **+106 to +138 %** CPU. "Three hosts, three answers" (`disk-access.md` §5); the production
  target is untested.
* A cold fill telling the kernel its next 4 MiB: misses from **59–66 %** to **0.7–1.1 %** of frames.
* Per session that misses: one file descriptor and 8.7 KiB; the ring takes 15.6 µs to build.
* A reading session, whole (**measured**, 2026-11-24, `dbts_b1`, clean relay, before PRs 453 and 458): the exact
  series **1.544 s** of server CPU, **291.87 MB** on the wire, peak memory +11.32 MB; the AV1 view 0.817 s and 149.68 MB,
  then still re-asking 6.1 times a frame ([`session-cost.md`](../server/session-cost.md) §Results). Wire ÷ payload
  1.037–1.04 (**derived** in `session-cost.md`).

**Alternatives.** Memory-mapping the file: a page fault freezes every task on its thread (`gap_max` 1.5–4.2 ms cold,
**measured**). Every read through the ring: **+164.8 %** CPU on a hit (**measured**). Direct I/O: throws away the page
cache all sessions on one series share. The server reordering asks: rejected (§2).

**Open.** Past ~64 reads in flight the test hosts stop separating the variants, so nothing is claimed beyond it;
thousands of sessions and series larger than RAM are designed for, not measured. The deploy publishes its ports;
the owner's answer is the host network (Amendment 2), by [`network-mode.md`](../transport/network-mode.md)'s theory
(**theory**: ~16 600 datagrams a fill through a 726 kB tap ring whose drops read as congestion).

**"How many readers can one server take?"** Not measured at scale. What is measured is
per session: about 1.5 s of CPU and 12 MB of memory to serve the largest volume exact, a few kilobytes and one file
descriptor of reading state, and nothing held per series beyond the shared page cache. Since PR 458 a frame is sent to
a reader once, so a session's cost should come close to its series' bytes once (**theory**, untimed on the three volumes).

## 5 · Fixtures and limits

Three timed DBT volumes of one dataset (`dbts_a1`, `dbts_b1`, `dbts_c1`); the largest, `dbts_b1`, 107 MB exact. The
wire's measurements ran on 4-core cloud hosts without a GPU, headless Chromium (141 and 158), loopback or the
userspace relay `lab/scripts/link_impair.py`, not a radio; the read path's also on one workstation. One premium phone
on one home Wi-Fi link (≥ 568 Mbit/s, a lower bound) gives the ~490 Mbit/s QUIC figure. The link profiles are
published measurements of other people's phones, none of a reader in a hospital; the QUIC and TCP comparison is a
reading of sources plus one loss campaign at 80 ms with 256 000 B asks. The session cost predates the cache and PR
453. The carriers' cells ran on one 4-vCPU container through a userspace relay capped at 100 Mbit/s. No Safari, no
5G, no handover, no carrier timed above 90 Mbit/s, no server at scale.
