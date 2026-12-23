# Transport

Last verified 2026-12-06 against `main` `ab2cc0fb0`, `claude/release-2026-12-04` `abc59e2c7`, `claude/release-2026-12-07`
`972b5fe3b` (PR 494, gathered, waiting for the owner's merge) and the drafts named below; the lab host's results, T6 and T7
2026-12-09 against `claude/release-v0` `4c07d34da` with the three host branches merged (`claude/transport-host-results`).
The design is [`../transport/design.md`](../transport/design.md) and [`../design/wire.md`](../design/wire.md); the bytes,
[`../WIRE.md`](../WIRE.md); the numbers, the evidence each line links. This file holds the work only (`CLAUDE.md` §Docs).
Labels: **measured** (a run timed it), **derived** (computed from measured inputs), **theory** (a model or a source, untested here).

## Goal

V0's transport: a phone on a lossy wireless link gets a faster fill and a lower latency on every ask, both, from one
WebTransport wire whose open choices are each decided by evidence on a real link.

## The wire today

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

Sources: [`../transport/design.md`](../transport/design.md) §What it is, §Rules; [`../design/wire.md`](../design/wire.md) §1, §2;
`deploy/compose.yml` (the two ports); `client/transport/downloader.js:29` (the deadlines). Two sessions is today's exact
path, *A*; *C*, the exact frame ranked first in the view's own session, is T5 below.

## Decided

One line each; the document holds the reasons and numbers.

* WebTransport is the one wire; the WebSocket built, off ([`../design/wire.md`](../design/wire.md) §1; [`../ARCHITECTURE.md`](../ARCHITECTURE.md) §The TCP fallback).
* One shared media stream, one envelope a frame ([`../adr/stream-shape.md`](../adr/stream-shape.md)).
* The client orders; an ask ends the running fill ([`../design/wire.md`](../design/wire.md) §2; [`../adr/reject-server-ordering.md`](../adr/reject-server-ordering.md)).
* The opening ask rides the session URL, on by default ([`../ARCHITECTURE.md`](../ARCHITECTURE.md) §The opening ask).
* `cubic-restart` the default controller; `bbr`, `bbr-bound` opt-in ([`../transport/design.md`](../transport/design.md) §Decided).
* Initial window quinn's 12 000 B; flow windows quinn's; GSO 24 segments a `sendmsg`; one endpoint (the same table).
* No migration and no 0-RTT from Chrome: none of 216 dials offered a PSK (**measured**, Chromium 141); every handover is
  a cold re-dial ([`../ARCHITECTURE.md`](../ARCHITECTURE.md) §Session survival).
* A dead session is byte silence: `stallMs` 3 s, `dialMs` 5 s, `tries` 5 ([`../ARCHITECTURE.md`](../ARCHITECTURE.md) §Re-dial and re-issue);
  in PR 494, `dialMs` doubles with each dial it ends, up to 120 s (`claude/release-2026-12-07:docs/ARCHITECTURE.md` the same §).
* The exact frame pauses the background download while it is on its way (the owner, 2026-12-03). **Not built in any
  release**: it exists as an off switch on `claude/exact-levers`, timed there (a trade set by the router's queue).

## Open

Each question with its evidence so far, labelled, and what decides it. The rows that own each are listed in
`claude/work-ledger:docs/queue/V0-INVENTORY.md` §1. Fixtures behind every *measured* below unless it says otherwise:
4-core cloud containers, headless Chromium, software decode, a userspace relay (100 Mbit/s ceiling through its TUN
plane, [`../rig-limits.md`](../rig-limits.md) §3), one DBT volume `dbts_b1` and its view; one phone on one home Wi-Fi.

| # | question | evidence so far | decides it | needs |
| --- | --- | --- | --- | --- |
| T1 | withdraw `bbr`, retire `bbr-bound`? | relay, 1 % random loss: BBR fills in 0.11–0.12 of Cubic's time (**measured**); the phone's Wi-Fi: loss congestive, `cubic-restart` faster in 9 of 10 pairs (**measured**) ([`../client/evidence/congestion-controller.md`](../client/evidence/congestion-controller.md)) | the loss mix on real links, read from the server's round-trip samples; protocol `claude/design-congestion-controller:docs/transport/transport-conclusions.md` §Proposed | a host, a phone, a real link |
| T2 | initial window 12 000 or 38 400 B; `--initial-rtt-ms` | 38 400 B: −28 to −33 % on a fresh session's first ask on the unshaped link, but +12 to +25 % on a 250 KB ask behind a 10-packet queue (**measured**, relay, [`../transport/transport-conclusions.md`](../transport/transport-conclusions.md) §3 *A 32-packet initial window* and its summary table); on the exact server no setting shown free: −708 ms a press at 18 Mbit/s behind a short queue with a view cost not excluded, −165 ms behind an 800 ms queue for +202 ms on the view (**measured**, `claude/exact-levers:lab/exact-levers/README.md`) | the same cells at loaded RTTs from published cellular and Wi-Fi measurements, then a real link | relay forms, then a real link |
| T3 | how an ask waits behind a fill | behind up to Chromium's 6 MiB stream credit: 2.8 s at 18 Mbit/s, 0.08 s at 600 (**derived**, [`../design/wire.md`](../design/wire.md) §2); a send window that follows cwnd: the ask ×0.32–0.90, the fill up to +45 ms in one cell (**measured**, [`../client/evidence/ask-during-a-fill.md`](../client/evidence/ask-during-a-fill.md)); a stream a frame with asks ranked first (PR 473): jumps ×0.15–0.58 on the lossy and LTE forms, but after a jump on deep queues the fill ×1.06–1.07, and seven cells ×1.06–1.12 with a 6 MiB send window; ~7.8 % more packets after a jump, unexplained (**measured**, PR 473 §Fix) | why PR 473 ran slower, against its floor; then the send cap against ranked streams, interleaved; a wire change is the owner's | the relay |
| T4 | the window's kept part on by default | a far jump during the download waited ×3.51 on emulated LTE, ×4.59 on the lossy form (**measured**, [`../design/client.md`](../design/client.md) §3) | after T3; whether one mode (the window) replaces the fill and on-demand modes | the relay, then a phone |
| T5 | the exact frame on its own session (A) or first in the view's (C) | C's floor ×0.15–0.49 of A's during a download (**derived**, `dbts_b1`; `claude/work-ledger:docs/queue/EXACT-PATH-OPTIONS/page.md` §1); C needs the series named on the wire and a server session over several stores | a race of A against C built and timed (in flight) | the relay |
| T6 | the WebSocket as default, fallback or race | 90 Mbit/s, 2 ms: fill and scroll tie, first picture not conclusive; 20 Mbit/s, 40 ms, 1 % loss: first picture ties, fill not conclusive (**measured**, 11 rounds a profile, [`../design/wire.md`](../design/wire.md) §1 *Timed since*); a swallowed UDP dial costs 4 s (**measured**); 3–5 % of networks impair UDP (**source**, 2016); off the host, 2026-12-08: the WebSocket and both WebTransport clients reach the lab host and deliver `usb_cine` whole and exact from GitHub-hosted runners at 114–197 ms, the WebSocket's fill no slower there (**measured**, a reading, not a comparison: §In flight *The lab host's first results*) | a field rate of UDP failures; the WebSocket on a phone's real link | a phone on the lab host (the cellular sitting's cell T) |
| T7 | host networking in the deploy | rootless publish drops at the tap, read as congestion (**theory**, [`../transport/network-mode.md`](../transport/network-mode.md) §1, §2); rootful publish against host networking from off the host: 54 of 54 checks exact, the one matched pair a tie, fill 2 768 against 2 770 ms (**measured**, 2026-12-08, one small series, the same §7) | its §6 check with rootless publish, tap drops counted | a host running rootless podman (the lab host runs rootful Docker only) |
| T8 | survival on a device: handover, screen lock, the idle radio, 3 s and 5 s on a phone, a long outage | relay cells (**measured**, [`../ARCHITECTURE.md`](../ARCHITECTURE.md) §Session survival); Chromium keeps a failed dial pending for 5 minutes, so a server back after a short outage is not reached until then (**source**, Chromium's throttle read; without the fix, back 7 s after a 300 s outage and not within 200 s after a 60 s one, **measured**, headless Chromium 141, loopback; `claude/release-2026-12-07:docs/ARCHITECTURE.md` §Re-dial and re-issue). The fix, a dial deadline that doubles up to 120 s, is gathered in PR 494, not on `main` | a device trace, by a pre-registered protocol | a phone, a real link |
| T9 | WebKit: does Safari negotiate; the iOS stall after 16 MB; `recycleAtBytes` | none on a device; the stall read from WebKit bug 319818, recycling measured in the lab only ([`../ARCHITECTURE.md`](../ARCHITECTURE.md) §The TCP fallback) | one Safari session and one frame; the stall on an iPhone | an iPhone or a Mac |
| T10 | the open path: a dial before the metadata (PR 491), the viewer's code fetched from the list (PR 492), both gathered in PR 494 | PR 491: 0.97 round trips fewer to frame 0's last byte, 0.90 to its paint; PR 492: a first visit 2.8 round trips sooner, a second a tie, 434 KB on a list visit with an empty cache (**measured**, synthetic study, no loss, 100 and 4 Mbit/s) | the owner: the data cost on a metered link | — |
| T11 | which delivery on which link | crossovers at 77, 97 and 357 Mbit/s on the round's phone (**derived**, [`../design/delivery.md`](../design/delivery.md) §1 *Open*, eight predictions P1–P8) | real links | a phone |

**Gaps, owned by no question above**: a host since 2026-12-08 (the lab host, about 50 Mbit/s up, rootful Docker), reached so
far only from GitHub's datacenters; no phone on a real link against it yet (blocks T1, T2's confirmation, T6, T8, T11); no telemetry to judge a
real link (Chromium has no WebTransport `getStats`, and the visit report carries no RTT or loss:
[`../adr/telemetry-in-production.md`](../adr/telemetry-in-production.md)); goodput at run time to size the window; ports
4433/4434 against UDP 443 on restrictive networks (in no document); cellular forms for the relay (loaded RTT, jitter,
uplink, trace replay; [`../transport/transport-conclusions.md`](../transport/transport-conclusions.md) §9 item 4); whether a
mobile NAT keeps the address (§9 item 3); recovery under reordering, a qlog cell (§9 item 4); admission and overload at
accept (§9 item 9); several series sharing one link; ECN; a data-use policy on metered links
([`../adr/asking-policy.md`](../adr/asking-policy.md)).

## In flight

* **Our transport against a stock HTTP/3 server, on the lab host** (2026-12-10, the owner's question; protocol only,
  `claude/h3-arms-design` from `claude/release-v0` `71a3c6d7e`, not merged): [`../transport/delivery-prior-art.md`](../transport/delivery-prior-art.md)
  §8.1, nginx 1.29 at the product's controller family and initial window, tuned (its 64 KiB stream credit raised), `fetch()`
  and the element against the product's raw session, seven cells, 2 × 16 rounds, about 40 host minutes; §8 re-read at
  Chromium 158, unchanged. Reviewed 2026-12-10: two blockers (a dial inside W's fill readings only; the element cell's HTTP/3 check can pass empty), `claude/work-ledger:docs/queue/H3-ARMS-DESIGN-REVIEW.md`. Fixed 2026-12-10 in place (§8.1, a dated line each): every reading but C0's starts at the ask on a ready transport in both arms; every S check names its expected requests and is void without an `h3` reading for each, C1e's from the net log; m1-m5, n1, n2 (`claude/work-ledger:docs/queue/H3-ARMS-DESIGN-FIX.md`). Fix reviewed 2026-12-10: both blockers closed, three minors for the build (a reused connection is told by `connectEnd` = `connectStart`, not `connectStart` = `fetchStart`; only `HTTP_STREAM_REQUEST_BOUND_TO_QUIC_SESSION` marks `h3`, `HTTP_STREAM_REQUEST_PROTO` being a TCP socket's ALPN; C1e's connection reuse read from the net log), `claude/work-ledger:docs/queue/H3-ARMS-DESIGN-FIX-REVIEW.md`. Next: H3-HOST-BUILD (after TRANSFER-OPTIONS-REVIEW) and H3-HOST-RUN (`claude/work-ledger:docs/queue-2026-12-09.md`). Built 2026-12-10 (`claude/h3-host-build`, with `claude/transfer-options` merged; nothing timed on the host): S as
  `lab/host/h3.sh` (nginx 1.29.8 from the product's web image, on 4434), the cells as `lab/net-client/h3.mjs` with its net-log
  reader and the rule as `h3_read.py`, each tested and mutated; the AV1 ultrasound series and its MP4 on `claude/h3-host-data`;
  checked end to end on loopback only (§8.1 *Built*). Reviewed 2026-12-10: no blocker; the arms match §8.1, the product untouched, the build's mutants reproduced; four minors (the rule's `READINGS` and `ARMS` wiring, the bootstrap's upper end, S's `Timing-Allow-Origin` and its removal untested; the page's own protocol reading not printed; C1e across two clocks), `claude/work-ledger:docs/queue/H3-HOST-BUILD-REVIEW.md`. Run 2026-12-10 (H3-HOST-RUN, two runs from Azure eastus3 and eastus2, 2 × 16 rounds, none void; [`../transport/evidence/h3-fetch.md`](../transport/evidence/h3-fetch.md)): **not decided** by the rule, nothing worse for S; the 34 MB DBT fills tie or are undecided (6.5-6.8 s both arms), while transfers under 1 MB are one to three round trips sooner on nginx (ultrasound fill ×0.79-0.81, exact frame after 1 s idle ×0.28 with W on a never-used session, first frames ×0.82-0.88), ~~the gap the transfer's starting window's (**theory**)~~ *corrected 2026-12-10, on review (B1):* the gap not the starting window's, its cause untested. Reviewed 2026-12-10: rows re-read from both workflow logs and the verdict re-derived, equal; HTTP/3 confirmed from nginx's access log; one blocker in the explanation, not the verdict: C1f's frame 0 (16 kB, over one initial window) ties (+0.8 %, +0.2 %), so a page-warmed start does not explain the small-transfer gap; pacing and other stack differences untested; m1, m2 (`claude/work-ledger:docs/queue/H3-HOST-RUN-REVIEW.md`). Fixed 2026-12-10 (H3-HOST-RUN-FIX, docs only, verdict and numbers unchanged): the explanation corrected in place in the evidence, §8.1, `levers.md` and here, a dated line each: both arms start a small transfer alike, the lead builds during it, the cause untested (nginx unpaced where quinn paces, ACK handling, the slow-start exit); C1x's gap its never-used session, C0's W's dial; no setting of ours pointed at; the 34 MB fill within a few per cent, not a tie by the rule (m1); C1e's two clocks named (m2) (`claude/work-ledger:docs/queue/H3-HOST-RUN-FIX.md`). Fix reviewed 2026-12-10: B1, m1, m2 closed, the verdict and every number unchanged, only the four docs touched; one minor left in H3-HOST-RUN's own plain words ("because the big load ties", unstruck) (`claude/work-ledger:docs/queue/H3-HOST-RUN-FIX-REVIEW.md`). The small-transfer gap's cause stays untested.
* **Every way a page can receive our data** (2026-12-10, the owner's ask; a survey, nothing built or timed; `claude/transfer-options`
  from `claude/h3-arms-design` `5f7f8eeb8`, not merged): [`../transport/delivery-prior-art.md`](../transport/delivery-prior-art.md)
  §8.2, ten ways in one table (who orders the bytes, how an ask jumps a fill, dial, migration, TCP fallback, caching, server,
  shipping), one paragraph each, sources quoted. §8.1's cells already cover the four that differ on the wire, so no arm is
  added (theory). G stays named for a fill in the server's order. The WebSocket fallback on the host is named for later.
  Reviewed 2026-12-10: no blocker; T1-T10 re-read and matching, no arm missing for §8.1; four minors (PR 510 is merged into
  `claude/release-v0`, not under review; MSE's shipping cell names only the iPhone; `fetch()`'s `priority` option, shipped in all
  three engines, is the page's lever on RFC 9218 urgency and needs no token on G; the 3.03 round trips are the dev dial's),
  `claude/work-ledger:docs/queue/TRANSFER-OPTIONS-REVIEW.md`. Next: H3-HOST-BUILD.
* **The arms plan for every way of receiving** (2026-12-10, the owner's word: try every way unless theory clearly rules it
  out; a plan, nothing built or timed; `claude/transfer-arms-plan` from `claude/h3-host-build` `e66df8bb6`, not merged):
  [`../transport/delivery-prior-art.md`](../transport/delivery-prior-art.md) §8.2 *The arms plan*. Each way and variation is an
  arm or ruled out with its reason: datagrams (unreliable, RFC 9221), DBT's whole file (C2r's shape, longer) and Media over QUIC
  (its wire is WebTransport's) ruled out; the WebRTC data channel not ruled out by theory, last by return; MSE and the service
  worker placed at the client and the cache, after a GET way wins a transport cell. Order (theory): (1) an ask during a running
  fill, S-abort and S-beside against W, with the frames-in-flight and group variations and the element's seek; (2) the TCP
  ways, the WebSocket and `fetch()` over HTTP/2, for T6; (3) G, our quinn behind a GET, which splits H3-HOST-RUN's S lead into
  stack or shape and carries the `priority` hint (a UDP port for it is needed first). The first group, (1) and (2), needs no
  server build; its rows wait for the plan's review (TRANSFER-ARMS-PLAN-REVIEW).
  *Reviewed 2026-12-10 (TRANSFER-ARMS-PLAN-REVIEW):* no blocker; every ruled-out quote checked against its source, no way of
  the survey dropped; one major (the K and g variations need C2f and a clean fill in their own rounds) and eight minors, carried
  into the briefs of the first group, now queued (H3-ASK-FILL-BUILD, TCP-WAYS-BUILD, each with its review, run and run review),
  `claude/work-ledger:docs/queue/TRANSFER-ARMS-PLAN-REVIEW.md`.
  *Built 2026-12-10 (H3-ASK-FILL-BUILD, `claude/h3-ask-fill`, nothing timed on the host):* the plan's item 1 as cells C3 (an ask
  for frame 40 at the fill's 2nd second: W, W′, S-abort, S-beside), C4 (the clean fill by W, Sf, K1, K4 and g4, the levers read
  against Sf in the round, M1) and C1s (the element's seek, at `loadedmetadata`: the MP4 loads in about 0.6 s), protocol and
  predictions written into §8.2 first; S's arms in `lab/net-client/h3/ask.js`, tested on a fake link (m8: the abort takes
  effect), 18 mutants killed; checked in Chromium 158 against a local HTTP/2 server (no number); W's ask cell and the seek
  not exercised here. *Reviewed 2026-12-10 (H3-ASK-FILL-BUILD-REVIEW):* no blocker; the cells match §8.2's protocol, M1 (Sf and a clean W in C4's rounds, the levers against Sf) and m8 (the abort takes effect on a queue) closed, m1, m2, m6 done, the product untouched, 7 of 8 mutants re-run killed; four minors for the run (C4's Sf band excludes the ×0.96 it cites; C4's arm list untested; no held-across-runs line for C3 and C4; W's ask cell and C1s first exercised on the host), `claude/work-ledger:docs/queue/H3-ASK-FILL-BUILD-REVIEW.md`. Next: H3-ASK-FILL-RUN.
  *Built 2026-12-10 (TCP-WAYS-BUILD, `claude/tcp-ways` from `claude/h3-ask-fill`, nothing timed on the host):* the plan's item 2
  as cells T0, T1, T2 (§8.1's C0, C1 and C2, with a second ask of frame 40 5 s after the 1 s one): W, W′, WS (the product's
  `ws-session.ts` in the same page, read where W is, m3) and H2 (S's `fetch()` from a `--disable-quic` Chromium, void unless
  every request reads `h2`); protocol and predictions written into §8.2 first (fills ×0.95-1.10, C2a ×1.00-1.40, C2a5
  ×1.8-2.8, re-derived for this path's RTT from the plan's relay bands); the host's TCP settings printed; 11 mutants killed;
  checked on loopback (T0, T2; no number). The run needs the deploy in `published` mode, so WS crosses nginx's 443 and W is
  published from Docker's bridge (named). *Reviewed 2026-12-10 (TCP-WAYS-BUILD-REVIEW):* no blocker; the arms and cells match §8.2's protocol, m3 closed (WS is the product's `ws-session.ts` read at W's `lastChunkMs`), the product untouched, the published deploy's `ws_url` through nginx's 443 and the origin check traced, 4 of 6 new mutants killed; two minors (C2a5's reading and the 5 s constant unpinned by a test) and two notes for the run, `claude/work-ledger:docs/queue/TCP-WAYS-BUILD-REVIEW.md`. Next: TCP-WAYS-RUN, after H3-ASK-FILL-RUN.
* **HTTP/2 against HTTP/3 from one nginx, under two controllers** (2026-12-10, H2-ARM-DESIGN, `claude/h2-arm-design` from `claude/tcp-ways`, nothing built or run): arm H, §8.2's H2 client on S's TCP 4434, the host's default controller and BBR for the runner's route only (`ip route ... congctl lock bbr`, a helper verb for the coordinator to install); cells K0 cold, K1 one response, K2 sixteen responses with a stall reading (HOL), K3 the DBT fill; four core profiles then four more; six setup checks first (SC2: H's cold GET one round trip later); the owner's "HTTP/3 slightly better clean, better under loss" corrected to: better by the cold round trip, and under loss only as stalls across several responses, the controller, not the protocol, deciding a single transfer; about 2 h 10 min of the host for the core, two runs; [`../transport/delivery-prior-art.md`](../transport/delivery-prior-art.md) §8.1.1. *Reviewed 2026-12-10 (H2-ARM-DESIGN-REVIEW):* one blocker, B1: K2 cannot show head-of-line blocking here, since both nginx paths send the sixteen responses one after another (`ngx_quic_stream_flush`, `ngx_quic_resend_frames`, `ngx_http_v2_queue_frame`); the kernel and RFC quotes hold but RFC 9114 §1.2's (m2); SC2 to read each side's handshake (m1); `claude/work-ledger:docs/queue/H2-ARM-DESIGN-REVIEW.md`. *Fixed 2026-12-10 (H2-ARM-DESIGN-FIX):* B1 by the second way: K2's prediction follows nginx's in-turn scheduler (stall H ÷ S ×0.9-1.5 under loss, theory), the protocol's HOL difference said untested here; `limit_rate` not adopted (its budget is whole seconds, so sixteen paced responses burst together once a second); m1 each side's handshake read against its own count, RFC 9000 §8.1's limit named; m2 quoted verbatim; n1 printed. *Fix reviewed 2026-12-10 (H2-ARM-DESIGN-FIX-REVIEW):* B1, m1, m2, n1 closed, nothing else changed, no blocker; one major, M1: K2's new stall prediction (H ÷ S ×0.9-1.5) leaves out that nginx re-queues a lost QUIC STREAM frame at the tail of the send queue, behind the responses still unsent (`ngx_quic_resend_frames`), so S's stall is the rest of that response's sending, not a recovery, and a simple model gives H ÷ S about 0.65 at 1 % and 0.43 at 3 % (*theory*); to be corrected in §8.1.1 before any K2 row; `claude/work-ledger:docs/queue/H2-ARM-DESIGN-FIX-REVIEW.md`. Next: H2-ARM-BUILD (M1 folded in before the run). *Built 2026-12-10 (H2-ARM-BUILD, `claude/h2-arm-build`, nothing timed):* M1 folded in (K2's stall H ÷ S now ×0.2-0.9 under loss, nginx's resend order, *theory*); `lab/host/h2.sh` runs S and the blocks per profile with the switch log and H's sockets sampled, the helper's `route-bbr` (BBR to the runner alone, tested in namespaces on a runner), the K cells in `lab/net-client/h3.mjs`, the reader `h2_read.py` with SC1-SC6; 33 mutants killed; §8.1.1 *Built*. Next: H2-ARM-BUILD-REVIEW, then the coordinator reinstalls the helper. *Reviewed 2026-12-10 (H2-ARM-BUILD-REVIEW):* no blocker; the product untouched, the tests pass, 11 of 15 new mutants killed, the net-log probe right on Chromium 158's own log; M1 the reader joins one job a run (the core spans several: group each run's jobs alike, `clean-40` with `far-40`), M2 K2's stall counts slow start's idle (*derived*, 0.4-0.8 s clean, not near 0); `claude/work-ledger:docs/queue/H2-ARM-BUILD-REVIEW.md`. Next: the coordinator reinstalls the helper; H2-ARM-RUN with M1, M2.
* **H2-ARM-RUN blocked** (2026-12-11 12:12 UTC): the helper installed on the host (`claude/profiles-of-interest` `29d5356dd`) has no `route-bbr` or `route-clear`, which `lab/host/h2.py` calls before every block; nothing run. Owed: the coordinator reinstalls `lab/host/egress-profile` from this branch's reviewed commit (`aa24a713a`) as `docs/design/lab-host.md` §10 says, then H2-ARM-RUN is re-queued.
* **H2-ARM-RUN blocked again, part run** (2026-12-11 18:10 UTC): the helper reinstalled, the row ran from 12:20. `loss1-40` and `loss3-40` ran as written, twice, and pass SC1-SC6. The rule holds no better or worse anywhere: K1's H′ ÷ H floor is ×1.5-3 under loss. Measured: H's cold GET one RTT longer; S (nginx QUIC CUBIC) ×1.2-4.5 slower than H on K1 under loss; BBR the larger lever, W `bbr` the fastest arm. `far-40` has one run; `clean-40`'s one run is void (SC3: the harness's own kept-alive poll, fixed). The host's job runner stopped answering job `20261211-1619-h2r-a2b` (hung at 16:47; no answer by 18:05): owed, a local look at the runner, then group A twice. Four harness faults fixed on the way (W's `cubic-restart` named; results under 1 MiB; segment.json on fresh connections; nginx's error-log addresses). [`evidence/h3-fetch.md`](../transport/evidence/h3-fetch.md) §HTTP/2 beside HTTP/3.
* **H2-ARM-RUN done** (2026-12-11 21:40 UTC, the stalled resume): the 18:10 hang was the host stopped for the owner's phone sitting. Group A ran again (A2c, A1d's `clean-40`; run 1's `far-40` is A1b): all four profiles now have two runs passing SC1-SC6. Held without loss: H's cold GET worse (+46-49 %); on `far-40` H better than S on K1 (−20 %), BBR worse for H's K1 (+24-29 %) and better for W's (−37 %, −61 %), W `cubic-restart` worse than S (+24-26 % K1) and H (+55-57 %); `clean-40` K2 and K3 ties. Two jobs void (an early ask; an outside scanner tripping the one-peer guard). The extension is H2-ARM-EXT. [`evidence/h3-fetch.md`](../transport/evidence/h3-fetch.md) §HTTP/2 beside HTTP/3.
* **H2-ARM-RUN-REVIEW** (2026-12-11 21:59 UTC, blind): rows equal the five workflow logs, every within-block reading re-derived equal; **one blocker**: `h2_read.py` judges every bbr ÷ cubic with K1's H′ ÷ H floor where §8.1.1 names S's own bbr ÷ cubic as its floor, so `clean-40` K1 W bbr ÷ cubic is **better** (not undecided), `clean-40` K3 H bbr ÷ cubic **worse** (+4.5-6.4 %, not a tie) and `far-40` K2 stall H bbr ÷ cubic **not decided** (not better); `clean-40` lost 12-14 % of its packets at netem's 667-packet queue. Fix: H2-ARM-RUN-FIX (`claude/work-ledger:docs/queue/H2-ARM-RUN-REVIEW.md`).
* **H2-ARM-RUN-FIX** (2026-12-11 22:03 UTC): `h2_read.py` floors each bbr ÷ cubic by S's own bbr ÷ cubic and S-stock ÷ S by W's own stock ÷ cubic (§8.1.1, a dated correction), two tests mutated; groups A and B read again: the review's verdicts reproduced, plus `clean-40` K2 last S-stock ÷ S tie → not decided; `evidence/h3-fetch.md` corrected in place (B1, the queue drops M1, m1, n1). Review: H2-ARM-RUN-FIX-REVIEW.
* **H2-ARM-RUN-FIX-REVIEW** (2026-12-11 22:09 UTC, a session that wrote none of it): B1 closed. The three readings rebuilt from the job files equal `read-*.json` as data; all 87 bbr ÷ cubic verdicts, floors and intervals equal the review's `floor-recheck.txt`; S-stock ÷ S re-derived with an independent bootstrap (K1 worse, K2 last not decided, both runs); the two new tests fail on the old floor. M1, m1, n1 in place; nothing else changed. One nit: the floor's lower-end term is not pinned by a test (no real verdict moves). `claude/work-ledger:docs/queue/H2-ARM-RUN-FIX-REVIEW.md`.
* **H2-ARM-EXT done** (2026-12-12 02:10 UTC): `burst1-40` and `policer-10`, two runs each passing SC1-SC6 (C1, E2; D1, D2), [`../transport/evidence/h3-fetch.md`](../transport/evidence/h3-fetch.md) §The extension. `burst1-40` as `loss1-40`: K0 H worse, K1 W bbr ÷ cubic better (−45, −49 %), K2 stall H bbr better. **`policer-10`: W far behind**, K1 W ÷ S ×7.8-8.7 and W ÷ H ×21-22 (W 33-38 s on 467 kB, H 1.5-1.8 s, S 3.7-4.9 s), its cause untested. A client fault found: `h3.mjs` ran K3 on an unread `segment.json` (C2's `burst1-40` void by SC4); fixed on `claude/h2-arm-build` `9ce84d690`, **not yet merged into `claude/net-check`** (this session's push was refused).
* **H2-ARM-EXT-REVIEW** (2026-12-12 02:10 UTC, blind): rows equal the five workflow logs, job files equal `lab-host/results`, SC1-SC4 and SC6 reproduce, and every held verdict of §The extension re-derived equal by an independent reader. **One blocker**: §8.1.1's "A check past 90 s is void" is applied by neither `h3.mjs` nor `h2_read.py`; W's K2 under `policer-10` passes it in every counted D1 cubic round (104-110 s) and 1 of 5 in D2, so K2 last W ÷ S and W ÷ H have no verdict (W slower all the same, a reading). Major: W's K1 under `bbr` lost 3 of 12 checks to a 15 s no-byte timeout, more than §8.1's void share: no verdict, survivors' medians censored. Fix rows H2-ARM-EXT-FIX and -FIX-REVIEW; findings `claude/work-ledger:docs/queue/H2-ARM-EXT-REVIEW.md`. `9ce84d690` is still not on `claude/net-check`.
* **H2-ARM-EXT-FIX** (2026-12-12 02:14 UTC): `h2_read.py` applies §8.1.1's 90 s void and §8.1's void share (`623ed69c6`, three tests, each mutant fails one); `policer-10` read again (`5f935eb24`). *Corrects the H2-ARM-EXT line above, kept:* under `policer-10` K2 last W ÷ S and W ÷ H **have no verdict** (W past 90 s in every D1 cubic round, a reading: S 23.5 s, H 4.4 s), and K1 W bbr ÷ cubic has none either (3 of 12 checks timed out, the kept ones 2.3-66.9 s in two clusters); "W 33-38 s" is W under `cubic-restart`, not the release's `bbr`; "passing SC1-SC6" is SC1-SC4 and SC6. K1 W ÷ S ×7.8-8.7 and W ÷ H ×21-22 stand. No other held verdict of H2-ARM-RUN or the extension moves.
* **H2-ARM-EXT-FIX-REVIEW** (2026-12-12 02:20 UTC, a session that wrote none of H2-ARM-EXT, its review or its fix): B1 closed. `read-policer-10.json` and `read-policer-10-w.txt` rebuilt equal; every reading past 90 s in the ten jobs is W's K2 in `policer-10`'s cubic blocks (D1 4, D2 1), all void; the held verdicts equal `rederived-void90.txt`'s but K1 W bbr ÷ cubic, which the void share (M1) moves to no verdict; old and new reader give the same held verdicts on every other job and pair. The three new tests fail on the old reader; ten more mutants each fail one. M1, m1, m2 in place; nothing else changed. Five nits, none moving a verdict. `claude/work-ledger:docs/queue/H2-ARM-EXT-FIX-REVIEW.md`.
* **POLICER-PROFILE-FIX** (2026-12-23, `claude/policer-profile-fix` from `claude/h2-arm-build`, draft PR, not merged): `policer-10` is a `police` between the splitter and netem, each datagram judged on arrival; the old `tbf … limit 3kb` below netem passed 2 of every send whatever the bucket held (measured on a runner, [`../design/lab-host.md`](../design/lab-host.md) §10). Every `policer-10` row before measured that queue. Review owed; the host's helper reinstalled by the owner.
* **Two small server simplifications** (2026-12-09, `claude/v0-simplify-server` from `claude/release-v0` `621caeaa5`, not merged;
  review owed: V0-SIMPLIFY-SERVER-REVIEW): the WebSocket's `refused` flag gone, so a refused origin's page logs two WARNs, not
  one (measured, curl on loopback; [`../WIRE.md`](../WIRE.md)'s line corrected in place), the 403 unchanged; `server/dev-server.py`
  keeps visit reports of schema 2 only, the deploy's nginx filter still keeping 1 and 2 (the deploy's call).
* **Server arms inside one runner run on the lab host** (2026-12-09, `claude/host-arms` from `claude/release-v0` with
  `claude/host-server-stats` merged; reviewed, no blocker, merged into `claude/release-v0` at `621caeaa5` and deployed with `stats` on the lab host 2026-12-09): `lab/host/arms.sh` switches two or three
  server arms ABBA on the host's clock with a switch log; the `-stats` tag gains `lab-levers`; `--send-window-follows-cwnd`
  runs under `--root`; on the runner `jump.mjs` (J1, J3, F), rounds for a length stamped in UTC ms with `RcvbufErrors`, and
  `assign.py` placing each check in its arm ([`../design/lab-host.md`](../design/lab-host.md) §5). The tool the lab host's
  transport program needs first; nothing run against the host.

* **The servers' path rows on the lab host** (2026-12-09, `claude/host-server-stats` from `claude/release-v0`, merged into `claude/release-v0` at `621caeaa5`;
  reviewed 12-09, one flaky test fixed and re-reviewed (70 of 70 runs, mutants killed), `claude/work-ledger:docs/queue/HOST-SERVER-STATS-REVIEW.md`
  and `HOST-SERVER-STATS-FIX-REVIEW.md`; a
  measuring job collects no sooner than the 30 s idle timeout after its last client): the lab sampler of [`../adr/telemetry-server-pipeline.md`](../adr/telemetry-server-pipeline.md) §Path sampling
  gains the UDP bytes sent, a wall clock and one closing row a session with its totals; the image workflow pushes a
  `-stats` server image; `lab/host/deploy.sh <commit> stats` runs it and `path-stats.sh` returns the rows
  ([`../design/lab-host.md`](../design/lab-host.md) §5). Answers the server's half of the gap below (RTT, cwnd, loss and sent
  counts per session); the client's half stays open. The `-stats` image of `621caeaa5` is built and deployed on the lab host (2026-12-09); no session's rows read yet.

* **The lab host's ceiling** (2026-12-09, `claude/host-ceiling`, HOST-CEILING; reviewed, B1 fixed by HOST-CEILING-FIX, reviewed, no blocker; merged into `claude/release-v0` at `621caeaa5`): `lab/host/ceiling.sh` and
  `ceiling.py`; about 53 Mbit/s each way over UDP, 45–47 over TCP, RTT 114–161 ms from four runners, capped outside both
  kernels each way (corrected 12-09 from "at the host"; [`../transport/evidence/host-ceiling.md`](../transport/evidence/host-ceiling.md)).
* **Two front-door limits, decided for V0 (2026-12-08, `claude/v0-front-door-leaks`; reviewed, its WebSocket column corrected, `claude/work-ledger:docs/queue/V0-FRONT-DOOR-LEAKS-REVIEW.md`):** DNS rebinding past
  the default origin rule under a hash-pinned certificate, and rootless podman's UDP forward making every reader one
  address; both documented, nothing built ([`../transport/design.md`](../transport/design.md) §Decided, the two 12-08 rows).
* **A lab host for real links** (2026-12-07, `claude/lab-host` from `claude/release-v0`, built 2026-12-08, nothing
  deployed): [`../design/lab-host.md`](../design/lab-host.md), a pull runner on the owner's small VM (jobs on a wt-pacs
  branch read anonymously, results pushed to another branch of wt-pacs, no inbound control port), images built on
  GitHub's machines, the first jobs deploy, health and a read of the kernel's transport settings. Reviewed 2026-12-07
  (`claude/work-ledger:docs/queue/LAB-HOST-DESIGN-REVIEW.md`): two blockers. Fixed the same day
  (`claude/work-ledger:docs/queue/LAB-HOST-DESIGN-FIX.md`): the host's token writes the results repository alone, the kernel report names
  no cloud, the setup block rewritten from a fresh host. Its review (`claude/work-ledger:docs/queue/LAB-HOST-DESIGN-FIX-REVIEW.md`, 2026-12-08) found both closed against
  GitHub's sources, no blocker; one minor point (the token prompt in a pasted block) and five nits go to the build. Built
  2026-12-08 (`claude/work-ledger:docs/queue/LAB-HOST-BUILD.md`): `lab/host/runner.py` with its three first jobs and its
  service, `.github/workflows/image.yml`, the page corrected in place; `claude/net-check` merged in, its scrub's address
  forms reused; the runner tested against local repositories in the gate, 35 mutants killed; nothing run on a host. Its
  review (`claude/work-ledger:docs/queue/LAB-HOST-BUILD-REVIEW.md`, 2026-12-08): no blocker; the setup's user, clones, env
  and unit ran in a container, then one runner pass against local repositories (fork-like and pruned commits refused). One
  major point: an address spelled with dashes, as reverse-DNS names write it, passes the scrub, and no first job prints one.
  Minor: the token file is erased by an auth failure, and four claims of §2 are untested. Owed: that fix before a job
  resolving names; the owner's setup; the image workflow's first run, once `claude/release-v0` carries this branch.
  **2026-12-08, the credential** (`claude/work-ledger:docs/queue/LAB-HOST-DEPLOY-KEY.md`, the owner's one-repository
  word): results on wt-pacs's `lab-host/results` (created, an orphan), pushed over SSH by a write deploy key born on the host,
  GitHub's ed25519 host key pinned; the token's steps, file and check removed (so the token-erase point is gone); the key
  reaches every unprotected branch, `main` guarded by its ruleset (§4). Reviewed 2026-12-08
  (`claude/work-ledger:docs/queue/LAB-HOST-DEPLOY-KEY-REVIEW.md`, at `ff953f53c`): no blocker; one minor point, the key's body
  printed without its armour lines passes the second pass. Owed: the setup on the host (VM-SETUP), the gather.
  **2026-12-08, the scrub's other spellings** (`claude/lab-host-scrub-dashed`, LAB-HOST-SCRUB-DASHED): each hidden address is
  hidden also dashed and reversed, as reverse-DNS names spell it (the review's M1, a test failing before); §2's untested
  claims tested but `--kill-after`; §3's version-string line and §5's dispatch rule corrected, the registry's two lines
  quoted. Owed: its review, then RELEASE-V0-GATHER-3.
  **2026-12-08, the setup's firewall** (`claude/work-ledger:docs/queue/LAB-HOST-SETUP-KEEP-CHAINS.md`, from VM-SETUP's
  deviation): step 2 keeps the chains and tables the image ships and replaces `INPUT` and `FORWARD` alone, the image's file
  saved first; dry-run in a network namespace on three files, nothing run on a host. Reviewed 2026-12-08
  (`claude/work-ledger:docs/queue/LAB-HOST-SETUP-KEEP-CHAINS-REVIEW.md`): one blocker, the page described the host's provider
  chain, fixed at `d4e714029`; the dry run reproduced on four files, both awks and both iptables back ends. Owed: RELEASE-V0-GATHER-3.
  Unblocks the host column of §Open (T1, T6, T7, T8, T11), within its 50 Mbit/s uplink.
* **A link profile on the lab host's egress** (2026-12-09, `claude/host-link-profile` from `claude/release-v0`, nothing run on
  the host): a job puts §4's LTE form capped at 40 Mbit/s, or a total outage, on the product's ports alone for its run, and
  removes it at its end, on SIGTERM, at a root-side deadline and on a reboot; one `sudo` line for a root-owned helper, the
  coordinator's commands in [`../design/lab-host.md`](../design/lab-host.md) §10. Its namespace test runs on a GitHub-hosted
  runner (this container's kernel has no netem). PR 512 (draft); reviewed, no blocker, merged into `claude/release-v0` at `621caeaa5`; waits for the coordinator's install on the host. Installed 2026-12-10 at `claude/egress-replace` `2641933f7` (`replace` for the root qdisc: the host's root `fq` refused `add`), reviewed and merged into `claude/release-v0` (EGRESS-REPLACE-REVIEW).
* **Profiles of interest on the egress** (2026-12-10, `claude/profiles-of-interest` from `claude/release-v0`, nothing run on
  the host): `clean-40`, `loss1-40`, `loss3-40`, `burst1-40`, `deep-18`, `far-40`, `policer-10` added to `lab/host/egress-profile`,
  each with the decision it serves and its source in [`../design/lab-host.md`](../design/lab-host.md) §10; each tested in two
  namespaces on a GitHub-hosted runner and its 16 mutants killed (*measured*, the form only, not its effect on a transfer).
  Waits for its review, then the coordinator's install on the host. Reviewed 2026-12-10: `far-40` adds 100 ms to the round trip
  (214-261 ms), not double, and netem's `limit` counts its delay line, so `far-40` and `deep-18` now hold 1 000 and 1 235 packets
  to keep 200 and 800 ms of queue beyond their delay, with a burst check each (PROFILES-OF-INTEREST-FIX); re-reviewed 2026-12-10 (PROFILES-OF-INTEREST-FIX-REVIEW): closed; the equal queue holds for a standing queue of 1 500 B packets, not for a burst from idle (`far-40` keeps 1 000 of 1 500, `clean-40` 684, *measured* in namespaces).
* **A second client off the host** (2026-12-07, T7, part of T6): GitHub-hosted runners send QUIC on UDP 443 (**measured**,
  three jobs, AWS and Azure); the workflow against the lab host built on `claude/net-check` (NET-CHECK-BUILD), its dry run
  green with no host, with what it can never claim: [`docs/design/net-client-actions.md`](../design/net-client-actions.md).
  Reviewed 2026-12-08 (NET-CHECK-BUILD-REVIEW): only `claude/net-check` can read the URL once the environment's branch rule is
  set; one leak fixed (an IPv4 address ending a sentence). UDP 4433/4434 to a far host untested until the owner sets the
  `lab-host` environment's rule, then its secret.
* **The lab host's first results** (2026-12-08; `claude/host-first-run-fix`, `claude/host-t7-publish`,
  `claude/host-exact-4434`, each reviewed with no blocker, merged on `claude/transport-host-results`; rows and reviews in
  `claude/work-ledger:docs/queue/HOST-FIRST-RUN*.md`, `HOST-T7-PUBLISH*.md`, `HOST-EXACT-4434*.md` and their folders).
  Fixtures for all: one small lab host (about 50 Mbit/s up, rootful Docker, host networking unless named), image
  `claude/release-v0` `4c07d34da`; GitHub-hosted runners in US regions, TCP connect 114–197 ms; headless Chromium on
  SwiftShader; `usb_cine` (64 × 512², 8-bit, lossy-sourced) unless named; 3 to 6 rounds a cell. Readings, not rates.
  * *Reached* (**measured**): UDP 4433 by both WebTransport clients and the WebSocket on TCP 4433 (HOST-FIRST-RUN-FIX: 18 of
    18 checks, 64 of 64 frames exact; fill ts 2 958–3 206, wasm 3 420–4 040, ws 2 782–3 021 ms, one region, 143 ms);
    the exact server on UDP and TCP 4434 under the pair, `dbts_b1-q8-g8` with `dbts_b1` (HOST-EXACT-4434: 9 of 9 presses
    painted the HTJ2K frame labelled Lossless, `l` to label 1.2–1.8 s; 9 of 9 with the digest flipped read *Lossless check
    failed* and kept the view; 129 ms). That the exact frame came over 4434 is **derived** from the configuration, not
    logged by the check (its review's S1).
  * *The check's own fault, fixed*: the first run's 15 of 50 frames was the view's 256 MiB window on `dbts_b1`, correct, and
    a run naming no series opened the list page (**derived** from the code by HOST-FIRST-RUN-REVIEW); the check now names a
    series that fits the window.
  * *T7, rootful publish against host networking* (**measured**, HOST-T7-PUBLISH): six interleaved blocks, 54 of 54 checks
    exact on both arms; in the one matched pair (us-east-1, 114 ms) the WebTransport fill is 2 768 against 2 770 ms and the
    first exact picture 1 848 against 1 875 ms; the other blocks' spread follows the runner's RTT, not the arm. No cost of
    rootful publish detectable at this rate; rootless publish, the theory's subject, is not runnable on this host
    ([`../transport/network-mode.md`](../transport/network-mode.md) §7).
  * *The WebSocket beside WebTransport* (T6, reported, not decided): on these clean datacenter paths its fill was no slower
    (host networking, us-east-1: 2 371–2 493 ms against the WebTransport median 2 770; through nginx's 443 in the published
    arm 2 505–3 378, three checks each), a hint that nginx's hop costs the WebSocket something.
  * *What this host can answer*: reachability and exactness from off the host on every transport and both ports; deploy
    modes (host, published, the pair) switched by a job and interleaved; fills of series that fit the window, up to its
    uplink. *What it cannot*: anything above about 50 Mbit/s (the uplink was not shown to bind: `usb_cine` in about 2.5 s is
    at most 54 Mbit/s decoded, **derived**); rootless publish; loss, radio, jitter or a UDP-blocked network (the runners'
    paths are clean datacenter links that send UDP); paint or decode times of a device (software GL); a field failure rate.
  * *What the cellular sitting will* (the owner's phone on its SIM against the lab host; its card section is
    PHONE-HOST-CELLS's, being written): cell T, WebTransport against the WebSocket on the phone's real link (T6); cell D,
    the deliveries on that link (T11); cell J, a press during the fill; then survival's Wi-Fi to cellular and back and the
    migration cell (T8). Data, not a field rate: one phone, one carrier, one place.
* **The exact frame's path, A against C** (T5): C built for a fair race, then the race; theory and the protocol are the
  page above.
* **The transport stacks compared** (moved from the codecs line 2026-12-06): HTJ2K alone over WebTransport against
  HTTP/2 `fetch`, WebSocket and HTTP/3 `fetch` on the link profiles; theory, protocol and results in
  `claude/transport-design:docs/transport/evidence/stacks.md` (theory and a prediction per profile 2026-11-17; §5
  pre-registered the same day: eight arms, fourteen cells through the TUN relay). Built, reviewed, fixed and run
  2026-11-18/19 on `claude/transport-arms` (PR 403; `claude/transport-arms:lab/transport-arms/`,
  `claude/transport-arms:docs/reviews/transport-arms.md`):
  every frame exact; fills tie on clean links; after a 5 s silence the TCP arms are ×1.35–1.70 (**measured**).
  Verdict-reviewed 2026-11-19 (§6.5): §6 reproduced from the rows, CR's H2-fill a miss, ENT unbalanced, AD's fill forms
  struck for a carrier defect, fixed and reviewed the same day. AD re-run 2026-11-19 (§6.6): H3-fill and H2-fill answer
  an ask during a fill faster than WebTransport's TS client (0.50–0.68), a miss below §5.3's ×1.0–2.0. Next: a decision
  page on the stack. One 4-core container, Chromium 157 headless, the TUN relay ≤ 90 Mbit/s, `dbts_b1` HTJ2K, no radio.
* **Host networking for the servers** (T7; [`../transport/network-mode.md`](../transport/network-mode.md), theory
  2026-11-12): host networking for the view and exact servers, since rootless pasta's publish drops at the host what the
  controller reads as congestion, carries no ECN and splits every GSO send; unmeasured, its §6 check owed to a host,
  written by a session that will not run it. *2026-12-08*: rootful publish against host networking from off the host, a
  tie in the one matched pair (above); rootless publish still unmeasured, the lab host runs rootful Docker only.

## PRs

| PR | what | state |
| --- | --- | --- |
| #391 | the transport's design, an inventory | draft |
| #403 | the transport arms (the stacks compared) | draft |
| #473 | asks first: a stream a frame, asks ranked above the fill | draft, held by its rule (T3) |
| #491, #492 | the dial before the metadata; the viewer's code fetched from the list | merged into `claude/release-2026-12-07` (PR 494, waiting for the owner's merge); their own PRs still open (T10) |

## Owed runs

* The real-link round: `claude/device-round-mobile:lab/devices/release_round.sh mobile HOST` (cells D, T, J; dry run only so
  far); the host exists, the round is the cellular sitting's (the owner's phone on its SIM).
* The congestion controller on real links (T1); host networking's §6 check with rootless publish (T7; not on the lab host); a device trace for survival (T8); one
  Safari session (T9).
* On the relay: the ask's wait (T3); the initial window at loaded RTTs (T2); A against C (T5).

## Waits for the owner

* Reinstalling `lab/host/egress-profile` on the lab host once `claude/policer-profile-fix` is merged, before any `policer-10` row runs there.
* The cellular sitting against the lab host (the host exists since 2026-12-08): it unblocks T1, T2, T6, T8, T11. A host
  running rootless podman, for T7's last arm, only if rootless is ever the deploy.
* T10's data cost on a metered link; any wire change (T3, T5).
* A GET path in the product (`claude/transport-design:docs/transport/evidence/stacks.md` §5.5).
* The phone round of 11-11's reading: whether its two failures under `bbr` withdraw it (T1).
* A cellular arm, only if a server the phone reaches over the Internet is in scope.

## Pointers

[`../transport/`](../transport/) (design, conclusions, link conditions and profiles, network mode, upstream drafts),
[`../design/wire.md`](../design/wire.md), [`../WIRE.md`](../WIRE.md), [`../adr/stream-shape.md`](../adr/stream-shape.md),
[`../adr/transport-idle-sessions.md`](../adr/transport-idle-sessions.md), [`../rig-limits.md`](../rig-limits.md),
`lab/scripts/link_impair.py`, `lab/session-survival/`, `claude/demo-network:scripts/demo-network.py`.
