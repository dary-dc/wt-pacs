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

## HTTP/2 beside HTTP/3, under two controllers (H2-ARM-RUN, 2026-12-11; the four profiles twice; the extension below, H2-ARM-EXT 2026-12-12)

The protocol is [`../delivery-prior-art.md`](../delivery-prior-art.md) §8.1.1 (H2-ARM-DESIGN, its fix and reviews; built by
H2-ARM-BUILD, reviewed with no blocker). The run's record is `claude/work-ledger:docs/queue/H2-ARM-RUN.md`. *Corrected 2026-12-11 21:40*: the
afternoon's text said `clean-40` and `far-40` had one run, `clean-40`'s void, after the job runner stopped answering (it had been
stopped for the owner's phone sitting, not hung). The evening's resume ran group A again: every profile now has two runs that
pass SC1-SC6. Run 1 of group A is two jobs: `far-40` from A1b, `clean-40` from A1d.

### What ran

* **W** the release as `claude/release-v0` `54d92c0b6` carries it (ranked streams, `bbr` the default since RANKED-ADOPT), deployed
  `host` without `stats` (job `20261211-1223-h2r-deploy`); its cubic and stock blocks run `--congestion cubic-restart`, its bbr
  blocks `--congestion bbr`. **S** nginx 1.29.8 (QUIC, CUBIC only), **H** the same nginx over HTTP/2 on TCP 4434, **H′** (HH) H again.
  The host: `tcp_congestion_control cubic`, `tcp_wmem` max 4 194 304 B, `tcp_no_ssthresh_metrics_save 1`, root qdisc `fq`, BBR
  available; S's first flight 3 817-3 818 B. H's bbr blocks by the helper's `route-bbr` (installed from `aa24a713a`).
* **Jobs**: `lab/host/h2.sh` at `claude/h2-arm-data` (`claude/h3-host-data`'s AV1 MP4 with this branch merged), group A
  `warm_s=240 clean-40=260 far-40=150`, group B `warm_s=240 loss1-40=200 loss3-40=320`, series `dbts_b1 usb_cine-q8-g8 usb_cine`.
  **Client**: `h3.mjs` cells K0-K3 from `claude/net-check`, Chromium 141.0.7390.37, the runner's `tcp_rmem` max 33 554 432 B, H's
  HTTP/2 windows 6 291 456 B (stream) and 15 728 640 B (connection): SC6's floor of 2.6 MB holds on every side.

| job | group, run | net-check run | runner | checks | read |
| --- | --- | --- | --- | --- | --- |
| `20261211-1226-h2r-a1` | A, — | 48782481337 | AWS us-west-2 | 642 | **lost**: results withheld (over 1 MiB); K1 void (the MP4 absent) |
| `20261211-1305-h2r-a1b` | A, 1 | 48788775150 | Azure westus | 660 | `far-40` passes SC1-SC6; `clean-40` **fails SC3** (below) |
| `20261211-1359-h2r-b1b` | B, 1 | 48797678229 | Azure centralus | 475 | both segments pass SC1-SC6 |
| `20261211-1445-h2r-a2` | A, 2 | 48805942816 | — | 814 | **lost**: results withheld ("a global address") |
| `20261211-1533-h2r-b2` | B, 2 | 48815091336 | AWS us-east-1 | 586 | both segments pass SC1-SC6 |
| `20261211-1619-h2r-a2b` | A, 2 | 48823773041 | Azure centralus | 1 176 | **void**: cut at 16:47 when the host was stopped for the owner's phone sitting |
| `20261211-2001-h2r-a2c` | A, 2 | 48864431532 | Azure eastus | 610 | both segments pass SC1-SC6 |
| `20261211-2048-h2r-a1c` | A, 1 | 48872562650 | — | 0 | **void**: the ask ran before the job's server was up; nothing measured |
| `20261211-2057-h2r-a1d` | A, 1 | 48873803476 | Azure eastus | 433 | `clean-40` passes SC1-SC6; the job then stopped at `far-40`'s guard: a second peer address (an outside scanner on TCP 4434, after `clean-40` ended), so run 1's `far-40` is A1b's |

Each loss was a harness fault, fixed on this branch with a test that fails on its mutant before the next job: the results over
1 MiB (H's sockets sampled every 1 s, the runner's only, and the access log's first six fields), the MP4 (the jobs moved to the data
branch), the address (nginx's error-log tail written with `<addr>`). **SC3 in A1's `clean-40`**: 10 samples in its first bbr block's
first 10 s showed a runner socket on `cubic`. It was not an H check's: none ran then (S and W did). It was `h3.mjs`'s own Node
`fetch` of `segment.json`, kept alive from the cubic block across the switch. By the rule the segment is void. Since then each poll
has its own connection (`freshJson`, a test counting connections). Rows and job files:
[`../../../lab/net-client/rows/h2-2026-12-11/`](../../../lab/net-client/rows/h2-2026-12-11/).

### Results (**measured**; medians in ms, cubic blocks, then bbr)

| profile, run | H minrtt | K0 S / H | K1 S / H / H′ / W | K2 last S / H / W | K2 stall S / H | K1 bbr: S / H / W |
| --- | --- | --- | --- | --- | --- | --- |
| `loss1-40`, 1 | 139 | 298 / 429 | 1 567 / 997 / 1 661 / 1 104 | 2 883 / 2 008 / 5 867 | 1 896 / 1 136 | 1 187 / 901 / 554 |
| `loss1-40`, 2 | 113 | 235 / 348 | 1 219 / 992 / 932 / 1 017 | 5 720 / 3 986 / 3 468 | 3 871 / 3 492 | 1 912 / 742 / 558 |
| `loss3-40`, 1 | 142 | 291 / 441 | 8 105 / 1 783 / 1 334 / 4 219 | 16 847 / 10 665 / 9 742 | 15 962 / 10 227 | 7 032 / 1 054 / 534 |
| `loss3-40`, 2 | 113 | 237 / 370 | 6 164 / 1 944 / 1 809 / 1 961 | 15 419 / 10 555 / 11 781 | 13 929 / 10 227 | 5 766 / 865 / 514 |
| `far-40`, 1 (A1b) | 273 | 557 / 828 | 1 420 / 1 137 / 1 138 / 1 794 | 1 968 / 1 499 / 2 211 | 1 336 / 943 | 1 418 / 1 467 / 1 140 |
| `far-40`, 2 | 215 | 450 / 654 | 1 129 / 901 / 899 / 1 395 | 1 560 / 1 217 / 1 771 | 925 / 709 | 1 163 / 1 155 / 567 |
| `clean-40`, 1 (A1d) | 115 | 242 / 354 | 676 / 503 / 498 / 754 | 858 / 709 / 980 | 396 / 263 | 636 / 635 / 431 |
| `clean-40`, 2 | 115 | 243 / 356 | 631 / 508 / 498 / 775 | 866 / 711 / 995 | 399 / 268 | 624 / 603 / 393 |
| `clean-40`, A1b, **void (SC3)** | 173 | 355 / 532 | 918 / 735 / 738 / 1 164 | 1 267 / 1 028 / 1 416 | 727 / 541 | 941 / 882 / 877 |

n is 5-9 rounds an arm in cubic blocks and 5-14 in bbr blocks: the loss rounds ran longer than the protocol's estimate (48-78 s),
so fewer than its 8 rounds landed in some blocks. The full table, every kind and n: `claude/work-ledger:docs/queue/H2-ARM-RUN/medians.txt`
(group B, A1b) and `medians-group-a.txt` (A1d, A2c).

### By the rule

* **Setup checks** (§8.1.1): every segment of B1, B2 and A1's `far-40` passes SC1-SC6. SC2: H's cold GET is one round trip
  longer than S's, as theory fixes (K0's median H − S 113-271 ms, within each segment's H `minrtt` of 113-273 ms). SC5: H's K1 under bbr is ×0.45-0.59 of
  cubic in `loss3-40`. SC4's drop shares are in their bands.
  *Corrected 2026-12-11 22:03 (H2-ARM-RUN-FIX, m1, n1, M1; the text above kept):* every segment that counts passes SC1-SC6: B1's and B2's, A1b's `far-40`,
  A1d's `clean-40` and both of A2c's. SC5 by §8.1.1's statistic (each ÷ S of its round, the ratio of the medians) is ×0.55 (B1) and
  ×0.34 (B2); the ×0.45-0.59 above is the raw medians' ratio. Both pass ×0.7. netem's drop share in every segment (**derived**, the
  helper's `show` counters, `job-*/seg-*-qdisc.txt`): `loss1-40` 1.13 and 0.83 %, `loss3-40` 2.35 and 2.41 %, `far-40` 0 and 0 %,
  and **`clean-40` 13.69 % (A1b, void), 12.28 % (A1d), 12.09 % (A2c)**. `clean-40` has no random loss, so these are drops at
  netem's 667-packet queue (`limit 667`; `far-40`'s is 1 000). Which checks took them is not read: a 467 kB K1 is about 320 packets,
  under the queue, so K3's 34 MB fills are the likelier source (**theory**). No setup check reads `clean-40`'s drops, so nothing voids.
* **Verdicts held in both runs** (`read-group-b.json`; W ÷ S and W ÷ H by `w_ratios.py`, the review's m1): none says better or
  worse. In `loss1-40` K0 H ÷ S, K2 H ÷ S (last frame and stall), K1 and K2 W bbr ÷ cubic and K1 W ÷ S are **tie**; everything
  else is **not decided**. **The floor makes "tie" here an artefact.** The rule's floor m is the larger end of K1's H′ ÷ H interval.
  Under loss that interval is wide: m = 1.54 and 2.05 in `loss1-40`, 0.53 and 1.36 in `loss3-40` (`far-40`: 0.02). So a reading
  within ×2-3 of S is a "tie", even K0's firm ×1.45. The rule as written cannot decide anything under loss on 5-9 rounds.
  *Corrected 2026-12-11 22:03 (H2-ARM-RUN-FIX, B1; the text above kept):* `h2_read.py` judged each bbr ÷ cubic with that K1 H′ ÷ H floor; §8.1.1 makes S's own
  bbr ÷ cubic of the same reading its floor. Read again with it (`read-group-b.json`, `w_ratios.py` unchanged): `loss1-40` K2 last
  W bbr ÷ cubic falls from tie to **not decided**, and so do `loss1-40` K0 and K1 H bbr ÷ cubic and `loss3-40` K0 H bbr ÷ cubic,
  ties held before. `loss1-40` K1 W bbr ÷ cubic stays a tie (S's floor 1.15 and 2.41). Still nothing better or worse.
* **Group A, held in both runs** (`read-clean-40.json`, `read-far-40.json`; W by `w_ratios.py`, `read-*-w.txt`). The floor is
  small here (m 0.22-0.41 clean, 0.02-0.04 far), so the rule decides. `far-40`: K0 H ÷ S **H worse** (+47-49 %, prediction
  ×1.3-1.5); K1 H ÷ S **H better** (−20 %, prediction ×0.90-1.20: past its lower end); K1 H bbr ÷ cubic **H bbr worse** (+24-29 %,
  prediction ×0.85-1.10); K1 W bbr ÷ cubic **W bbr better** (−37 %, −61 %); K2 stall H bbr ÷ cubic **H bbr better**; W ÷ S
  **W worse** on K1 (+24-26 %) and K2 last (+11-12 %), W ÷ H **W worse** on K1 (+55-57 %). `clean-40`: K0 H ÷ S **H worse** (+46 %);
  K1 S-stock ÷ S **S-stock worse** (+61-70 %); K2 stall H bbr ÷ cubic **H bbr better**; K2 last, K3 and K3's first frame H ÷ S and
  W ÷ S **tie**; K1 W bbr ÷ cubic better in run 2 only (−48 %; run 1 −39 % under a floor of 0.41), so not decided.
  *Corrected 2026-12-11 22:03 (H2-ARM-RUN-FIX, B1; the text above kept):* the bbr ÷ cubic readings above were judged with K1's H′ ÷ H floor (0.22-0.41 clean),
  not the floor §8.1.1 names, S's own bbr ÷ cubic of the same reading (0.02-0.09 clean, up to 0.95 far). Read again with it
  (`read-clean-40.json`, `read-far-40.json`; W ÷ S and W ÷ H unchanged): `clean-40` K1 W bbr ÷ cubic **W bbr better** in both runs
  (−39 % [−49, −16], floor 0.09; −49 % [−55, −45], floor 0.04); `clean-40` K3 H bbr ÷ cubic **H bbr worse** in both (+6.4 % [+2.3,
  +7.6], floor 0.02; +4.5 % [+2.8, +8.0], floor 0.024): BBR's 34 MB fill a few percent slower for HTTP/2 at the cap; `far-40` K2 stall
  H bbr ÷ cubic **not decided** (run 1 −88 % [−100, −84] against S's own [−4, +95]); `clean-40`'s stall verdict stands (H bbr better).
  Held ties that fall to not decided: `clean-40` K0, K2 last and K3 frame 0 H bbr ÷ cubic, K3 W bbr ÷ cubic, and K2 last S-stock ÷ S
  (floored now by W's own stock ÷ cubic, 0.06; §8.1.1's correction). `far-40` K1 H bbr worse and W bbr better, and `clean-40` K1
  S-stock worse, stand.

### Reading (**theory**, not tested here)

* **What is firm**: HTTP/2's extra round trip on a cold connection, in every profile, as predicted.
* **Without loss, our WebTransport under `cubic-restart` is the slowest arm on one and sixteen files** (W ÷ H +55 % on K1 at
  `far-40`), and under `bbr` the fastest (K1 431/393 ms clean, 567 ms far, against H's 603-1 155). Theory, not tested here: the
  release defaults to `bbr`, so the cubic blocks measure a configuration the product no longer ships; why W's CUBIC is slower than
  nginx's and the kernel's on a clean link is SMALL-XFER-CAUSE's question.
  *Corrected 2026-12-11 22:03 (H2-ARM-RUN-FIX, M1; the text above kept):* "without loss" holds for `far-40` only: `clean-40` dropped 12-14 % of its packets at
  netem's queue (§By the rule). The `far-40` reading stands; on `clean-40` the arms ran through those queue drops.
* **BBR made HTTP/2 slower on `far-40`'s K1** (+24-29 %) while it removed K2's stall: theory, unchecked, is BBR's startup probing
  on a 215-273 ms path where CUBIC's initial window already fills the 1 MB file in fewer round trips.
  *Corrected 2026-12-11 22:03 (H2-ARM-RUN-FIX, B1; the text above kept):* "while it removed K2's stall" is not decided on `far-40` by the rule (run 1's S moved
  up to +95 % on its own); on `clean-40` it holds.
* **Under random loss S is the slow one.** It is nginx's QUIC CUBIC, the only controller it has, slower than the kernel's CUBIC by
  ×1.2-4.5 on K1 and ×1.4-1.6 on K2 in cubic blocks. In bbr blocks S keeps CUBIC while H and W take BBR, so S falls further behind.
  This is the stacks' loss recovery, not the protocol: §8.1.1 says so before any row, and nothing here tests why nginx's recovery is
  slower (its unpaced sends and the resend order of §*Correction, K2* are candidates).
* **BBR is the larger lever.** In `loss3-40` it takes H's K1 from 1.8-1.9 s to 0.87-1.05 s and W's from 2.0-4.2 s to 0.51-0.53 s.
  W under `bbr` is the fastest arm under loss in every block that has it. That agrees with the relay's 12-19× (W) and the release's
  default since RANKED-ADOPT.
* **K2's stall is slow start as well as recovery** (H2-ARM-BUILD-REVIEW's M2): `clean-40` (void) has 541-727 ms of stall at no
  loss, so the loss profiles' H ÷ S includes it. H's stall under bbr is near 0 clean and 0.3-0.9 s under loss.
  *Corrected 2026-12-11 22:03 (H2-ARM-RUN-FIX, m1; the text above kept):* 541-727 ms is the void segment's (A1b); the two runs that count have S 396-399 ms and
  H 263-268 ms of stall in `clean-40`, whose 12-14 % queue drops (§By the rule) are not "no loss".

### Fixtures and limits

`usb_cine` (64 lossless frames, **lossy-sourced**: a function check, not a measurement of ultrasound bytes), its AV1 MP4
`usb_cine-q8-g8`, and `dbts_b1` (K3, ran only in the void `clean-40`); one lab host of about 53 Mbit/s with two CPUs, each profile
under its cap; three GitHub-hosted runners (Azure centralus, AWS us-east-1, Azure westus; 4 vCPU, headless Chromium 141, software
decode); netem, not a radio; one afternoon and evening. Not run: the extension (`burst1-40`, `policer-10`,
`deep-18`, none: H2-ARM-EXT), and K3 outside `clean-40`. Group A's two runs both landed on Azure eastus
(A1d, A2c) or westus (A1b): one cloud's paths. Never claimed: §8.1.1's list.
*Corrected 2026-12-11 22:03 (H2-ARM-RUN-FIX, m1; the text above kept): `dbts_b1` ran K3 in A1d's and A2c's `clean-40` (as well as the void A1b's); the runners
were four: Azure westus (A1b), Azure eastus (A1d, A2c), Azure centralus (B1), AWS us-east-1 (B2); `clean-40` dropped 12-14 % of its
packets at netem's queue.*

### For the owner, in plain words

We raced HTTP/2 against HTTP/3 from the same ordinary web server on the lab machine, and our own WebTransport beside both, over
two simulated lossy links (1 % and 3 % random loss at 40 Mbit/s), each twice. Then we switched each server's sending method between
CUBIC and BBR. In the evening the clean link and the long-delay link (40 Mbit/s, no loss) were run again, so every link now has
two usable runs. (The afternoon's text said the machine needed someone to look at it; it had only been paused for your phone
sitting.)

What we can say: HTTP/2 always pays one extra round trip to open a connection, exactly as theory says. Under loss, HTTP/3 from
this server was the slowest of the three, sometimes four times slower than HTTP/2 on the same files. That is not HTTP/3 itself: this
server's HTTP/3 has only one sending method (CUBIC), and it recovers from losses worse than the operating system's TCP. The biggest
effect by far was the sending method. With BBR, both HTTP/2 and our WebTransport got about two times faster on one file and seven to over ten times faster on sixteen files under 3 % loss, and
our WebTransport with BBR, which the release now uses by default, was the fastest of all. The pre-agreed statistical rule calls
nothing better or worse, because the same server measured twice varied too much under loss to tell differences of less than about
two to three times. Without loss the rule does decide: HTTP/2 is about 20 % faster than this server's HTTP/3 on one file over the
long-delay link, and our WebTransport is the slowest arm when it runs CUBIC (about 25 % slower than HTTP/3, 55 % slower than
HTTP/2) but the fastest when it runs BBR, which is what the release ships. Nothing is adopted and nothing needs your decision.

*Corrected 2026-12-11 22:03 (H2-ARM-RUN-FIX; the paragraphs above kept):* one part of the scoring was not done the way we agreed in advance. When we compare a server
running BBR against the same server running CUBIC, the agreed yardstick for "is this difference real" is how much the untouched
HTTP/3 server drifted between those same two periods; the reading program used another, wider one. With the agreed yardstick:
our WebTransport with BBR is clearly faster than with CUBIC on the clean link too (39-49 % on one file), not only on the long-delay
one; HTTP/2 with BBR is a few percent slower than with CUBIC on the big 34 MB download (+4.5 to +6.4 %); and "BBR removes HTTP/2's
pauses on the long-delay link" is no longer proven, because in one run the HTTP/3 server's own pauses varied by up to 95 %. Several
results called "no difference" become "can't tell". Also, the "clean" simulated link was not lossless: its queue overflowed and
dropped about one packet in eight, most likely during the big download; only the long-delay link was truly loss-free. Nothing is
adopted and nothing needs your decision.

### The extension: `burst1-40` and `policer-10` (H2-ARM-EXT, 2026-12-12)

The same protocol (§8.1.1), harness, setup checks and reader (`h2_read.py` at `7c1e78354`, H2-ARM-RUN-FIX's floors); W the
release `54d92c0b6` deployed `host` without `stats` (job `20261211-2210-h2x-deploy`), put back to `621caeaa5` host with `stats`
afterwards (`20261212-0157-h2x-back`). `deep-18` and none were not in the row. The record is
`claude/work-ledger:docs/queue/H2-ARM-EXT.md`; rows, job files and reads under
[`../../../lab/net-client/rows/h2-2026-12-11/`](../../../lab/net-client/rows/h2-2026-12-11/) (`c1`, `c2`, `d1`, `d2`, `e2`).

| job | what | net-check run | runner | read |
| --- | --- | --- | --- | --- |
| `20261211-2212-h2x-c1` | `burst1-40=300 policer-10=240`, run 1 | 48886941870 | AWS us-west-2 | `burst1-40` passes SC1-SC6: run 1. `policer-10` n = 1 a kind: kept as record |
| `20261211-2258-h2x-c2` | the same, run 2 | 48894063076 | AWS us-west-2 | `burst1-40` **void, SC4** (below); `policer-10` n 1-3: kept as record |
| `20261211-2345-h2x-d1` | `policer-10=700`, run 1 | 48900657764 | Azure centralus | passes SC1-SC6 |
| `20261212-0037-h2x-d2` | `policer-10=700`, run 2 | 48907334243 | AWS us-east-1 | passes SC1-SC6 |
| `20261212-0130-h2x-e2` | `burst1-40=300`, run 2 again | 48913451239 | AWS us-west-2 | passes SC1-SC6 |

*Corrected 2026-12-12 02:14 UTC (H2-ARM-EXT-FIX, the review's m1; the table kept):* "passes SC1-SC6" reads **SC1-SC4 and SC6**.
SC5 is read in `loss3-40` (§8.1.1), which none of these jobs ran, so it is not readable in the extension.

**Why the extra jobs.** Under `policer-10` a round takes 3-4 min (W's K1 30-80 s, its K2 up to 120 s), so C1's 240 s blocks held
about one round each; the policer ran again alone with 700 s blocks (4-8 rounds a kind). **C2's `burst1-40` failed SC4**: netem
dropped 6.2 % of its packets (band 0.5-2 %; C1 0.78 %, E2 0.75 %). The cause is the client: `h3.mjs` runs K3 when its
`segment.json` poll comes back unread, and two polls failed under the profile's loss, so two 34 MB fills ran in the segment
(W in a bbr block, 12 s; H in a cubic block, 113 s) and overflowed netem's 667-packet queue. Fixed on this branch (`9ce84d690`:
no K3 once the job has announced a segment, a test its mutant fails); the fix is **not** on `claude/net-check`, whose merge this
row's session was not allowed to push, so D1, D2 and E2 ran the old client: no K3 check ran inside any of their blocks (each
read checked).

**Results** (**measured**; medians in ms, cubic blocks, then bbr):

| profile, run | H minrtt | K0 S / H | K1 S / H / H′ / W | K2 last S / H / W | K2 stall S / H | K1 bbr: S / H / W | K2 stall bbr: S / H |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `burst1-40`, 1 (C1) | 190 | 391 / 585 | 1 157 / 964 / 982 / 1 406 | 1 589 / 1 377 / 1 757 | 1 012 / 978 | 1 046 / 1 194 / 756 | 1 075 / 238 |
| `burst1-40`, 2 (E2) | 189 | 385 / 600 | 1 163 / 986 / 962 / 1 344 | 1 584 / 1 518 / 1 782 | 976 / 996 | 1 179 / 1 132 / 720 | 887 / 354 |
| `policer-10`, 1 (D1) | 145 | 289 / 459 | 4 914 / 1 831 / 2 073 / 38 059 | 23 510 / 4 384 / 106 735 | 22 176 / 3 575 | 5 170 / 895 / 10 335 | 21 537 / 749 |
| `policer-10`, 2 (D2) | 113 | 237 / 347 | 3 727 / 1 532 / 1 732 / 32 960 | 20 681 / 4 209 / 87 699 | 19 193 / 3 789 | 4 044 / 784 / 32 276 | 20 588 / 781 |

n is 10-16 rounds an arm and kind in `burst1-40`, 4-8 in `policer-10`. netem's drop share (**derived**, `seg-*-qdisc.txt`):
`burst1-40` 0.78 and 0.75 %; `policer-10` 41.3 and 41.1 % (the 32 kB bucket's drops, counted at netem, its parent).

*Corrected 2026-12-12 02:14 UTC (H2-ARM-EXT-FIX, B1 and m2; the table kept):* §8.1.1: "A check past 90 s is void, with that
reason." W's K2 last in `policer-10`'s cubic blocks is 104.3, 106.1, 110.0 and 107.4 s in D1, every counted round void, and 85.5,
87.1, 87.7, 88.9 and 91.1 s in D2, one void: the 106 735 and 87 699 above are readings the rule does not count. The policer's n is
4-6 rounds a kind in cubic blocks (D1 4, D2 5-6) and 5-7 in bbr blocks, against the 8 §8.1.1 pre-registers.

**By the rule, held in both runs** (`read-burst1-40.json`, `read-policer-10.json`; W ÷ S and W ÷ H by `w_ratios.py`,
`read-policer-10-w.txt`):

* `burst1-40` (floor m 0.25 and 0.04): K0 H ÷ S **H worse** (+50 %, +56 %; predicted ×1.3-1.7); K1 W bbr ÷ cubic **W bbr better**
  (−45 %, −49 %); K2 stall H bbr ÷ cubic **H bbr better** (−84 %, −77 %). Everything else not decided or tie in one run only, among
  them K1 H ÷ S (−16 % both, predicted ×0.80-1.25) and K1 W ÷ S (+16 % worse in run 2, not decided in run 1). Predicted and missed:
  K2's stall "H's ×2 or more of S's" (measured ×0.97 and ×1.02, the medians); K1 H bbr ÷ cubic ×0.4-0.9 (measured +32 % and +13 %,
  not decided).
* `policer-10` (floor m 0.18 and 0.19): K0 H ÷ S **H worse** (+59 %, +48 %; predicted ×1.3-1.6); K1 H ÷ S **H better** (−63 %,
  −57 %; predicted ×0.80-1.30: missed, H is more than twice as fast); K2 last and stall H ÷ S **H better** (−81 % and −79 %; −84 % and
  −81 %); K2 last and stall H bbr ÷ cubic **H bbr better** (−66 %, −64 %; −81 %, −79 %); **W ÷ S worse** on K1 (×7.8, ×8.7) and K2
  last (×4.6, ×4.4); **W ÷ H worse** on K1 (×21, ×22) and K2 last (×25, ×21). *Corrected 2026-12-23 (POLICER-BUNDLES; the readings kept)*: W's
are the profile's, not a strictly limited line's: `policer-10` drops all but two datagrams of each of W's bundles, which a policer
on arrival does not; there W is faster than H (§Bundles behind the host's policer). K1 W bbr ÷ cubic not decided (−70 % and −17 %, wide
  intervals on 4-5 rounds), and so H's K1 bbr ÷ cubic (−56 %, −56 %, against S's own A/A up to 0.64).

*Corrected 2026-12-12 02:14 UTC (H2-ARM-EXT-FIX; the list above kept).* Read again with `h2_read.py` at `623ed69c6`, which applies
§8.1.1's 90 s void and §8.1's void share ("an arm with more than 2 of 16 rounds void has no verdict": more than an eighth of an
arm's rounds in a kind of block), and `w_ratios.py` with the same share (`read-policer-10.json`, `read-policer-10-w.txt` at
`5f935eb24`). No held verdict of `burst1-40`, or of H2-ARM-RUN's four profiles, moves.

* **K2 last W ÷ S and W ÷ H under `policer-10` have no verdict** (B1): D1 has no W reading under 90 s, D2 one of five void. The
  ×4.6, ×4.4 and ×25, ×21 above are not verdicts. Kept as a reading (**measured**): W did not deliver `usb_cine`'s sixteen frames
  (1.24 MB) within 90 s in any D1 cubic round, where S took a median 23.5 s and H 4.4 s. K1's W ÷ S and W ÷ H stand (W's K1 31-54 s
  in cubic blocks, none void).
* **K1 W bbr ÷ cubic has no verdict** by the void share, not "not decided" (M1): W's K1 in bbr blocks lost 2 of 7 checks in D1 and 1
  of 5 in D2 (1 of 2 in each of C1's and C2's record segments), each "FrameTimeoutError: timeout waiting for frame 37: no byte for
  15000 ms", a harness limit §8.1's void list does not name. The checks missing are the slow ones, so the kept medians (10.3 s D1,
  32.3 s D2) are **censored** low, not a sample. The kept checks fall in two clusters (**measured**): 2.3, 2.4, 3.1, 8.9 and 10.3 s;
  20.9, 62.1, 66.6 and 66.9 s. D2's K2 last W bbr ÷ cubic has no verdict for the same share on its cubic side.
* **Two verdicts on the floor's edge** (m2): D1's K2 last and K2 stall H bbr ÷ cubic hold by 0.007 and 0.010 (interval's upper
  end −0.573 against the floor 0.566; −0.727 against 0.717); D2's by 0.320 and 0.398. Both stand by the rule; counting D1's warm-up
  round, which the protocol discards, moved them to not decided (H2-ARM-EXT-REVIEW, point 3). Every H ÷ S verdict here rests on 4
  (D1) or 5 (D2) ratios.

**Reading (theory, not tested here).** `burst1-40` behaves as `loss1-40` with fewer, longer loss events: W under `bbr` is again the
fastest on one file, and HTTP/2's K2 stall almost vanishes under BBR. `policer-10` is the first profile where our WebTransport is far
behind: a 467 kB file takes W 33-38 s under `cubic-restart` and 10-32 s under `bbr`, against 1.5-1.8 s for HTTP/2 and 3.7-4.9 s for
nginx's HTTP/3, all through the same policer that drops 41 % of the packets offered to it. A token bucket of 32 kB refilled at
10 Mbit/s drops whatever arrives faster than its rate once the bucket is empty; quinn paces at 1.25 × cwnd ÷ srtt (SMALL-XFER-CAUSE's
sources), so a window that grows past the policed rate is cut by drops, and the question is how each stack recovers from losses at
that rate. Linux TCP (SACK, RACK) recovers fastest here, nginx next; that W's recovery is the slow part is a lean, not a finding, and
whether it is quinn's loss detection, its persistent-congestion collapse or our server's credit is untested. W's dial is not the
cause (K0's W dial 1.6 s under the policer, against 0.6 s in `burst1-40`); the K0 W check then runs to its 60 s limit, which costs
host time and voids nothing (W's K0 has no verdict). The release's `bbr` does not rescue it reliably (10 s in D1, 32 s in D2).

*Corrected 2026-12-12 02:14 UTC (H2-ARM-EXT-FIX, M1; the paragraph kept):* "10-32 s under `bbr`" and "10 s in D1, 32 s in D2" are
censored medians. The release's `bbr` took 2.3 to 66.9 s a check on the 467 kB clip and stalled out (15 s without a byte) 3 times in
12; the 33-38 s is W under `cubic-restart`, the controller the release no longer uses. On K2 W under `cubic-restart` passed 90 s in
every D1 round.

**Fixtures and limits.** `usb_cine` (64 frames, lossy-sourced: a function check), `usb_cine-q8-g8` (the 467 kB MP4); `dbts_b1`
served but K3 is not a cell of these profiles; one lab host of about 53 Mbit/s with two CPUs, both profiles under its cap; the four
GitHub-hosted runs that count, three regions (AWS us-west-2 for C1 and E2, Azure centralus for D1, AWS us-east-1 for D2; 4 vCPU,
headless Chromium 141, software decode); netem and a tbf policer, not a radio or a carrier's policer; 4-8 rounds a kind under the policer. Bound: the
profile in every reading (the link), not the host or the client. Never claimed: §8.1.1's list; nothing adopted.

**For the owner, in plain words.** We finished the race on two more simulated links. On a link that loses packets in short bursts
the picture is the one you already have: HTTP/2 costs one extra round trip to open, and our WebTransport with BBR, the release's
default, fetches one file about twice as fast as with the old method. The new result is a link with a traffic policer, the kind of
rate limit some mobile carriers put on a connection (here 10 Mbit/s with a small allowance for bursts). There our WebTransport was
very slow: one 467 kB clip took 33 to 38 seconds, where HTTP/2 from an ordinary web server took under 2 seconds and that server's
HTTP/3 about 4 to 5. BBR helped in one run and not the other. We do not yet know why; the likeliest place is how our transport
library recovers after the policer drops a burst of packets. Nothing is adopted. Worth a decision later: whether a follow-up row should
find the cause, because if real carriers police this way, a phone on such a network would see it.

*Corrected 2026-12-12 02:14 UTC (H2-ARM-EXT-FIX), in plain words:* two of the claims above were stated more strongly than the plan
allows. The plan says a single test that takes longer than 90 seconds does not count, and that a side with more than one test in
eight not counting gets no verdict. With the old congestion method our WebTransport took 104 to 110 seconds to fetch sixteen
ultrasound frames in every round of the first policer run, so "four to twenty-five times slower" on that test is not a verdict:
it was clearly slower (the others took about 4 and 23 seconds), but the plan does not let us put a number on it. And with BBR, the
method the release uses, the 467 kB clip took anywhere from 2 to 67 seconds, and three of twelve tries stopped because nothing
arrived for 15 seconds; those were left out, which made BBR look better than it was. So under a policer the release is not 33 to 38
seconds a clip, it is unpredictable: sometimes 2 seconds, sometimes over a minute, sometimes stuck.

## The policer's cause on the lab relay (POLICER-CAUSE, 2026-12-12)

The question: why our WebTransport collapsed behind `policer-10` (§The extension). The theory, the six candidates and the rule,
committed before any row (and its amendment 1, also before any row), are `lab/policer-cause/rule.md` on `claude/policer-cause`
(`7ca57b7fd`, `2fbddcc81`); the record is `claude/work-ledger:docs/queue/POLICER-CAUSE.md`. Nothing ran on the lab host.

**What ran.** The lab relay (`lab/scripts/link_impair.py`) gained tbf's token bucket on its server-to-client side
(`--police-kbit`, `--police-burst`; a test whose six mutants each fail it). `POL10`: a 120 ms round trip, the host's ~53 Mbit/s
line, the bucket at 10 Mbit/s and 32 kB, as `policer-10`; `SH10`: a 10 Mbit/s shaper with one round trip of queue, the same mean
rate and no policer. The release (`claude/release-v0` `ec48c80dd`) as one server built with `telemetry`, `lab-levers`, the session
log patch and path stats (black holes, blocked frames); arms **AB** `bbr` (the release) and **R** `cubic-restart`, interleaved in
Williams order, 7 rounds each form. The measure is the first picture: frame 0 of `dbts_b1-q8-g8`, **467 835 B**, a fresh session's
first transfer, the size of H2-ARM-EXT's 467 kB clip, timed from the page's navigation with the page fetched beside the relay.

**Results (measured;** medians, ms, 7 visits an arm and form; rows `lab/policer-cause/rows-step1.jsonl` at `0482043e9`, read by `read.py`).

| arm | `POL10` | `SH10` | `POL10` ÷ `SH10` | drops, `POL10` | drops, `SH10` |
| --- | --- | --- | --- | --- | --- |
| AB `bbr` | 1 580 (1 537-1 856) | 1 018 (998-1 337) | ×1.55 | 58 % (55-63), policed | 22 % (9-25), queue overflow |
| R `cubic-restart` | 1 533 (1 382-1 566) | 1 370 (1 337-1 405) | ×1.12 | 20 % (18-24), policed | 24 % (22-25), queue overflow |

The checks theory makes firm held: the relay policed nothing under `SH10` and 1 300-1 700 packets a visit under `POL10`; the bucket's
arithmetic (27 packets of 1 200 B pass a back-to-back burst, a sender paced under the rate loses none) is its test's.

**By the rule: not reproduced**, for either arm (×4 asked; ×1.55 and ×1.12). The relay's policer costs our WebTransport a third more
time under `bbr` and a tenth under `cubic-restart` on the first picture, where the host showed 33-38 s under `cubic-restart` for the
same size. So the rule stops here: no intervention ran, and no candidate is decided.

**Readings (measured,** on visits that were not slow, so they refute nothing for the host's collapse). In 14 `POL10` visits: no
persistent congestion (C3: 0 events), no MTU black hole (C4: 0; one in a longer smoke visit before the rows, the session then at
1 200 B), no flow-control block (C5: 0 frames), no ACK gap over 1 s (C6: 0). BBR lost 58 % of what it sent to the bucket against
Cubic's 20 % (C1's waste, as BBR-HOST-THREE found), and still drew the first picture in 1.6 s. *Corrected 2026-12-12 (POLICER-CAUSE-FIX,
the review's m1)*: under `SH10` the shaper's queue took Cubic's 24 % and BBR's 22 %, so Cubic's 20 % is no cost of the policer: Cubic
loses as much to a plain queue of the same rate; BBR's excess over its 22 % is the policer's.

**What the relay does not have that the host had (theory, the candidates for the difference).** *Corrected 2026-12-12
(POLICER-CAUSE-FIX, closing POLICER-CAUSE-REVIEW's B1): this paragraph first named tbf's 3 kB limit as a queue the relay drops
instead of keeping; it is not a queue for our sends, it is a filter, and it leads the list.* **C7, the leading candidate**: tbf's
`limit 3kb` is a byte cap tested against each send's whole length, and a UDP GSO send (quinn's default, `segmentation_offload: true`;
4.9 datagrams a `sendmsg` in these visits) is one unit until the device, so every send of three or more 1 200 B datagrams is
dropped whole, whatever the bucket holds (*corrected 2026-12-23, POLICER-BUNDLES: true of a bare tbf, not of the host's chain,
where a splitter above netem segments each send and netem hands its datagrams to this fifo together, which keeps two of each:
§Bundles behind the host's policer*; Linux v6.18 `net/sched/sch_tbf.c` `tbf_enqueue`: "if (qdisc_pkt_len(skb) > q->max_size)
{ ... return qdisc_drop(skb, sch, to_free); } ret = qdisc_enqueue(skb, q->qdisc, to_free);", the child "fifo_create_dflt(sch,
&bfifo_qdisc_ops, qopt->limit,", `sch_fifo.c` `bfifo_enqueue`: "if (likely(sch->qstats.backlog + qdisc_pkt_len(skb) <=
READ_ONCE(sch->limit)))"). **Measured on a veth, not the host** (`claude/work-ledger:docs/queue/POLICER-CAUSE-REVIEW/tbf-gso-1212.txt`:
Linux 6.18, that tbf as root, Python senders, the bucket full before each send, 20 trials an arm): a 24-datagram send passed 0 of
480 datagrams, a 3-datagram send 0 of 60, a 2-datagram send 40 of 40, the same 24 sent singly 480 of 480. nginx 1.29.8 batches only
while its queued frames fit the window's room and exceed three packets (`ngx_quic_allow_segmentation`: "if
(qc->congestion.in_flight + bytes >= qc->congestion.window) { return 0; }", "if (bytes > len * 3) { /* require at least ~3 full
packets to batch */ return 1; }"), else it sends one datagram a call: behind a policer, mostly single datagrams, which tbf passes
(**theory**). The relay forwards datagram by datagram and never sees a GSO send, so it could not show C7 (`docs/rig-limits.md`:
GSO through the relay is not admissible). The rule's amendment 2 (`lab/policer-cause/rule.md` on `claude/policer-cause` `672a1aa48`)
adds C7 with its sources. The other differences stand as candidates: the bucket shared by every flow on the host's egress (S, H and
W ran in turn; a tail of one check's flow may empty the bucket for the next); netem as tbf's parent with a 1 000-packet queue; the
host kernel's other UDP paths and its two CPUs; the runner's Chromium 141 (here 158) across a real path with its own jitter; and W's
dial: 1.6 s under `policer-10` on the host (§The extension), which the relay's visits did not time. H2-ARM-EXT's 3 stalls of 15 s
with `bbr` have no counterpart here.

*On the 41 % quoted above (§The extension; the review's m2)*: tc's counters mix units under GSO: `sent` counts segments and
`dropped` counts whole sends (measured on the veth: 540 datagrams lost counted as 40 drops). If C7 holds, the datagrams the host's
policer dropped were far more than 41 % of those offered (**theory**); §The extension's own text is left as written. *Corrected
2026-12-23 (POLICER-BUNDLES)*: on the host's chain the policer sees datagrams (the splitter segments first), so its drops and
netem's count datagrams and the 41 % stands as a share of datagrams; measured on a runner: 560 drops counted for 560 datagrams lost.

**Fixtures and limits.** One DBT view series (`dbts_b1-q8-g8`, 50 frames, 23.2 MB; frame 0 only timed); one container, 4 CPUs,
loopback through a userspace relay on its own CPU; Chromium 158 headless, software decode; tbf's bucket modelled, its queue not; 7
rounds a pair; the bound is the relay's form; no GSO send crosses the relay, so C7 is outside what it can test. Never claimed:
anything about the host, a carrier's policer or a phone.

**Proposed, not queued here:** the confirmation on the lab host with the server's counters on (path stats as
`lab/policer-cause/stats.patch` at `0482043e9`, the controller and loss traces), W alone through `policer-10`, its dial and its first transfer
timed, and a check of the bucket's state when a W check starts; *corrected 2026-12-12 (POLICER-CAUSE-FIX)*: the server a `lab-levers`
build with two arms interleaved, `--segmentation-offload false` against the default, and tc's `-s` counters on the egress read before
and after each check; C7 predicts the single-datagram arm near nginx's HTTP/3 time and the default arm collapsed, with tc's drops far
fewer than the datagrams lost; C1-C6 read there as well.

**For the owner, in plain words.** We built a copy of the lab host's traffic policer into our laboratory link (a rate limit of
10 Mbit/s that throws away whatever arrives faster once its small allowance is used up) and fetched one 467 kB picture through it
fourteen times with the release's two congestion methods, against the same speed delivered gently by a queue. On the lab host the
same size took 33 to 38 seconds with the older method; here it took about one and a half seconds, only 10 to 55 % slower than through
the gentle queue. So the collapse did not come back in the laboratory. *Corrected 2026-12-12 (POLICER-CAUSE-FIX)*: the laboratory copy was missing
one thing, and it may be the whole story. Our server hands the network card up to two dozen packets at a time as one bundle; the
host's limiter checks each bundle against a tiny 3 kB holding area and throws away any bundle bigger than about two packets, even
when it has plenty of allowance left. On a small test network, bundles of three or more never arrived and the same packets sent one
by one all arrived. *Corrected 2026-12-23 (POLICER-BUNDLES)*: on the host's own setup the bundle is cut into packets first, but
they reach the 3 kB holding area all at once, so two of each bundle survive and the rest are thrown away; on a test machine with
the host's own script that alone brings the collapse back (§Bundles behind the host's policer). nginx's HTTP/3 bundles only when
it has room for more than three packets, which behind a limiter is rare, so it mostly sends one at a time and gets through. Our laboratory link passes packets one by one, so it could never show this. Other
differences remain possible (the limiter shared with the other servers' traffic, a real path, an older browser). We also learned
that BBR, the release's method, throws away more than half of what it sends into such a policer; the older method's fifth is no
worse than what it loses to an ordinary queue of the same speed. The slow paths we suspected never triggered. Nothing is adopted.
The next step, if wanted: the same test on the lab host with bundling switched off and on, which would settle it.

## Bundles behind the host's policer (POLICER-BUNDLES, 2026-12-23)

The question (the owner, 2026-12-23): do we really lose to HTTP/2 on a link with a strict rate limit? The protocol,
committed before any row, is `lab/policer-bundles/rule.md` on `claude/policer-bundles` (`0aae0ff12`); the cell `1ada637f7`; the
record `claude/work-ledger:docs/queue/POLICER-BUNDLES.md`. Nothing ran on the lab host or a phone.

**What the host's chain does with a bundle (theory, read before any row).** `lab/host/egress-profile` at `12c6a0093` puts a
splitter above netem and the policer: `tbf rate 10gbit burst $(($(<"/sys/class/net/$dev/mtu") + 64)) limit 1mb`, then `netem
limit 1000`, then `tbf rate 10mbit burst 32kb limit 3kb`. Against Linux v6.18: the splitter segments every send longer than
its burst (`tbf_enqueue`, "if (qdisc_pkt_len(skb) > q->max_size) { if (skb_is_gso(skb) && skb_gso_validate_mac_len(skb,
q->max_size)) return tbf_segment(skb, sch, to_free);"), so §The policer's cause's "dropped whole" is a bare tbf's behaviour, not
the host's; but netem, asked for a packet, first moves every packet already due into its child (`netem_dequeue`: "err =
qdisc_enqueue(skb, q->qdisc, &to_free); … goto tfifo_dequeue;"), and `policer-10` gives netem no delay, so a bundle's datagrams
reach the 3 kB fifo together: two 1 242 B datagrams fit, the rest are dropped whatever the bucket holds.

**What ran.** A GitHub runner (`ubuntu-24.04`, kernel 7.0.0-1020-azure, iproute2 6.1.0, nginx 1.24.0, Playwright 1.56.1's
Chromium), run `51265161571`: two network namespaces on a veth, MTU 1500, 120 ms of round trip on the client's side. Links:
**HOST** the host's `egress-profile apply policer-10` unchanged; **BUNDLE** the policer alone at the root (the review's probe);
**WIRE** the same rate and 32 kB bucket as a policer on arrival with no queue (`matchall action police … conform-exceed drop`
on the client's ingress). *Corrected 2026-12-23 (the review's B1):* this WIRE judged each **bundle** whole, not each packet: a
veth hands a UDP GSO send, and a TCP TSO send, to its peer as one skb, and the police passes or drops an skb as one unit
(**measured**: the probe's `rule hit 562` for `Sent 1473684 bytes 1202 pkt`; `Wb`'s police dropped 8 a visit where the server
lost 80 datagrams). It is named a **bundle policer** below; §A policer that judges each datagram runs the one meant here. Arms: our server (`claude/policer-cause` `5201fcfd1`, `lab-levers`) **Wb** `bbr`, **Wbo** `bbr` with
`--segmentation-offload false`, **Wr** `cubic-restart`, **Wro** `cubic-restart` without offload; **H** nginx over HTTP/2
(`nextHopProtocol` `h2` in every visit); **HH** H again on HOST. Williams order, 8 rounds, 16 arms. The reading: a fresh Chromium's
product `TransportSession` dialling and asking frame 0, or one `fetch` on a fresh connection, from before the dial to the last
byte. Fixture: 467 835 seeded random bytes, frame 0 of `dbts_b1-q8-g8`'s size. Rows, probe and reading:
`lab/policer-bundles/rows/2026-12-23/` on `claude/policer-bundles`
(`7046612c6`). A second run on the same harness (`51268283780`, rows `rows/2026-12-23-run2/` at `dbc9e6b8f`) repeats the setup
check cell for cell and every verdict below (HOST `cubic-restart` 14 039 ms against 1 148 without offload and 1 892 for HTTP/2;
BUNDLE `bbr` 8 of 8 visits failed again; WIRE W 907-1 151 ms against HTTP/2's 2 294).

**The setup check (measured;** 20 trials, datagrams received of those sent; every cell as the protocol predicted).

| link | 2 a send (40) | 3 a send (60) | 7 a send (140) | 24 a send (480) | 24 sent singly (480) |
| --- | --- | --- | --- | --- | --- |
| BUNDLE | 40 | 0 | 0 | 0 | 480 |
| HOST | 40 | 40 | 40 | 40 | 480 |
| WIRE (a bundle policer) | 40 | 60 | 140 | 480 | 480 |

With the bucket full before each trial, a 24-datagram send (29.8 kB) fits the 32 kB bucket whole or datagram by datagram, so
WIRE's row cannot tell the two policers apart. On HOST two datagrams of every bundle arrive, so its policer drops n − 2 of a send of n; its counters count datagrams (560 drops
for 560 lost), BUNDLE's whole sends (60 drops).

**Results (measured;** first picture, ms, median (min-max) of 8 visits; the server's lost share and datagrams a `sendmsg`, medians).

| arm | HOST | BUNDLE | WIRE (a bundle policer) |
| --- | --- | --- | --- |
| Wb `bbr` | 1 610 (1 445-2 861); 60 %, 4.5 | **no picture**: 8 of 8 visits ended by the client's 15 s no-byte deadline; 74 %, 3.3 | 895 (883-965); 18 %, 7.2 |
| Wbo `bbr`, no offload | 1 021 (1 002-1 113); 50 % | 1 023 (998-1 124); 51 % | 1 021 (1 006-1 128); 52 % |
| Wr `cubic-restart` | **15 830 (12 324-18 287)**; 16 %, 2.0 | **33 332 (32 597-33 978)**; 39 %, 2.2 | 1 143 (1 140-1 600); 12 %, 6.5 |
| Wro `cubic-restart`, no offload | 1 151 (1 133-1 183); 11 % | 1 152 (1 143-1 172); 11 % | 1 152 (1 148-1 168); 11 % |
| H HTTP/2 | 1 934 (1 931-2 052) | 2 336 (2 174-2 531) | 2 352 (2 051-2 447) |
| HH (A/A) | 1 934 (1 852-2 054) | | |

**By the rule.** V3 (collapse on the host's chain) **holds**: HOST Wr ×13.8 its offload-off arm and ×8.2 H. V1 (on whole sends)
holds for Wr (×28.9); for Wb it is **not readable** by the rule, which counts no failed visit: every one failed. On WIRE, a bundle policer,
offload ties its absence (×0.88, ×0.99) and every W arm is faster than H (×0.38-0.49); V2 (the reader's loss behind a wire
policer) is read below on a policer that judges each datagram, where it **does not hold** either. H ties across the links (none ×2 of WIRE's); HH ties H. Predicted and missed: Wb on HOST does not collapse (×1.58
its offload-off arm, not decided; ×0.83 H), where the host measured `bbr`'s first transfer at 10-32 s (§The extension).

**A policer that judges each datagram (measured, 2026-12-23).** The protocol's dated section, pushed before its rows:
`lab/policer-bundles/rule.md` §2026-12-23, the fix, at `e7660f9b1`; the cell `16324da74`. WIRE as above, and the server's veth
segments before it sends (`ethtool -K vs tx-udp-segmentation off tso off gso off` on setting WIRE, restored after), so the police
sees each datagram and each TCP segment. Arms: WIRE's five and HOST's `cubic-restart` pair as an anchor, Williams order, 8 rounds,
the same visit, fixture and rule. Two runs on the same harness: `51273073724` (rows `rows/2026-12-23-fix/`) and `51273201607`
(`rows/2026-12-23-fix-run2/`, the harness unchanged), at `9ab03624e` on `claude/policer-bundles`.

*Setup check*: the probe gained a send larger than the bucket, 32 datagrams (≈ 39.7 kB). Datagrams received, both runs alike:

| link | 2 (40) | 3 (60) | 7 (140) | 24 (480) | 24 singly (480) | 32 (640) |
| --- | --- | --- | --- | --- | --- | --- |
| BUNDLE | 40 | 0 | 0 | 0 | 480 | **40** |
| HOST | 40 | 40 | 40 | 40 | 480 | 40 |
| WIRE, each datagram | 40 | 60 | 140 | 480 | 480 | **520** |

WIRE passes 26 of each 32-datagram send (32 768 / 1 242 ≈ 26, the bucket's worth), where a bundle policer passes none; its
police decided 1 841 times for 1 841 packets, and in the rounds 19 444 for 19 444 and 19 694 for 19 694. Every cell as
pre-registered but one: BUNDLE's 32-datagram send was predicted 0 and is 40. *Theory for that miss*: the bare tbf's `max_size`
is its 32 kB burst, so a 24-datagram send enters the 3 kB fifo whole and is dropped, but a 32-datagram send is longer and is
segmented (`tbf_segment`, quoted above), and two of its datagrams fit. BUNDLE is not in these rounds.

*Results*, ms, median (min-max) of 8 visits, run 1 then run 2; the server's lost share and datagrams a `sendmsg` (run 1):

| arm | WIRE, each datagram | HOST (anchor) |
| --- | --- | --- |
| Wb `bbr` | 876 (799-940); 833 (796-1 168); 15 %, 6.5 | |
| Wbo `bbr`, no offload | 1 040 (914-1 263); 1 027 (1 004-1 244); 55 %, 1.0 | |
| Wr `cubic-restart` | 1 158 (1 143-1 202); 1 156 (1 142-1 206); 11 %, 5.8 | **14 565 (12 253-15 537); 15 440 (11 905-16 822)**; 15 %, 2.0 |
| Wro `cubic-restart`, no offload | 1 151 (1 140-1 183); 1 151 (1 139-1 174); 11 %, 1.0 | 1 169 (1 141-1 177); 1 175 (1 141-1 194); 11 %, 1.0 |
| H HTTP/2 | 2 173 (1 862-2 293); 2 212 (2 053-2 419) | |

The police's drops equal the server's lost datagrams visit for visit (Wb 61.5 and 58.5 a visit, medians). *By the rule*: the
anchor holds (HOST Wr ×12.5, ×13.1 its offload-off arm); on WIRE each offload arm ties its offload-off arm (×0.84, ×1.01; ×0.81,
×1.00) and every W arm is faster than H (×0.38-0.53), so **V2 does not hold**, as predicted. H here is not compared with the
bundle policer's H: its TCP segments are now judged one by one. Misses: none in 112 visits.

**Verdict, with its scope.** A flaw of our test link, not a loss of the product: the lab host's `policer-10` throws away all but
two datagrams of every bundle, which a policer on a wire does not, and that alone brings back a collapse of the host's size for
`cubic-restart` (16 s here, 33-38 s there). Behind a policer that passes or drops each datagram as it arrives (measured above; the first runs'
WIRE judged bundles whole), our WebTransport does not lose to HTTP/2 in this cell; it is about twice as fast, with bundling on
or off. So §The extension's `policer-10` readings
of W measure the profile, not a strictly limited line; H's are not touched (its sends fit the fifo here), S's are not read here. **Scope**: a model of a policer on one runner's kernel,
not any provider's; times are the runner's, between arms interleaved on it; frame 0 only, no viewer, no decode; the host's
collapse of `bbr` is not reproduced here and its cause stays open. **Action**: POLICER-PROFILE-FIX (appended): `policer-10` made a
policer on arrival, so the lab host's link stops measuring this.

**For the owner, in plain words.** The lab host's speed limit is built from three pieces, and the middle one releases a bundle
of packets all at once into a holding area that fits two, so every bundle our server sends loses all but two of its packets,
however much allowance the limit has left. A real line's limiter looks at each packet as it arrives and keeps all of them while
it has allowance. We rebuilt the host's limit exactly on a test machine, next to a bare copy and a real-line style limiter, and
fetched one 467 kB picture 8 times through each with our server (bundling on and off, both congestion methods) and with HTTP/2.
With the host's limit, the older congestion method took 16 seconds instead of about one, which is the host's collapse; without
bundling it took about one second. Behind the bare copy, the release's method (BBR) with bundling gave the reader no picture at
all: every one of the 8 fetches stopped after 15 seconds without a byte. Our first real-line limiter turned out to judge a whole
bundle at once rather than each packet in it, so we fixed it to judge each packet, checked that it does (it counted one decision
per packet, and a bundle bigger than its allowance got through in part), and ran the comparison again, twice. Behind it nothing
collapsed, and our server delivered the picture in about one second against HTTP/2's two, with bundling on or off. So we do not
lose to HTTP/2 on a strictly limited line in this test; the earlier loss came from how our lab limiter was built. The fix is to
the lab's limiter, not to the product; the release's own method (BBR) did not collapse here behind the host's limit, which the
host showed it doing, so that part is still unexplained.
