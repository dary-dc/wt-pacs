# Transport

Last verified 2026-12-24 (#750 gathered; #843, the vendors' words on Safari and a network change); 2026-12-23 (#779; nginx keep-alive, #781); 2026-12-22 (the stall fix, #668; the studies gathered, #624 over #623; the short sittings, #627; the WebSocket fallback built; #673, #681); the rest
2026-12-16 against `claude/release-v0` `71550b59b`. Finished entries leave this file and git keeps them (`git show
71550b59b:docs/lines/transport.md`; the longer 12-22 text: `git show f09556301:docs/lines/transport.md`, then `7d564d6a4`; T7, decided: `9b067f95b`). The design is
[`../transport/design.md`](../transport/design.md) (§Decided, §Open, and §The questions by number with every number
T1–T11 rests on) and [`../design/wire.md`](../design/wire.md); the bytes, [`../WIRE.md`](../WIRE.md). Labels:
**measured**, **derived**, **theory**.

## Plan

Not written: it comes from the owner's design session (worker-usage.md N2); its input is the open items below.

## Goal

V0's transport: a phone on a lossy wireless link gets a faster fill and a lower latency on every ask from one
WebTransport wire whose open choices are each decided by evidence on a real link.

## One view

```
 page ─ view worker ─ holds two downloader clients; orders the want (nearest the reader first)
          │
          ├─ view session ══ WebTransport, QUIC on UDP ══► view server (:4433)  ─ the AV1 view
          │    control stream (bidi) ──► asks: request_frame per ask · stream_frames for a fill · end_stream
          │                              (the opening ask rides the session URL, ?ask=)
          │    media stream (one uni, shared) ◄── [len][index][coded frame] · [len][index][coded frame] · …
          │
          └─ exact session ═ WebTransport, QUIC on UDP ══► exact server (:4434) ─ the exact (lossless) series
               the same two streams; asked only for a frame the reader presses Lossless on

 Who orders: the client. The server serves asks in arrival order and never reorders; an ask ends the running fill,
 the asked frame goes next, and the client asks again for the rest. A frame is complete at its envelope's last byte.
 Each session: cubic-restart, initial window 12 000 B, quinn's flow windows, GSO 24 a send. A WebSocket carrying the
 same envelopes over TCP takes over after a failed dial (a day a host) or a silent session (the page). A session silent for 3 s while owed frames is re-dialled.
```

Sources: [`../transport/design.md`](../transport/design.md) §What it is, §Rules; [`../design/wire.md`](../design/wire.md)
§1, §2; `deploy/compose.yml`; `client/transport/downloader.js` (the deadlines). Decided, one line each with its evidence:
[`../transport/design.md`](../transport/design.md) §Decided. Since 2026-12-12 a stop on a media stream ends that stream
only (the owner; `claude/stream-stop`, PR 527, in the release). A dial deadline that doubles up to 120 s
(`claude/release-2026-12-07`, in the release): [`../ARCHITECTURE.md`](../ARCHITECTURE.md) §Re-dial and re-issue.

**The lab host** (since 2026-12-08, [`../design/lab-host.md`](../design/lab-host.md)): one small VM, rootful Docker, about
53 Mbit/s each way over UDP and 45–47 over TCP from GitHub-hosted runners at RTT 114–161 ms, capped outside both kernels
(**measured**, [`../transport/evidence/host-ceiling.md`](../transport/evidence/host-ceiling.md)); a pull runner, a
`-stats` server image, server arms switched ABBA (`lab/host/arms.sh`), a link profile or an outage on its egress. It
answers reachability, exactness and deploy modes from off the host up to its uplink; not loss, radio, jitter, a
UDP-blocked network, a device's paint, rootless publish or a field rate.

## In flight

The questions, one line each (the evidence: the design's §The questions by number;
their rows: `claude/work-ledger:docs/queue/V0-INVENTORY.md` §1):

* **T1** withdraw `bbr`, retire `bbr-bound`? Decides: the loss mix on a phone's real links.
* **T2** initial window 12 000 or 38 400 B; `--initial-rtt-ms`. Decides: the cells at loaded RTTs, then a real link.
* **T3** how an ask waits behind a fill: why PR 473 ran slower against its floor, then the send cap against ranked
  streams, interleaved; a wire change is the owner's. The relay. The cap also cut a session's memory through the relay; on a fast link unmeasured (PR 631).
* **T4** the window's kept part on by default: after T3. The relay, then a phone.
* **T5** the exact frame on its own session (A) or first in the view's (C): raced 2026-12-06 (`claude/exact-race-run:lab/exact-race/README.md`,
  outside the release). *Measured*, one cloud host, `dbts_b1`: C about half A's first press during a download; not decided
  by the protocol's rule; provisional on reading B, which the owner has not chosen.
* **T6** the WebSocket fallback, built (#650, gathered in #679): what it costs the readers it moves, on a phone's real link
  (the cellular sitting's cell T).
* **A vanished WebSocket reader** (#779): its place held past 120 s; `TCP_USER_TIMEOUT` 30 s: back in 31 s (**measured**,
  `claude/ws-dead-reader-run` §7.1); behind nginx, keep-alive on 443: 12 s (#781).
* **Fill cut cost** (#612): re-asking a cut frame whole against resuming it by offset; over 100 ms on 262 kB–1 MB frames
  at 10 Mbit/s or 80 ms, so open for a design ([`../transport/evidence/fill-cut-cost.md`](../transport/evidence/fill-cut-cost.md); `lab/fill-cut/`).
* **T8** survival on a device (handover, screen lock, the idle radio, a long outage): a device trace by a pre-registered
  protocol. Its studies: [`connection-migration.md`](../transport/evidence/connection-migration.md) §6,
  [`migration-mechanics.md`](../transport/evidence/migration-mechanics.md), [`network-change.md`](../transport/evidence/network-change.md),
  [`reconnect-0rtt.md`](../transport/evidence/reconnect-0rtt.md), [`network-change-ranking.md`](../transport/evidence/network-change-ranking.md),
  the emulator's ([`emulator-network-switch.md`](../transport/evidence/emulator-network-switch.md), [`http3-switch.md`](../transport/evidence/http3-switch.md)).
  Owed: the handover cell's phone run; network-change.md §6's five measurements, the owner's; the cell's re-dial-over-move test case at 3 800, not 4 000.
* **T9** WebKit: macOS 15's Safari stalls after 7 frames a session, waiting for stream credit (**measured** on two macOS
  runners, #607; [`../transport/evidence/safari-session.md`](../transport/evidence/safari-session.md)). Owed: the stall on
  an iPhone; the owner's call on macOS 15: a recycle after fewer than 7 frames, or the WebSocket.
* **T10** the open path (the dial before the metadata, the viewer's code fetched from the list): in the release since
  PR 494's branch was merged; the owner's call on the data cost on a metered link.
* **T11** which delivery on which link (crossovers at 77, 97, 357 Mbit/s, **derived**): real links.
* **Gaps** owned by none: no phone on a real link against the host; no client telemetry of RTT or loss
  ([`../adr/telemetry-in-production.md`](../adr/telemetry-in-production.md)); ports 4433/4434 against UDP 443; cellular
  forms for the relay; admission and overload at accept; ECN; a data-use policy on metered links.
* **The exact frame pauses the background download** (the owner, 2026-12-03): an off switch on `claude/exact-levers` only.
* **The transport stacks compared** (PR 403): H3 and H2 `fetch` answer an ask during a fill faster than WebTransport's
  TS client (**measured**, `claude/transport-design:docs/transport/evidence/stacks.md` §6). Next: a decision page.
* **Short transfers against nginx's HTTP/3** (#610, a namespace rig, not the real path): against a cold nginx W is 5.4 %
  behind, all of it pacing; W's frame 0 behind every frame's first packet
  ([`short-transfers-against-http3.md`](../transport/evidence/short-transfers-against-http3.md)). Next: the owner's T2 and pacing call.
* **The lab host's results not read**: the `-stats` image's path rows; `lab/host/arms.sh` (nothing run on it).

* **The stall at a reading pace** (#668, reviewed, gathered in #679): [`../transport/evidence/stall-at-a-reading-pace.md`](../transport/evidence/stall-at-a-reading-pace.md).
  Owed separately: why a viewer started under blackouts hangs silently (5 of 13 `release` starts).
* **Wire asks trimmed** (#687) onto the gather, draft #750; #641's goodbye kept as `EndSession`. CI green (once red at the strip check).

## PRs

| PR | what | state |
| --- | --- | --- |
| #391 | the transport's design, an inventory (`claude/transport-design`, outside the release) | draft |
| #403 | the transport arms, the stacks compared (`claude/transport-arms`, outside the release) | draft |
| #473 | asks first: a stream a frame, asks ranked above the fill (branch in the release) | draft, held by its rule (T3) |
| #779, #781 | a vanished WebSocket reader's place back in 30 s; behind nginx, 12 s | drafts; in `claude/release-gather-4` |
| #622, #650, #629, #641, #668, #631, #651, #655, #603, #633, #626, #628, #625, #673, #681 | the 12-22 fixes and studies | gathered into draft #679 (`claude/release-gather-fixes`) |
| #687, #750 | wire asks trimmed | in `claude/release-gather-5` |
| #843 | Safari and a network change: no vendor sentence either way, the claim stays a reading; a question ready to post (`apple-network-change.md` §6) | draft, into `claude/release-v0`, its review next |

## Owed runs

* The congestion controller on real links (T1); a device trace for survival (T8); the stall on an iPhone (T9).
* On the relay: the ask's wait (T3); the initial window at loaded RTTs (T2). T5 on a phone.
* A network change split on a phone (network-change.md §6, measurements 1–3) with #583's tools, driven by `switches.py`
  timed from ready with §7's offsets (#614). Not run: logcat's line and `ip monitor` unseen on a phone.
* T6's cell T, with cells D and J, on the deployed viewer (`lab/phone/viewer_cells.py`, #591 in #601); the phone's HTJ2K
  decode by size and C9's shared frames, cells E and M ([`exact-decode-and-frame-memory-on-a-phone.md`](../client/evidence/exact-decode-and-frame-memory-on-a-phone.md), #606);
  the phone's migration and H1–H3 cells with S (#586). In six short sittings, each alone, about 10 GB of mobile:
  `claude/work-ledger:docs/queue/PHONE-SHORT-SITTING/page.md`; their tools #627, reviewed.
* T1 on the phone: `bbr` against `cubic-restart` and `bbr-bound`, sitting C of the short sittings' page, cell C and
  `lab/phone/controllers.py` (#653). Owed: the lab host's ports 4435–4436 open; not run.
* The sent-bytes ratio on a phone (#633: `bbr` sends about twice what a 150 ms path holds; [`../transport/evidence/sent-bytes.md`](../transport/evidence/sent-bytes.md) §9).

## Waits for the owner

* The cellular sitting's reading (it ran 2026-12-10, §Pointers): it bears on T1, T2, T6, T8, T11.
* T5's reading (A or B) and C as a wire change; T10's data cost on a metered link; any wire change (T3, T5).
* A GET path in the product (`claude/transport-design:docs/transport/evidence/stacks.md` §5.5).
* The phone round of 11-11's reading: whether its two failures under `bbr` withdraw it (T1).
* A cellular arm, only if a server the phone reaches over the Internet is in scope.
* PRs 391, 403, 473: merge or close.
* Whether to post §6's question on Safari and a network change ([`../transport/evidence/apple-network-change.md`](../transport/evidence/apple-network-change.md) §6) to WebKit's tracker or Apple's forum.
* The WebSocket fallback (T6) on a phone's real link and a Safari on macOS 15: built and checked on loopback in headless
  Chromium only ([`../transport/evidence/websocket-fallback.md`](../transport/evidence/websocket-fallback.md) §Built).

## Pointers

[`../transport/`](../transport/) (design, conclusions, link conditions and profiles, network mode, upstream drafts),
[`../design/wire.md`](../design/wire.md), [`../WIRE.md`](../WIRE.md), [`../adr/stream-shape.md`](../adr/stream-shape.md),
[`../adr/transport-idle-sessions.md`](../adr/transport-idle-sessions.md), [`../rig-limits.md`](../rig-limits.md),
[`../design/lab-host.md`](../design/lab-host.md), `lab/host/`, `lab/scripts/link_impair.py`, `lab/session-survival/`,
`claude/demo-network:scripts/demo-network.py`; the lab host's rows and reviews:
`claude/work-ledger:docs/queue/HOST-*.md`, `LAB-HOST-*.md`, `EGRESS-*.md`. The cellular sitting ran 2026-12-10 (the owner's phone on
its SIM against the lab host; its card `claude/work-ledger:docs/phone-rows/run-card-2026-12.md` §The cellular sitting): its rows
`claude/work-ledger:docs/phone-rows/raw/2026-12-10/sitting-cellular/`, its record `claude/work-ledger:docs/queue/PHONE-ROUND-SITTING-CELLULAR.md`.
