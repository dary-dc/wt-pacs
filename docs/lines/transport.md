# Transport

Last verified 2026-12-22 (the stall fix, #668; the studies gathered, #624 over #623; the short sittings, #627; the WebSocket fallback built); the rest
2026-12-16 against `claude/release-v0` `71550b59b`. Finished entries leave this file and git keeps them (`git show
71550b59b:docs/lines/transport.md`; the longer 12-22 text: `git show f09556301:docs/lines/transport.md`). The design is
[`../transport/design.md`](../transport/design.md) (§Decided, §Open, and §The questions by number with every number
T1–T11 rests on) and [`../design/wire.md`](../design/wire.md); the bytes, [`../WIRE.md`](../WIRE.md). Labels:
**measured**, **derived**, **theory**.

## Plan

Not written: it comes from the owner's design session (worker-usage.md N2); its input is the open items below.

## Goal

V0's transport: a phone on a lossy wireless link gets a faster fill and a lower latency on every ask, both, from one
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

The questions, one line each (the evidence: [`../transport/design.md`](../transport/design.md) §The questions by number;
their rows: `claude/work-ledger:docs/queue/V0-INVENTORY.md` §1):

* **T1** withdraw `bbr`, retire `bbr-bound`? Decides: the loss mix on real links. Needs a phone on a real link.
* **T2** initial window 12 000 or 38 400 B; `--initial-rtt-ms`. Decides: the cells at loaded RTTs, then a real link.
* **T3** how an ask waits behind a fill: why PR 473 ran slower against its floor, then the send cap against ranked
  streams, interleaved; a wire change is the owner's. The relay. The cap also cut a session's memory through the relay; on a fast link unmeasured (PR 631).
* **T4** the window's kept part on by default: after T3. The relay, then a phone.
* **T5** the exact frame on its own session (A) or first in the view's (C): raced 2026-12-06 (EXACT-RACE-RUN, -C-REDIAL,
  -LOSS, each reviewed; `claude/exact-race-run:lab/exact-race/README.md`, outside the release). *Measured*, one cloud host,
  `dbts_b1`: C about half A's first press during a download on every link the host carries; not decided by the
  protocol's rule; provisional on reading B, which the owner has not chosen; the loss cells in its §The loss cells' results.
* **T6** the WebSocket as default, fallback or race: a field rate of UDP failures; the WebSocket on a phone's real link
  (the cellular sitting's cell T). Off the host its fill was no slower on clean datacenter paths (a reading, not a rate).
* **T7** host networking in the deploy: decided 2026-12-22 by a CI runner's check (#608, gathered in #624;
  [`../transport/evidence/rootless-publish.md`](../transport/evidence/rootless-publish.md)). Owed if ever wanted: the
  rate between 218 Mbit/s and 0.8 Gbit/s where tap drops begin.
* **Fill cut cost** (#612): re-asking a cut frame whole against resuming it by offset; over 100 ms on 262 kB–1 MB frames
  at 10 Mbit/s or 80 ms, so open for a design ([`../transport/evidence/fill-cut-cost.md`](../transport/evidence/fill-cut-cost.md); `lab/fill-cut/`).
* **T8** survival on a device (handover, screen lock, the idle radio, a long outage): a device trace by a pre-registered
  protocol. Its studies: which stacks migrate ([`connection-migration.md`](../transport/evidence/connection-migration.md)
  §6), what a move keeps ([`migration-mechanics.md`](../transport/evidence/migration-mechanics.md), §5 redone against the
  release, #599), what a change costs ([`network-change.md`](../transport/evidence/network-change.md)), what 0-RTT takes
  off a reconnect ([`reconnect-0rtt.md`](../transport/evidence/reconnect-0rtt.md)), which changes matter
  ([`network-change-ranking.md`](../transport/evidence/network-change-ranking.md); the owner is asked for the Wi-Fi-switch
  paper's PDF); their code claims re-read at the release (#600). The emulator pilot failed at Wi-Fi's return, twice
  ([`emulator-network-switch.md`](../transport/evidence/emulator-network-switch.md), #617). Owed: the handover cell's phone
  run; network-change.md §6's five measurements, the owner's; the cell's re-dial-over-move test case at 3 800, not 4 000.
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
* **The transport stacks compared** (PR 403, 2026-11-18/19): fills tie on clean links; H3 and H2 `fetch` answer an ask
  during a fill faster than WebTransport's TS client (**measured**, one container;
  `claude/transport-design:docs/transport/evidence/stacks.md` §6). Next: a decision page on the stack, not written.
* **Short transfers against nginx's HTTP/3** (#610, a namespace rig, not the real path): against a cold nginx W is 5.4 %
  behind, all of it pacing; W's frame 0 behind every frame's first packet
  ([`short-transfers-against-http3.md`](../transport/evidence/short-transfers-against-http3.md)). Next: the owner's T2 and pacing call.
* **The exact frames under loss at mobile round trips** (#603, protocol and pilots): not gathered, since it adds a
  `lab-get` path to `server/src`; it waits for the owner beside the product's gather.
* **The lab host's results not yet read**: the `-stats` image's path rows; `lab/host/arms.sh` (nothing run against it).
* **The lab's tools and studies gathered** (2026-12-22): `claude/release-gather-studies`, over #623, holds #601 (PRs 592,
  583, 590, 591, 586, 585, 584) with #614, #602, #615, #617, and #606, #600, #599, #597, #595, #598, #607, #608, #610, #611,
  #612, #613, #616, #618, each at its reviewed commit; the phone sitting's build is its tip. Draft PR #624, review next.
* **WebSocket Close read late** (#641): [fixed](../transport/evidence/websocket-close-mid-fill.md).

* **The stall at a reading pace** (2026-12-22): silence counted from the oldest work owed, the doubled wait given
  back once a session delivers, the watch not left armed after a fill; `claude/stall-from-oldest-ask`, draft #668,
  reviewed, its fix pushed (the start failures in `dark` no longer given as the release's; a clause for a pause with
  nothing owed), the fix's review next. Evidence: [`../transport/evidence/stall-at-a-reading-pace.md`](../transport/evidence/stall-at-a-reading-pace.md);
  owed separately: why a viewer started under blackouts hangs silently (5 of 13 `release` starts) or fails without a retry (1 of 13 `built`).

## PRs

| PR | what | state |
| --- | --- | --- |
| #391 | the transport's design, an inventory (`claude/transport-design`, outside the release) | draft |
| #403 | the transport arms, the stacks compared (`claude/transport-arms`, outside the release) | draft |
| #473 | asks first: a stream a frame, asks ranked above the fill (branch in the release) | draft, held by its rule (T3) |
| #589, #609, #604, #619 | the port-only change, telemetry as product code, the test gaps | gathered into #623 (`claude/release-gather-product`), its review next |
| #601 and the studies above | the lab's tools and the 12-22 studies, each at its reviewed commit | gathered into #624 (`claude/release-gather-studies`, over #623) |
| #668 | the stall at a reading pace (`claude/stall-from-oldest-ask`, into the release) | draft, fix pushed, its review next |
| #603 | the exact frames under loss: protocol, pilots, a `lab-get` server path | reviewed, no blocker; left out of #624 (server code) |
| #622 | the WebSocket fallback: options and a recommendation (`claude/websocket-fallback`) | reviewed, no blocker; merged into `claude/websocket-fallback-build` |
| #650 | the WebSocket fallback built: after a failed dial, remembered a day; after a silent session; the race removed (`claude/websocket-fallback-build`) | draft; fixed 12-22, fix review next |
| #629 | a goodbye ends the session at the next frame (`claude/goodbye-ends-fill`; `claude/work-ledger:docs/queue/GOODBYE-ENDS-FILL/page.md`) | draft, review next |
| #631 | what the transport spends above a session's floor: CPU a MB 4–5× a WebSocket's, needed; memory held a session up to the 10 MB send window and more, on loopback and the relay alike, its fix queued for both links (`claude/waste-transport`, 2026-12-22; corrected in place 2026-12-22 after its blind review: the memory not the slow link's, the relay's loss named, a source quoted verbatim) | draft; the correction reviewed blind 2026-12-22: ready to merge at `3574a5314`; a unit (KiB quoted as MB), the loopback ratio, the plain words and one rounding corrected in place 2026-12-22 at `055d20e08`, reviewed blind 2026-12-22: ready to merge at `65855e8c4`; two roundings (17.0 for 16.9, 16.0 for 15.9) corrected in place 2026-12-22 at `2a81b3626`, reviewed blind 2026-12-22: right, but this file was over the gate's 12 288 bytes; trimmed 2026-12-22 at `dab7b1743`, reviewed blind 2026-12-22: ready to merge |
| #633 | the sent-bytes ratio defined and measured: at 150 ms the QUIC overflow is quinn's `bbr`, not the relay; `bbr-bound` halves the bytes, misses the rule on one link's fill (`claude/sent-bytes`, 2026-12-22; carries #603's and #604's branches) | draft, reviewed; its correction's review owed |

## Owed runs

* The congestion controller on real links (T1); a device trace for survival (T8); the stall on an iPhone (T9).
* On the relay: the ask's wait (T3); the initial window at loaded RTTs (T2). T5 on a phone.
* A network change split on a phone (network-change.md §6, measurements 1–3) with #583's tools, driven by `switches.py`
  timed from ready with §7's offsets (#614). Not run: logcat's line and `ip monitor` unseen on a phone.
* T6's cell T, with cells D and J, on the deployed viewer (`lab/phone/viewer_cells.py`, #591 in #601); the phone's HTJ2K
  decode by size and C9's shared frames, cells E and M ([`exact-decode-and-frame-memory-on-a-phone.md`](../client/evidence/exact-decode-and-frame-memory-on-a-phone.md), #606);
  the phone's migration and H1–H3 cells with S (#586). In six short sittings, each alone, about 10 GB of mobile:
  `claude/work-ledger:docs/queue/PHONE-SHORT-SITTING/page.md`; their tools #627, reviewed.
* T1 on the phone: the default controller, `bbr` against `cubic-restart` and `bbr-bound`, Wi-Fi then mobile, fill, jump
  and bytes sent: sitting C on that page (pre-registered, 3.5 GB), cell C and `lab/phone/controllers.py` on
  `claude/phone-controller-cell` (#653); after its review the rule bounds F and J at a median 1 + δ (re-pushed at
  `3d48a6e8f`) and the tools carry its fixes; their review next. Owed: the lab host's ports 4435–4436 open; not run.
* The exact frames under loss (#603): run and reviewed, outcome C on every form, [`../transport/evidence/exact-frames-under-loss.md`](../transport/evidence/exact-frames-under-loss.md);
  its documents and lab files are in the release, its server `lab-get` path stays on `claude/htj2k-transports` `3f1c108eb`.
* Run 2026-12-22 on runners: the sent-bytes ratio (bytes on the wire ÷ frame bytes needed) at 150 ms through the relay
  (queues 100 and 400 ms) and through a kernel qdisc, six arms, 720 visits:
  [`../transport/evidence/sent-bytes.md`](../transport/evidence/sent-bytes.md) §9; outcome S, the design's *Open*
  item now `bbr` or `bbr-bound`, the owner's. Reviewed, corrected, reviewed again: no blocker (#633). Owed: the same on a phone.

## Waits for the owner

* The cellular sitting's reading (it ran 2026-12-10, §Pointers): it bears on T1, T2, T6, T8, T11.
* T5's reading (A or B) and C as a wire change; T10's data cost on a metered link; any wire change (T3, T5).
* A GET path in the product (`claude/transport-design:docs/transport/evidence/stacks.md` §5.5).
* The phone round of 11-11's reading: whether its two failures under `bbr` withdraw it (T1).
* A cellular arm, only if a server the phone reaches over the Internet is in scope.
* PRs 391, 403, 473: merge or close.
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
