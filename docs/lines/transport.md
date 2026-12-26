# Transport

Last verified 2026-12-26 (#924, #973, #958, #921, #917; gather 11: #915, #918, #946; #975); 2026-12-22 to 12-25 (#869, #737, #803, #843, #750, #779, #781, #668, #624, #627, #673, #681); the rest
2026-12-16 against `claude/release-v0` `71550b59b`. Finished entries leave; git keeps them (`git show
71550b59b:docs/lines/transport.md`; 12-22: `f09556301`, then `7d564d6a4`; T7, decided: `9b067f95b`). The design is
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
          │    media streams (one uni a frame) ◄── [len][index][coded frame] · [len][index][coded frame] · …
          │
          └─ exact session ═ WebTransport, QUIC on UDP ══► exact server (:4434) ─ the exact (lossless) series
               the same two streams; asked only for a frame the reader presses Lossless on

 Who orders: the client. The server serves asks in arrival order and never reorders; an ask ends the running fill,
 the asked frame goes next, and the client asks again for the rest. A frame is complete at its envelope's last byte.
 Each session: bbr, initial window 12 000 B, quinn's flow windows, GSO 24 a send. A WebSocket carrying the
 same envelopes over TCP takes over after a failed dial (a day a host) or a silent session (the page). A session silent for 3 s while owed frames is re-dialled.
```

*Corrected 12-23* (was "one uni, shared", "cubic-restart"). Sources: [transport/design](../transport/design.md) §What it is, §Rules; [design/wire](../design/wire.md)
§1, §2; `deploy/compose.yml`; `client/transport/downloader.js` (the deadlines). Decided, one line each with its evidence:
[transport/design](../transport/design.md) §Decided. Since 2026-12-12 a stop on a media stream ends that stream
only (the owner; `claude/stream-stop`, PR 527, in the release). A dial deadline that doubles up to 120 s
(`claude/release-2026-12-07`, in the release): [`../ARCHITECTURE.md`](../ARCHITECTURE.md) §Re-dial and re-issue.

**The lab host** (since 2026-12-08, [design/lab-host](../design/lab-host.md)): one small VM, rootful Docker, its ceiling
[host-ceiling](../transport/evidence/host-ceiling.md); a pull runner, a
`-stats` server image, server arms switched ABBA (`lab/host/arms.sh`), a link profile or an outage on its egress. It
answers reachability, exactness and deploy modes from off the host up to its uplink; not loss, radio, jitter, a
UDP-blocked network, a device's paint, rootless publish or a field rate.

## In flight

The questions, one line each (the evidence: the design's §The questions by number;
their rows: `claude/work-ledger:docs/queue/V0-INVENTORY.md` §1):

* **T1** withdraw `bbr`, retire `bbr-bound`? Decides: the loss mix on a phone's real links. `bbr-bound` capped at its floor
  by one small loss before its first full round: fixed on `claude/bbr-bound-first-round`, not rerun ([`../transport/transport-conclusions.md`](../transport/transport-conclusions.md) §1).
* **Controllers and links** (12-26, gathered in #975): theory [controllers](../transport/controllers.md),
  [in code](../transport/controllers-in-code.md), [links-and-needs](../transport/links-and-needs.md), [the QUIC stack](../transport/server-quic-stack.md);
  measured [reordering](../transport/evidence/reordering-on-quinn.md), [recordings](../transport/evidence/links-from-recordings.md),
  [the candidate](../transport/evidence/candidate-on-a-relay.md) (`lab-levers`), [K1, K2](../transport/evidence/controller-tests.md).
* **T2** initial window: `bbr`'s 240 000 B; 38 400 was against Cubic's 12 000 (#915); `--initial-rtt-ms`. Decides: the cells at loaded RTTs, then a real link.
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
  at 10 Mbit/s or 80 ms, so open for a design ([fill-cut-cost](../transport/evidence/fill-cut-cost.md); `lab/fill-cut/`).
* **T8** survival on a device (handover, screen lock, idle radio, long outage): a device trace by a pre-registered
  protocol. Studies: [connection-migration](../transport/evidence/connection-migration.md) §6, [migration-mechanics](../transport/evidence/migration-mechanics.md), [network-change](../transport/evidence/network-change.md),
  [reconnect-0rtt](../transport/evidence/reconnect-0rtt.md), [network-change-ranking](../transport/evidence/network-change-ranking.md), [apple-network-change](../transport/evidence/apple-network-change.md),
  emulator: [emulator-network-switch](../transport/evidence/emulator-network-switch.md), [http3-switch](../transport/evidence/http3-switch.md).
  Owed: the handover cell on a phone; network-change.md §6's five measurements, the owner's; the cell's re-dial-over-move test case at 3 800, not 4 000.
* **T9** WebKit: macOS 15's Safari stalls after 7 frames a session, waiting for stream credit (**measured** on two macOS
  runners, #607; [safari-session](../transport/evidence/safari-session.md)). Owed: the stall on
  an iPhone; the owner's call on macOS 15: a recycle after fewer than 7 frames, or the WebSocket.
* **T10** the open path (the dial before the metadata, the viewer's code fetched from the list): in the release since
  PR 494's branch was merged; the owner's call on the data cost on a metered link.
* **T11** which delivery on which link (crossovers at 77, 97, 357 Mbit/s, **derived**): real links.
* **Gaps** owned by none: no phone on a real link against the host; no client telemetry of RTT or loss
  ([adr/telemetry-in-production](../adr/telemetry-in-production.md)); ports 4433/4434 against UDP 443; cellular
  forms for the relay; admission and overload at accept; ECN; a data-use policy on metered links.
* **The exact frame pauses the background download** (the owner, 2026-12-03): an off switch on `claude/exact-levers` only.
* **The transport stacks compared** (PR 403): H3 and H2 `fetch` answer an ask during a fill faster than WebTransport's
  TS client (**measured**, `claude/transport-design:docs/transport/evidence/stacks.md` §6). Next: a decision page.
* **Short transfers against nginx's HTTP/3** (#610, a namespace rig, not the real path): against a cold nginx W is 5.4 %
  behind, all of it pacing; W's frame 0 behind every frame's first packet
  ([`short-transfers-against-http3.md`](../transport/evidence/short-transfers-against-http3.md)). Next: the owner's T2 and pacing call.
* **The lab host's results not read**: the `-stats` image's path rows; `lab/host/arms.sh` (nothing run on it).

* **The stall at a reading pace** (#668, reviewed, gathered in #679): [stall-at-a-reading-pace](../transport/evidence/stall-at-a-reading-pace.md).
  Owed separately: why a viewer started under blackouts hangs silently (5 of 13 `release` starts).

## PRs

| PR | what | state |
| --- | --- | --- |
| #391 | the transport's design, an inventory (`claude/transport-design`, outside the release) | draft |
| #403 | the transport arms, the stacks compared (`claude/transport-arms`, outside the release) | draft |
| #473 | asks first: a stream a frame, asks ranked above the fill (branch in the release) | draft, held by its rule (T3); the shape adopted 12-11 |
| #975 | the controller and link studies: #941, #950, #955, #939, #935, #960, #962, #963, #964, #965 | draft |
| #921 | a dial at a new network while the session is open (§6); recycle() gone | draft |
| #958 | Chrome on loopback: `bbr` 1.95× sent (its socket drops), `bbr-bound` 1.04× (T1) | draft; link fixed |
| #973 | K3, the candidate: missed | in gather 12 |
| #924 | no connection type (Safari, iPhone): `online` and a return from away count as a switch (`websocket-fallback.md`); suite: no decode left owed | draft |

## Owed runs

* The congestion controller on real links (T1); a device trace for survival (T8); the stall on an iPhone (T9).
* On the relay: the ask's wait (T3); the initial window at loaded RTTs (T2). T5 on a phone.
* A network change split on a phone (network-change.md §6, measurements 1–3) with #583's tools, driven by `switches.py`
  timed from ready with §7's offsets (#614). Not run: logcat's line and `ip monitor` unseen on a phone.
* T6's cell T, with cells D and J, on the deployed viewer (`lab/phone/viewer_cells.py`, #591 in #601); the phone's HTJ2K
  decode by size and C9's shared frames, cells E and M ([`exact-decode-and-frame-memory-on-a-phone.md`](../client/evidence/exact-decode-and-frame-memory-on-a-phone.md), #606);
  the phone's migration and H1–H3 cells with S (#586). In six short sittings, each alone, about 10 GB of mobile:
  `claude/work-ledger:docs/queue/PHONE-SHORT-SITTING/page.md`; their tools #627, reviewed.
* T1's links on the phone: sitting C restated, `cubic-restart` alone, three facts at the server
  (`claude/work-ledger:docs/queue/PHONE-SITTING-C.md`), its tools #965. Not run.
* Keep-alive (#917): the native client's own, a [phone cell](../transport/evidence/keep-alive-on-a-phone.md); its tools owed.
* The sent-bytes ratio on a phone (#633: `bbr` sends about twice what a 150 ms path holds; [sent-bytes](../transport/evidence/sent-bytes.md) §9).

## Waits for the owner

* The cellular sitting's reading (it ran 2026-12-10, §Pointers): it bears on T1, T2, T6, T8, T11.
* T5's reading (A or B) and C as a wire change; T10's data cost on a metered link; any wire change (T3, T5).
* A GET path in the product (`claude/transport-design:docs/transport/evidence/stacks.md` §5.5).
* The phone round of 11-11's reading: whether its two failures under `bbr` withdraw it (T1).
* A cellular arm, only if a server the phone reaches over the Internet is in scope.
* PRs 391, 403, 473: merge or close.
* Whether to post `apple-network-change.md` §6's question to WebKit or Apple; who wrote forum thread 795547's "No." (§6; a browser only).
* The WebSocket fallback (T6) on a phone's real link and a Safari on macOS 15: built and checked on loopback in headless
  Chromium only ([websocket-fallback](../transport/evidence/websocket-fallback.md) §Built).

## Pointers

[`../transport/`](../transport/) (design, conclusions, link conditions and profiles, network mode, upstream drafts),
[design/wire](../design/wire.md), [`../WIRE.md`](../WIRE.md), [adr/stream-shape](../adr/stream-shape.md),
[adr/transport-idle-sessions](../adr/transport-idle-sessions.md), [`../rig-limits.md`](../rig-limits.md),
[design/lab-host](../design/lab-host.md), `lab/host/`, `lab/scripts/link_impair.py`, `lab/session-survival/`,
`claude/demo-network:scripts/demo-network.py`; the lab host's rows and reviews:
`claude/work-ledger:docs/queue/HOST-*.md`, `LAB-HOST-*.md`, `EGRESS-*.md`. The cellular sitting, 2026-12-10: its card
`claude/work-ledger:docs/phone-rows/run-card-2026-12.md`, its rows `claude/work-ledger:docs/phone-rows/raw/2026-12-10/sitting-cellular/`, its record `claude/work-ledger:docs/queue/PHONE-ROUND-SITTING-CELLULAR.md`.
