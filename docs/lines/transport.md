# Transport

Last verified 2026-12-16 against `claude/release-v0` `71550b59b` (LINE-DOCS-RELEASE: the file in
`claude/worker-usage:docs/design/worker-usage.md` N4's order, finished entries left to git; each removed entry is a line
of `claude/work-ledger:docs/queue/LINE-DOCS-RELEASE/map.md`, and the whole file as it was is `git show
71550b59b:docs/lines/transport.md`; PR states by `gh api` 2026-12-16 about 03:05 UTC). The design is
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
* **T7** host networking in the deploy: rootful publish ties host networking off the host (one matched pair, 2 768
  against 2 770 ms, **measured** 2026-12-08); rootless publish, the theory's subject, needs a rootless-podman host.
* **T8** survival on a device (handover, screen lock, the idle radio, a long outage): a device trace by a pre-registered
  protocol.
  Its studies, reviewed and merged here by PR 592 (2026-12-21): which stacks migrate
  ([`../transport/evidence/connection-migration.md`](../transport/evidence/connection-migration.md) §6), what a move keeps
  ([`../transport/evidence/migration-mechanics.md`](../transport/evidence/migration-mechanics.md)), what a change costs
  ([`../transport/evidence/network-change.md`](../transport/evidence/network-change.md)); the handover cell's tool,
  `lab/session-survival/handover.py`, on the server's path rows (the client's address in each). Owed: the cell's phone run
  (§5 there; found there: at a reading pace the downloader's 3 s stall never fires, not queued); §6's five measurements,
  the owner's choice; before §7's first round, a switch offset per round in PR 590's driver, an advocate per option, the
  lab host serving the page for measurement 2 and the page's build named; the cell's re-dial-over-move test case at
  3 800, not 4 000.
* **T9** WebKit: does Safari negotiate; the iOS stall after 16 MB. One Safari session; an iPhone.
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
* **The lab host's results not yet read**: the `-stats` image's path rows (RTT, cwnd, loss per session; no session's
  rows read); `lab/host/arms.sh` (nothing run against the host). Its minor open point: a deploy key's body printed
  without its armour lines passes the scrub's second pass (LAB-HOST-DEPLOY-KEY-REVIEW).

## PRs

| PR | what | state |
| --- | --- | --- |
| #391 | the transport's design, an inventory (`claude/transport-design`, outside the release) | draft |
| #403 | the transport arms, the stacks compared (`claude/transport-arms`, outside the release) | draft |
| #473 | asks first: a stream a frame, asks ranked above the fill (branch in the release) | draft, held by its rule (T3) |
| #633 | the sent-bytes ratio defined and measured: at 150 ms the QUIC overflow is quinn's `bbr`, not the relay; `bbr-bound` halves the bytes, misses the rule on one link's fill (`claude/sent-bytes`, 2026-12-22; carries #603's and #604's branches) | draft, reviewed; its correction's review owed |
| #658 | `bbr-delivered`: quinn's BBR with its window from the delivered rate, measured on five forms; bytes 0.59–0.61 of `bbr`'s at 150 ms, nothing slower; proposed as the default to the owner (`claude/sent-bytes-fix` into `claude/sent-bytes`, 2026-12-22; carries #632); the review's test gap (the best of the rounds, the floor) and three wordings closed 12-22 | draft, its fix review owed |
| #604 | telemetry as product code, off by default: `server/telemetry/`, `client/telemetry/`, path rows with numbered client addresses (2026-12-22) | draft, its review owed; the dev image's build owed at the merge |

## Owed runs

* The congestion controller on real links (T1); host networking's §6 check with rootless publish (T7; not on the lab
  host); a device trace for survival (T8); one Safari session (T9).
* Above 100 Mbit/s (2026-12-22, FAST-LINK-DESIGN, draft PR 625): four kernel-shaped cells on a CI runner, proposed in
  [`../transport/evidence/fast-link.md`](../transport/evidence/fast-link.md) §4; a host of 1 Gbit/s only after them. Corrected after its review (2026-12-22): P2 and P3 predicted from
  each arm's measured receive cost, the model's 20 mutants listed and killed.
  Run 2026-12-22 on `claude/fast-link-run`, draft PR 683 (from the design's branch with the exact-frames harness merged in): the four
  cells, ten rounds, rows and §7 in the page. Reviewed 2026-12-23 (FAST-LINK-RUN-REVIEW, three blockers); fixed in place
  2026-12-23 (FAST-LINK-RUN-FIX, PR 683): §7 per QUIC start at 40 ms, §2's QUIC initial window 240 000 B and its floors,
  the drops as send batches, the review's P1 ruling (the run counts; the owner's to overrule). Its fix review is next;
  the slow start's own run (WT-START-MODE) after it. Owed: P4 (the viewer's V and E fills at 300 · 40), restated against the viewer's memory-window fill first; stage B.
* On the relay: the ask's wait (T3); the initial window at loaded RTTs (T2). T5 on a phone.
* On the relay: the exact frames under 1 and 3 % loss at 40 and 150 ms, WT against WS, HTTP/2 and HTTP/3 `fetch` on
  BBRv1 (pre-registered 2026-12-22, PR 603; reviewed, four blockers, amended in place the same day at `97962bda9`; its
  fix review found every blocker closed, ready to run at that commit; the run cites it):
  [`../transport/evidence/exact-frames-under-loss.md`](../transport/evidence/exact-frames-under-loss.md). Its build is
  on `claude/htj2k-transports`: the fixture, nginx and the runner's setup in `lab/htj2k-transports/`; the H3
  arm's `GET` path (`series-server --features lab-get`, `--lab-get-port P --lab-get-file F`, banner line `lab_get=`,
  `server/README.md` §Lab only); the TUN plane's drop log (`link_impair.py --tun --drop-log`, checked by
  `lab/scripts/tun_check.sh`); the driver (`lab/htj2k-transports/run.mjs`, its checks' mutants, the workflow run by
  `plan.json`'s mode, `lab/htj2k-transports/README.md`). Run 2026-12-22: pilot, page amended before any counted row (`19613eb90`), two counted runs on runners, rows in
  `lab/htj2k-transports/rows/counted/`, results in its §11; outcome C on every form. Its blind review found one
  blocker (the QUIC arms' overflow at the relay's queue unreported) and seven minor; §11, `../transport/design.md`
  (its line and the new *Open* item on quinn's `bbr` or the relay) and this line amended 2026-12-22, docs only, no
  rerun. Owed: the amendment's blind review.
* Run 2026-12-22 on runners: the sent-bytes ratio (bytes on the wire ÷ frame bytes needed) at 150 ms through the relay
  (queues 100 and 400 ms) and through a kernel qdisc, six arms, 720 visits:
  [`../transport/evidence/sent-bytes.md`](../transport/evidence/sent-bytes.md) §9; outcome S, the design's *Open*
  item now `bbr` or `bbr-bound`, the owner's. Reviewed 2026-12-22 (one blocker: the 40 ms overflow stated as absent);
  corrected the same day, docs and one test, no rerun: §9's correction and the design's `bbr` option. Owed: the
  correction's blind review; the same on a phone.
* Run 2026-12-22 on runners: the window from the delivered rate (`bbr-delivered`) against `bbr`, `bbr-bound` and WS on
  five forms, 1 000 visits: [`../transport/evidence/the-window-from-the-delivered-rate.md`](../transport/evidence/the-window-from-the-delivered-rate.md)
  §9; no outcome by the letter (five cells `not conclusive`, none `worse`), `bbr-delivered` proposed as the default to the
  owner. The jump's frames written twice (1.24–1.29) are not touched by the stop; cause read, fix queued (FILL-WRITTEN-ONCE).
  Owed: its blind review; the owner's choice of default; the same on a phone.
* A jump during a fill (2026-12-22, `claude/jump-wait`, draft PR 632 into `claude/htj2k-transports`): the client stops the
  fill frames in flight a new want dropped; measured on runners, c40 and c150, J 0.70–0.92 s sooner, fill and scroll
  a tie (the scroll decided by a rerun, 12-22, 20 rounds a run); outcome P, proposed: [`../transport/evidence/a-jump-during-a-fill.md`](../transport/evidence/a-jump-during-a-fill.md).
  Its first review's findings fixed 12-22 (the scroll rerun, two contract clauses, a downloader test). Owed: their blind
  review; the owner's choice of the second commit (`d6959ad1c`, late arrivals
  stopped too); the WASM client's stop.

## Waits for the owner

* The cellular sitting's reading (it ran 2026-12-10, §Pointers): it bears on T1, T2, T6, T8, T11. A host running rootless podman, for T7's
  last arm, only if rootless is ever the deploy.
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
