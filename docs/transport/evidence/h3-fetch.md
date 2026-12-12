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

## An ask during a fill, and the fill's levers (H3-ASK-FILL-RUN, 2026-12-10)

The run of [`../delivery-prior-art.md`](../delivery-prior-art.md) §8.2 *An ask during a fill, and the fill's own levers*
(protocol and build H3-ASK-FILL-BUILD, reviewed with no blocker; this run `claude/work-ledger:docs/queue/H3-ASK-FILL-RUN.md`,
by a session that wrote neither). Before any row, C4's Sf ÷ W band was widened to ×0.94-1.10 (the review's m1, dated in §8.2).

**What ran.** W as §8.1 (host mode, no `stats`, deploy job `20261210-1943-h3af-deploy` of `621caeaa5`); S by host job
`20261210-1948-h3af-run` (`h3.sh 3000 dbts_b1 usb_cine-q8-g8 usb_cine` at `claude/h3-ask-fill-data` `9295251c9`: the data
branch with this build merged); the client `h3.mjs` from `claude/net-check` (this build merged), Chromium 141.0.7390.37.

| run | net-check run | UTC | runner | TCP connect (5) | cells | checks | void | `RcvbufErrors` rising |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 48632563435 | 19:48-20:12 | Azure westus, `rmem_max` 1 MiB | 172-174 ms | C3, C4, C1s | 170 | 34: every C3 W and W′ | 0 |
| 2 | 48637318787 | 20:13-20:27 | AWS us-west-2, `rmem_max` 4 MiB | 188-223 ms | C4, C1s | 102 | 0 | 0 |

Rows: [`h3-ask-2026-12-10-run1.txt`](../../../lab/net-client/rows/h3-ask-2026-12-10-run1.txt),
[`-run2.txt`](../../../lab/net-client/rows/h3-ask-2026-12-10-run2.txt), the rule's reading
[`-read.txt`](../../../lab/net-client/rows/h3-ask-2026-12-10-read.txt) (`h3_read.py` unchanged). A first ask of run 1
(48631668653) found no S and counted nothing: job `-1944-h3af-run` asked 3 500 s and `h3.sh` takes 1 to 3 000.

**C3 has no verdict: a harness bug voids W.** Every C3 check of W and W′ (17 a run) is void with "the rest answered undefined
undefined". W's `wAskFill` (`lab/net-client/h3/index.html`) returns `rest` as the first frame it re-asks, a number, and
`askVoid` (`lab/net-client/h3-cells.mjs`) reads any truthy `rest` as S-abort's rest response (**measured**: `askVoid({rest: 1})`
returns that string, `askVoid({rest: 0})` null). With no W, C3 has no base and no A/A, so run 2 left C3 out and kept S's time
for C4 and C1s. Sa and Sb ran clean in run 1 (none void; Sa's rest every time 206 with the asked `Content-Range`); their
medians, **measured**, deciding nothing without W: the ask 1 332 ms (Sa) and 934 ms (Sb), the fill 7 711 and 6 983 ms, frame 0
1 246 and 1 248 ms. Fixing it is one line in either file (W's field renamed, or `askVoid` checking `rest` is an object) and a
test whose W result holds a re-ask; then C3 again, two runs.

**Sa's abort reached nginx** (the review's m4; S's job answered exit 0, serving 19:47:44 to 20:37:46 UTC, nginx 1.29.8, 2 709
requests on `HTTP/3.0` and 11 on TCP, the job's own checks and the runners' manifest reads). For each of run 1's 16 counted
Sa checks, nginx's access log closes the aborted `bytes=0-34277350` request after 2.0 s (median) with 13.4 MB logged as sent
(median), against 7.5 MB the page had read when it aborted: 5.9 MB (4.8-6.5) logged past the page's read point, about 1.1 s
at the fill's rate (**measured** from the log and the rows; **theory**: nginx counts what it handed to its QUIC stream, so
that is what was queued or in flight when the stream was reset, not what crossed the path; Chromium's 6 MiB of credit, §An
ask during a fill in [`../WIRE.md`](../WIRE.md), is the same size).

**C4, by the rule** (16 rounds a run; X ÷ base − 1, its 95 % interval; the floor is 2 %, **not** C3's fill A/A the protocol
names, which was void: a floor possibly too narrow, said here):

| reading | run 1 | run 2 | held | predicted | against it |
| --- | --- | --- | --- | --- | --- |
| fill Sf ÷ W | −5.7 % [−10.3, −3.2], S better | −0.8 % [−2.7, −0.4], not decided | no | ×0.94-1.10 | in (×0.94, ×0.99) |
| fill K1 ÷ Sf | +34.7 % [+29.7, +36.7], S worse | +37.8 % [+34.7, +41.5], S worse | **K1 worse** | ×1.27-1.40 | in |
| fill K4 ÷ Sf | +2.4 % [−0.5, +5.2], not decided | +1.4 % [−1.3, +4.5], not decided | no | a tie | not shown a tie, not worse |
| fill g4 ÷ Sf | −1.3 % [−2.9, +1.8], not decided | −1.4 % [−5.8, +2.7], not decided | no | a tie | as K4 |
| frame 0 K1 ÷ W | −23.1 % [−24.5, −21.5], S better | −21.8 % [−25.6, −20.4], S better | **S better** | ×0.85-1.00 | **missed**: ×0.77-0.78, better for S |
| frame 0 K1 ÷ Sf | −0.2 % [−2.1, +2.5], not decided | +0.5 % [−2.6, +1.5], not decided | no | ×0.95-1.05 | in |
| frame 0 K4 ÷ Sf | −0.2 % [−2.6, +0.9], not decided | +0.0 % [−2.7, +2.7], not decided | no | a tie | not shown |
| frame 0 g4 ÷ Sf | −0.6 % [−1.2, +0.5], tie | −0.8 % [−2.9, +1.4], not decided | no | a tie | not held |

Medians (ms, run 1 / 2, **measured**): fill W 7 012 / 6 941, Sf 6 539 / 6 891, K1 8 766 / 9 537, K4 6 671 / 6 997, g4 6 599 /
6 754; frame 0 W 1 614 / 1 768, Sf 1 247 / 1 386, K1 1 245 / 1 373. The settings line of both runs names W and Sf in C4 (the
review's m2, checked by eye). Held verdicts across the two runs were applied by hand from the two tables (m3).

**C1s** (decides nothing): in all 32 checks the MP4's one request (`bytes=0-`, 206 whole) had read its last byte before the
seek, so every check is labelled **after the load**: `loadedmetadata` came 882 / 972 ms (median) after `src`, after the whole
472 941 B had arrived, and the seek to frame 56 reached `seeked` in 9.2 / 6.7 ms and its first frame in 10.7 / 11.4 ms. The
cell as built does not show what the element asks for after a jump during its load on this path: the file is smaller than
what arrives before metadata is reported.

**Reading** (**theory**, untested): K1's cost is the round trip of silence between frames the protocol predicted; four
requests in flight (K4) or four range GETs (g4) keep the path as busy as sixteen, within the rule's resolution. W's frame 0
inside a 16-frame fill comes 0.37-0.38 s after S's (any S arm), more than the one to three round trips §8.1 found on C2r's
frame 0 (×0.86-0.87); W's fill sends frames in order on one stream, while S's frame 0 is a request of its own (K1, Sf) or the
first bytes of a range (g4): why W's first frame lags, untested.

**Limits.** Two runs, one evening, two US-west runners of two clouds; C3 unmeasured (above); C4's floor is the rule's 2 %, not
an A/A; the host's ~53 Mbit/s cap holds every fill (34.3 MB in 6.5-7.0 s is 39-42 Mbit/s, under it; the link binds, not the
host or the client, *derived*); `dbts_b1` is one DBT volume, `usb_cine-q8-g8` lossy-sourced (a function check); never a
phone, a radio, Firefox or Safari.

## C3 again, with the harness fixed (H3-ASK-FILL-RERUN, 2026-12-11)

*Corrects §An ask during a fill's "C3 has no verdict" above for C3 only; that text kept as it was run.* The fix
(`claude/h3-ask-fill` `1e7d988c0`): `askVoid` reads `rest` as S-abort's rest answer only when it is an object, so W's `rest`,
the first frame it re-asks, no longer voids W; `h3-ask.test.mjs` checks W's 0, 1, 16 and S's `null`, and fails on three
mutants (the old `r.rest &&`; `typeof r.rest === "object"`, which throws on S's `null`; `false &&`, caught by the two older
tests). Re-reading the first run's voided rows: all 34 W and W′ checks were void for that reason alone; nothing else in them
was checked, since the rule stops at the first reason. Run by `claude/work-ledger:docs/queue/H3-ASK-FILL-RERUN.md`, a session
that wrote neither protocol nor build.

**What ran.** W as before (deploy job `20261211-0345-h3ar-deploy` of `621caeaa5`, host mode, no `stats`); S by host job
`20261211-0346-h3ar-run` (`h3.sh 3000 dbts_b1 usb_cine-q8-g8 usb_cine` at `claude/h3-ask-fill-data` `b69252ef1`: the first
run's data branch with the fix merged, so the page S serves is the first run's); the client `h3.mjs` from `claude/net-check`
(the fix cherry-picked, `6f75ef60c`; its runner side carries TCP-WAYS's additions, C3's functions unchanged); C3 only, since C4
and C1s were read in the first run; Chromium 141.0.7390.37.

| run | net-check run | UTC | runner | TCP connect (5) | checks | void | `RcvbufErrors` rising | W's re-ask from frame |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 48706755365 | 03:34-03:45 | AWS us-west-2, `rmem_max` 4 MiB | 188-196 ms | 68 | 0 | 0 | 3 (6), 5 (26) |
| 2 | 48708252790 | 03:46-03:56 | Azure eastus, `rmem_max` 1 MiB | 115-122 ms | 68 | 0 | 0 | 6 (27), 8 (5) |

Every W and W′ try is counted: 32 a run past the warm-up round, none void. Rows
[`h3-ask-2026-12-11-rerun1.txt`](../../../lab/net-client/rows/h3-ask-2026-12-11-rerun1.txt),
[`-rerun2.txt`](../../../lab/net-client/rows/h3-ask-2026-12-11-rerun2.txt), the rule's reading
[`-reread.txt`](../../../lab/net-client/rows/h3-ask-2026-12-11-reread.txt) (`h3_read.py` unchanged).

**C3, by the rule** (16 rounds a run; X ÷ W − 1, its 95 % interval; the floor the larger of 2 % and W′ ÷ W's interval end, as
§8.2 wrote it; held only if both runs give it):

| reading | run 1 (floor) | run 2 (floor) | held | predicted | against it |
| --- | --- | --- | --- | --- | --- |
| ask Sa ÷ W | +16.8 % [+5.5, +30.6] (11.9 %), not decided | −15.5 % [−21.8, +79.8] (20.5 %), not decided | no | ×1.1-1.5 | not shown |
| ask Sb ÷ W | +33.4 % [+10.7, +47.0] (11.9 %), not decided | −22.3 % [−44.5, −1.8] (20.5 %), not decided | no | ×1.3-2.0 | not shown |
| fill Sa ÷ W | +11.4 % [+1.2, +19.0] (2.8 %), not decided | +14.8 % [+8.2, +21.0] (6.4 %), S worse | no | ×1.00-1.10 | medians ×1.11-1.15, just past |
| fill Sb ÷ W | −4.1 % [−6.4, −1.6] (2.8 %), not decided | −0.7 % [−5.6, +3.8] (6.4 %), tie | no | ×0.95-1.10 | in |
| frame 0 Sa ÷ W | −22.4 % [−24.0, −20.6] (3.4 %), S better | −21.0 % [−23.8, −18.8] (6.5 %), S better | **S better** | ×0.85-0.90 | **missed**: ×0.78-0.79, better for S |
| frame 0 Sb ÷ W | −21.1 % [−23.2, −19.5] (3.4 %), S better | −21.2 % [−24.3, −18.5] (6.5 %), S better | **S better** | ×0.85-0.90 | **missed**, as Sa |

Medians (ms, run 1 / 2, **measured**): ask W 1 125 / 837, W′ 1 137 / 893, Sa 1 306 / 727, Sb 1 627 / 710; fill W 7 307 /
6 969, W′ 7 384 / 7 220, Sa 8 158 / 7 863, Sb 7 002 / 6 789; frame 0 W 1 764 / 1 077, W′ 1 768 / 1 101, Sa 1 364 / 855, Sb
1 388 / 845.

**What it decides, by §8.2's rule.** Neither branch fires: no S arm is worse than W on the ask in both runs, and none ties or
wins in both. The ask is **not decided on this path**: W's own A/A spread (W′ ÷ W up to 11.9 % and 20.5 %) is wider than
any difference the runs agree on, and the two runs disagree in sign (S slower on the US-west runner, faster on the US-east
one). So "no GET design follows" is not shown, nor is "go on to G". The one held reading is frame 0 before the ask: S's
first frame comes 0.2-0.4 s sooner than W's, as C4 found for any S arm in the first run (×0.77-0.78); it lies outside the
band §8.2 predicted from C2r, and why is untested (§An ask during a fill's Reading).

**Limits.** Two runs, one night, two runners of two clouds and coasts (115-196 ms); one ask a fill at 2 s, one frame; the
floor is W's own A/A, which is wide for the ask; the host's ~53 Mbit/s cap holds every fill (34.3 MB in 6.8-8.2 s, 33-40
Mbit/s, under it: the link binds, *derived*); `dbts_b1` is one DBT volume; never a phone, a radio, Firefox or Safari.

## Why the stock server leads on small transfers: theory and the rule (SMALL-XFER-CAUSE, 2026-12-11)

The owner's question (12-11): why nginx over HTTP/3 (§Results above) and over HTTP/2 (§The TCP ways, on `claude/tcp-ways`)
finishes small transfers and first frames sooner than our WebTransport, ×0.78-0.88 of W's time, and whether that still holds
on the release. Run by `claude/work-ledger:docs/queue/SMALL-XFER-CAUSE.md`. **This section is the theory and the rule, written
and committed before any row**; nothing below is measured unless it cites a row already in this file.

**What is measured already** (S ÷ W, runs 1 / 2; H2 from §The TCP ways): C1f, the 467 kB fill, S 0.81 / 0.79, H2 0.77 / 0.69;
C2r frame 0 (2.1 MB inside a fill) S 0.86 / 0.87, H2 0.79 / 0.71; C2f frame 0 S 0.88 / 0.85; **C1f's frame 0 (16 028 B) ties**,
+0.8 % and +0.2 % (H3-HOST-RUN-FIX). So the transfers start alike and the lead builds over the first few hundred kB; on the
34.3 MB fill it is a few per cent. C1x (×0.28) is W's never-used session and C0 W's dial, both named above: not this question.
W then was `cubic-restart` with quinn's 12 000 B initial window; **the release now runs `bbr`**, whose default initial
window is 240 000 B, with ranked streams (`docs/adr/stream-shape.md` §Adopted).

### What differs at the sender (sources quoted verbatim in `claude/work-ledger:docs/queue/SMALL-XFER-CAUSE/sources.txt`)

| sender | initial window | pacing | slow-start exit |
| --- | --- | --- | --- |
| W, quinn-proto 0.11.18 | cubic `14720.clamp(2 * BASE_DATAGRAM_SIZE, 10 * BASE_DATAGRAM_SIZE)` = 12 000 B; bbr `K_MAX_INITIAL_CONGESTION_WINDOW * BASE_DATAGRAM_SIZE`, 200 × 1 200 = 240 000 B | a token bucket fed the controller's window: refill `window as f64 * 1.25 * elapsed_rtts`, burst `window × 2 ms / srtt` clamped to 10-256 packets | cubic: on loss only (no HyStart in the crate); bbr: its startup's bandwidth plateau |
| S, nginx 1.29.8 QUIC | `ngx_min(10 * NGX_QUIC_MIN_INITIAL_SIZE, ngx_max(2 * NGX_QUIC_MIN_INITIAL_SIZE, 14720))` = 12 000 B | none in `src/event/quic` (no match for pacing); `quic_gso on` sends the window in bursts | CUBIC on loss only; slow start `cg->window += f->plen` per packet acknowledged |
| H2, Linux TCP on the host | 10 segments | the host's `default_qdisc` is `fq` (§The TCP ways) and fq enforces the rate TCP sets, `tcp_pacing_ss_ratio` 200 % of cwnd/srtt in slow start, 120 % after (**theory**: which qdisc sat on the sending interface was not printed) | HyStart (Linux CUBIC's default) or loss |

RFC 9002 §7.7: "Using a value for "N" that is small, but at least 1 (for example, 1.25) ensures that variations in RTT do not
result in underutilization of the congestion window." Linux's `ip-sysctl.rst` gives slow start its own ratio, "to let TCP probe
for bigger speeds, assuming cwnd can be doubled every other RTT. Default: 200". The receiver of W and S is the same Chromium
QUIC stack; quinn sends no ACK_FREQUENCY frame by default (`ack_frequency_config: None`).

### The candidates and the shape each predicts (**theory**; the model's figures **derived**)

A packet model of slow start (`claude/work-ledger:docs/queue/SMALL-XFER-CAUSE/ss_model.py`, its output `model.txt`; 50 Mbit/s,
no loss, an ACK per packet, an unbounded queue, the window grown by every ACK; quinn's pacer as quoted) gives, at a 140 ms round
trip, the last byte after (ms): 77.6 kB S 357, W-cubic 428, paced at 2.0 399, W-bbr 101; 467 kB 786, 812, 797, 283; 2.1 MB 1 147,
1 161, 1 147, 585; 34.3 MB 6 292, 6 306, 6 292, 5 729 (120 and 190 ms in the file). Its limits: no loss, no ACK decimation, no
BBR gains (bbr is only a 240 000 B start there), no request leg, no per-frame work.

1. **The pacer's ratio** (W 1.25 × cwnd/srtt in slow start; S unpaced; H2 2.0). Shape: a lag that peaks for transfers of a few
   flights and shrinks to nothing past slow start. The model puts it at 26 ms on C1f and 14 ms on 2.1 MB, a fifth or less of
   the measured 140-160 ms and 150-170 ms: **too small by the model**, unless losses or the client's ACK timing stretch it.
   H2, paced too, leads W by more than S does, which also argues against pacing alone.
2. **The pacer's first flight** (quinn's burst: 10 packets, then the bucket). Shape: equal for cubic at 12 000 B (the burst is
   the window), so no lag in the run of 12-10; with bbr's 240 000 B, the first round trip's bytes leave over about 0.8 of it
   instead of at once: a lag of tens of ms on transfers under 240 kB, none after.
3. **The initial window** (12 000 B for both then; 240 000 B for W now). Shape: a lag of whole round trips on every cold
   transfer, set from the first flight. **Ruled out for 12-10's C1f** by its tied frame 0 (measured). For the release the
   model predicts the reverse: W ahead of S on everything under about 1 MB (C1f 283 against 786 ms). If the re-check below
   still shows S ahead, W is held by something that is not its window.
4. **ACK frequency**. Same receiver, no ACK_FREQUENCY from quinn: no W-S difference predicted. A lever on W can act only if
   Chromium negotiates the extension (its transport parameters in a net log show it; not known).
5. **The slow-start exit** (HyStart on H2; loss on S and W-cubic; bbr's plateau). Shape: only transfers past the path's
   bandwidth-delay product (about 0.9 MB at 50 Mbit/s and 140 ms): the large fill, not C1f. Not this question's cause.
6. **Per-frame work and the fill's credit in our server and client** (the store read and framing per frame; the client's
   want/ack window; reading each stream in the page). Shape: a lag that grows with the **number of frames**, not with bytes,
   and that a capture shows as gaps in the sender's flights while its window is not full. C1f is many small frames; S's C1f is
   one GET of the MP4.
7. **Flow control** (added here; not in the brief): the credit Chromium grants a WebTransport stream and session against an
   HTTP/3 request. Shape: W's flights capped at a fixed number of bytes per round trip whatever its window; a net log shows
   the credit frames.
8. **The session dial** decides C0 only (named above), so it is outside this question.

Expected, before any row: candidates 6 and 7 are the ones whose shape fits a lead that builds over a few hundred kB and that the
release's larger window would not close; 1-3 cannot reach the measured size by the model. This is a lean, not a finding.

### The rule (fixed before any row)

**Checks by intervention first**, each before its cell counts: (i) W's arm is the release's tip as deployed, its controller and
window printed by the server's `describe()`; (ii) a lever changes what it must: the initial window shows as the first round
trip's bytes in the host's capture (about 12 000 against up to 240 000 B); (iii) the capture's clock agrees with the page's,
the first packet of a reply within 5 ms of the request's arrival.

* **A. Re-check on the release** (on the host, holding HOST-LOCK): W at the release's tip in host mode (ranked, `bbr`), W′ the
  same, S as §What ran; cells C1f, C1x, C2r and C2f (frame 0 kept), C0; two runs of 17 rounds, round 0 dropped, Williams order,
  `h3_read.py` unchanged. **Predicted** from the model (theory): S ÷ W ≥ ×1.3 on C1f (W ahead) if W's window was the limit;
  S ÷ W ≤ ×0.95 on C1f in both runs means the gap **still holds** on the release and is not W's window. A tie or W ahead on C1f
  and both frame-0 readings in both runs: the gap **no longer holds**, B and C run for the cause on `--congestion cubic` only if
  the owner asks.
* **B. The relay, where it can answer** (a cloud container, `lab/scripts/link_impair.py` at 50 Mbit/s and 140 ms, W local):
  W's C1f with a Chromium net log and the server's per-stream send times, for `bbr` 240 000 B and `cubic` 12 000 B. It answers
  candidates 6 and 7: bytes in flight against the window each round trip (window-limited, credit-limited or idle between
  frames), and the credit frames. It cannot rank W against S (no S on the relay).
* **C. One lever at a time on W, on the host**, each pair interleaved with W′, the capture of the first 300 ms of a C1f
  transfer for W, S and H2 (`tcpdump` on the host, addresses scrubbed): L1 the initial window (`--initial-window-bytes 12000`
  against the default); L2 the pacer's first flight (a lab build that lifts quinn's burst clamp: structural, proposed before it
  is built, and not run until reviewed); L3 ACK frequency, only if B's net log shows Chromium negotiating it. **A lever
  explains the gap** when it moves W's C1f median by at least half of S's lead, its interval clear of zero in both runs, and its
  firm difference shows in the capture; otherwise **not shown**.

**Fixtures and limits, set now**: `usb_cine-q8-g8` (466 786 B, lossy-sourced), `usb_cine` frame 37 (77 593 B), `dbts_b1` frames
0-15 and 40; the host's ceiling about 53 Mbit/s ([`host-ceiling.md`](host-ceiling.md)), nothing claimed past it; GitHub-hosted
runners (4 vCPU, software GL, a region GitHub picks); never a phone, a radio, Firefox or Safari. The relay is not a real path
(`docs/rig-limits.md` §3).

### A. The re-check on the release (2026-12-12, after the rule above)

**Ran**: W the release's tip `28de81a82` in host mode (job `20261212-1309-sxc-deploy`, server image `b20f90910`; its default
`bbr`, 240 000 B initial window, ranked streams, by the source at that commit: `tuning.rs`'s `the_default_controller_is_bbr`;
the server's `describe()` line itself was not read; S's job printed W's command as `--bind <addr> --websocket`, no
`--congestion` or window flag, so check (i) is by the source, the deployed commit and that command); S by `h3.sh` at
`8840604d9` (job `-1311-sxc-s`, nginx as §What ran); cells C0, C1, C2, 17 rounds, round 0 dropped; run 1 AWS us-east-1 (TCP
connect 113-114 ms, `rmem_max` 4 MiB, net-check 48978323325), run 2 Azure westus2 (180-196 ms, `rmem_max` 1 MiB,
48979667161); Chromium 141.0.7390.37; 170 checks a run, **none void**, no `RcvbufErrors` rise. Rows
`lab/net-client/rows/h3-2026-12-12-run1.txt`, `-run2.txt`, `h3_read.py`'s reading `-read.txt` (unchanged script).

**Measured** (medians, ms, run 1 / run 2; S ÷ W from `h3_read.py`, its interval and verdict):

| reading | W | S | S ÷ W − 1, verdict run 1 | run 2 |
| --- | --- | --- | --- | --- |
| C1f, the 467 kB fill | 279 / 903 | 576 / 909 | +105.5 % [−9.9, +116.0], not decided (A/A floor 56.6 %) | +0.9 % [−0.7, +5.3], tie |
| C1f frame 0 (16 028 B, `frame0.py`) | 159 / 245 | 117 / 183 | −26.7 % [−27.1, −26.1] | −25.1 % [−25.5, −25.0] |
| C1x, one 77 593 B frame after 1 s idle | 146 / 225 | 117 / 183 | −20.4 %, S better | −18.8 %, S better |
| C2r, the 34.3 MB fill | 5 979 / 6 345 | 6 388 / 6 697 | +6.3 %, not decided | +7.9 %, S worse |
| C2r frame 0 | 1 044 / 1 368 | 878 / 1 317 | −16.9 %, tie (floor 20.8 %) | −4.6 %, not decided |
| C2f frame 0 | 1 044 / 1 368 | 847 / 1 299 | −18.3 %, not decided | −4.2 %, not decided |
| C0, cold | 1 544 / 1 462 | 1 069 / 1 646 | −30.2 %, S better | +13.3 %, not decided |

W's C1f is **bimodal** in both runs (measured): run 1 W ten checks at 259-297 ms and six at 636-817, WW thirteen at 267-291
and three at 509-682; run 2 W one at 469 and fifteen at 837-1 033, WW four at 429-467 and twelve at 723-1 006. The fast mode
is about 1.9 round trips, the model's W-bbr (283 ms at 140 ms); the slow mode about 4-5, S's own.

**By the rule: neither outcome.** C1f is W ahead (×2.06 by medians, though `h3_read.py` calls it not decided on W's own
spread) in run 1 and a tie in run 2: never S ahead, so the lead that was ×0.79-0.81 on 12-10 **no longer holds on C1f**. But
the rule's "no longer holds" also asks both frame-0 readings tie or favour W in both runs, and they do not: C2r and C2f frame
0 still favour S in medians (by 4-18 %), and C1f's frame 0, a tie on 12-10, now favours S by 25-27 % in both runs. So the gap
**moved**: from the transfer as a whole to the first frame and to one frame asked alone (C1x, −19 to −20 %), a fixed 30-60 ms.

**Reading (theory, not checked by intervention):**

* *The slow mode of C1f*: the 240 000 B first flight meets the host's queue, which drops bursts (`host-ceiling.md`'s Bound),
  and recovery costs the round trips W saved. Not checked: the server's path statistics (the `stats` deploy) or a capture
  would show the first flight's losses.
* *C1x's fixed lead*: quinn paces every flight at 1.25 × cwnd/srtt, and at bbr's 240 000 B over a 114-180 ms round trip that
  is 13-21 Mbit/s, under the 50 Mbit/s link that S, unpaced, sends one frame at. **Derived**
  (`claude/work-ledger:docs/queue/SMALL-XFER-CAUSE/pace_fit.py`, cwnd assumed at its start): 17 and 34 ms extra against 29 and
  42 ms measured, the right size and direction, short by 8-12 ms. This is candidate 1 at a window below the path's
  bandwidth-delay product, which the 12-11 model left out (it put the pacer at a window that grows past the link's rate).
* *C1f's frame 0* (16 kB, +42 and +62 ms): the pacer gives it 4 ms at most; unexplained. Ranked streams send the fill's frames
  in order, so it should not wait behind them; a capture or the server's per-stream send times (step B) would say.

**What follows (proposed, not run)**: the cause by intervention is now the single-frame lead: L1 as the rule writes it
(`--initial-window-bytes`, here upward or the pacer's ratio, either a lab lever) on C1x and C1f frame 0, with the server's path
statistics on, and the capture. B and C as written were set for a C1f gap that the release no longer shows.

**Fixtures and limits**: `usb_cine-q8-g8` (466 786 B, lossy-sourced), `usb_cine` frame 37 (77 593 B), `dbts_b1` frames 0-15
and 40; the host's ceiling about 53 Mbit/s, the large fills at about 41-46 Mbit/s, under it; two GitHub-hosted runners (4 vCPU,
software GL), two regions, one afternoon; the C1f bound is the link and W's own window, not the client (no `RcvbufErrors`);
never a phone, a radio, Firefox or Safari.
