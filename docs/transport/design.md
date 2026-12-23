# The transport's design

How a frame's bytes get from the server's store to a client: what the transport is, its rules, what is decided and
what is open. What the product is for is [`../ARCHITECTURE.md`](../ARCHITECTURE.md) §The product; the bytes on the
wire are [`../WIRE.md`](../WIRE.md); the reasons and numbers are the evidence files linked below, which stay where
they are this round. Rewritten in place, never appended to (`CLAUDE.md` §Docs). *Written 2026-11-14 as an inventory
of what exists; nothing here is new evidence.*

## What it is

```
browser                                                    series server (one process, one UDP port)
 downloader worker  (client/transport/downloader.js)
  └ session carrier: WebTransport  (ts/session.ts; wasm/)  ═ QUIC, ALPN h3 ══╗
                     WebSocket     (ts/ws-session.ts, off) ═ TCP + TLS ═══╗  ║   one quinn endpoint
                     race of both  (ts/race-session.ts, opt-in)           ║  ╠═► routes by ALPN (transport/server.rs)
    control bidi ── FoD asks: request_frame · stream_frames · end_stream ─╫──╫─►  planner   what to send next
    media uni   ◄── one envelope per frame [len BE][index BE][coded frame]╫──╫──  link      the send path, frame pool
native client (client/native)  ═ raw QUIC, ALPN wt-pacs/1 ═══════════════╫══╝   frame store, read path (media/)
                                                                         ╚══►  websocket.rs (--websocket)
```

| part | owns | where |
| --- | --- | --- |
| downloader | the session, a record per owed frame, the want sent as asks or a fill, re-dial on a dead session | `client/transport/downloader.js`, [`../ARCHITECTURE.md`](../ARCHITECTURE.md) §The downloader, §Session survival |
| carriers | one session's bytes over WebTransport, WebSocket, or the race of the two; the same frame session above each | `client/transport/ts/`, `client/transport/wasm/` |
| endpoint | QUIC and TLS, the ALPN routing, the controller, the windows, the opening ask | `server/src/transport/server.rs`, `tuning.rs` |
| planner | asks in hand, a fill recited between them, the read-ahead | `server/src/transport/planner.rs` |
| link | the envelope head then the frame as `Bytes` from the pool; one shared uni stream | `server/src/transport/link.rs`, `server/src/media/frame_pool.rs` |
| native mapping | the same FoD and envelopes on a raw QUIC connection, no HTTP/3 | [`../WIRE.md`](../WIRE.md) §The raw QUIC mapping, [`../native/README.md`](../native/README.md) §8 |

## Rules

* The wire carries the stored coded frame unchanged; a frame is named by its index, never by its stream.
* A frame is complete at its envelope's last byte; there is no acknowledgement message.
* The want's order is the client's; the server serves asks in order and never reorders by a rule of its own.
* An ask ends a running fill; the asked frame is served next and the client asks again for the rest.
* The server bounds every message before allocating it: FoD ≤ 64 KiB, an envelope ≤ 64 MiB.
* A dial past the admission bound (sessions in all, per client address) is refused before its handshake.
* Past half of either bound, a dial whose address is not proved is asked to retry before it takes a place.
* A client's goodbye (close, a stop or FIN on the control stream, WebSocket Close) is a normal end, never a WARN.
* A stop on a media stream ends that stream only: the server drops the rest of that frame and the session serves on.
* One endpoint serves WebTransport and raw QUIC from the same code below the first FoD message.
* The WebSocket's sockets ask the kernel for `--ws-congestion` (`bbr`); refused, they keep the host's default, one WARN, and the banner's `ws_congestion=` names the one in force.
* Every option still under investigation is a flag whose default is the tip's behaviour, until its rule decides it.

## Decided

| choice | date | whose | evidence |
| --- | --- | --- | --- |
| `cubic-restart` (Cubic, slow start restarted after a silence) the default controller; `bbr`, `bbr-bound` options; real-world runs decide | 2026-10-02; kept 2026-11-11 | measured rule; the owner | [`transport-conclusions.md`](transport-conclusions.md) §The answer, §1, §3 *After a blink*; [`../client/evidence/congestion-controller.md`](../client/evidence/congestion-controller.md) |
| Initial window: quinn's default (12 000 B); 32 packets stays an opt-in proposal | 2026-09-19; 2026-10-13 | measured; the owner | [`transport-conclusions.md`](transport-conclusions.md) §3 *The first ask on an idle session*; [`link-conditions.md`](link-conditions.md) §Re-measured, proposed |
| The opening ask in the session URL (`?ask=`), on by default | 2026-10-02 | measured | [`../ARCHITECTURE.md`](../ARCHITECTURE.md) §The opening ask; [`../WIRE.md`](../WIRE.md) §The opening ask |
| One shared media stream (`shared`); `per-frame` a flag | 2026-09-26 | measured | [`../adr/stream-shape.md`](../adr/stream-shape.md); [`transport-conclusions.md`](transport-conclusions.md) §2 |
| The fill and the ask: `stream_frames` for a fill, `request_frame` per ask, an ask ends the fill; one queue with a send window that follows cwnd measured a trade-off, flags off | 2026-10-03; 2026-10-22 | measured; the owner's call open | [`../WIRE.md`](../WIRE.md) §An ask during a fill; [`../client/evidence/ask-during-a-fill.md`](../client/evidence/ask-during-a-fill.md) |
| Flow-control windows: quinn's defaults (a stalled client costs 180 kB) | 2026-09-04 | measured | [`../adr/transport-quic-stream-receive-window-defaults.md`](../adr/transport-quic-stream-receive-window-defaults.md); [`transport-conclusions.md`](transport-conclusions.md) §3 |
| Early SETTINGS and a probe in every handshake space, build-time crate patches, on | by 2026-10-02 | measured | [`../ARCHITECTURE.md`](../ARCHITECTURE.md) §Early SETTINGS; [`upstream-wtransport-settings.md`](upstream-wtransport-settings.md) |
| GSO cap 24 segments a `sendmsg` in the default build | 2026-10-14 | the owner | [`transport-conclusions.md`](transport-conclusions.md) §4, §9 item 6 |
| One endpoint on the multi-thread runtime; per-core endpoints parked (they drop rebinds) | 2026-09 | measured | [`transport-conclusions.md`](transport-conclusions.md) §6 |
| Raw QUIC (`wt-pacs/1`) for the native client, beside WebTransport on the same endpoint | 2026-10-26 | the owner | [`../native/quic.md`](../native/quic.md) §5; [`../client/evidence/native-client-wire-parity.md`](../client/evidence/native-client-wire-parity.md) (a tie) |
| A WebSocket carrying the same bytes, built, off by default; no TCP for the fill unless proven | 2026-10-02; 2026-11-11 | the owner | [`../ARCHITECTURE.md`](../ARCHITECTURE.md) §The TCP fallback; [`../client/design.md`](../client/design.md) §Decided |
| The WebSocket's sockets on the kernel's `bbr`, set by the server on its listener and inherited by each accepted socket, not by a host sysctl (which would reach every TCP socket on the host); `--ws-congestion` names another. On a host whose default is `cubic`, the WebSocket's fill at 1 % loss took ×6–21 of `bbr`'s, and on bursty loss it re-dialled in 17 of 40 visits (**measured**, GitHub runners, 20–50 Mbit/s, 40–60 ms). With the server's own setting on a `cubic` host, `cubic` asked filled ×6.3–6.4 (1 % random loss) and ×2.8 (bursty) slower than the default and re-dialled in 18 of 40 visits against 1, every re-dial the downloader's 3 s silence rule (**measured**, 20 Mbit/s, 40 ms, §12). A process without `CAP_NET_ADMIN`, as the deploy's container, may set only `net.ipv4.tcp_allowed_congestion_control`'s names, so `deploy/host-setup.sh` adds `bbr` to that list | 2026-12-23 | the owner's rule: a problem found gets its action the same day | `evidence/tcp-controllers.md` §10 (PR 723, on its own branch until merged); [`../../deploy/README.md`](../../deploy/README.md) §Why each step |
| The default origin rule kept; DNS rebinding under a hash-pinned certificate documented, not fixed: it needs a private-network server and the visitor's yes to Chromium's prompts, and a study's access control would close it | 2026-12-08 | proposed for V0, the owner informed | [`evidence/origin-rebinding.md`](evidence/origin-rebinding.md) (theory) |
| The per-address bound keyed on the socket's address; a forward that rewrites it (rootless podman, UDP) documented with its two ways out, nothing built | 2026-12-08 | proposed for V0, the owner informed | [`evidence/admission.md`](evidence/admission.md) §2026-12-08 (sources, not run) |
| The sent-bytes ratio is the transport's efficiency metric (bytes on the wire ÷ frame bytes the reader needed, floor ≈ 1.04); at 150 ms the QUIC overflow is our sender's (quinn's `bbr`), not the relay's | 2026-12-22 | measured | [`evidence/sent-bytes.md`](evidence/sent-bytes.md) §2, §9 |
| A stop on a media stream ends that stream only; leaving is the session's close or the control stream's end. A wire change: before, any stream stop was a goodbye | 2026-12-12 | the owner | [`../WIRE.md`](../WIRE.md) §FoD messages; the owner's call on EXACT-BEHIND-FILL (PR 524) |

## Open

Fixtures behind every number below unless an item says otherwise: synthetic and DBT series on 4-core cloud hosts
without a GPU, headless Chromium, the userspace relay `lab/scripts/link_impair.py` or loopback, not a radio
([`../rig-limits.md`](../rig-limits.md) §3); one phone run on one home Wi-Fi link
([`link-profiles.md`](link-profiles.md)).

* **The target links.** Six profiles (home, enterprise and public Wi-Fi, LTE, 5G sub-6 and mmWave) from published
  measurements, with the regime per profile derived: the optimal-quality view decode-bound on a phone above
  ~83 Mbit/s, HTJ2K wire-bound almost everywhere if its phone decode keeps the cloud's ratio (unmeasured).
  *Decides:* the phone's HTJ2K decode per frame, the loss a radio leaves, loaded RTT per profile.
  *Evidence:* `claude/link-targets:docs/transport/link-profiles.md` (theory, sources; a draft PR), building on
  [`link-conditions.md`](link-conditions.md).
* **HTJ2K alone over WebTransport against TCP-based stacks (HTTP/2 `fetch`, WebSocket) and HTTP/3 `fetch`**, on the
  profiles above, the codec fixed so only the transport varies. *Theory so far, not measured:* HTTP/3 `fetch` in
  Chromium runs the same QUIC stack with the same 6 MB stream window, so on a clean link it should tie, gaining a
  pooled connection (no dial, TLS resumption, 0-RTT for a GET) and costing discovery (`Alt-Svc` or an HTTPS record)
  ([`delivery-prior-art.md`](delivery-prior-art.md) §8, Chromium 141 read). Over TCP one ordered byte stream holds
  every frame behind a loss, so the per-frame inter-arrival p99 should part from QUIC's under loss while the median
  follows the controller, which the ask's loss slope already did on both (QUIC and kernel TCP within the same
  controller's band, [`transport-conclusions.md`](transport-conclusions.md) §5 *The ask's loss sensitivity*); an ask
  during a fill waits behind TCP's socket buffer in place of QUIC's send window, not the same size; a cold dial is
  three round trips over TCP + TLS + upgrade against QUIC's 2.1 (not measured on a link,
  [`../ARCHITECTURE.md`](../ARCHITECTURE.md) §The TCP fallback). *Decides:* a protocol pre-registered by a session that
  will not run it — arms our session (TS and WASM clients), HTTP/3 `fetch`, HTTP/2 `fetch`, WebSocket; one metric a
  comparison (a fill's time, the first frame, an ask's latency during and after a fill; bytes; client and server
  CPU), a prediction per profile, arms interleaved, the host's saturation stated, each profile labelled measured or
  assumed. The comparison's brief: `claude/work-ledger:docs/transport-session-2026-11-14.md` question 2.
  *Theory and a prediction per profile, 2026-11-17:* [`evidence/stacks.md`](evidence/stacks.md) (the fill ties where the wire
  binds; setup, the ask during a fill and CPU part the arms; the protocol is TRANSPORT-PROTOCOL's).
  *Measured 2026-12-22* (1 and 3 % loss, random and in bursts, at 40 and 150 ms, every arm on BBRv1 in two
  implementations, runners and the relay's model only): undecided on every form; WT and H3 fill fastest (HTTP/2
  ×1.01–1.23), every HTTP `fetch` arm jumps in ×0.30–0.55 of WT's time, clean included; at 150 ms the QUIC arms have
  about half their packets dropped at the relay's queue and the TCP arms about 3 %, so a TCP arm's difference there may
  be the senders', not the transport's (next item): [`evidence/exact-frames-under-loss.md`](evidence/exact-frames-under-loss.md) §11.
  The jump's gap is mostly the fill frames in flight; the client's stop of them closes 0.7–0.9 s of it on clean links:
  [`evidence/a-jump-during-a-fill.md`](evidence/a-jump-during-a-fill.md).
* **quinn's `bbr` sends about twice what a 150 ms path holds: keep it, `bbr-delivered` or `bbr-bound`.** The excess is
  our sender's (Decided, 2026-12-22): sent-bytes ratio 2.1 through the relay and 2.05 through a kernel qdisc, the kernel's
  `bbr` 1.07; its cause, a bandwidth estimate from pairs of acknowledgements kept at its maximum (theory, from the source).
  *Options:* keep `bbr` (twice the bytes and about 2 × `bbr-delivered`'s server CPU at 150 ms, 3.5–4 × `bbr-bound`'s;
  at 40 ms and on a 400 ms queue 3–12 of 20 visits send up to 2.6 × what crosses); `bbr-delivered`, its window held to 2 × the BDP a round delivered (ratio 1.23–1.25
  at 150 ms, 1.04 where 2 × BDP fits the path, no overflowing visit at 40 ms or on the deep queue, CPU 0.48; F `tie` on
  five forms, nothing `worse`; five cells `not conclusive` under the rule); `bbr-bound` (ratio 1.11–1.16; the fill on a
  jump 2–5 % slower on two forms). *Proposed:* `bbr-delivered` as the default, to the owner, not made. *Decides:* the
  owner; then the same on a phone. *Evidence:* [`evidence/the-window-from-the-delivered-rate.md`](evidence/the-window-from-the-delivered-rate.md)
  §9 (measured, runners, 20 Mbit/s, 40 and 150 ms, tail drop 100/400 ms and a kernel qdisc, 1 % random loss on one
  form), [`evidence/sent-bytes.md`](evidence/sent-bytes.md) §9; on a kernel netem + tbf shaper at 300 Mbit/s and 40 ms
  the QUIC arms still drop at the 100 ms queue, no TCP visit does ([`evidence/fast-link.md`](evidence/fast-link.md) §7, measured, runners).
* **The loss mix, and whether `bbr` is withdrawn.** BBR fills in 0.11–0.12 of Cubic's time under 1 % random loss on
  the lab's links; on the phone's Wi-Fi the loss was congestive and `cubic-restart` faster in 9 of 10 pairs, both
  failures under `bbr`. *Decides:* the server's round-trip samples before each loss on real links; the owner, on the
  phone round's rule. *Evidence:* [`../client/evidence/congestion-controller.md`](../client/evidence/congestion-controller.md),
  [`transport-conclusions.md`](transport-conclusions.md) §1, §9 item 2; a real-link protocol on
  `claude/design-congestion-controller:docs/transport/transport-conclusions.md` §Proposed: the congestion controller, on real links.
* **Host networking for the servers.** `deploy/compose.yml` publishes ports; the phone run used `--network host`.
  *Theory, not measured in a forwarded mode:* rootless publish walks the host stack once a datagram (~16 600 a fill
  against 750–1 200 sendmsg calls) through a 726 kB tap ring whose drops read as congestion; the proposal is an
  override with `network_mode: host`, the default unchanged until a check from a client off the host, arms
  interleaved, tap drops counted. *Measured 2026-12-08, from off the host:* rootful publish ties host networking at one
  region and 114 ms on a small series; rootless publish unmeasured (the lab host runs rootful only). *Evidence:*
  [`network-mode.md`](network-mode.md) §1, §2, §5, §6, §7.
* **The first ask's window and `--initial-rtt-ms`** at the target's real round trip: 32 packets is −28 to −33 % on a
  fresh session's first ask and does not stack with the opening ask; under BBR on the exact server it read slower,
  unexplained. *Decides:* the owner; a run at the real RTT. [`transport-conclusions.md`](transport-conclusions.md) §3
  *A 32-packet initial window*, *A 100 ms initial RTT*.
* **The ask during a fill as the product:** one server queue with a send window that follows cwnd moved the ask to
  ×0.32–0.90, at a fill cost up to +45 ms in one cell. *Decides:* the owner.
  [`../client/evidence/ask-during-a-fill.md`](../client/evidence/ask-during-a-fill.md).
* **The idle radio and keep-alive:** by report a radio idles after 5–10.5 s and wakes in 0.19–1.9 s; neither the
  browser's ping nor the 20 s keep-alive prevents it. *Decides:* a device trace.
  [`transport-conclusions.md`](transport-conclusions.md) §3 *The idle radio*; [`../adr/transport-idle-sessions.md`](../adr/transport-idle-sessions.md).
* **Browsers beyond Chromium:** draft-02 and draft-07 negotiate in Chrome and Firefox; Safari unmeasured, and by
  report iOS stalls a WebTransport session after 16 MB (recycling measured in the lab only). *Decides:* one Safari
  session and one frame, and a device check of the stall. [`transport-conclusions.md`](transport-conclusions.md) §9
  items 1, 12; [`../ARCHITECTURE.md`](../ARCHITECTURE.md) §The TCP fallback.
* **Reachability and the fallback:** by report 3–5 % of networks impair UDP, and a swallowed dial costs 4 s; whether
  the WebSocket or the race is enabled waits on a field failure rate. [`transport-conclusions.md`](transport-conclusions.md) §9 item 10.
* **A handover:** no browser's WebTransport migrates (Chromium 159–160, Firefox 162, WebKit *derived*, read 2026-12-20; HTTP/3 `fetch`
  only in Chromium on Android with a request open; Apple's and Android's native stacks only when an app opts in, with no
  WebTransport: [`evidence/connection-migration.md`](evidence/connection-migration.md) §6), so every handover
  is a cold re-dial: on one phone every switch did, the reader waiting 1.6–2.7 s off Wi-Fi and 0.25–0.65 s back
  (measured 2026-12-10). By theory nothing needs the connection to survive, and the re-dial's own round trips are
  0.1–0.3 s of that wait; the rest is the phone's switch and the browser's noticing, not yet split. A move waits for
  the phone's switch; whether it also waits for the noticing is open: Chromium's WebTransport notices by a failed
  write, its HTTP/3 pool and a native app are told by the OS (source). *Decides:* a device reading, the phone cell
  written and dry-run ([`evidence/connection-migration.md`](evidence/connection-migration.md) §5), not run; and that split
  ([`evidence/network-change.md`](evidence/network-change.md) §4, §6 item 1).
  [`../ARCHITECTURE.md`](../ARCHITECTURE.md) §Session survival.
  What a move would keep, by mechanism and stack, and that this server's dual-stack quinn keeps no window on a port-only
  change (*derived*): [`evidence/migration-mechanics.md`](evidence/migration-mechanics.md).
* **The admission bound's numbers:** 256 in all and 16 an address (since 2026-12-16; 1024 and 64 before) are guesses; the bound costs an admitted session
  nothing measurable on loopback, and a crowded server's retry 0.2 ms there (one round trip more on a real link, *theory*). *Decides:* the thousand-stalled-sessions run. [`evidence/admission.md`](evidence/admission.md).
* **A link above 100 Mbit/s:** up to 300 Mbit/s the link holds every arm (*theory*). On a CI runner (*measured*, one run,
  counted by its review's ruling, which the owner may overrule) Chrome 158 read QUIC at 1.5–2.4 Gbit/s (*derived*), so at
  1 Gbit/s the link held every arm: WT tied the WebSocket at 5 ms and, by `aa_rule.py`, led it by 2.6 % at 150 ms. At
  40 ms the QUIC arms start in one of two ways: fast, WT fills in ×0.55 (1 Gbit/s) and ×0.82 (300 Mbit/s, one visit) of
  the WebSocket's time; ~0.3 s later, in ×1.01 and ×1.14. *Decides:* what makes the slow start, then a real path only
  for what moved.
  [`evidence/fast-link.md`](evidence/fast-link.md) §7.
* **Named only:** the stream shape under BBR; a thousand stalled sessions; a PING after a
  frame's tail; multipath and the native stack ([`transport-conclusions.md`](transport-conclusions.md) §9 items 7, 9,
  11; [`../native/quic.md`](../native/quic.md) §5).

## The questions by number

Moved here verbatim from `docs/lines/transport.md` §Open on 2026-12-16 (LINE-DOCS-RELEASE); the line doc keeps one line
a question. As of 2026-12-09; T5 and T10 have moved since: see the line doc.

Each question with its evidence so far, labelled, and what decides it. The rows that own each are listed in
`claude/work-ledger:docs/queue/V0-INVENTORY.md` §1. Fixtures behind every *measured* below unless it says otherwise:
4-core cloud containers, headless Chromium, software decode, a userspace relay (100 Mbit/s ceiling through its TUN
plane, [`../rig-limits.md`](../rig-limits.md) §3), one DBT volume `dbts_b1` and its view; one phone on one home Wi-Fi.

| # | question | evidence so far | decides it | needs |
| --- | --- | --- | --- | --- |
| T1 | withdraw `bbr`, retire `bbr-bound`? | relay, 1 % random loss: BBR fills in 0.11–0.12 of Cubic's time (**measured**); the phone's Wi-Fi: loss congestive, `cubic-restart` faster in 9 of 10 pairs (**measured**) ([`../client/evidence/congestion-controller.md`](../client/evidence/congestion-controller.md)) | the loss mix on real links, read from the server's round-trip samples; protocol `claude/design-congestion-controller:docs/transport/transport-conclusions.md` §Proposed | a host, a phone, a real link |
| T2 | initial window 12 000 or 38 400 B; `--initial-rtt-ms` | 38 400 B: −28 to −33 % on a fresh session's first ask on the unshaped link, but +12 to +25 % on a 250 KB ask behind a 10-packet queue (**measured**, relay, [`../transport/transport-conclusions.md`](transport-conclusions.md) §3 *A 32-packet initial window* and its summary table); on the exact server no setting shown free: −708 ms a press at 18 Mbit/s behind a short queue with a view cost not excluded, −165 ms behind an 800 ms queue for +202 ms on the view (**measured**, `claude/exact-levers:lab/exact-levers/README.md`) | the same cells at loaded RTTs from published cellular and Wi-Fi measurements, then a real link | relay forms, then a real link |
| T3 | how an ask waits behind a fill | behind up to Chromium's 6 MiB stream credit: 2.8 s at 18 Mbit/s, 0.08 s at 600 (**derived**, [`../design/wire.md`](../design/wire.md) §2); a send window that follows cwnd: the ask ×0.32–0.90, the fill up to +45 ms in one cell (**measured**, [`../client/evidence/ask-during-a-fill.md`](../client/evidence/ask-during-a-fill.md)); a stream a frame with asks ranked first (PR 473): jumps ×0.15–0.58 on the lossy and LTE forms, but after a jump on deep queues the fill ×1.06–1.07, and seven cells ×1.06–1.12 with a 6 MiB send window; ~7.8 % more packets after a jump, unexplained (**measured**, PR 473 §Fix); a jump that moves the want, with the client stopping the fill frames in flight it dropped: 0.70–0.92 s sooner (×0.60–0.79) at 40 and 150 ms on clean links, the fill and a scroll a tie (the scroll by a second run: ×0.97–1.02); stopping late arrivals too, ×0.46–0.49 at 150 ms (**measured**, runners, [`evidence/a-jump-during-a-fill.md`](evidence/a-jump-during-a-fill.md)) | why PR 473 ran slower, against its floor; then the send cap against ranked streams, interleaved; a wire change is the owner's | the relay |
| T4 | the window's kept part on by default | a far jump during the download waited ×3.51 on emulated LTE, ×4.59 on the lossy form (**measured**, [`../design/client.md`](../design/client.md) §3) | after T3; whether one mode (the window) replaces the fill and on-demand modes | the relay, then a phone |
| T5 | the exact frame on its own session (A) or first in the view's (C) | C's floor ×0.15–0.49 of A's during a download (**derived**, `dbts_b1`; `claude/work-ledger:docs/queue/EXACT-PATH-OPTIONS/page.md` §1); C needs the series named on the wire and a server session over several stores | a race of A against C built and timed (in flight) | the relay |
| T6 | the WebSocket as default, fallback or race | 90 Mbit/s, 2 ms: fill and scroll tie, first picture not conclusive; 20 Mbit/s, 40 ms, 1 % loss: first picture ties, fill not conclusive (**measured**, 11 rounds a profile, [`../design/wire.md`](../design/wire.md) §1 *Timed since*); a swallowed UDP dial costs 4 s (**measured**); 3–5 % of networks impair UDP (**source**, 2016); off the host, 2026-12-08: the WebSocket and both WebTransport clients reach the lab host and deliver `usb_cine` whole and exact from GitHub-hosted runners at 114–197 ms, the WebSocket's fill no slower there (**measured**, a reading, not a comparison: §In flight *The lab host's first results*); 20 and 50 Mbit/s, 40–60 ms, clean, 1 % random or bursty loss, a deep queue, a policer, each transport under the kernel's or quinn's CUBIC and BBR: the WebSocket fills ×1.01–1.07 of WT under BBR and ×0.81–1.06 under CUBIC (`better` ×0.93 on a policer, a tie ×0.81–0.84 on bursty loss), the controller ×2.6–21 on loss; no head-of-line wait shown on 2 MB frames; the deploy sets no TCP controller, so the fallback runs on the host's default (**measured**, runners, [`evidence/tcp-controllers.md`](evidence/tcp-controllers.md) §10) | a field rate of UDP failures; the WebSocket on a phone's real link | a phone on the lab host (the cellular sitting's cell T) |
| T7 | host networking in the deploy | rootless publish drops at the tap, read as congestion (**theory**, [`../transport/network-mode.md`](network-mode.md) §1, §2); rootful publish against host networking from off the host: 54 of 54 checks exact, the one matched pair a tie, fill 2 768 against 2 770 ms (**measured**, 2026-12-08, one small series, the same §7) | its §6 check with rootless publish, tap drops counted | a host running rootless podman (the lab host runs rootful Docker only) |
| T8 | survival on a device: handover, screen lock, the idle radio, 3 s and 5 s on a phone, a long outage | relay cells (**measured**, [`../ARCHITECTURE.md`](../ARCHITECTURE.md) §Session survival); Chromium keeps a failed dial pending for 5 minutes, so a server back after a short outage is not reached until then (**source**, Chromium's throttle read; without the fix, back 7 s after a 300 s outage and not within 200 s after a 60 s one, **measured**, headless Chromium 141, loopback; `claude/release-2026-12-07:docs/ARCHITECTURE.md` §Re-dial and re-issue). The fix, a dial deadline that doubles up to 120 s, is gathered in PR 494, not on `main` | a device trace, by a pre-registered protocol | a phone, a real link |
| T9 | WebKit: does Safari negotiate; the iOS stall after 16 MB; `recycleAtBytes` | none on a device; the stall read from WebKit bug 319818, recycling measured in the lab only ([`../ARCHITECTURE.md`](../ARCHITECTURE.md) §The TCP fallback) | one Safari session and one frame; the stall on an iPhone | an iPhone or a Mac |
| T10 | the open path: a dial before the metadata (PR 491), the viewer's code fetched from the list (PR 492), both gathered in PR 494 | PR 491: 0.97 round trips fewer to frame 0's last byte, 0.90 to its paint; PR 492: a first visit 2.8 round trips sooner, a second a tie, 434 KB on a list visit with an empty cache (**measured**, synthetic study, no loss, 100 and 4 Mbit/s) | the owner: the data cost on a metered link | — |
| T11 | which delivery on which link | crossovers at 77, 97 and 357 Mbit/s on the round's phone (**derived**, [`../design/delivery.md`](../design/delivery.md) §1 *Open*, eight predictions P1–P8) | real links | a phone |

**Gaps, owned by no question above**: a host since 2026-12-08 (the lab host, about 50 Mbit/s up, rootful Docker), reached so
far only from GitHub's datacenters; no phone on a real link against it yet (blocks T1, T2's confirmation, T6, T8, T11); no telemetry to judge a
real link (Chromium has no WebTransport `getStats`, and the visit report carries no RTT or loss:
[`../adr/telemetry-in-production.md`](../adr/telemetry-in-production.md)); goodput at run time to size the window; ports
4433/4434 against UDP 443 on restrictive networks (in no document); cellular forms for the relay (loaded RTT, jitter,
uplink, trace replay; [`../transport/transport-conclusions.md`](transport-conclusions.md) §9 item 4); whether a
mobile NAT keeps the address (§9 item 3); recovery under reordering, a qlog cell (§9 item 4); admission and overload at
accept (§9 item 9); several series sharing one link; ECN; a data-use policy on metered links
([`../adr/asking-policy.md`](../adr/asking-policy.md)).
