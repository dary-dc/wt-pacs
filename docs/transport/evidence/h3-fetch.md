# Our WebTransport against a stock HTTP/3 server, on the lab host's path (2026-12-10)

The owner's question (2026-12-10): on the lab host's real path, does HTTP/3 delivery from a browser do as well as our
WebTransport? The protocol, its predictions and its rule were fixed before any row in
[`../delivery-prior-art.md`](../delivery-prior-art.md) §8.1 (H3-ARMS-DESIGN, its fix and two reviews); the arms were built on
this branch (H3-HOST-BUILD, reviewed with no blocker). This file is the run: H3-HOST-RUN,
`claude/work-ledger:docs/queue/H3-HOST-RUN.md`.

## What ran

* **W**, the product as deployed on the lab host (`host` mode, no `stats`; the commit HOST-TOOLS-GATHER deployed, as the
  lab host's hold file records it), UDP 4433, `cubic-restart` and a 12 000 B initial window; W′ (`WW` in the rows) the same
  again, the A/A arm. **S**, nginx 1.29.8 with `--with-http_v3_module` from the product's web image, on TCP and UDP 4434, the
  protocol's configuration (`http3_stream_buffer_size 4m`, `quic_gso on`), started and removed by host job
  `20261210-1543-h3-run` (`lab/host/h3.sh 3000 dbts_b1 usb_cine-q8-g8 usb_cine` at `claude/h3-host-data` `030096fae`, the
  reviewed build `1f60ace28` with the AV1 series; its answer on `lab-host/results`).
* **Client**: `lab/net-client/h3.mjs` from `claude/net-check` (`a7d69c202`, `8f3b2bb39`: this branch merged at `68c5dc6f8`),
  Chromium 141.0.7390.37 (Playwright 1.56.1) launched with `--origin-to-force-quic-on=<host>:4434`; `canPlayType` of the
  AV1 MP4 `probably`, so C1e ran.
* **Two runs, 17 rounds each, round 0 dropped**, every cell every round, the arms in `lab/order.mjs`'s Williams order:

| run | net-check run | UTC | runner | TCP connect to the host (5) | checks | void | rounds with `RcvbufErrors` rising |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 48583967427 | 15:46-15:58 | Azure eastus3, `rmem_max` 1 MiB | 128-178 ms | 170 | 0 | 0 |
| 2 | 48587115979 | 16:02-16:14 | Azure eastus2, `rmem_max` 1 MiB | 117-156 ms | 170 | 0 | 0 |

Rows: [`../../../lab/net-client/rows/h3-2026-12-10-run1.txt`](../../../lab/net-client/rows/h3-2026-12-10-run1.txt),
[`-run2.txt`](../../../lab/net-client/rows/h3-2026-12-10-run2.txt); the rule's reading of both,
[`-read.txt`](../../../lab/net-client/rows/h3-2026-12-10-read.txt) (`h3_read.py`, unchanged from the reviewed build).
The host job's answer (`lab-host/results`, `results/20261210-1543-h3-run/`): exit 0, 15:44:46 to 16:35:04 UTC, S serving
from 15:45:01, the container removed at the end; `nginx version: nginx/1.29.8` with `--with-http_v3_module`, image
`wt-pacs-web@sha256:c1b10971…`, the configuration printed verbatim as §8.1 sets it; W's server `wt-pacs-server [--bind <addr>
--websocket]`, quinn 0.11.11. nginx's access log: 1 296 requests over `HTTP/3.0` (1 228 answered 200, 68 answered 206), and
11 over TCP (`HTTP/1.1` 6, `HTTP/2.0` 5): the job's own five checks and the runners' manifest reads from Node before the
browser starts, none timed.
Every S request had a protocol reading of `h3` (Resource Timing; C1e's from the net log: one request a check,
`bytes=0-`, answered whole), and every frame in both arms matched the host's SHA-256 manifest.

## Results (**measured**)

Medians over 16 rounds, ms on the client's clock from the ask on a ready transport (C0: from the dial). S ÷ W − 1 is the
rule's statistic: the median over rounds of each round's ratio, its 95 % bootstrap interval, the noise floor m from the A/A.

| cell | W run 1 / 2 | S run 1 / 2 | S ÷ W − 1, run 1 [95 %] | run 2 [95 %] | verdict |
| --- | --- | --- | --- | --- | --- |
| C0 cold first frame (`dbts_b1` frame 0, 2.1 MB) | 1 385 / 1 329 | 1 136 / 1 087 | −16.9 % [−20.5, −12.7] | −18.1 % [−21.0, −16.2] | **S better** |
| C1f ultrasound fill (467 kB AV1, one GET of the MP4) | 782 / 784 | 643 / 621 | −18.8 % [−19.3, −15.4] | −20.8 % [−24.3, −18.1] | **S better** |
| C1e the same through `<video src>` | 782 / 784 | 637 / 618 | −18.5 % [−20.9, −17.9] | −21.2 % [−24.7, −18.2] | **S better** |
| C1x exact frame (77.6 kB, after 1 s idle) | 451 / 437 | 125 / 120 | −72.3 % [−72.5, −72.2] | −72.4 % [−73.2, −71.8] | **S better** |
| C2r DBT fill (frames 0-15, 34.3 MB, one range) | 6 757 / 6 668 | 6 525 / 6 603 | −3.3 % [−8.3, +1.0] | −1.7 % [−4.2, +5.6] | not decided (run 1), tie (run 2): **not held** |
| C2r frame 0 | 1 149 / 1 152 | 982 / 981 | −13.9 % [−15.0, −12.9] | −13.2 % [−16.6, −11.3] | **S better** |
| C2f DBT fill, 16 GETs at once | 6 757 / 6 668 | 6 517 / 6 537 | −4.0 % [−6.5, +2.7] | −4.0 % [−5.2, +1.1] | not decided, tie: **not held** |
| C2f frame 0 | 1 149 / 1 152 | 1 001 / 970 | −12.4 % [−14.4, −10.3] | −15.0 % [−17.1, −11.8] | **S better** |
| C2a warm ask (`dbts_b1` frame 40, 2.1 MB, after 1 s idle) | 540 / 491 | 493 / 476 | −9.0 % [−15.2, +0.7] | −3.0 % [−7.2, +0.9] | **not decided** |

The A/A (W′ against W): C1f 784 / 776, C1x 451 / 434, C2r 6 673 / 6 497, C2a 502 / 494 ms; floors m 4.3-7.8 %. W's dial
(`new WebTransport` to `ready`) 372 / 354 ms, about three round trips. The DBT fills ran at about 41-42 Mbit/s in both arms
(**derived**: 34.3 MB over 6.5-6.8 s), under the path's ceiling.

## Verdict, by the rule

**Not decided.** The answer needs S to tie or win C1f, C2r (or C2f), C1x and C2a in both runs. S wins C1f and C1x in both,
but the large DBT fill ties in run 2 and is not decided in run 1, in both shapes, and the warm DBT ask is not decided in
either run. **No cell is worse for S.** C0, C1e and both frame-0 readings, which inform without deciding, all favour S by
12-21 %.

## Reading (**theory**, not tested here)

Where the byte count is small next to the path's bandwidth-delay product (about 0.7-0.9 MB at 42 Mbit/s and 130-160 ms),
S is ahead by one to three round trips. Where a transfer lasts many round trips (34 MB, about 45 of them), the two ~~tie~~ are within a few per cent, not a tie by the rule (m1). ~~That is
what a difference in the **congestion window at the start of the transfer** predicts, and the protocol named the causes before
any row:~~
*Corrected 2026-12-10, on review (H3-HOST-RUN-REVIEW B1; H3-HOST-RUN-FIX):* the starting window does not explain this. The run's own rows contradict it for C1f (its bullet
below): both arms start the transfer alike and S's lead builds during it. What builds it is **not known**; the candidates,
each **untested**: nginx sends unpaced where quinn paces (§8.1 *Why nginx*), ACK handling, the slow-start exit. The start
window is shown only in C1x, by construction. The bullets, as first written:

* **C1x**, the largest gap (326 / 317 ms, about 2.5 round trips): W asks on a second session that carried nothing yet
  (a session serves one series, `§8.1 Built`), so 77.6 kB leaves a 12 000 B window in slow start; S asks on the connection
  that has just carried the 467 kB fill, and nginx keeps its CUBIC window through the second of silence. This is the
  "never-used session" deviation H3-HOST-BUILD-REVIEW asked the verdict to name. It measures the product's cold window
  against a warm one, not HTTP/3 against WebTransport.
* ~~**C1f and both frame-0 readings** (140-170 ms, about one round trip): S's connection had already loaded the page (a few
  tens of kB and an RTT sample) while W's session had carried only its CONNECT: the unequal start §8.1 named and kept.~~
  W's first ultrasound frame is no later than S's (243 / 246 ms); W falls behind over the rest of the fill.
  *Corrected 2026-12-10, on review (H3-HOST-RUN-REVIEW B1; H3-HOST-RUN-FIX):* C1f's frame 0 is 16 028 B, more than W's 12 000 B initial window. Had S's
  connection started with a window grown by the page's ~21 kB (`/h3/` 6 805 B, `session.js` 14 005 B), that frame would
  have left in one flight instead of two, about one round trip (115-180 ms) sooner. It ties: S ÷ W − 1 **+0.8 % [+0.5, +1.3]**
  run 1, **+0.2 % [−1.8, +1.2]** run 2 (**measured**, `claude/work-ledger:docs/queue/H3-HOST-RUN-REVIEW/frame0.py`,
  `rederived.txt`). So the two start the transfer alike, and S's 140-160 ms lead builds later in the fill; the frame-0
  readings of C2 (2.1 MB each) are leads within one transfer of the same shape. The cause is one of the untested candidates
  above, not the starting window.
* **C2a** (2.1 MB after 1 s idle), where W's `cubic-restart` drops back to slow start and nginx does not, leans S's way
  (−9.0 %, −3.0 %) inside the floor: the transfer is long enough to grow the window back.
  *Corrected 2026-12-10, on review (H3-HOST-RUN-REVIEW B1; H3-HOST-RUN-FIX):* a candidate only: C2a decides nothing, and the idle restart is untested here.
* **C0** (about 250 ms, two round trips): W's dial adds SETTINGS and CONNECT to the handshake (3.03 round trips,
  `ARCHITECTURE.md`); S's GET rides the handshake.
  *Corrected 2026-12-10, on review (H3-HOST-RUN-REVIEW B1; H3-HOST-RUN-FIX):* C0's gap is W's dial (372 / 354 ms against S's handshake), a cost of the protocol,
  not a setting.

So the run says nothing against the stack or the wire format: the fill of 34 MB is ~~the same~~ within a few per cent in both. ~~It says that, on this
path, our delivery starts every transfer from a smaller window than a stock HTTP/3 server does, and that the price is about
one to three round trips on anything under a megabyte. The levers already named for that are the initial window
(HOST-IW-REAL, `docs/lines/transport.md` T2, the owner's), the restart after a silence and the keep-alive
([`../../levers.md`](../../levers.md), rows "`cubic-restart` after a silence", held, and "Keep-alive", the owner's).~~
*Corrected 2026-12-10, on review (H3-HOST-RUN-REVIEW B1; H3-HOST-RUN-FIX):* it says that, on this path, a stock HTTP/3 server finishes transfers under a megabyte one
to three round trips sooner, and the run does not say why. C1f's tied frame 0 rules out a page-warmed starting window
as the cause there; pacing, ACK handling and the slow-start exit are the untested candidates; C1x's gap is its never-used
session, by construction; C0's is W's dial, a protocol cost. No setting of ours is shown to close the gap, and the run is
no evidence for the initial window (HOST-IW-REAL, `docs/lines/transport.md` T2, the owner's) or the restart after a
silence. *Corrected the same day (m1):* "the same in both" struck for "within a few per cent": by the rule the 34 MB fill is
not held (run 1 not decided, [−8.3, +1.0] %), S's median ahead in all four readings (−1.7 to −4.0 %).

**Against the predictions** (§8.1, written before any row; S ÷ W, runs 1 / 2): C0 ×0.70-0.95, measured 0.83 / 0.82, in;
C2a ×0.85-1.00, 0.91 / 0.97, in; C2r ×1.00-1.10, 0.97 / 0.98, just below; C2f ×0.97-1.10, 0.96 / 0.96, just below;
C1f ×1.00-1.10, 0.81 / 0.79, and C1e ×1.00-1.30, 0.81 / 0.79, **S better than predicted** (~~the warm page connection weighed
more on 467 kB than the prediction allowed~~; *corrected 2026-12-10, on review (B1):* why, untested, C1f's tied frame 0
ruling out the warm start); C1x ×0.90-1.05, 0.28 / 0.28, **far better**, for the never-used session above;
C2r frame 0 ×0.90-1.05, 0.86 / 0.87, below; C2f frame 0 ×1.5-8, 0.88 / 0.85, **the prediction wrong**: frame 0 did not
wait behind the other fifteen streams (the round-robin of §8.1 not seen; why not, untested).

## Fixtures and limits

* **Bytes**: `dbts_b1` (HTJ2K lossless DBT, frames 0-15 34 277 351 B, frame 40 2 123 432 B); `usb_cine` (lossy-sourced
  ultrasound, frame 37 77 593 B; [`../../FIXTURES.md`](../../FIXTURES.md)); its AV1 coding `usb_cine-q8-g8` (466 786 B of
  frames, 472 941 B as MP4, 7 563 B over). The ratios are transport readings on these bytes only, not clinical sizes.
* **Host**: the lab host, 2 vCPU, about 1 GB, both servers up at once; its path's ceiling about 53 Mbit/s UDP each way
  ([`host-ceiling.md`](host-ceiling.md)); nothing here claims past it. **Clients**: two GitHub-hosted `ubuntu-24.04` runners
  (4 vCPU, image 20261129.29.1), both Azure, eastus3 and eastus2: one region family, RTT 117-178 ms by TCP connect. The
  bound of each reading is the link or the windows, not the client (no `RcvbufErrors` rose in any of 340 checks).
* **Never claimed**: a phone, a radio, loss beyond the path's own; migration, 0-RTT; Firefox or Safari; an ask during a
  running fill; several viewers; discovery of HTTP/3 (the browser was forced onto it); the element's decode on a phone.
* *Corrected 2026-12-10, on review (H3-HOST-RUN-REVIEW m2; H3-HOST-RUN-FIX):* **C1e's time spans two clocks**: the net log's last byte against the page's
  stamp at setting `src`. C1e decides nothing.
* **C1e's first frame shown** was recorded in 1 of 32 checks: the harness stops waiting once the whole file is buffered,
  which comes before `loadeddata` in a muted element that is not playing. No verdict depended on it.
* **Two runs, one evening, one region family.** A later run from another region, or at a different hour, may move the
  undecided cells either way.

## For the owner, in plain words

We raced our own way of sending images (WebTransport, the product as deployed on the lab machine) against an ordinary web
server speaking HTTP/3 (nginx, the same one the product ships for its pages), on the real internet path from GitHub's
machines on the US east coast to the lab machine. Both sent exactly the same bytes, every image was checked byte for byte,
and the rule for winning was written down before the first try. ~~For the large breast-tomosynthesis load (34 MB), the two
are equal: about 6.6 seconds either way, the line's speed.~~ For the large breast-tomosynthesis load (34 MB), the two are
within a few per cent, about 6.6 seconds, the line's speed; that is not a tie by the rule, and the ordinary server's
median was slightly ahead every time. For everything small, the ordinary server is quicker by one to
three round trips: the ultrasound clip about 140 ms sooner (0.62-0.64 s against 0.78 s), a single exact ultrasound frame
asked after a pause 0.12 s against 0.44 s, and the first frame of a study about 0.15-0.25 s sooner. By the rule this is
"not decided" overall, because the big load ~~ties~~ is too close to call and so is one warm ask, but nothing was worse for the
ordinary server. ~~The likely reason is not HTTP/3 itself: our connection starts each transfer cautiously (a small starting
window, and it starts small again after a second of silence, and our single-frame ask used a fresh connection), while the
ordinary server's connection is already warmed up. Those are settings of ours that can be changed, and two of them are
already open questions for you (the starting window, and starting over after a pause).~~ Nothing is adopted by this run.

*Corrected 2026-12-10, on review:* the struck explanation was wrong. The first ultrasound frame, bigger than our starting
window, arrived at the same moment from both servers; a warmer start on the ordinary server would have brought it a
round trip sooner. So both start a transfer alike and the gap opens later in it. Why is not known: the ordinary server
does not pace its packets where ours does, and there are other differences in how the two stacks acknowledge and leave
their fast start; none is tested. The single exact frame was slower for us because our test asked it on a connection
that had sent nothing yet, a choice of the test, and a study's first frame partly because our connection takes one more
exchange to open, a cost of the protocol. This run gives no reason to change the starting window or the restart after a
pause.

## The TCP ways: the WebSocket and HTTP/2 against W (TCP-WAYS-RUN, 2026-12-11)

The protocol, predictions and rule are [`../delivery-prior-art.md`](../delivery-prior-art.md) §8.2 *The TCP ways*, fixed before
any row (TCP-WAYS-BUILD, reviewed with no blocker); run by a session that wrote neither, `claude/work-ledger:docs/queue/TCP-WAYS-RUN.md`.

**What ran.** W, W′: `621caeaa5` deployed in `published` mode, no `stats` (job `20261211-0030-tcpw-deploy`), so W's UDP 4433 is
published from Docker's bridge and **WS** dials the transport file's `ws_url`, nginx's TCP 443 to the server's WebSocket;
**H2**: nginx 1.29.8 on TCP 4434 (`h3.sh` at `claude/tcp-ways-data` `8840604d9`), `fetch()` from a second Chromium with
`--disable-quic`. Chromium 141.0.7390.37 headless, Playwright 1.56.1. The host's kernel (job `-0031-tcpw-run1`'s `out.txt`):
`cubic`, `tcp_slow_start_after_idle` 1, `tcp_wmem` 4096 16384 4194304, `default_qdisc` `fq`. Two runs of 17 rounds (round 0
a warm-up), 187 checks each, **none void**: every WS dial through 443 held, every H2 request on `h2`, every frame on its hash,
no `RcvbufErrors` rise. Rows: `lab/net-client/rows/tcp-ways-2026-12-11-run{1,2}.txt`.

| run | net-check | runner | TCP connect | runner `rmem_max` |
| --- | --- | --- | --- | --- |
| 1 | 48682437276 | AWS us-west-2 | 188-198 ms | 4 MiB |
| 2 | 48689019617 | Azure eastus | 146-180 ms | 1 MiB |

**Results** (**measured**; medians of 16 rounds in ms, W first; X ÷ W − 1 by `h3_read.py`, its 95 % interval and floor m):

| reading | W (run 1 / 2) | WS | WS ÷ W − 1 (run 1; run 2) | H2 | H2 ÷ W − 1 (run 1; run 2) | predicted |
| --- | --- | --- | --- | --- | --- | --- |
| T0 C0, cold frame 0 | 2 166 / 1 295 | 2 169 / 1 172 | −2.8 % [−8.3, +0.1] m 3.2; −9.4 % [−11.9, −8.5] m 5.5 | 2 079 / 1 207 | −5.1 % [−7.6, −2.9]; −7.7 % [−9.2, −2.0] | ×0.9-1.1 both: in |
| T1 C1f, the AV1 fill | 1 250 / 751 | 1 180 / 691 | −5.1 % [−6.7, −0.2] m 3.0; −7.2 % [−10.0, −6.2] m 4.2 | 977 / 518 | −22.6 % [−25.9, −20.2]; −30.8 % [−32.6, −24.5] | ×0.75-1.05: WS in; H2 in, then below |
| T1 C1x, the exact frame 1 s after | 700 / 431 | 585 / 347 | −16.0 % [−18.9, −15.0]; −19.4 % [−20.2, −19.0] | 211 / 241 | −69.9 % [−70.8, −69.2]; −44.0 % [−44.5, −43.7] | WS ×0.9-1.1: **missed**, better; H2 ×0.25-0.45: in, then above |
| T2 C2r, 34.3 MB fill | 6 979 / 6 717 | 6 764 / 6 384 | −1.8 % [−3.7, +1.1]; −2.9 % [−7.4, +4.0] | 6 587 / 6 051 | −5.6 % [−8.4, −2.2]; −9.3 % [−12.2, −6.8] | ×0.95-1.10: WS in; H2 just below, then below |
| T2 C2r frame 0 | 1 794 / 1 093 | 1 750 / 938 | −3.8 % [−6.8, −1.1] m 4.6; −12.9 % [−15.4, +5.4] m 8.2 | 1 427 / 772 | −20.8 % [−22.2, −17.9]; −29.0 % [−31.0, −27.0] | WS ×0.9-1.1: in, then below; H2 ×0.80-1.00: below |
| T2 C2a, frame 40 1 s after | 589 / 513 | 801 / 702 | **+35.8 %** [+26.3, +46.8]; **+37.3 %** [+30.7, +43.7] | 1 138 / 812 | **+81.1 %** [+59.7, +96.2]; **+61.2 %** [+51.8, +68.1] | ×1.00-1.40: WS in; H2 **missed**, worse |
| T2 C2a5, frame 40 again 5 s after | 605 / 506 | 1 570 / 969 | **+157.8 %** [+120.7, +180.5] m 20.7; **+94.4 %** [+71.2, +111.4] m 8.8 | 1 654 / 1 106 | **+193.7 %** [+126.8, +224.2]; **+109.0 %** [+98.0, +136.8] | ×1.8-2.8: WS in; H2 above, then in |

W′ ÷ W gave the floors (`h3_read.py`'s m); W's C2a5 equals its C2a (605 against 589 ms, 506 against 513): W keeps its window
through 5 s of silence, ~~as predicted~~.
*Corrected 2026-12-11, on review (TCP-WAYS-RUN-REVIEW m2; TCP-WAYS-RUN-FIX):* as the medians show, in line with the prediction; the rule was not applied to W's C2a5
against its C2a, and W′ ÷ W on C2a5 is −1.2 % [−14.2, +10.0] in run 1.

**Verdict, by the rule** (held only where both runs give it):

* **WS**: **worse** on C2a (+36 %, +37 %) and C2a5 (+158 %, +94 %); **better** on C1x (−16 %, −19 %); C0 and C1f better in run 2
  only, not decided in run 1; the 34.3 MB fill C2r and its frame 0 **not decided** in both (−1.8 %, −2.9 %; intervals across 0).
* **H2**: **worse** on C2a (+81 %, +61 %) and C2a5 (+194 %, +109 %); **better** on C1f (−23 %, −31 %), C1x (−70 %, −44 %) and
  C2r frame 0 (−21 %, −29 %); C2r better in run 2 only; C0 not decided in both.

**What it decides** (T6): on this path the WebSocket through nginx's 443 is **never worse on a fill** ~~(C0, C1f, C2r: tie or
better)~~, and **worse on every ask after a silence**: about +0.2 s at 1 s idle, +0.5-1.0 s at 5 s, the cost theory named
~~(`tcp_slow_start_after_idle` 1 on the host)~~. So, where UDP passes, WebTransport stays the better default for a viewer that
scrolls after a pause; the fallback costs a fill nothing here. The default stays the owner's; nothing is adopted.
*Corrected 2026-12-11, on review (TCP-WAYS-RUN-REVIEW M1, B1; TCP-WAYS-RUN-FIX):* no fill reading is worse in either run and none is decided in both: C1f and C2r
not decided in run 1, C1f better in run 2, C2r not decided in run 2 (no reading is a tie by the rule); C0 is the cold first
frame, the dial inside its clock, not a fill, and is likewise not decided in run 1 and better in run 2. The cost theory names is
TCP's slow start after idle (**theory**), and it is not the host's setting for WS: `tcp_slow_start_after_idle` is per network
namespace and starts at 1 in a new one whatever the host's (Linux `tcp_sk_init()`, quoted in
`claude/work-ledger:docs/queue/TCP-WAYS-RUN-REVIEW/netns-source.txt`); WS's sender, nginx in the `web` container on Docker's
bridge, ran at that default, unprinted; H2's, with `--network host`, under the host's printed 1.

**Reading** (**theory**, not tested here): C2a5's cost is ~~the host's~~ `tcp_slow_start_after_idle` 1 (the protocol predicted a
tie at 0); ~~setting it to 0 on a deployment would be the lever to test for WS, a kernel setting of the host, not of the product.~~
*Corrected 2026-12-11, on review (TCP-WAYS-RUN-REVIEW B1; TCP-WAYS-RUN-FIX):* the setting is per network namespace, so the lever to test is per sender, *theory*:
the `web` container's own `sysctls` for WS (its namespace starts at 1 whatever the host's), the host's for H2; setting the
host's to 0 would leave WS unchanged (*derived* from the kernel source above). A setting of the deployment, not of the product.
WS's C1x lead is the frame's 77.6 kB from a 10-segment window over a fresh TCP connection against W's 12 000 B; H2's C1x
and C1f leads are §8.1's S lead again, now over TCP: nginx's own sending, not HTTP/3, carries it (that S and H2 share it is
**measured**; why is not). Run 1's longer RTT and 5 s idle (several RTOs, more halvings) widen C2a5 against run 2.

**Fixtures and limits**: `dbts_b1` frames 0-15 (34 277 351 B) and frame 40 (2 123 432 B); `usb_cine` frame 37 (77 593 B,
lossy-sourced); `usb_cine-q8-g8` 466 786 B ([`../../FIXTURES.md`](../../FIXTURES.md)). The host's ~53 Mbit/s cap binds every
fill (C2r 34.3 MB in 6.0-7.0 s, 39-45 Mbit/s); two runners in two clouds and regions, one night; 4 vCPU, software GL; the
host 2 vCPU. **Never claimed**: a network that blocks UDP (both TCP arms ran beside a working W), the race (T6's third
option), a phone or a radio, WebSocket over HTTP/2 or HTTP/3, Firefox or Safari, any host kernel setting but those printed.
*Added 2026-12-11, on review (TCP-WAYS-RUN-REVIEW m1; TCP-WAYS-RUN-FIX):* **WS's sender's settings were not printed**: `h3.py`
reads `/proc/sys/net` in the job's process, the host's namespace, while WS's nginx runs in the `web` container's own (found by
TCP-WAYS-RUN-REVIEW, from `deploy/compose.yml` and `lab/host/h3.py`), so the protocol's premise of one kernel TCP for both arms
failed silently; a later TCP-way run prints the `web` container's values too (or runs nginx's 443 on the host's network).
Whether the host's `fq` paces WS's packets after they cross the container's veth is not read (*theory* either way): a reason,
untested, that WS and H2 may differ on C1f beside nginx's own sending.
