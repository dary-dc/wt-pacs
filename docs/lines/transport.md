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
  *Corrected 2026-12-11*: `bbr` is the default since RANKED-ADOPT ([`../adr/stream-shape.md`](../adr/stream-shape.md) §Adopted); on the
  relay's lossy form about half its visits overflow the queue, 4–17 MB lost, from quinn's bandwidth estimate that only rises
  (**measured**, the cause **theory**); the ways out and their plan: [`../transport/bbr-cost.md`](../transport/bbr-cost.md).
  *Corrected 2026-12-11, BBR-COST-FIX (BBR-COST-REVIEW n2)*: 7 of 15 visits an arm (RANKED-LEVERS' AB, PB) and 7 of 20
  (RANKED-ADOPT, today's release), 4.2–19.8 MB lost; the page's recommended rate cap is the bound retired in October
  (`transport-conclusions.md` §1 *A bounded BBR, retired*), so its ranking is now provisional.
  *Added 2026-12-11, CARRIER-COUNT*: on a phone, those lost bytes are billed if the overflow is in the base station's queue
  for that phone: 3GPP counts usage at the core gateway, before the radio, and a QUIC resend is a new packet to it
  (**source**; where the overflow sits **theory**): [`../transport/bbr-cost.md`](../transport/bbr-cost.md) §6.
  *Added 2026-12-11, BBR-FILTER-FIX*: quinn's filter offered every sample (option 3's patch, lab flag `--bbr-every-sample`,
  `claude/bbr-filter-fix`, not merged) does not bound the estimate: new maxima arrive every ~0.4 s and restart its window, the
  run void by its rule, no fewer blow-ups (**measured**, relay, one volume): [`../transport/bbr-cost.md`](../transport/bbr-cost.md) §7.
  *Corrected 2026-12-11, BBR-FILTER-FIX-FIX (review M2)*: the new maxima are measured; that they restart the window and are the
  whole cause is **theory** (the trace logs no round and no app-limited flag; two alternatives named in §7).
  *Added 2026-12-11, BBR-FILTER-FIX-FIX*: the release's `bbr` start, 240 000 B, against 12 000 and 38 400 B: neither smaller start
  helps anywhere or blows up fewer visits; both cost the first picture (90-460 ms) and the exact frame (**measured**, relay, one
  volume, 240 visits): [`../transport/bbr-cost.md`](../transport/bbr-cost.md) §8.
  *Added 2026-12-11, BBR-RATE-SAMPLE*: the sample made as the delivery-rate draft specifies (lab flag `--bbr-delivery-rate`,
  `claude/bbr-rate-sample`, not merged) reads at most 1.15× the link and ends the blow-ups (LOSS 0 of 20 blown, JIT 1 of 20,
  against 16 and 38 of 40), faster on JIT, but costs the first picture and the exact frame 6-11 % (**measured**, relay, one
  volume, 300 visits; why, **theory**): [`../transport/bbr-cost.md`](../transport/bbr-cost.md) §9.
  *Corrected 2026-12-11, BBR-RATE-SAMPLE-FIX (the review's B1)*: "the sample made as the delivery-rate draft specifies … costs"
  read for **this patch** (436801597), which departs from the draft where the cost sits (a later ACK frame acking more of a send
  instant already sampled made no sample); the cost is the patch's, its cause **theory**, two candidates in §9.
  *Added 2026-12-11, BBR-RATE-SAMPLE-FIX*: that departure undone (AR2: every ACK frame samples, 2.5× the early samples) leaves the
  start cost where it was: AR2 ties AR on all six first-picture and exact-frame readings and costs ×1.07-1.13 against the release
  (**measured**, relay, one volume, LOSS and DEEP18 × J1 and X, 60 visits); the release's first over-reading sizing its first
  bursts is the candidate left, **theory**: [`../transport/bbr-cost.md`](../transport/bbr-cost.md) §9.1.
* Initial window quinn's 12 000 B (*corrected 2026-12-11, BBR-FILTER-FIX-FIX*: Cubic's; under the release's `bbr` it is quinn's
  BBR start, 200 × 1 200 = 240 000 B, **source**; measured against 12 000 and 38 400 B in `bbr-cost.md` §8); flow windows quinn's; GSO 24 segments a `sendmsg`; one endpoint (the same table).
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

* **Cubic that skips the cut on a loss classed random, against the release's `bbr`** (2026-12-11, BBR-CUBIC-RANDOM,
  `claude/bbr-cubic-random` from `claude/bbr-cost`; review owed: BBR-CUBIC-RANDOM-REVIEW): the existing lab flag
  `cubic-classify` on ranked streams, relay only. On LOSS it fills in 0.31–0.44 of `cubic-restart`'s time and within 8 % of
  calm `bbr`, losing 0.24–0.33 MB a visit against `bbr`'s 4–15 MB in its blown ones; on DEEP18 it is `cubic-restart`;
  on the ±20 ms jitter form the release's `bbr` lost 4.2–12.4 MB in every visit. Worth a host or phone run by its rule;
  nothing adopted ([`../transport/bbr-cost.md`](../transport/bbr-cost.md) §BBR-CUBIC-RANDOM).
* **The release's `bbr`, option 10, `cubic-restart` and §9's patch on the host's five profiles** (2026-12-12, BBR-HOST-THREE,
  `claude/bbr-host-three`; review owed: BBR-HOST-THREE-REVIEW): on `loss1-40` and `burst1-40` option 10's fill within the
  10 % guard of the release's, two cells worse (×1.32, ×1.36), and no visit losing over 1 MB (0 of 37) where the release did
  in 29 of 38; `cubic-restart` several times slower; under `policer-10` the release and option 10 each lose about three
  quarters of what they send; `deep-18` void (the release overflowed it, against the firm check); nothing adopted
  ([`../transport/bbr-cost.md`](../transport/bbr-cost.md) §BBR-HOST-THREE).
  *Reviewed 2026-12-12 (BBR-HOST-THREE-REVIEW, `docs/queue/BBR-HOST-THREE-REVIEW.md` on `claude/work-ledger` `2fd5d6294`): numbers re-derived equal; two blockers in the reading ("within the 10 % guard" is not the rule's verdict: two cells worse, six undecided; the wire counts leave out sessions without a closing row, so AR against B on `burst1-40` is not read); BBR-HOST-THREE-FIX corrects them.*
  *Corrected 2026-12-12, BBR-HOST-THREE-FIX (B1, B2)*: option 10's time under random loss is, by the rule, worse in two
  cells (`loss1-40` FT ×1.32, `burst1-40` J1 ×1.36) and without a verdict in the other six (five noisy, `burst1-40` F ×1.16
  not decided), none a tie; "0 of 37" and "29 of 38" are sessions over 1 MB with a closing row (with the sessions killed
  open: C 0–14 of 51, B 42–48 of 57).
  *Re-reviewed 2026-12-12 (BBR-HOST-THREE-FIX-REVIEW, `docs/queue/BBR-HOST-THREE-FIX-REVIEW.md` on `claude/work-ledger`): B1, B2, m1, m2, n1 closed; no blocker.*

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
  runner (this container's kernel has no netem). PR 512 (draft); reviewed, no blocker, merged into `claude/release-v0` at `621caeaa5`; waits for the coordinator's install on the host. Installed 2026-12-10 at `claude/egress-replace` `2641933f7` (`replace` for the root qdisc: the host's root `fq` refused `add`), reviewed and merged into `claude/release-v0` (EGRESS-REPLACE-REVIEW). Its test made one run at a time 2026-12-10 (EGRESS-TEST-ONE-RUN, `claude/egress-test-one-run`; reviewed, no blocker, merged into `claude/release-v0` at `e3c7109dd`, EGRESS-TEST-ONE-RUN-REVIEW): a second run refused by name (a `flock` under `/run`), a run refused while the helper's pid file exists, the namespaces printed on any failure; each change killed by its mutant on a GitHub-hosted runner (`claude/work-ledger:docs/queue/EGRESS-TEST-ONE-RUN.md`).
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
