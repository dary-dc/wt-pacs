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
                     WebSocket     (ts/ws-session.ts) ═ TCP + TLS ════════╗  ║   one quinn endpoint
                     after a failed dial or a silent session              ║  ╠═► routes by ALPN (transport/server.rs)
    control bidi ── FoD asks: request_frame · stream_frames · end_stream ─╫──╫─►  planner   what to send next
    media uni   ◄── one envelope per frame [len BE][index BE][coded frame]╫──╫──  link      the send path, frame pool
native client (client/native)  ═ raw QUIC, ALPN wt-pacs/1 ═══════════════╫══╝   frame store, read path (media/)
                                                                         ╚══►  websocket.rs (--websocket)
```

| part | owns | where |
| --- | --- | --- |
| downloader | the session, a record per owed frame, the want sent as asks or a fill, re-dial on a dead session or at a change to a new network type (the session may be kept dead, [`evidence/redial-after-a-drop.md`](evidence/redial-after-a-drop.md) §6), the carrier (WebTransport, else the WebSocket) | `client/transport/downloader.js`, [`../ARCHITECTURE.md`](../ARCHITECTURE.md) §The downloader, §Session survival |
| carriers | one session's bytes over WebTransport or the WebSocket; the same frame session above each | `client/transport/ts/`, `client/transport/wasm/` |
| endpoint | QUIC and TLS, the ALPN routing, the controller, the windows, the opening ask | `server/src/transport/server.rs`, `tuning.rs` |
| planner | asks in hand, a fill recited between them, the read-ahead | `server/src/transport/planner.rs` (at `2b7c5af0da`) |
| link | the envelope head then the frame as `Bytes` from the pool; one uni stream a frame, every ask ranked above the fill | `server/src/transport/link.rs`, `server/src/media/frame_pool.rs` |
| native mapping | the same FoD and envelopes on a raw QUIC connection, no HTTP/3 | [`../WIRE.md`](../WIRE.md) §The raw QUIC mapping, [`../native/README.md`](../native/README.md) §8 |

## Rules

* The wire carries the stored coded frame unchanged; a frame is named by its index, never by its stream.
* A frame is complete at its envelope's last byte; there is no acknowledgement message.
* The want's order is the client's; the server serves asks in order and never reorders by a rule of its own.
* An ask ends a running fill; the asked frame is served next and the client asks again for the rest.
* The server bounds every message before allocating it: FoD ≤ 64 KiB, an envelope ≤ 64 MiB.
* A dial past the admission bound (sessions in all; per client address once half of those are established) is refused before its handshake.
* Past half of either bound, a dial whose address is not proved is asked to retry before it takes a place.
* A client's goodbye (close, a stop or FIN on the control stream, WebSocket Close) is a normal end, never a WARN.
* A server restarted on the same key file resets its predecessor's sessions: its connection-ID and stateless-reset keys come from the TLS key ([`evidence/server-restart.md`](evidence/server-restart.md)).
* A stop on a media stream ends that stream only: the server drops the rest of that frame and the session serves on.
* Beside an exact file an ask's write runs off the session's loop, exact asks' writes at most `ASKS_AHEAD` unacknowledged, counted apart from fills'; past that the planner holds exact asks (in the exact file's range; one out of range counts toward `ASKS_AHEAD` and is refused at its turn), once per frame and in order, and serves view asks and fills past them (`server.rs` `exact_frames_read_and_unsent_are_bounded`, `an_exact_ask_is_not_held_behind_fills_unacknowledged`, `a_view_ask_is_not_held_behind_exact_asks_unacknowledged`; `planner.rs` `without_exact_room_view_asks_pass_exact_asks_held_in_order`, `without_exact_room_out_of_range_asks_are_not_held_without_bound`, `without_exact_room_an_out_of_range_ask_is_refused_past_held_exact_asks`); its write error is dropped there: a lost session is ended by the read side instead (read, not tested alone; the paired page check's reconnects pass; `link.rs` `send`; [`../WIRE.md`](../WIRE.md) `?exact=`).
* A WebSocket peer silent 30 s, written to or probed, ends its session, as QUIC's idle timeout does ([`../WIRE.md`](../WIRE.md) §The WebSocket mapping).
* The WebSocket's writer yields once a frame, so a Close mid-fill is read before the next frame ([`evidence/websocket-close-mid-fill.md`](evidence/websocket-close-mid-fill.md)).
* One endpoint serves WebTransport and raw QUIC from the same code below the first FoD message.
* Every option still under investigation is a flag whose default is the tip's behaviour, until its rule decides it.
* Behind nginx, keep-alive on its 443 listener ends a WebSocket tunnel whose reader vanished while idle ([`../../deploy/README.md`](../../deploy/README.md) §The WebSocket on 443).

## Decided

| choice | date | whose | evidence |
| --- | --- | --- | --- |
| `bbr` the default controller, with ranked streams; `cubic-restart` (Cubic, slow start restarted after a silence; the default 2026-10-02 to 2026-12-11), `cubic`, `bbr-bound` options; real-world runs decide | 2026-12-11 | measured rule; adopted for the release | [`../adr/stream-shape.md`](../adr/stream-shape.md) §Adopted; [`transport-conclusions.md`](transport-conclusions.md) §The answer, §1, §3 *After a blink*; [`../client/evidence/congestion-controller.md`](../client/evidence/congestion-controller.md) |
| Initial window: the controller's own, 240 000 B under `bbr` (12 000 B under Cubic); 32 packets stays an opt-in proposal, measured and scoped to Cubic (*corrected 2026-12-25*: it said quinn's 12 000 B) | 2026-09-19; 2026-10-13 | measured; the owner | [`transport-conclusions.md`](transport-conclusions.md) §3 *The first ask on an idle session*; [`link-conditions.md`](link-conditions.md) §Re-measured, proposed |
| The opening ask in the session URL (`?ask=`), on by default | 2026-10-02 | measured | [`../ARCHITECTURE.md`](../ARCHITECTURE.md) §The opening ask; [`../WIRE.md`](../WIRE.md) §The opening ask |
| One uni stream a frame, every ask ranked above the fill, no other shape and no setting (the shared stream, the default from 2026-09-26, and `--stream-mode` removed); a rank set after the stream's header is queued moves it (a quinn-proto patch, 2026-12-25) | 2026-12-02; adopted 2026-12-11 | measured; the owner | [`../adr/stream-shape.md`](../adr/stream-shape.md) §Asks first, §Adopted; [`transport-conclusions.md`](transport-conclusions.md) §2; [`evidence/ask-behind-fill-headers.md`](evidence/ask-behind-fill-headers.md) |
| The fill and the ask: `stream_frames` for a fill, `request_frame` per ask, an ask ends the fill; one queue with a send window that follows cwnd measured a trade-off, flags off | 2026-10-03; 2026-10-22 | measured; the owner's call open | [`../WIRE.md`](../WIRE.md) §An ask during a fill; [`../client/evidence/ask-during-a-fill.md`](../client/evidence/ask-during-a-fill.md) |
| Flow-control windows: quinn's defaults (a stalled client costs 180 kB) | 2026-09-04 | measured | [`../adr/transport-quic-stream-receive-window-defaults.md`](../adr/transport-quic-stream-receive-window-defaults.md); [`transport-conclusions.md`](transport-conclusions.md) §3 |
| Early SETTINGS and a probe in every handshake space, build-time crate patches, on | by 2026-10-02 | measured | [`../ARCHITECTURE.md`](../ARCHITECTURE.md) §Early SETTINGS; [`upstream-wtransport-settings.md`](upstream-wtransport-settings.md) |
| GSO cap 24 segments a `sendmsg` in the default build | 2026-10-14 | the owner | [`transport-conclusions.md`](transport-conclusions.md) §4, §9 item 6 |
| What the transport spends above its floor is needed: datagrams at the floor (701 a MB); a WebTransport MB 4.1–5.3× the same server's WebSocket MB of CPU, QUIC's per-packet work in user space and through UDP; `sendmsg` at twice its floor, clocked by the browser's ACKs, 2–3 % of the CPU. No fix row; the memory is *Open* | 2026-12-22 | measured, on loopback, synthetic series, the product's downloader not its viewer | [`evidence/transport-waste.md`](evidence/transport-waste.md) §6 |
| One endpoint on the multi-thread runtime; per-core endpoints parked (they drop rebinds) | 2026-09 | measured | [`transport-conclusions.md`](transport-conclusions.md) §6 |
| An IPv4 client whose port alone changes keeps its congestion window and RTT on the dual-stack socket too (a build-time quinn-proto patch); a new address resets them; an IPv6 client's port-only change resets them, as quinn has it | 2026-12-21 | measured, loopback, dual-stack emulated; reviewed blind 2026-12-21, no blocker; on a real `[::]` socket with IPv4 and IPv6 clients 2026-12-22 | [`evidence/port-only-change.md`](evidence/port-only-change.md) |
| An ACK the client held past a PTO (one sent across an outage) gives no RTT sample, a build-time quinn-proto patch: after an outage on a kept path the server no longer crawls (`both`: the move −0.43 s, now within 0.1 s of the reconnect) | 2026-12-26 | measured, the emulator's one NAT, 6 rounds a kind; a blind review owed | [`evidence/held-ack-rtt.md`](evidence/held-ack-rtt.md) §4 |
| quinn's `bbr` takes the draft's per-packet delivery-rate sample, over the longer of the ack and send intervals (a build-time quinn-proto patch): published it read R ÷ k with k packets a frame and its window in ProbeBw grew to tens of MB; per frame it read 18.6 × R when frames come in bunches; now within 30 % of R under every receiver of the model | 2026-12-31 | model and test, the model's receivers; a blind review owed | [`evidence/bbr-bandwidth-sample.md`](evidence/bbr-bandwidth-sample.md) §5 |
| Raw QUIC (`wt-pacs/1`) for the native client, beside WebTransport on the same endpoint | 2026-10-26 | the owner | [`../native/quic.md`](../native/quic.md) §5; [`../client/evidence/native-client-wire-parity.md`](../client/evidence/native-client-wire-parity.md) (a tie) |
| The WebSocket after a WebTransport dial that never reached the server, remembered for the host a day (the page's first dial only) unless a WebTransport probe beside it reaches the server, and after a session proved silent with no network switch (a new connection type, `offline`, `online`, the page back from away: 2026-12-25, [`evidence/websocket-fallback.md`](evidence/websocket-fallback.md) §Where the browser names no network) since the session before it was dropped, its dial included, for the rest of the page (the switch's exception 2026-12-23, [`../client/evidence/release-on-an-android-emulator.md`](../client/evidence/release-on-an-android-emulator.md) §Rerun); a refusal or both carriers down moves nothing; the race removed. Before: built, off by default (2026-10-02; 2026-11-11) | 2026-12-22 | the owner | [`evidence/websocket-fallback.md`](evidence/websocket-fallback.md) §Built; [`../ARCHITECTURE.md`](../ARCHITECTURE.md) §The TCP fallback |
| The default origin rule kept; DNS rebinding under a hash-pinned certificate documented, not fixed: it needs a private-network server and the visitor's yes to Chromium's prompts, and a study's access control would close it | 2026-12-08 | proposed for V0, the owner informed | [`evidence/origin-rebinding.md`](evidence/origin-rebinding.md) (theory) |
| The per-address bound keyed on the socket's address; a forward that rewrites it (rootless podman, UDP) documented with its two ways out, nothing built | 2026-12-08 | proposed for V0, the owner informed | [`evidence/admission.md`](evidence/admission.md) §2026-12-08 (sources, not run) |
| The per-address bound applies only once half of the bound in all is established (2026-12-26: dials that never answer no longer count there; the Retry and the bound in all still count them), and is kept: an uncrowded server admits any number of pages from one address | 2026-12-25 | built, in review | [`../WIRE.md`](../WIRE.md) §How many sessions a server admits (*derived*; server tests, not measured) |
| Behind nginx's tunnel a WebSocket counted by the reader's address nginx sends (`X-Real-IP`, `--websocket-behind-proxy`), not nginx's | 2026-12-24 | built, in review; merge at the owner's word | [`evidence/admission.md`](evidence/admission.md) §2026-12-24 (the gate's deploy job, before and after) |
| Host networking for the servers (`deploy/compose.host.yml`), rootless: rootless publish through pasta dropped datagrams at its tap, read as loss, in 14 of 36 loads at 0.8–2.9 Gbit/s; none at 218 Mbit/s and 10 ms, where the fills tie | 2026-12-01; measured 2026-12-22 | the owner; measured | [`evidence/rootless-publish.md`](evidence/rootless-publish.md); [`network-mode.md`](network-mode.md) §1, §2, §7 |
| The sent-bytes ratio is the transport's efficiency metric (bytes on the wire ÷ frame bytes the reader needed, floor ≈ 1.04); at 150 ms the QUIC overflow is our sender's (quinn's `bbr`), not the relay's | 2026-12-22 | measured | [`evidence/sent-bytes.md`](evidence/sent-bytes.md) §2, §9 |
| The viewer's page names the transport's origin, port included, in a `dns-prefetch` that nginx's entrypoint renders from `WT_URL`; the transport stays on 4433 | 2026-12-23 | measured: the dial −0.98 round trips, level with UDP 443, 7/7 at 40/80/160 ms (headless Chromium, TUN relay, stand-in resolver) | `claude/first-visit-port-hint` `docs/transport/evidence/first-visit-round-trips.md` §The port's lookup (PR 733); [`../../deploy/README.md`](../../deploy/README.md) §Container settings |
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
  [`link-conditions.md`](link-conditions.md). The phone's HTJ2K decode a frame: pre-registered, not run
  ([`../client/evidence/exact-decode-and-frame-memory-on-a-phone.md`](../client/evidence/exact-decode-and-frame-memory-on-a-phone.md) §1 Q1).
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
* **quinn's `bbr` sends about twice what a 150 ms path holds: keep it, or `bbr-bound`.** The excess is our sender's
  (Decided, 2026-12-22): sent-bytes ratio 2.1 through the relay and 2.05 through a kernel qdisc, the kernel's `bbr`
  1.07. *Options:* keep `bbr` (twice the bytes and 2.4–3.4 × the server's CPU at 150 ms; at 40 ms 4–6 of 20 QUIC visits
  an arm send up to 2.1 × what crosses, none of the TCP arms', [`evidence/exact-frames-under-loss.md`](evidence/exact-frames-under-loss.md)
  §11's clean `c40` rows); `bbr-bound`
  (ratio 1.13, F, G, J better through the relay; through the kernel link F +1.5–1.8 %, G and J better); a fix of quinn's
  bandwidth sampler or recovery window (theory, not built). *Decides:* the owner, on the rule's miss of F on one link;
  then the same on a phone. *Evidence:* [`evidence/sent-bytes.md`](evidence/sent-bytes.md) §9 (measured, runners,
  20 Mbit/s, 150 ms, tail drop, no random loss). To Chrome 158 on a runner's loopback `bbr` sends 1.95× (every extra packet the reader's 2 MiB socket dropped), `bbr-bound` 1.04× at 0.999 of its fill time, `cubic` 1.00× at 0.93 ([`evidence/sends-to-a-receiver-behind.md`](evidence/sends-to-a-receiver-behind.md) §4, measured, one runner, 7 rounds). On a kernel netem + tbf shaper at 300 Mbit/s and 40 ms, the QUIC arms still drop at the 100 ms queue (WT a median 364 send batches a fill, each up to 40 datagrams, H3 69) and no TCP visit does ([`evidence/fast-link.md`](evidence/fast-link.md) §7, measured, runners).
* **The loss mix, and whether `bbr` is withdrawn.** BBR fills in 0.11–0.12 of Cubic's time under 1 % random loss on
  the lab's links; on the phone's Wi-Fi the loss was congestive and `cubic-restart` faster in 9 of 10 pairs, both
  failures under `bbr`; on the viewer through the relay with no random loss (20 Mbit/s, a 100 ms queue), 56 of 80 `bbr`
  sessions overflowed the queue from their first second and a far jump in them waited ×2, `cubic-restart` none and no
  cell later (**measured**, 2026-12-22, [`../client/evidence/far-jump-two-modes.md`](../client/evidence/far-jump-two-modes.md)).
  *Theory from the specifications (2026-12-25):* on a phone's links the queue and a fall of the rate part the
  controllers more than random loss, which the radio's own retransmission keeps rare ([`controllers.md`](controllers.md)). One shaped-lab run by a user of quinn's PR 2481 (100 Mbit/s, 50 ms, 1 % iid): the old BBR 98.9 Mbit/s with 25.5 % of its packets lost in the network (≈24.5 % at the queue), the PR's BBRv3 19.0, Cubic 2.9; behind a policer 50.6 · 17.0 · 0.23 % lost (**measured**, not ours, [`controllers.md`](controllers.md) §Measured beside the specifications).
  *Theory, the links against the needs (2026-12-26, corrected the same day):* a policer is the case the loss mix leaves out,
  and the radio's sleep after a quiet read is a wake's to take off, not a controller's, unless the server sends first; no controller of six has the five properties the needs ask for ([`links-and-needs.md`](links-and-needs.md)).
  *Theory, the deep queue under `cubic-restart` (2026-12-26, corrected 2026-12-27):* one candidate, its window capped at twice the delivery
  rate times the least round trip, a drain round every 2 s telling whose queue it is and letting go when the round trip does not fall: a jump
  914 → 215 ms at the cellular median over a whole fill (derived, a fluid model), the fill within 0.4 % (model); not built ([`cubic-on-a-deep-queue.md`](cubic-on-a-deep-queue.md)).
  From source, quinn 0.11.19's `bbr` keeps the largest inter-ACK sample of the connection's life, never applies its
  pacing rate and moves nothing on a loss (**source**, 2026-12-25, [`controllers-in-code.md`](controllers-in-code.md) §1, §6).
  The candidate after the release, `cubic-classify-bound` (`lab-levers` only): ×2.0 `cubic-restart`'s rate at 0.1 % random
  loss, ×1.14 at 1 % (its 2 % bound a round trips on one loss under 50 packets in flight), Cubic at 3 % (**measured**,
  2026-12-26, relay, 20 Mbit/s, 50 ms, tail drop, [`evidence/candidate-on-a-relay.md`](evidence/candidate-on-a-relay.md)).
  *Decides:* the server's round-trip samples before each loss on real links; the owner, on the
  phone round's rule. *Evidence:* [`../client/evidence/congestion-controller.md`](../client/evidence/congestion-controller.md),
  [`transport-conclusions.md`](transport-conclusions.md) §1, §9 item 2; a real-link protocol on
  `claude/design-congestion-controller:docs/transport/transport-conclusions.md` §Proposed: the congestion controller, on real links.
* **Short transfers against a stock HTTP/3 server.** On a namespace rig (relay, 120 ms, 50 Mbit/s, no loss) a cold
  nginx (the series the first request of a fresh connection) finished the 467 kB AV1 series 5.4 % sooner than
  `cubic-restart`, and quinn's pacer is all of it: unpaced, W tied it (−0.5 %); both start at 12 000 B. The 17.9 % first
  measured was nginx's connection warmed by its page (*corrected 2026-12-22*: first read as a 16 kB start of nginx's).
  A 19 200 B start unpaced beat both, and `bbr`'s 240 kB start beat the warm nginx by 39 % (**measured**, 2026-12-22).
  W's frame 0 waits behind every frame's first packet there (511 against 245 ms; the cause *theory*). *Decides:* the
  owner, with T2 and pacing; the real path not rerun. [`evidence/short-transfers-against-http3.md`](evidence/short-transfers-against-http3.md).
* **The first ask's window and `--initial-rtt-ms`** at the target's real round trip: 32 packets is −28 to −33 % on a
  fresh session's first ask and does not stack with the opening ask; under BBR on the exact server it read slower,
  unexplained. *Decides:* the owner; a run at the real RTT. [`transport-conclusions.md`](transport-conclusions.md) §3
  *A 32-packet initial window*, *A 100 ms initial RTT*.
* **The ask during a fill as the product:** one server queue with a send window that follows cwnd moved the ask to
  ×0.32–0.90, at a fill cost up to +45 ms in one cell. *Decides:* the owner.
  [`../client/evidence/ask-during-a-fill.md`](../client/evidence/ask-during-a-fill.md).
* **The memory a session holds:** a fresh server's session holds 9–17 MB (8.8–16.3 MiB; *corrected 2026-12-22*: was 9–16 MB, MiB taken as MB) above its start, up to quinn's 10 MB send window
  and more, on loopback and through the relay alike, against a floor of about one frame (**measured**, one session at a
  time, synthetic `dbts_b1`-sized series, the product's downloader; [`evidence/transport-waste.md`](evidence/transport-waste.md)
  §6 *Memory held*). The send window that follows cwnd cut it to 3.9 MB from 11.8 (view series) and 12.5 from 16.9
  (exact; *corrected 2026-12-22*: was 3.7, 11.3, 12.0, 16.1, in MiB), the fill no slower, through the relay only (20 Mbit/s, 40 ms, 46–77 % of datagrams lost, MTU 1 200); on a
  fast link unmeasured. *Decides:* a run of it as the default on a fast and a slow link, interleaved; then the owner, with
  the ask above.
* **The idle radio and keep-alive:** by report a radio idles after 5–10.5 s and wakes in 0.19–1.9 s; neither the
  browser's ping nor the 20 s keep-alive prevents it. *Decides:* a device trace. The server's keep-alive sends
  nothing to Chromium, which pings every 15 s (source; measured on desktop at 30 s), so it stays unset; whether the native
  client keeps its own session alive, a phone cell pre-registered, its tools built and checked on an emulator, not run on a phone ([`evidence/keep-alive-on-a-phone.md`](evidence/keep-alive-on-a-phone.md)).
  [`transport-conclusions.md`](transport-conclusions.md) §3 *The idle radio*; [`../adr/transport-idle-sessions.md`](../adr/transport-idle-sessions.md).
* **The server's QUIC stack: stay on quinn, patch its pacer, move to the fork noq, or another stack.** The experimental
  label is on quinn's BBR: Cubic is its default; every 2026 advisory is fixed at our pin; its pacer follows the window,
  not a controller's rate, noq's does not; and released quinn never undoes a cut that reordering caused, Cubic included
  (its `main` and noq do; corrected 2026-12-26). *Recommended (theory):* stay; carry upstream's undo if readers' paths
  reorder. *Decides:* the controller decision (T1); a reordering cell with and without the undo. *Evidence:*
  [`server-quic-stack.md`](server-quic-stack.md).
* **Browsers beyond Chromium:** draft-02 and draft-07 negotiate in Chrome and Firefox; Safari 27.2 on macOS 15 and 26
  negotiates and delivers exact, but its session stalls, at about 7 MiB every time on macOS 15 and once in three at
  23 MiB on macOS 26 (**measured**, loopback, [`evidence/safari-session.md`](evidence/safari-session.md)); by report
  iOS stalls too (recycling measured in the lab only). *Decides:* a device check of the stall on an iPhone; the
  owner's choice of recycling for WebKit and its size. [`transport-conclusions.md`](transport-conclusions.md) §9
  items 1, 12; [`../ARCHITECTURE.md`](../ARCHITECTURE.md) §The TCP fallback.
* **Reachability and the fallback:** by report 3–5 % of networks impair UDP; the fallback is built (§Decided) and a
  swallowed dial costs 4 s once a day a host. A field rate of failed dials decides whether a head start pays; a rate of
  stall switches off macOS 15 whether the stall rule moves too many. [`evidence/websocket-fallback.md`](evidence/websocket-fallback.md) §What would change it.
  It moved Wi-Fi's loss on an Android emulator (a false error, a stall); since 2026-12-23 a switch the browser names (a new
  connection type, `offline`) keeps the page on WebTransport: 0 of 6 visits moved against the release's 1 of 6, every
  check passing (*measured*; the rule's own proof is the node tests; Safari's and Firefox's switches between live
  networks still move, *derived*), [`../client/evidence/release-on-an-android-emulator.md`](../client/evidence/release-on-an-android-emulator.md) §Rerun results.
* **A handover:** no browser's WebTransport migrates (Chromium 159–160, Firefox 162, WebKit *derived*, read 2026-12-20; HTTP/3 `fetch`
  only in Chromium on Android with a request open; Apple's and Android's native stacks only when an app opts in, with no
  WebTransport: [`evidence/connection-migration.md`](evidence/connection-migration.md) §6), so every handover
  is a cold re-dial: on one phone every switch did, the reader waiting 1.6–2.7 s off Wi-Fi and 0.25–0.65 s back
  (measured 2026-12-10). By theory nothing needs the connection to survive, and the re-dial's own round trips are
  0.1–0.3 s of that wait; the OS's default moves within about 0.2 s (measured 2026-12-22, 21 switches,
  [`evidence/network-change.md`](evidence/network-change.md) §8), so the rest is the browser's noticing (derived across
  two evenings, if mobile carries packets at the OS's move, which the rows do not show). At their best a reconnect and a
  move differ by −0.12 to +0.11 s on every switch with numbers, and the move's one gain, a half-received frame, an ask by
  offset also buys (*theory*): [`evidence/switch-designs.md`](evidence/switch-designs.md). A move waits for
  the phone's switch; whether it also waits for the noticing is open: Chromium's WebTransport notices by a failed
  write, its HTTP/3 pool and a native app are told by the OS (source). On the Android emulator (mobile data's always-on
  request off), `change` reached the page before the session's `closed` at every switch, 20 of 20 each way (behaviour
  only, measured 2026-12-22: [`evidence/switch-event-order.md`](evidence/switch-event-order.md)); there a page's HTTP/3 `fetch`
  with its body arriving moved and lived through 20 of 20 switches each way, against a quinn server with migration on,
  with and without a cellular network up at the drop (measured 2026-12-22: [`evidence/http3-switch.md`](evidence/http3-switch.md)). *Decides:* a device reading, the phone cell
  written and dry-run ([`evidence/connection-migration.md`](evidence/connection-migration.md) §5), not run; and that split
  ([`evidence/network-change.md`](evidence/network-change.md) §4, §6 item 1). On Safari 27.2 (two macOS runners,
  loopback, no Apple phone) the session fails at the page's first send after its address goes, 3 s gone or 20 s, 12 of
  12; with nothing sent it carries on through 20 s and serves the next ask, 12 of 12: Safari notices at a send
  (**measured**; corrected 2026-12-23 from "the noticing is about 0.1 s"). Chrome 159 does the same and also ends a quiet
  session at its 15 s keep-alive; Firefox 162 rides a lost address, sends and all; no browser ends a session on 3 s of lost
  packets with the address kept ([`evidence/short-drops.md`](evidence/short-drops.md), **measured**, macOS runners, the address a loopback alias). On the product's viewer, Chrome paints the step a reader is on 2.06 s after a 3 s address loss and within 0.8 s after 20 s, later than the 1.5 s that leaves the re-dial alone; with the re-dials starting 1 s apart (2026-12-23) 1.04–1.14 s against 1.96–2.15 s interleaved; the wait after a refused dial ends when a network arrives (2026-12-25): at a Wi-Fi loss in the app's web view on the Android emulator, the wait it adds 0.2–0.3 s, not 1.1 s (behaviour, §5), the rest being Chrome's own 4 s timer on a dial that crosses the restore (0 to about 4.2 s by the loss's length, derived); Safari's viewer stalls stepping on demand with no loss at all ([`evidence/redial-after-a-drop.md`](evidence/redial-after-a-drop.md), **measured**, one macOS runner). "Apple readers need native" does not follow
  from Safari's not migrating (read from WebKit's source and seen on macOS; no vendor document read says it either way, searched 2026-12-24, three forum threads unread), and the share of Apple readers is unknown; the least a move saves, on one Android
  phone's numbers in Chrome, is 0.20–0.57 s of 1.7–3.0 s ([`evidence/apple-network-change.md`](evidence/apple-network-change.md)).
  On the product's server a fill as one ranged HTTP/3 `GET` moved at 20 of 20 emulated switches where the session died at 20 of 20 (*measured*, behaviour only); a frame `GET` for the fill, Chromium on Android only, waits on a phone cell and the owner ([`evidence/frames-over-http3.md`](evidence/frames-over-http3.md)).
  [`../ARCHITECTURE.md`](../ARCHITECTURE.md) §Session survival.
  A WebRTC data channel, its ICE restarted at each change, kept its association and every byte at 20 of 20 emulated
  switches where WebTransport re-dialled at each, its frame across a drop waiting longer than the re-dial's (behaviour
  only, 2026-12-23: [`evidence/data-channel-switch.md`](evidence/data-channel-switch.md)); a phone cell decides it.
  What a move would keep, by mechanism and stack, that this server's dual-stack quinn keeps no window on a port-only
  change, and that on the release's ranked streams a move only delays a frame or sends one twice (*derived*):
  [`evidence/migration-mechanics.md`](evidence/migration-mechanics.md) (§5 at `aa8e4958e`).
  0-RTT cannot shorten the cold re-dial (no session cache in Chromium's client; draft-17 keeps the CONNECT out of 0-RTT). For
  a native reconnect it saves one round trip when the answer fits the unvalidated `3×` budget or the client holds an
  address token for its new IP; past half an admission bound, one for any answer and two with that token (*theory, source*):
  [`evidence/reconnect-0rtt.md`](evidence/reconnect-0rtt.md).
* **Continuing a half-received frame by offset** after a cut, instead of asking it whole again: would save a median
  of 0.10–0.55 s after the re-dial on 262 kB and 1 MB frames at 10 Mbit/s or 80 ms, under 0.1 s at 50 Mbit/s and
  40 ms, ~10 ms on 30 kB (*measured*, relay, one container, a derived counterfactual); over the 100 ms bar, so open
  for a design (wire, server, client). *Decides:* the owner. [`evidence/fill-cut-cost.md`](evidence/fill-cut-cost.md).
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
| T1 | withdraw `bbr`, retire `bbr-bound`? | relay, 1 % random loss: BBR fills in 0.11–0.12 of Cubic's time (**measured**); the phone's Wi-Fi: loss congestive, `cubic-restart` faster in 9 of 10 pairs (**measured**); relay, no random loss: a far jump ×2 in about half the `bbr` sessions, none under `cubic-restart` (**measured**, [`../client/evidence/far-jump-two-modes.md`](../client/evidence/far-jump-two-modes.md)) ([`../client/evidence/congestion-controller.md`](../client/evidence/congestion-controller.md)); the viewer through recorded LTE links: `cubic-restart`'s jump ×1.00–1.13 of `bbr`'s behind a 100 ms queue, ×1.7–2.2 behind 725 ms; for the same need `bbr` sent 1.07–1.73× Cubic's bytes behind 100 ms and Cubic 1.17–1.19× `bbr`'s behind 725 ms (**measured**, [`evidence/controller-tests.md`](evidence/controller-tests.md)); the candidate `cubic-classify-bound` misses K3 there: at 1 % random loss it fills in 3.3× the lossless time (Cubic 7.8×, `bbr` 1.0×), behind a 50 Mbit/s policer it loses 4.0 % as Cubic does, and elsewhere it equals Cubic (**measured**, same file §K3's results) | the loss mix on real links, read from the server's round-trip samples; protocol `claude/design-congestion-controller:docs/transport/transport-conclusions.md` §Proposed | a host, a phone, a real link |
| T2 | initial window 12 000 or 38 400 B; `--initial-rtt-ms` | 38 400 B: −28 to −33 % on a fresh session's first ask on the unshaped link, but +12 to +25 % on a 250 KB ask behind a 10-packet queue (**measured**, relay, [`../transport/transport-conclusions.md`](transport-conclusions.md) §3 *A 32-packet initial window* and its summary table); on the exact server no setting shown free: −708 ms a press at 18 Mbit/s behind a short queue with a view cost not excluded, −165 ms behind an 800 ms queue for +202 ms on the view (**measured**, `claude/exact-levers:lab/exact-levers/README.md`) | the same cells at loaded RTTs from published cellular and Wi-Fi measurements, then a real link | relay forms, then a real link |
| T3 | how an ask waits behind a fill | behind up to Chromium's 6 MiB stream credit: 2.8 s at 18 Mbit/s, 0.08 s at 600 (**derived**, [`../design/wire.md`](../design/wire.md) §2); a send window that follows cwnd: the ask ×0.32–0.90, the fill up to +45 ms in one cell (**measured**, [`../client/evidence/ask-during-a-fill.md`](../client/evidence/ask-during-a-fill.md)); as the default for a session's memory, not adopted: 3–9 MB less held on seven of eight cells, but a far ask during the fill +58 % on a lossy 20 Mbit/s link, a fill +13 % at 5 Mbit/s with loss, no saving behind a deep 100 Mbit/s queue (**measured**, [`evidence/send-window-held.md`](evidence/send-window-held.md)); their causes: the deep queue's, no ceiling on the window; the fill's, frames the server writes twice; the far ask's, not the window's per-frame re-set: a third the ask waiting for room in a window smaller than its frame, the rest fill bytes beside it — a bounded variant not worth a rerun until the frames written twice are gone (**measured**, same page §The cause); a stream a frame with asks ranked first (PR 473): jumps ×0.15–0.58 on the lossy and LTE forms, but after a jump on deep queues the fill ×1.06–1.07, and seven cells ×1.06–1.12 with a 6 MiB send window; ~7.8 % more packets after a jump, unexplained (**measured**, PR 473 §Fix) | why PR 473 ran slower, against its floor; then the send cap against ranked streams, interleaved; a wire change is the owner's | the relay |
| T4 | the window's kept part on by default | a far jump during the download waited ×3.51 on emulated LTE, ×4.59 on the lossy form (**measured**, [`../design/client.md`](../design/client.md) §3) | after T3; whether one mode (the window) replaces the fill and on-demand modes | the relay, then a phone |
| T5 | the exact frame on its own session (A) or first in the view's (C) | C's floor ×0.15–0.49 of A's during a download (**derived**, `dbts_b1`; `claude/work-ledger:docs/queue/EXACT-PATH-OPTIONS/page.md` §1); C needs the series named on the wire and a server session over several stores | a race of A against C built and timed (in flight) | the relay |
| T6 | what the WebSocket fallback costs the readers it moves | 90 Mbit/s, 2 ms: fill and scroll tie, first picture not conclusive; 20 Mbit/s, 40 ms, 1 % loss: first picture ties, fill not conclusive (**measured**, 11 rounds a profile, [`../design/wire.md`](../design/wire.md) §1 *Timed since*); a swallowed UDP dial costs 4 s (**measured**); 3–5 % of networks impair UDP (**source**, 2016); off the host, 2026-12-08: the WebSocket and both WebTransport clients reach the lab host and deliver `usb_cine` whole and exact from GitHub-hosted runners at 114–197 ms, the WebSocket's fill no slower there (**measured**, a reading, not a comparison: §In flight *The lab host's first results*); the fallback built, each case on the viewer in headless Chromium on loopback (**measured**, [`evidence/websocket-fallback.md`](evidence/websocket-fallback.md) §Built); whether the link should choose: no rule earns its code for a page (no desktop browser tells it is wired) or an app (the system reports the first hop), WS leads past the bar on two cells, WT's per-visit slow start at 300 Mbit/s · 40 ms and a reordering jitter model at 90 Mbit/s (ENT ×0.842, unbalanced, the 11-18 build), which only the server sees and which points to quinn's fixed reorder thresholds, not to the link; a race to frame 0 wins only while the slow start lasts (**theory** on these rows, [`evidence/transport-by-link.md`](evidence/transport-by-link.md); *corrected 2026-12-23: was "WS's one clean lead is WT's per-visit slow start"*) | a field rate of failed dials and of stall switches; the WebSocket on a phone's real link | a phone on the lab host (the cellular sitting's cell T) |
| T7 | host networking in the deploy | rootless publish drops at the tap, read as congestion: **measured** at 0.8–2.9 Gbit/s on one runner's veth (14 of 36 loads), none at 218 Mbit/s and 10 ms, fills tie there ([`evidence/rootless-publish.md`](evidence/rootless-publish.md), 2026-12-22); rootful publish ties host networking from off the host (**measured**, 2026-12-08, [`network-mode.md`](network-mode.md) §7) | decided: host networking kept | the rate between 218 Mbit/s and 0.8 Gbit/s where tap drops begin; a NIC and a phone |
| T8 | survival on a device: handover, screen lock, the idle radio, 3 s and 5 s on a phone, a long outage | relay cells (**measured**, [`../ARCHITECTURE.md`](../ARCHITECTURE.md) §Session survival); Chromium keeps a failed dial pending for 5 minutes, so a server back after a short outage is not reached until then (**source**, Chromium's throttle read; without the fix, back 7 s after a 300 s outage and not within 200 s after a 60 s one, **measured**, headless Chromium 141, loopback; `claude/release-2026-12-07:docs/ARCHITECTURE.md` §Re-dial and re-issue). The fix, a dial deadline that doubles up to 120 s, is gathered in PR 494, not on `main` | a device trace, by a pre-registered protocol | a phone, a real link |
| T9 | WebKit: the iOS stall; a recycle and its trigger (the byte trigger `recycleAtBytes` removed 2026-12-25, the recycle 2026-12-26) | Safari 27.2 on macOS 15.8.3 and 26.7.3 negotiates and delivers frame 0 exact, 6 of 6 rounds; the WebSocket all 40 MiB exact, 6 of 6; WebTransport stalls after 7 frames of 1 MiB in 3 of 3 rounds on macOS 15, the server waiting for stream credit, and after 23 MiB in 1 of 3 on macOS 26, waiting for byte credit (**measured**; the credits **derived** from the server's close lines; loopback, two macOS runners, [`evidence/safari-session.md`](evidence/safari-session.md)); on macOS 15 the bound is 7 frames a session whatever their size (7 × 128 KiB stalled the same way, 3 of 3, **measured**), so no byte threshold prevents it; recycling measured in the lab only ([`../ARCHITECTURE.md`](../ARCHITECTURE.md) §The TCP fallback) | the stall on an iPhone; the owner: on macOS 15, a recycle after fewer than 7 frames or the WebSocket | an iPhone |
| T10 | the open path: a dial before the metadata (PR 491), the viewer's code fetched from the list (PR 492), both gathered in PR 494 | PR 491: 0.97 round trips fewer to frame 0's last byte, 0.90 to its paint; PR 492: a first visit 2.8 round trips sooner, a second a tie, 434 KB on a list visit with an empty cache (**measured**, synthetic study, no loss, 100 and 4 Mbit/s) | the owner: the data cost on a metered link | — |
| T11 | which delivery on which link | crossovers at 77, 97 and 357 Mbit/s on the round's phone (**derived**, [`../design/delivery.md`](../design/delivery.md) §1 *Open*, eight predictions P1–P8) | real links | a phone |

**Gaps, owned by no question above**: a host since 2026-12-08 (the lab host, about 50 Mbit/s up, rootful Docker), reached so
far only from GitHub's datacenters; no phone on a real link against it yet (blocks T1, T2's confirmation, T6, T8, T11); no telemetry to judge a
real link (Chromium has no WebTransport `getStats`; *corrected 2026-12-23*: present from Chromium 160.0.8173.0, a pre-release
build, [`../decode/engines.md`](../decode/engines.md) row 12; and the visit report carries no RTT or loss:
[`../adr/telemetry-in-production.md`](../adr/telemetry-in-production.md)); goodput at run time to size the window; ports
4433/4434 against UDP 443 on restrictive networks (a trade with no shares published; with the page on HTTP/3, the page takes UDP 443, *derived*: [`evidence/udp-443.md`](evidence/udp-443.md); on round trips, UDP 443 on the page's own name saves the cold dial's lookup, and the page on the release's nginx HTTP/3 with its record gives back by the config the round trip it saves to the page, on a rig that flatters HTTP/2: [`evidence/first-visit-round-trips.md`](evidence/first-visit-round-trips.md), **measured**, loopback); cellular forms for the relay (loaded RTT, jitter,
uplink, trace replay; [`../transport/transport-conclusions.md`](transport-conclusions.md) §9 item 4; open recordings chosen, LTE replayed at its rate and 5G not, the relay's ceiling 50–100 Mbit/s: [`evidence/links-from-recordings.md`](evidence/links-from-recordings.md), **measured**); whether a
mobile NAT keeps the address (§9 item 3); recovery under reordering (on the relay at ±10 ms quinn's time threshold declares most of Cubic's false losses; BBR sends 1.16 for each byte needed at ±2 ms and 2.66 at ±10 ms, which a packet threshold of 12 takes to 1.01 and 1.60 with ±10 ms's fill halved, no cost measured on clean or 1 % lossy links and ~40–60 ms more end smoothed RTT on the reordering ones; how often readers' links reorder is unmeasured: [`evidence/reordering-on-quinn.md`](evidence/reordering-on-quinn.md) §8); admission and overload at
accept (§9 item 9); several series sharing one link; ECN; a data-use policy on metered links
([`../adr/asking-policy.md`](../adr/asking-policy.md)).
