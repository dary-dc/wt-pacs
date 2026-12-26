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
ask during a fill in [`../../WIRE.md`](../../WIRE.md), is the same size).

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

## Outages and network changes: HTTP/3 fetch beside our WebTransport (H3-OUTAGE, 2026-12-11)

The owner's question (2026-12-11): what do outages and network changes do to an HTTP/3 `fetch()`, beside what HOST-OUTAGE,
HOST-OUTAGE-LONG and the phone measured for our WebTransport? **Written, not run**: the theory from sources, then a protocol for
cell O with S's arm on the host and for the phone's handover and migration cells with S, each rule fixed before any row. Sources
are quoted verbatim in `claude/work-ledger:docs/queue/H3-OUTAGE/sources.txt` (Chromium tag `159.0.8154.59` and the quiche
revision its `DEPS` pins, `ac027f3065b8`; nginx `release-1.29.8`, S's version; nginx.org; the WHATWG Fetch standard; each file's
sha256 prefix there). Labels: **source** (code or a standard, read), **measured** (a row timed it), **derived**, **theory**.

**The answer in theory.** A cut that leaves the phone's network as it was gives Chromium no signal: S's pooled HTTP/3
connection just goes quiet and, if the cut ends before about 15 to 30 s, carries on at the server's next retransmission, with
no new connection and no error the page sees; W re-dials after its 3 s stall. A longer cut ends S's connection inside the cut,
the `fetch()` fails, and the page must ask for the rest itself, as W's downloader does.
*Corrected 2026-12-11, on review (H3-OUTAGE-REVIEW B1; H3-OUTAGE-FIX):* "15 to 30 s" is wrong: quiche's blackhole detector, on by default, closes S's
connection about 7-11 s into a cut when the client had an ack-eliciting frame unanswered, or about 22-27 s when only its 15 s
keep-alive PING is (*derived*, the bullet below); the 30 s idle timeout never comes first. A network change is different: on
Android, Chromium moves a pooled HTTP/3 connection to the new network, **but only one with a request in flight**, and only
if the server routes the moved packets to the connection, which S's nginx, as the lab runs it, does about half the time. W's
session never moves (§5 of `connection-migration.md`, measured on the phone: every switch `died`).

### A cut, the client's network unchanged (cell O)

Cell O cuts the host's sending side (server to client, ports 443, 4433, 4434) for L seconds during a fill
([`../../design/lab-host.md`](../../design/lab-host.md) §10).

* **W, measured** (HOST-OUTAGE, HOST-OUTAGE-LONG: `dbts_b1`, GitHub-hosted runners, the deploy `621caeaa5`): the downloader's
  3 s stall re-dials; after a 3 or 5 s cut the fill resumed 2.0-2.7 s after the link's return (R) and completed, 6 of 6; after
  60 s, 9.0-9.7 s (3 of 3), after 300 s, 14.0-34.0 s (4 of 4), each after the re-dials ran out at about 53 s and the frames were
  "asked again" (`client/transport/downloader.js` `resume()` at that deploy: five dials 1 s apart, `redialMs` 1 000, each dial's timeout
  doubled from `dialMs` 5 000; the controller's `RETRY_MS` 1 000). *Changed 2026-12-26*: the re-dials no longer run out while
  anything is owed, so the frames are not failed and asked again but dialled for ([`../../ARCHITECTURE.md`](../../ARCHITECTURE.md)
  §Re-dial and re-issue); these cuts were not rerun on it.
* **S, no signal** (*source*): migration on a network change needs one (`OnNetworkDisconnectedV2`, `OnNetworkMadeDefault`);
  a one-way cut raises neither. On a poor path Chromium tries another port: "If true, sessions with open streams will attempt
  to migrate to a different port when the current path is poor." (`allow_port_migration = true`, `quic_context.h`; this quote
  and the two below marked *joined* run across a comment's line wrap, the words verbatim); on a
  server-to-client cut the probe's answer is dropped too, so that cannot succeed (*theory*).
* **S, how long the connection lives** (*source*): Chromium's idle timeout "Defaults to 30 seconds" (`quic_context.h`); nginx
  sets its own from `keepalive_timeout` (`h3scf->quic.idle_timeout = clcf->keepalive_timeout;`), "Default: keepalive_timeout
  75s", which S's configuration leaves; each end takes the lower of the two (`ngx_event_quic.c`: `if (ctp->max_idle_timeout > 0
  && ctp->max_idle_timeout < qc->tp.max_idle_timeout)`), so 30 s. quiche's keep-alive is `kPingTimeoutSecs = 15`, and its
  connection counts 5 unanswered timeouts as a black hole when `default_enable_5rto_blackhole_detection_` is set (that flag's
  default not read). *Theory*: during a cut the client receives nothing and has nothing unanswered until its 15 s PING, so it
  closes between about 15 s (the PING's five timeouts) and 30 s (idle) into the cut. W's dedicated session closes in 6.55 s with
  data owed ([`../../ARCHITECTURE.md`](../../ARCHITECTURE.md) §Session survival, loopback, n = 7); why the two differ is not read.
  *Corrected 2026-12-11, on review (H3-OUTAGE-REVIEW B1; H3-OUTAGE-FIX):* the flag's default and both deadlines are readable at `ac027f3065b8`
  (quoted in `claude/work-ledger:docs/queue/H3-OUTAGE-REVIEW/sources.txt`, *source*): the flag is on
  (`quiche_reloadable_flag_quic_default_enable_5rto_blackhole_detection2, true, true`), which sets
  `num_rtos_for_blackhole_detection_ = 5`, and Chromium sends no connection option that turns it off, so `ShouldDetectBlackhole()`
  is true once the handshake is complete. The detector starts at the first retransmittable packet sent with none in progress and
  fires after `GetNConsecutiveRetransmissionTimeoutDelay(kDefaultMaxTailLossProbes + num_rtos_for_blackhole_detection)`: two
  tail-loss probes of `max(2 srtt, 1.5 srtt + 100 ms)` (one packet in flight) plus (2^5 − 1) × `max(srtt + 4 mean_dev, 200 ms)`,
  never under six PTOs (`CalculateNetworkBlackholeDelay`); the close is `QUIC_TOO_MANY_RTOS`, "Network blackhole detected". The idle
  deadline counts from `max(time_of_last_received_packet_, time_of_first_packet_sent_after_receiving_)`, and only retransmittable
  sends move it, so a 15 s PING sent with nothing ack-eliciting since the last receipt puts the idle close near 45 s, not 30.
  *Derived* (srtt 115-212 ms, the runners' TCP connect in HOST-OUTAGE and -LONG; mean deviation not measured, 0-30 ms taken): the
  blackhole delay is 6.7-11.1 s. So S's connection dies **(a)** about 7-11 s into a cut when the client had an ack-eliciting frame
  unanswered at the cut (during a fill: a flow-control update or the HTTP/3 control stream, *theory*: which the client sends when
  is not read), or **(b)** about 22-27 s into it when only the keep-alive PING is (15-16 s, the alarm's 1 s granularity, plus the
  delay); `QUIC_TOO_MANY_RTOS` either way, `QUIC_NETWORK_IDLE_TIMEOUT` (30-46 s) only were detection off. The same formula at
  loopback (srtt about 0): 2 × 100 ms + 31 × 200 ms = 6.4 s, against W's measured 6.55 s (*derived*): the same detector explains
  W's number.
* **S, a short cut** (*derived*, from nginx's backoff `ngx_quic_pto(c, ctx) << qc->pto_count`, `ngx_event_quic_ack.c`): the server
  re-sends at one PTO, then two, four, ...; at the path's ~140 ms (TCP connect 115-212 ms, the runs above) a PTO is about 0.2 s
  (srtt + 4 rttvar + max_ack_delay, rttvar not measured), so its probes fall about 0.2, 0.6, 1.4, 3.0, 6.2, 12.6 s after its last
  answered packet. The first probe after R restarts the fill: after a 3 s cut, 0 to about 3.2 s after R. The window collapses
  after so many timeouts, so the rest of the fill starts slow again (both arms). The 3 s cut's margin (*derived*): the shortest
  blackhole delay, 6.7 s, against L = 3 s, less the up to one round trip by which the detection's start can precede the cut.
* **S, a long cut: what `fetch()` does** (*source*). With the response's headers in, the stream's error is
  `ERR_QUIC_PROTOCOL_ERROR` (`QuicHttpStream::ComputeResponseStatus`), the body's read is not retried (`DoReadBodyComplete`), and
  "If any response headers (including informational ones) have already been received and passed up then the request can not be
  retried." (`HttpNetworkTransaction::HandleIOError`, *joined*). The page sees the Fetch standard's "Otherwise, if stream is readable, error
  stream with a TypeError.": the body's reader rejects. A request still waiting for its headers is retried by Chromium itself:
  "Disable alternative services for this request and retry it. If the retry succeeds, then the alternative service will be
  marked as broken then." (*joined*), i.e. once over HTTP/2 and TCP, and HTTP/3 is then skipped for 300 s, doubling on each repeat
  (`kDefaultBrokenAlternativeProtocolDelay`, `broken_alternative_services.cc`). That path needs HTTP/3 reached by `Alt-Svc`: the
  runners force it with `--origin-to-force-quic-on`, which leaves no alternative service, so there the error reaches the page.
  A new connection during the cut fails its handshake within `kInitialIdleTimeoutSecs = 5` (`kMaxTimeForCryptoHandshakeSecs =
  10` at most), `ERR_QUIC_HANDSHAKE_FAILED`, retried by Chromium up to `kMaxRetryAttempts = 2` times, then `fetch()` rejects:
  "If response is a network error, then reject p with a TypeError".
* **What the page must retry**: the rest of the range from its first byte not read (`Range: bytes=<have>-`), on a rejected
  `fetch()` or an errored body, the 206's `Content-Range` checked. Nothing else: Chromium already retries a request that has no
  response. **A page cannot open a new HTTP/3 connection**: an aborted and re-asked `fetch()` rides the same pooled connection
  until Chromium declares it dead (*theory*, from the pool's reuse; no API names a connection), so a stall timer like W's
  buys S nothing; S notices a dead path at 15-30 s where W notices at 3 s, and neither can fetch during the cut.
  *Corrected 2026-12-11, on review (H3-OUTAGE-REVIEW B1; H3-OUTAGE-FIX):* "cannot" is too strong, and "15-30 s" is the old reading. *Theory*: a re-asked
  `fetch()` with the same credentials mode rides the same pooled connection; `QuicSessionKey` carries `privacy_mode_`, so one in
  another credentials mode may be keyed to another session (the mapping from `credentials` to `PrivacyMode` not read). That
  changes nothing during a cut (a new handshake fails too) but may after R. S notices a dead path 7-27 s into the cut (above).

### A network change (the phone)

* **W, measured** (PHONE-ROUND-SITTING-CELLULAR, one S23, Chrome 158, its carrier, the host, 2026-12-10): the migration cell
  (`usb_cine` at 937 ms a frame, Wi-Fi off at 8 s and on at 20 s, 8 rounds): every switch `died`, one re-dial each, 0 moved; the
  reader's longest wait 1 625-2 668 ms at the switch to mobile data, 251-647 ms back to Wi-Fi. Survival H1 and H2 (5 runs each), O
  (6), I (9), H3 (3): every fill completed, 0 withheld; H3 noticed in 2 095-2 296 ms.
* **S on Android** (*source*): `kMigrateSessionsOnNetworkChangeV2` is `FEATURE_ENABLED_BY_DEFAULT` on Android and disabled
  elsewhere ("Network-change migration requires NetworkHandle support, which are currently only supported on Android"). On the
  current network's loss Chromium looks for another (`FindAlternateNetwork`) and migrates at once
  (`MigrateNetworkImmediately`), but `if (!migrate_idle_session_ && !HasActiveRequestStreams())` it closes the connection
  instead, `ERR_NETWORK_CHANGED`, and `migrate_idle_sessions = false` by default. With no other network it waits
  `kQuicWaitForNewNetworkTimeoutParam`, 10 s, then closes with `ERR_INTERNET_DISCONNECTED`. A desktop runner never migrates.
* **The server must follow** (*source*): nginx's `quic_bpf` "Default: quic_bpf off" and "When enabled, this allows supporting QUIC
  connection migration."; S runs `worker_processes auto` with `listen 4434 quic reuseport` on the host's two CPUs. *Theory*: a
  moved connection's packets are steered by their new address, to the other worker about half the time, where the connection is
  unknown: the `(W−1)/W` the per-core endpoints measured for our server
  ([`../transport-conclusions.md`](../transport-conclusions.md), the parked per-core section). With one worker nginx validates
  the new path and logs it at `info`: "quic migrated to path seq:%uL addr:%V" (`ngx_event_quic_migration.c`).
* **So, predicted** (*theory*): S moves under a fill (a request in flight) and dies between frames at a reading pace, where a
  GET is in flight only for a round trip and a frame's transfer (`usb_cine` frame 37: 77 593 B): about 0.1-0.3 of a 937 ms
  pace (*derived*, at 50-150 ms and 5-20 Mbit/s, neither measured on this phone). A death costs S a new connection, one round
  trip fewer than W's re-dial (no CONNECT; `ssl_early_data off` in S, so no 0-RTT).

### The rule for cell O with S (on the host; fixed before any row)

**Arms**: W, the release as deployed at the run (host mode with `stats`, its commit and `describe()` printed); S, nginx as §What
ran on UDP and TCP 4434. Both rerun here; HOST-OUTAGE's rows are cited, never pooled. **Lengths** 3, 60 and 300 s, **3 counted
cuts an arm a length** (18), one cut a job (the results' 1 MiB limit holds one: HOST-OUTAGE-LONG), the arms alternating cut by
cut (W S S W ...), the lengths in a fixed shuffled order written in the jobs before the first. Series `dbts_b1` (15 frames,
HTJ2K lossless), each frame against the host's SHA-256 manifest. A cut counts when it lands inside a fill (`lead_ms` 2 500 after
the visit's first byte, as HOST-OUTAGE).
*Corrected 2026-12-11, on review (H3-OUTAGE-REVIEW B1; H3-OUTAGE-FIX):* `lead_ms` counts from different events in the two arms: for W, the server's
first path row of a new session (`outage.py` `first_since`), after the CONNECT; for S, the marker GET's line in nginx's access log
(`trigger=access`, below). **The instruments' branches**: `lab/host/outage.py`, `lab/host/outage.sh` and `lab/net-client/jump.mjs`'s
`longestSilence` are on `claude/host-outage-long` (`2291ad64e`), not on this branch nor `claude/release-v0`;
`docs/transport/evidence/connection-migration.md` (§3, §5) is on `claude/migration-official` (`265ba3a7b`). A builder starts by
merging both.

**Built first, reviewed before the run** (lab only, tests failing on their mutants): `outage.py trigger=access`, which cuts at
`lead_ms` after S's marker GET (`/mark?visit=<n>`, a 1-byte file the S page asks at its visit's start) appears in nginx's
access log, since S writes no path rows; `h3.mjs` cell O: the fill as one GET `bytes=0-` with the retry above, waits raised to
600 s, its longest silence on the wall clock (`jump.mjs`'s `longestSilence`), each retry with its error's name, and the net log
(`netlog.mjs`): each QUIC session to the host's 4434, its open, its close and the close's QUIC error.

**Checks by intervention, each before its cut counts**: (i) the cut reached the arm: its longest silence is at least L − 0.5 s,
else the cut is void; (ii) at 3 s, S's net log shows one QUIC session across the cut (a second one refutes "no signal, the
connection is kept": said, the cut still counts); (iii) at 60 and 300 s, S's session closes inside the cut with
`QUIC_NETWORK_IDLE_TIMEOUT` near 30 s or `QUIC_TOO_MANY_RTOS` earlier, read from the net log (neither refutes the timeout theory:
said). Uncut visits between cuts give each arm's reference fill.
*Corrected 2026-12-11, on review (H3-OUTAGE-REVIEW B1; H3-OUTAGE-FIX):* check (iii) restated: at 60 and 300 s, read from S's net log the first packet the
client sent unanswered at the cut (its frames: ack-eliciting other than a PING, case (a); only the keep-alive PING, case (b)), the
close's QUIC error and its time after the cut. Predicted: `QUIC_TOO_MANY_RTOS` at 7-11 s in (a), 22-27 s in (b); a close outside
6-28 s, or with another code (`QUIC_NETWORK_IDLE_TIMEOUT` included), refutes the blackhole theory: said, the cut still counts.

**Predicted** (*theory*; W's column is its measured range):

| L | W (HOST-OUTAGE, -LONG) | S |
| --- | --- | --- |
| 3 s | re-dial; resume − R 2.0-2.5 s; 3 of 3 complete | one connection kept; no error the page sees; resume − R 0-3.5 s; 3 of 3 complete |
| 60 s | "asked again" once; 9.0-9.7 s; 3 of 3 | closed 15-31 s into the cut; the body errors; retries fail to R; resume − R ≤ 7 s; 3 of 3 |
| 300 s | "asked again" 11 times; 14.0-34.0 s; 4 of 4 | as 60 s |

*Corrected 2026-12-11, on review (H3-OUTAGE-REVIEW B1; H3-OUTAGE-FIX):* the S cells at 60 and 300 s, replacing "closed 15-31 s into the cut":

| L | S |
| --- | --- |
| 3 s | as above (one connection kept; the shortest blackhole delay, 6.7 s, is longer than the cut) |
| 60 s | `QUIC_TOO_MANY_RTOS`, (a) 7-11 s into the cut or (b) 22-27 s (check (iii) says which); the body errors; retries fail to R; resume − R ≤ 7 s; 3 of 3 |
| 300 s | as 60 s |

S's ≤ 7 s is *derived*: the page's 1 s wait, plus a handshake started before R that completes at its next Initial
retransmission after R (≤ about 2.5 s at quiche's backoff from its initial RTT, `kInitialRttMs = 100` or the round trip Chromium cached for the
server, `ConfigureInitialRttEstimate`; *theory*) or fails at 5 s and is retried
at once by Chromium. **At 60 and 300 s the arms differ in their retry schedules as much as in their transports** (W's five
dials with a doubling timeout, then a re-want; S's flat 1 s): a gap there is named as the schedule's unless (iii) shows it is the
connection's.

**Verdict a length**: S **recovers no worse** when its 3 fills complete and each resume − R is at most W's longest in the same
run; **worse** when a fill does not complete in 600 s or a resume − R exceeds W's longest by more than 2 s; otherwise **not
decided**. It feeds one decision: whether survival argues for or against a GET path beside WebTransport
([`../delivery-prior-art.md`](../delivery-prior-art.md) §8, "migration and 0-RTT decide it on a phone").

**Host time** (*derived*): about 3, 4 and 8 min a cut at 3, 60 and 300 s (the lead, the cut, `rest_s` 150 and the settle), 18 cuts
about 1 h 45 min, two deploys and the checks about 2 h in all, holding HOST-LOCK, after the host rows already queued.
*Corrected 2026-12-11, on review (H3-OUTAGE-REVIEW B1; H3-OUTAGE-FIX):* under-counted. HOST-OUTAGE-LONG measured that the rest plus `settle_s` always ran to
350 s after R (`rest_s` 150, `settle_s` 200: back-to-back visits never leave every session closed), so a cut costs about
L + 2.5 + 350 s: about 6, 7 and 11 min at 3, 60 and 300 s, 18 cuts about 2 h 20 min, two deploys and the checks about 2 h 35 min in
all (*derived*). The rule keeps `rest_s` 150 and `settle_s` 200 for both arms. S writes no path rows, so `outage.py`'s "all sessions
closed" cannot end S's settle: S's settle runs the full 350 s after R, and S's next cut counts only if its visit's net log shows a
new QUIC session for the marker GET (else void, said).

### The rule for the phone's cells with S (local, the owner's sitting; fixed before any row)

**Cells**: the migration cell (`connection-migration.md` §5's instrument and pace, 8 rounds an arm) and survival H1, H2 (5 runs an
arm each) and H3 (3), each with S beside W, in blocks of 2 rounds or runs, W S S W, the host's one free UDP port (4434) given to
the block's server (W's migration server or S, swapped between blocks, each start logged). **S**: nginx as §What ran but
`worker_processes 1` and `error_log ... info`, printed by its start; a fetch arm of `lab/session-survival/index.html`
(`?arm=fetch`: one GET a frame at the pace, or the fill as one ranged GET, with the retry above; each GET's
`nextHopProtocol`) — a build, reviewed before the sitting. Chrome on the phone without flags (the owner's word, 12-08): a first
GET over TCP brings `Alt-Svc`; three warm GETs; **a round counts only if every GET before its first switch reports `h3`**.

**Outcome a switch for S**: `moved`, nginx logs "quic migrated to path" between this switch and the next; `died`, a GET is
answered on a new connection (a new client address with no such line, or a retried GET); `kept`, neither; `fell back`, a GET over
`h2` after the switch. Addresses are replaced by labels before any file is written, as §5 does.

**Checks by intervention**: (i) one block of S with `worker_processes 2` (H3-HOST-RUN's setting) in the migration cell, 4 rounds,
predicted to lose about half its moves (the steering theory above); (ii) each S round's GETs before the switch all `h3` (above).

**Predicted** (*theory*): the migration cell at the 937 ms pace: S `died` at most switches, `moved` at about 0.1-0.3 of them; its
longest wait at the switch to mobile data no longer than W's 1 625-2 668 ms. H1, H2, H3 (a fill in flight at each switch): S
`moved` at most switches with one worker, the fill completes with no fetch error, its longest silence at the switch below W's
H3 noticed 2 095-2 296 ms. **Verdict a cell**: S **survives better** when at least 6 of 8 rounds (4 of 5 runs, 2 of 3 for H3)
move with no error the page sees and its median wait at the switch is at most W's; **the same** when its switches die as W's do;
otherwise **not decided**. Nothing is claimed past this phone, its Chrome, its carrier at that place, the host.

### Fixtures and limits, set now

`dbts_b1` (15 frames, HTJ2K lossless) for cell O; `usb_cine` (64 frames, **lossy-sourced**, a function check) for the phone
cells; the host's ceiling about 53 Mbit/s ([`host-ceiling.md`](host-ceiling.md)), nothing claimed past it; the cut one way on the
host's ports; GitHub-hosted runners (4 vCPU, software GL, a region GitHub picks, Chromium with `--origin-to-force-quic-on`, so
cell O cannot show the TCP fallback or the 300 s "broken" state); one phone. The sources are Chromium 159 and nginx 1.29.8; the
phone ran Chrome 158 and the runners Chromium 141, and field trials can change Chromium's defaults (not read). Never Safari or
Firefox (Firefox opens a new connection after a network change: `connection-migration.md` §3).

### For the owner, in plain words

You asked what happens to an ordinary HTTP/3 download when the connection drops or the phone changes network, next to our
WebTransport. I read Chrome's and nginx's code rather than guess, and wrote the tests; nothing has run yet. For a short drop
(a few seconds), the ordinary download should simply carry on by itself once the line is back, with no reconnection, because
the browser does not even notice; ours notices after 3 seconds and reconnects, which we measured at about 2.5 s after the line
returns. For a long drop (a minute or more), the browser gives the ordinary connection up after 15 to 30 seconds and the page
must ask again for the rest, which is what our viewer already does for itself, so there the two should be close and the test
mostly compares how often each one retries. Changing network on the phone is where they really differ: Chrome on Android can
carry an ordinary HTTP/3 connection over from Wi-Fi to mobile data, but only while a download is under way, and only if the
server is set up to follow it (the nginx we use, as configured, would lose about half of those). Our WebTransport session never
moves; on your phone it reconnected every time, the viewer waiting 1.6 to 2.7 s. The two tests say whether that carrying-over
is real on your phone, and so whether it is a reason to add an ordinary-download path beside ours.

*Corrected 2026-12-11, on review (H3-OUTAGE-REVIEW B1; H3-OUTAGE-FIX):* the "15 to 30 seconds" above is wrong. Chrome's QUIC code has a second detector,
switched on by default, that gives the connection up after about seven unanswered retransmissions: roughly 7 to 11 seconds into
a drop on our host's path, or 22 to 27 seconds if the browser had nothing outstanding when the line went quiet. The same arithmetic
gives the 6.5 seconds we measured for our own session's give-up, which was unexplained. Nothing has run, so no result changes; the
test's written expectations are corrected, and the host time is about 2 h 35 min, not 2 h.

## The phone's cells with S: the tools and their dry run (2026-12-21)

*Built* for §The rule for the phone's cells with S, which is unchanged: the fetch arm
([`fetch.js`](../../../lab/session-survival/fetch.js), its retry in [`fetch-range.js`](../../../lab/session-survival/fetch-range.js));
`h3.sh phone <seconds> <workers> <series>` (S as §What ran with `worker_processes` 1 or 2, `error_log` at `info`, each GET's client
address and port in the access log, both logs' addresses replaced by `remote-N` on the host before either is written); and
`handover.py fetch-summary`, an outcome a switch as the rule defines it, beside the count of new paths nginx refused. Read as
written where the rule is silent: the Alt-Svc GET is left out of the round count (it is TCP by design on a first visit); a
switch with a GET over `h2` reads `fell back` before `died`, and one with a retried GET `died` before `moved`, even with a move
logged in its span; a round with a GET the server answered but its access log lacks (another block's logs) reads `void`, "not in
these logs"; each GET asks its exact range (`bytes=<first>-<last>`), so a fill shorter than the series ends at its last frame.

**Dry run** (*measured*, the tools' check, not the question's answer): one cloud container; nginx 1.29.8 from nginx.org's Ubuntu
`noble` package (`--with-http_v3_module`; S's version, not the product's image) with `h3.sh phone`'s configuration; headless
Chromium 158.0.8127.88 (Playwright), QUIC forced to the relay and its certificate trusted by SPKI; `link_impair.py` at 5 Mbit/s
on UDP and TCP, its `rebind` standing for a move and its `cut` for a death; a synthetic series of 40 random 100 KiB frames, one GET
every 250 ms or the fill as one GET; 2 rounds a case; [`fetch_dry.sh`](../../../lab/session-survival/fetch_dry.sh), rows in
[`../../../lab/session-survival/rows/fetch-dry-2026-12-21/`](../../../lab/session-survival/rows/fetch-dry-2026-12-21/). Every
frame matched its SHA-256; the page saw no failed frame.

| case | outcomes, round 1; round 2 | nginx's error log in the switch's span |
| --- | --- | --- |
| two rebinds, 3 s and 6 s, one worker | `died` `kept`; `died` `died` | "quic no available client ids for new path" 79, 24; 42, 24 times; no "migrated" line |
| a cut at 3 s | `died`; `died` | a new connection at a new port; 3; 4 refusals |
| the fill, one rebind at 2 s | `died`; `died`, the body errored and was asked again from its first byte not read | 51; 207 refusals |
| two rebinds, QUIC not forced (Alt-Svc alone) | `void`, `void`: "a GET before the first switch over h2" | — |
| two rebinds, two workers | `died` `kept`; `died` `died` | 13, 4; 0, 16 refusals |

So the reader tells `died`, `kept` and `void` apart from nginx's own lines, and the round-count rule refuses a round on TCP
(Chromium did not take Alt-Svc's `h3` for a certificate trusted by SPKI alone: *theory*, not read). `moved` was never reached
on this host, so it is checked by the reader's crafted logs alone.

**Found on the way** (*measured* here; the mechanism *from source*): nginx did not move a Chromium connection once. A new path
needs a client connection ID nginx has not used — `/* new path requires new client id */` then, with none, "quic no available
client ids for new path" (`ngx_event_quic_migration.c`, 1.29.8) — and Chromium's client does not issue one:
`quic_session_pool.cc` builds the connection with the server's ID alone, quiche starts the default path with
`/*client_connection_id=*/EmptyQuicConnectionId()`, and its `QuicConnection::set_client_connection_id()` says "Note in Chromium
client, set_client_connection_id is not called and thus self_issued_cid_manager_ should be null." (`quic_connection.cc`, google/quiche
`abb622a0f0ed`, read 2026-12-21).
*Theory*: if Chrome on Android behaves so, S reads `died` at every switch on the phone, not `moved`, whatever its worker count;
the rule's H1, H2 and H3 prediction ("`moved` at most switches with one worker") would be refuted, and the two-worker control
has no moves to lose. The rule is not edited here; the sitting's rows decide.

**Not run here**: the phone (Chrome on Android, its networks, `handover.py run`'s adb half with `--arms fetch`), and `h3.sh
phone` on the lab host (its own check; it needs the host's hold; run after the review's fixes, below).

### Rerun after the review's fixes (2026-12-21, evening)

*Fixed*: each GET asks its exact range and checks the answer's `Content-Range` (a fill shorter than the series ran past its buffer
and asked again every second until it gave up); a round with an answered GET missing from the access log reads `void`, "not in these
logs" (it read `kept`). **Dry run redone** (*measured*, the tools' check): `fetch_dry.sh 2` as above, the same nginx package
(sha256 `7d743df9…`) and Chromium, plus a fill of 30 of the 40 frames; rows in
[`../../../lab/session-survival/rows/fetch-dry-2026-12-21b/`](../../../lab/session-survival/rows/fetch-dry-2026-12-21b/). The same
picture: rebinds `died` then `kept` or `died`, the cut `died`, the whole fill and the short fill (30/30 frames, the body asked again
once) `died`, Alt-Svc alone `void`, two workers as one; 0 "migrated to path" lines, 774 refused paths; every frame matched its
SHA-256, no failed frame. The same rows read with empty logs give `void`, "not in these logs", for all 12 rounds. Fixtures and
limits: one cloud container, loopback behind a userspace relay at 5 Mbit/s, a synthetic series of random 100 KiB frames; no phone,
no radio, no timed claim.

**`h3.sh phone 60 1 usb_cine` on the lab host** (*measured*, its own check, 2026-12-21 17:50 UTC, at `b62b183e0`): S started
with `worker_processes 1` and `error_log` at `info`, answered its three own GETs (200, over TCP), wrote both logs with the
client's address as `remote-1`, and stopped after 60 s, its container removed; rows in
[`../../../lab/session-survival/rows/h3-phone-host-check-2026-12-21/`](../../../lab/session-survival/rows/h3-phone-host-check-2026-12-21/).
Not checked there: a GET over HTTP/3 and a migration line, since no HTTP/3 client on the host can change its port; the phone's
sitting is the first to exercise both.
