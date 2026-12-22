# Transport

Short-transfer entry added 2026-12-22 and corrected the same day by stage 4 (draft PR, `claude/short-transfer-gap`); the rest last verified 2026-12-16 against `claude/release-v0` `71550b59b` (LINE-DOCS-RELEASE: the file in
`claude/worker-usage:docs/design/worker-usage.md` N4's order, finished entries left to git; each removed entry is a line
of `claude/work-ledger:docs/queue/LINE-DOCS-RELEASE/map.md`, and the whole file as it was is `git show
71550b59b:docs/lines/transport.md`; PR states by `gh api` 2026-12-16 about 03:05 UTC). The design is
[`../transport/design.md`](../transport/design.md) (§Decided, §Open, and §The questions by number with every number
T1–T11 rests on) and [`../design/wire.md`](../design/wire.md); the bytes, [`../WIRE.md`](../WIRE.md). Labels:
**measured**, **derived**, **theory**.

Updated 2026-12-22: T7 decided by the rootless run (§In flight, §Owed runs).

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
 same envelopes over TCP is built and off (?client=ws). A session silent for 3 s while owed frames is re-dialled.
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
  streams, interleaved; a wire change is the owner's. The relay.
* **T4** the window's kept part on by default: after T3. The relay, then a phone.
* **T5** the exact frame on its own session (A) or first in the view's (C): raced 2026-12-06 (EXACT-RACE-RUN, -C-REDIAL,
  -LOSS, each reviewed; `claude/exact-race-run:lab/exact-race/README.md`, outside the release). *Measured*, one cloud host,
  `dbts_b1`: C about half A's first press during a download on every link the host carries; not decided by the
  protocol's rule; provisional on reading B, which the owner has not chosen; the loss cells in its §The loss cells' results.
* **T6** the WebSocket as default, fallback or race: a field rate of UDP failures; the WebSocket on a phone's real link
  (the cellular sitting's cell T). Off the host its fill was no slower on clean datacenter paths (a reading, not a rate).
* **T7** host networking in the deploy: decided 2026-12-22 by §6's check on a CI runner (`claude/rootless-publish`, draft PR
  into `claude/release-v0`, its blind review owed; [`../transport/evidence/rootless-publish.md`](../transport/evidence/rootless-publish.md)).
  Owed if ever wanted: the rate between 218 Mbit/s and 0.8 Gbit/s where tap drops begin.
* **T7** host networking in the deploy: rootful publish ties host networking off the host (one matched pair, 2 768
  against 2 770 ms, **measured** 2026-12-08); rootless publish, the theory's subject, needs a rootless-podman host.
* **Fill cut cost** (2026-12-22): what re-asking a cut frame whole costs against resuming it by offset;
  over 100 ms on 262 kB–1 MB frames at 10 Mbit/s or 80 ms, so open for a design. `claude/fill-cut-cost`, draft PR;
  [`../transport/evidence/fill-cut-cost.md`](../transport/evidence/fill-cut-cost.md); the tool `lab/fill-cut/`.
* **T8** survival on a device (handover, screen lock, the idle radio, a long outage): a device trace by a pre-registered
  protocol.
  Its studies, reviewed and merged here by PR 592 (2026-12-21): which stacks migrate
  ([`../transport/evidence/connection-migration.md`](../transport/evidence/connection-migration.md) §6), what a move keeps
  ([`../transport/evidence/migration-mechanics.md`](../transport/evidence/migration-mechanics.md); its §5, data in flight,
  redone 2026-12-22 against the release at `aa8e4958e`, draft PR 599 into `claude/release-v0`, its review owed), what a change costs
  ([`../transport/evidence/network-change.md`](../transport/evidence/network-change.md)); the handover cell's tool,
  `lab/session-survival/handover.py`, on the server's path rows (the client's address in each). Owed: the cell's phone run
  (§5 there); §6's five measurements, the owner's; before §7's first round, a switch offset per round in PR 590's driver, an advocate per option, the
  lab host serving the page for measurement 2 and the page's build named; the cell's re-dial-over-move test case at
  3 800, not 4 000. Emulator pilot (`claude/emulator-pilot`,
  [`emulator-network-switch.md`](../transport/evidence/emulator-network-switch.md)): failed 12-22 (Wi-Fi back), twice.
  The studies' code claims re-read at the release 2026-12-22 (`claude/old-base-audit`, draft PR, review
  owed): the initial window under `bbr` shortens network-change.md's slow-start bands; a run against the release names its
  `--congestion`; the stale shared-stream lines in this subject's design.md and conclusions corrected. Its review's
  search found more; corrected 2026-12-22 on the same branch (PR 600), among them a pause's bound in
  `../decode/README.md`, now the connection's 15 MiB window (theory); its fix review owed.
  What 0-RTT would take off a reconnect (2026-12-21, theory and source, `claude/reconnect-0rtt`, PR 588):
  [`../transport/evidence/reconnect-0rtt.md`](../transport/evidence/reconnect-0rtt.md); reviewed blind and corrected
  2026-12-21 (a crowded server's Retry added); the correction reviewed with no blocker, its minors closed.
* **Which network changes matter** (2026-12-21, sources only,
  [`../transport/evidence/network-change-ranking.md`](../transport/evidence/network-change-ranking.md)): Wi-Fi lost and
  joined first by wait (no readable rate for either), then the session kept through a cellular outage, 70.8% of which
  last under 30 s. PR 594, corrected 2026-12-21 after its blind review; the fix's review found no blocker, its minors
  closed (PR 594's body footer excepted); the owner is asked for the Wi-Fi-switch paper's PDF. Feeds T8.
  Both studies are on `claude/release-studies` (2026-12-21), a draft PR into `claude/release-v0`.
* **T9** WebKit: does Safari negotiate; the iOS stall after 16 MB. One Safari session; an iPhone.
* **T9** WebKit: one Safari session measured 2026-12-22 on two macOS runners (`claude/safari-session`, its draft PR; [`../transport/evidence/safari-session.md`](../transport/evidence/safari-session.md)). macOS 15 stalls after 7 frames a session whatever their size (1 MiB and 128 KiB, 2026-12-22), waiting for stream credit. Owed: the stall on an iPhone; the owner's call on macOS 15: a recycle after fewer than 7 frames, or the WebSocket.
* **T10** the open path (the dial before the metadata, the viewer's code fetched from the list): in the release since
  PR 494's branch was merged; the owner's call on the data cost on a metered link.
* **T11** which delivery on which link (crossovers at 77, 97, 357 Mbit/s, **derived**): real links.
* **Gaps** owned by none: no phone on a real link against the host; no client telemetry of RTT or loss
  ([`../adr/telemetry-in-production.md`](../adr/telemetry-in-production.md)); ports 4433/4434 against UDP 443; cellular
  forms for the relay; admission and overload at accept; ECN; a data-use policy on metered links.
* **The exact frame pauses the background download** (the owner, 2026-12-03): not built in any release; an off switch
  on `claude/exact-levers` (outside the release), timed there.
* **The transport stacks compared** (`claude/transport-arms`, PR 403; run 2026-11-18/19): every frame exact; fills tie on
  clean links; after a 5 s silence the TCP arms ×1.35–1.70; H3 and H2 `fetch` answer an ask during a fill faster than
  WebTransport's TS client (0.50–0.68) (**measured**, one 4-core container, the TUN relay ≤ 90 Mbit/s, `dbts_b1` HTJ2K,
  `claude/transport-design:docs/transport/evidence/stacks.md` §6). Next: a decision page on the stack, not written.
* **Short transfers against nginx's HTTP/3** (`claude/short-transfer-gap`, 2026-12-22, a namespace rig, not the real
  path): the gap reproduced (−17.9 %) against a page-warmed nginx; against a cold one W is 5.4 % behind, all of it
  pacing (stage 4, the review's fix); W's frame 0 behind every frame's first packet (511 against 245 ms).
  [`../transport/evidence/short-transfers-against-http3.md`](../transport/evidence/short-transfers-against-http3.md). Next: the fix's blind review; the owner's T2 and pacing call.
* **The lab host's results not yet read**: the `-stats` image's path rows (RTT, cwnd, loss per session; no session's
  rows read); `lab/host/arms.sh` (nothing run against the host). Its minor open point: a deploy key's body printed
  without its armour lines passes the scrub's second pass (LAB-HOST-DEPLOY-KEY-REVIEW).

* **The lab's tools on one branch** (2026-12-22): `claude/lab-tools` from `claude/release-v0` `aa8e4958e` holds PRs 592,
  583, 590, 591, 586, 585 and 584, each merged at its reviewed commit; later runs name that build. Also pushed as
  `claude/release-lab-tools` for CI's gate. Blind-reviewed 2026-12-22, no blocker; not merged into the release.

## PRs

| PR | what | state |
| --- | --- | --- |
| #391 | the transport's design, an inventory (`claude/transport-design`, outside the release) | draft |
| #403 | the transport arms, the stacks compared (`claude/transport-arms`, outside the release) | draft |
| #473 | asks first: a stream a frame, asks ranked above the fill (branch in the release) | draft, held by its rule (T3) |
| #589 | a port-only change keeps the window on the dual-stack socket: quinn-proto patch and two tests (`claude/server-port-change-window`, into the release; [`../transport/evidence/port-only-change.md`](../transport/evidence/port-only-change.md); raw rows and the upstream draft: `claude/work-ledger:docs/queue/SERVER-PORT-CHANGE-WINDOW/` and its status file) | reviewed blind 2026-12-21, no blocker; gathered with #609 into #623 (`claude/release-gather-product`), the owner's word owed |
| #609 | the port-only change on a real `[::]` socket, IPv4 and IPv6 clients: four tests ignored without IPv6, their one-run CI workflow at `4a427f523`, not carried into the release (`claude/port-change-ipv6`, over #589's review branch; [`../transport/evidence/port-only-change.md`](../transport/evidence/port-only-change.md) §IPv6; raw rows: `claude/work-ledger:docs/queue/PORT-CHANGE-IPV6/rows/`) | reviewed blind 2026-12-22, no blocker; gathered into #623 |
| #604 | telemetry as product code, off by default: `server/telemetry/`, `client/telemetry/`, path rows with numbered client addresses (2026-12-22) | reviewed blind 2026-12-22, no blocker; gathered into #623; the dev image's build still owed |
| #619 | tests where planted faults passed the gate: the cache's series identity, the server's goodbye grace, the digest check (`claude/test-gaps`; survivors listed in `claude/work-ledger:docs/queue/TEST-GAPS/page.md`, 2026-12-22) | reviewed blind 2026-12-22, no blocker; gathered into #623 |
| #583 | a network change's split: the lab page's worker rows, the phone's network log (`lab/devices/phone_net.py`), `change=redial|recycle`, `follow=always|failure` off unless asked (`claude/network-change-split-tools`) | draft; reviewed twice, no blocker; in `claude/lab-tools` |
| #590 | the phone driver for the split page: `lab/session-survival/switches.py`, the page's `pace=`, a desktop dry run (`claude/phone-split-driver`) | draft; fix reviewed, no blocker; in `claude/lab-tools` |
| #586 | the phone's cells with S: the fetch arm `?arm=fetch`, `h3.sh phone`, `handover.py fetch-summary`, with `claude/h3-outage`'s lab line (`claude/h3-phone-cell`) | draft; fix reviewed, no blocker; M1 the owner's; in `claude/lab-tools` |

## Owed runs

* The congestion controller on real links (T1); host networking's §6 check with rootless publish (T7; not on the lab
  host); a device trace for survival (T8); the stall on an iPhone (T9).
* The congestion controller on real links (T1); the review of T7's rootless run; a device trace for survival (T8); one
  Safari session (T9).
* On the relay: the ask's wait (T3); the initial window at loaded RTTs (T2). T5 on a phone.
* A network change split on a phone (`claude/network-change-theory:docs/transport/evidence/network-change.md` §6,
  measurements 1–3), with PR 583's tools: the worker's rows beside `phone_net.py`'s log, then `follow=` and
  `change=recycle`, driven by `switches.py`, timed from ready with §7's offsets since 2026-12-22
  (PR 614; a void re-run: `--offsets`). Not run: logcat's line and `ip monitor` unseen on a phone.
* T6's cell T, with cells D and J, on the deployed viewer of two hosts on one phone, carrier and hour (2026-12-21):
  `lab/phone/viewer_cells.py` (README §The viewer's cells), the phone session's; dry run only so far, draft PR 591 into
  `claude/release-v0`, not merged. Its review's blocker and findings closed 2026-12-21 (each open's view bytes at the
  fill, for its goodput); the fix's review is owed before the phone runs it.
* The phone's migration and H1-H3 cells with S (the sitting; tools from PR 586).
* The phone's HTJ2K decode a frame by size, and C9's shared against transferred frames (2026-12-22): pre-registered
  in [`exact-decode-and-frame-memory-on-a-phone.md`](../client/evidence/exact-decode-and-frame-memory-on-a-phone.md),
  cells E and M of `viewer_cells.py` on `claude/phone-decode-memory`, a draft PR stacked on PR 591; dry run only; its
  blind review's findings closed 12-22 (Chrome's renderers only, the battery pause in the driver, `--read`'s refutation
  tests); the fix's review is owed before the phone sitting runs it.

## Waits for the owner

* The cellular sitting's reading (it ran 2026-12-10, §Pointers): it bears on T1, T2, T6, T8, T11.
* T5's reading (A or B) and C as a wire change; T10's data cost on a metered link; any wire change (T3, T5).
* A GET path in the product (`claude/transport-design:docs/transport/evidence/stacks.md` §5.5).
* The phone round of 11-11's reading: whether its two failures under `bbr` withdraw it (T1).
* A cellular arm, only if a server the phone reaches over the Internet is in scope.
* PRs 391, 403, 473: merge or close.

## Pointers

[`../transport/`](../transport/) (design, conclusions, link conditions and profiles, network mode, upstream drafts),
[`../design/wire.md`](../design/wire.md), [`../WIRE.md`](../WIRE.md), [`../adr/stream-shape.md`](../adr/stream-shape.md),
[`../adr/transport-idle-sessions.md`](../adr/transport-idle-sessions.md), [`../rig-limits.md`](../rig-limits.md),
[`../design/lab-host.md`](../design/lab-host.md), `lab/host/`, `lab/scripts/link_impair.py`, `lab/session-survival/`,
`claude/demo-network:scripts/demo-network.py`; the lab host's rows and reviews:
`claude/work-ledger:docs/queue/HOST-*.md`, `LAB-HOST-*.md`, `EGRESS-*.md`. The cellular sitting ran 2026-12-10 (the owner's phone on
its SIM against the lab host; its card `claude/work-ledger:docs/phone-rows/run-card-2026-12.md` §The cellular sitting): its rows
`claude/work-ledger:docs/phone-rows/raw/2026-12-10/sitting-cellular/`, its record `claude/work-ledger:docs/queue/PHONE-ROUND-SITTING-CELLULAR.md`.
