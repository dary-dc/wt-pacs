# The exact frames under loss at mobile round trips: WebTransport against WebSocket, HTTP/2 and HTTP/3 `fetch`

*Pre-registered 2026-12-22 by a session that will neither build nor run it. **Protocol only: nothing here is measured.**
Every prediction is **theory** (arithmetic marked **derived**); a number from a run cites its file. This page is pushed
before the first counted row, and the run cites the commit that holds it. An amendment goes in before a counted row
or not at all. Amended 2026-12-22, before any row, for its review's four blockers and eight minor findings
(`claude/work-ledger:docs/queue/HTJ2K-TRANSPORTS-PROTOCOL-REVIEW/findings.md`) by a session that wrote neither.*

## 1 · The decision

**Does the WebTransport server earn its place over a standard HTTP server for the exact frames, and on which links?**
The codec is fixed (HTJ2K, the stored bytes, `dbts_b1`), so only the transport varies.

Verdicts are `aa_rule.py`'s words for an arm's ratio to WT (§8): `worse` (the arm slower), `better`, `tie`, `not
conclusive`, `undecided`.

| outcome, per link form (§4) | what it leads to |
| --- | --- |
| **A.** H2 and H3 both `worse` on at least one of F, J, G, and neither `better` on any, in both runs | WT earns its place on that form; the design names the form |
| **B-H2.** H2 `tie` or `better` on F, J, G and JF, in both runs | a stock server does as well for the exact frames on that form, **on two conditions where it is deployed**: kernel `bbr` and `tcp_notsent_lowat` 16 kB (§5). A decision page for the owner on serving them by `GET` from a stock server (a second wire, structural: [`../delivery-prior-art.md`](../delivery-prior-art.md) §8) |
| **B-H3.** H3 `tie` or `better` on F, J, G and JF, in both runs, and not B-H2 | an HTTP/3 `GET` path **inside this server, on its quinn controller**, does as well; not that a stock server does (§5: stock nginx over HTTP/3 is not an arm). A decision page for the owner on a `GET` path we would still run, beside or instead of WT's frames (structural, as above) |
| **C.** Anything else (a split, `not conclusive`, `undecided`, or the runs disagree) | not decided on that form; nothing changes; the cells are named |

B-H2 and B-H3 can both hold; B-H2 is then the one reported first, as the stronger. Across forms: B-H2 on every lossy
form means WT's only remaining claims for the exact frames are those already on file (the ask during a fill, the
dial, the server's CPU; §3); B-H3 alone on every lossy form means the same claims are WT's against a `GET` path we
would still build and run. A on any lossy form keeps WT for the exact series, scoped to the forms where it holds.
**How it serves the value statement**: it says whether the wire we maintain buys the phone a faster fill and a sooner
jumped frame on a lossy mobile link, or only costs us a server.

## 2 · Published results, read first: which would make a cell needless

* **Liu et al., *Performance Comparison of HTTP/3 and HTTP/2: Proxy vs. Non-Proxy Environments*** (arXiv 2409.16267v3,
  read 2026-12-22). Setup: "A fixed 10 Mbps bandwidth is applied in all tests"; loss 0, 2 and 4 % at 0, 25 and 50 ms;
  "Nginx serves as the web server"; "We employ Cubic as the CCA on the client side, and New Reno on the server side
  for both QUIC and TCP." Finding: "With a proxy and BBR, H2's time decreased to 10 seconds, an improvement of 90%."
  … "However, other CCAs like Cubic and New Reno did not show such gains." … "BBR-enabled proxies significantly
  enhance H2's performance, allowing it to approach H3's level." **It makes needless** any cell that races arms on
  different controllers under 1–3 % loss: that measures the controller. So no arm here keeps a controller of its own
  (§5), and stock nginx over HTTP/3, whose QUIC controller cannot be set (§5), is not an arm. It does **not** answer
  these cells: no WebTransport or WebSocket, files and page loads rather than frames needed in order, no jump, no wait
  between frames, 10 Mbit/s only.
* **Sander, Kunze, Wehrle, *Analyzing the Influence of Resource Prioritization on HTTP/3 HOL Blocking and
  Performance*** (TMA 2022, the authors' copy, read 2026-12-22): "We find that for bursty loss, e.g., from
  congestion, sequential scheduling achieves good web performance, but that parallelism can help for increasing
  random loss rates"; "for higher bandwidths, lower RTTs, or burst loss, parallelism is detrimental". Tested: 2 Mbit/s,
  100 ms, random 0–5 % and 2 % in bursts of 5–15. **It makes needless** an HTTP/3 arm with several frames in flight on
  the burst forms (and this repository measured that shape slower on the wait between frames at 1 % bursty loss,
  [`stacks.md`](stacks.md) §6.1 HOL, ×1.598). On random loss it leaves that shape open: §9 names it as a limit.
* **No published measurement found** of WebTransport against WebSocket or `fetch` under controlled loss in a browser
  (searched 2026-12-22); the nearest is an informal localhost benchmark at 15 % loss (`github.com/Sh3b0/realtime-web`),
  not a measurement by this page's rules. So no cell below is made needless by a WebTransport result.

## 3 · What is on file, and is not repeated

* [`stacks.md`](stacks.md) §5–§6.5 and its §6.6 (on `claude/transport-design` at `dd7548948`, not on the release)
  (2026-11-17 to 19): the four stacks on the relay, WT then `cubic-restart` on **one
  shared stream**. On file there and not re-run: the clean fill at 90 Mbit/s (all tie), the cold first frame at 2–56 ms,
  the ask after a fill (AA), the credit bound at 0.8 s (CR), bytes and CPU, an ask during a fill at 0.1 % loss, and one
  lossy form (20 Mbit/s, 40 ms, 1 % bursty) on the cubic family.
* [`h3-fetch.md`](https://github.com/dary-dc/wt-pacs/blob/claude/h3-phone-cell/docs/transport/evidence/h3-fetch.md)
  (`claude/h3-phone-cell`): WT against stock nginx over HTTP/3 on a real path with the path's own loss, 113–196 ms;
  on the release (`bbr`, ranked streams) the 34 MB fill favours WT (+6 to +8 %) and single frames favour nginx; an
  ask during a fill not decided.
* [`../../design/wire.md`](../../design/wire.md) §1 *Timed since*: the WebSocket ties WT's fill at 90 Mbit/s and 2 ms,
  and its first picture at 20 Mbit/s, 40 ms and 1 % loss.

**The cells nobody has**, and so this page's only cells: 1 % and 3 % loss, random and in bursts, at two mobile round
trips, on the release's transport (`bbr`, one stream a frame, asks ranked above the fill), each arm on the same
controller family; for each, a fill, a jump during a fill, and the wait between frames.

## 4 · Link forms

The relay `lab/scripts/link_impair.py --tun` (QUIC and kernel TCP share one queue and one clock each way; "Claim nothing
through the TUN above 100 Mbit on this host", [`../../rig-limits.md`](../../rig-limits.md) §3). Every form: 20 Mbit/s
each way, a tail-drop queue `--queue-ms 100`, `--self-timing`. **Loss applies each way** (`link_impair.py` builds
both of the TUN plane's pipes lossy): ACKs, asks, `GET`s and handshake packets are dropped at the form's rate as data
is. One relay process a visit (§8).

| form | one-way delay (RTT) | loss |
| --- | --- | --- |
| `c40`, `c150` | 20 ms (40), 75 ms (150) | none: the run's own control, not a decision |
| `r1-40`, `r1-150` | as above | `--loss 1`, iid |
| `r3-40`, `r3-150` | as above | `--loss 3`, iid |
| `b1-40`, `b1-150` | as above | `--loss-model ge --ge-p 0.2525 --ge-r 25` |
| `b3-40`, `b3-150` | as above | `--loss-model ge --ge-p 0.7732 --ge-r 25` |

**Why these** (all **assumed**, none fitted to a radio). 40 ms: LTE's idle median, "minimum, average and maximum RTT
using LTE network are 27, 38, 51 ms" (Walelgne et al., quoted in `claude/link-targets:docs/transport/link-profiles.md`).
150 ms: past that source's "90% … less than 100 ms" and short of the loaded cellular 405 ms lower quartile there; it is
also the band of this repository's real paths (113–196 ms). 20 Mbit/s: below LTE's quoted 27–85, so the relay and the
host stay far from saturation. Bursts: in the relay's Gilbert model a bad state drops every packet and is left with
`--ge-r`, so a burst averages 1 ÷ 0.25 = **4 packets** and the loss is p ÷ (p + r) = **1.00 % and 3.00 %** (derived).

## 5 · Arms, each at its best

One machine, one series, the same coded frames and digests. **One controller family on every arm: BBRv1.** quinn's
`bbr` is "a port of quiche's BBRv1, not BBRv3" (`server/src/transport/tuning.rs`); the kernel's `bbr` is Linux's BBRv1.
Both pace. Their implementations differ; that difference is named, not removed.

| arm | client | server | why this is its best |
| --- | --- | --- | --- |
| **WT** (reference) | the release's downloader, `ts/session.ts` | the release's tip, defaults (`bbr`, one uni stream a frame, asks ranked above the fill, the opening ask) | the product as it ships; the WASM client ties on the wire ([`stacks.md`](stacks.md) §6.1) and is not run |
| **WT′** | WT again | the same | the A/A arm |
| **WS** | `ts/ws-session.ts` | the release's `--websocket`, kernel TCP + TLS 1.3, kernel `bbr` | the product's own fallback, `TCP_NODELAY` set by the server |
| **H2** | the fetch carrier, fill shape | stock nginx (the version the product's web image ships), HTTP/2 over TLS 1.3, `tcp_nodelay on`, kernel `bbr`, the series as one file of stored frames | the fill shape: one ranged `GET` from the first owed byte to the fill's end; a jump aborts it, `GET`s the frame, then `GET`s the rest **from the first byte not received**. Fastest measured for an ask during a fill (H2-fill ×0.501–0.682 and H3-fill ×0.525–0.548 of WT, the two forms' medians, `stacks.md` §6.6 on `claude/transport-design` at `dd7548948`, not on the release); the frame shape was ×1.9–2.0 there and buys a TCP connection nothing under loss |
| **H3** | the fetch carrier, fill shape | an HTTP/3 `GET` path on a quinn endpoint of its own in the server process (the build of [`stacks.md`](stacks.md) §5.7 item 1), from the same `TransportTuning`, so `bbr` | as H2. Stock nginx is not used: its QUIC sender has its own CUBIC and no pacing (`h3-fetch.md` §What differs at the sender) and cannot be set, which §2's first source says would measure the controller |

**The TCP arms' controller.** Both sysctls below are per network namespace. Before nginx and the WS server start, the
run writes `bbr` to `/proc/sys/net/ipv4/tcp_congestion_control` inside the server's namespace (**measured** writable
inside a cloud container's `unshare -rn` on 2026-12-22, by the review of this page: available `reno bbr cubic`; an
earlier container could not, [`stacks.md`](stacks.md) §5.7) and reads it back: the pilot's first check (§8 check 1).
If the write is refused, the run stops on that machine and says so: the TCP arms are not run on another controller.

**The TCP arms' send buffer.** Both run with `net.ipv4.tcp_notsent_lowat = 16384` in the server's namespace (written
there the same way, measured writable the same day), the setting an HTTP/2 server tuned for priorities runs with. For
H2 it keeps a jump from waiting behind megabytes of unsent socket buffer. For WS it does not shorten J: the server
writes a whole frame and flushes before it reads the next ask (`server/src/transport/websocket.rs` `send_frame`), so
the ask waits for the frame being written (§7); WS keeps the setting so both TCP arms share one host setup. The
kernel's default (unlimited) is not an arm. If the machine refuses the write, the run says so and no TCP arm's loss
on J (§6) counts against it.

## 6 · Cells and metrics

Two visit kinds a round, each arm: **plain** (a fill of frames 0–15, 34.3 MB) and **jump** (the same fill; when frame
4's last byte lands, the page asks for frame 40, outside the fill, so no arm has a byte of it in flight). *t₀* is the
page's call for the dial or the ask ([`stacks.md`](stacks.md) §5.7 item 2). A time ends at a frame's **last byte**, so
the decode stays out; every frame is checked against the series' digest.

| metric | from | value a visit | decides? |
| --- | --- | --- | --- |
| **F**, the fill | plain | the dial's *t₀* → frame 15's last byte | yes |
| **J**, the jump | jump | the ask's *t₀* → frame 40's last byte | yes |
| **G**, the wait between frames | plain | the largest of the 15 gaps between frame *k*'s in-order completion and *k*+1's (in-order: *k* and every frame before it complete) | yes |
| G99 | plain | the p99 of an arm's gaps pooled over its rounds (150 a run) | reported beside G; with 150 gaps it is the second largest |
| F0, the first frame | plain | *t₀* → frame 0's last byte | informs only (on file at 2–56 ms clean) |
| JF, the fill after a jump | jump | the dial → the last of frames 0–15 | for B only (§1): an HTTP arm that ties F, J and G but finishes the series later after a jump, its aborted fill's bytes sent again, has not done as well |

## 7 · Predictions (theory), and what refutes each

Ratios are the arm's to WT in the same round; < 1 is faster. A prediction **holds** when the median ratio lies in its
band, else it is a **miss**, reported beside it. WT′ ties WT everywhere.

**WT's own times (derived).** A frame is 2.15 MB, 0.86 s at 20 Mbit/s; the fill's 34.3 MB is 13.7 s on the wire. BBRv1
does not cut its rate on loss alone, so at 1–3 % the fill stays near the link: **F ≈ 14–15 s** on every form, + ~1 s at
150 ms for the dial and startup. G ≈ 0.86 s clean; a loss holds a frame's completion about one RTT for its
retransmission, so **G ≈ 0.9 s at 40 ms and ≈ 1.0 s at 150 ms** on lossy forms. J ≈ the request (½ RTT) + the bytes
already sent ahead of the ask (~one BDP: 0.1 MB at 40 ms, 0.375 MB at 150 ms) + the frame: **≈ 0.95 s at 40 ms, ≈ 1.1 s
at 150 ms**, plus about one RTT at 3 %.

| arm | F | G | J | why (theory) |
| --- | --- | --- | --- | --- |
| H3 | ×0.97–1.03 everywhere | ×0.95–1.05 | ×0.90–1.10 | the same quinn and controller; one stream per fill against one per frame changes nothing when frames go in order; the abort clears the server's queue as the ranked ask jumps it |
| H2 | ×0.95–1.05 on `c` and `r`; ×0.95–1.15 on `b3` | ×0.95–1.10 on `c` and `r`; ×1.0–1.4 on `b3-150` | ×0.9–1.3 | the same family on the kernel; one ordered byte stream holds every byte behind a hole, but frames are needed in order anyway, so the hold shows only when a burst takes a retransmission too (TCP's RTO, floor 200 ms, against QUIC's probe timeout) |
| WS | as H2 | as H2 | ×1.5–2.0 | as H2 for F and G. For J the server reads an ask only between frames (`websocket.rs` `send_frame` feeds a whole 2.15 MB frame and flushes): an ask landing ~one RTT into frame 5 waits for its other ~0.7–0.8 s, so J ≈ 1.7 s against WT's 0.95–1.1 s (**derived**) |

**What refutes the page's lean** (that the HTTP arms tie WT on every lossy form): any arm's F outside ×0.95–1.05 on an
`r` form; H3 outside its bands anywhere (it would mean the protocol, not the stack, matters); a TCP arm's G above its
band's top on a `b` form (×1.4 on `b3-150`, ×1.10 on the others), a cost of bursts larger than the theory allows. A
form the table does not name (`b1-*`, `b3-40`) takes the `c` and `r` band.

## 8 · The rule, fixed before any row

**Checks by intervention, before a form's first counted round**, each in the pilot (*Rounds* below), each with a mutant
the build row breaks on purpose and watches fail:

1. **The controller.** The server's banner prints `congestion=bbr` for WT and H3; `ss -tin` on the server's sockets
   reads `bbr` for H2 and WS **every visit** (a visit that reads anything else is `VOID`). Mutant: the kernel default
   left at `cubic`.
2. **The loss is what the form says, each way.** The relay's tally (`tun client->server … lost`, `server->client …
   lost`), pooled over the form's pilot, within ±20 % of its loss **in each direction**; on a `b` form the TUN drop
   log's mean run length (consecutive arrival indices in one direction) within 3–5 packets in each direction. The log
   is owed by the build: `--drop-log` today refuses anything but `--udp` (`link_impair.py`: "--drop-log logs the udp
   plane's FIFO: --udp, without --fq-codel"). Mutants: `--ge-r 100` (runs of one) fails the run length; the log
   written for one direction only fails its own check, that each direction's line count equals the tally's `lost`.
3. **The protocol.** Every `fetch` records `nextHopProtocol` `h2` or `h3` as its arm says; a WS visit records the
   upgrade. Otherwise `VOID`. Mutant: the H3 arm without the force-QUIC switch.
4. **The jump took effect.** In every fetch-arm jump visit frame 40's last byte lands before the fill's remaining frames
   (the defect [`stacks.md`](stacks.md) §6.5 found); otherwise the run stops. Mutant: the `await` of §6.5 restored.
5. **The bytes.** Every frame matches the digest; one failure stops the run, never voided.

**Order.** Per form, a Williams square over the five arms (`lab/order.mjs`), ten rounds a period, one period a run;
in each round the arms' plain visits, then their jump visits, in the square's order. **A relay process a visit**,
started before the visit's server and browser and stopped after them, its `--seed` drawn per visit from (form, run, round, arm, visit
kind) and written in the row: no two visits share a draw, WT and WT′ included, so the A/A spread carries the loss
draw's variance as every other arm's ratio does. A fresh browser profile a visit, 10 s idle between visits. Forms run
in this order: `b3-150`, `r3-150`, `b1-150`, `r1-150`, `c150`, then the same at 40 ms.

**Rounds.** A pilot of two rounds a form, not counted, may set only the visit timeout: one a form and visit kind,
for every arm, 3× the slowest arm's pilot median; its choice is an amendment here before the form's first counted
round. Then **ten counted rounds a form, in each of two runs** on two machines of the
same kind (two GitHub-hosted `ubuntu-24.04` runners, or two cloud containers; one kind for both, named). A form is one
job on one machine, so its arms are always interleaved on one machine; no time is compared across machines.

**Amendment, 2026-12-22, from the pilot, before any counted row** (by the run's session; pilot rows
`lab/htj2k-transports/rows/pilot-1/` from runner run 50973892182 at `18561f4c3`, and `pilot-2/` for `b3-150` and `b3-40`
from run 50976195540 at `a76b78393`; not counted). *Visit timeouts*, plain / jump in s, 3× the slowest arm's pilot
median (the lower of its two visits; a visit's time is the whole visit, dial to its end; `lab/htj2k-transports/timeouts.json`):
`b3-150` 49.6 / 61.2 · `r3-150` 51.0 / 58.7 · `b1-150` 47.8 / 59.0 · `r1-150` 48.7 / 61.2 · `c150` 47.4 / 58.3 ·
`b3-40` 46.1 / 59.2 · `r3-40` 45.6 / 59.2 · `b1-40` 44.5 / 56.6 · `r1-40` 44.5 / 59.3 · `c40` 44.1 / 59.1.
*Readings the build makes of this section, fixed now*: a visit whose dial or `fetch` the link failed before its owed
frames landed (the pilot saw a WebTransport opening handshake fail at `b3-40` and an H3 fill's `fetch` fail at
`b3-150`) is the link's doing, not a machine fault, so it is not `VOID`: it is kept as `failed` and counted as a `TIMEOUT` at the
limit; check 4 excludes the one fill frame in flight at the ask; a TIMEOUT jump visit whose ask never went takes the
limit as J; check 2's per-visit count (lines = `lost`, each way) voids the visit and its pooled part runs on the pilot.

**A visit past its timeout counts against its arm, never `VOID`.** It is stopped, kept as `TIMEOUT`, and each metric
it did not reach takes the time at the timeout (G: the larger of the gaps seen and the time since the last in-order
frame), so its ratio is a lower bound on the arm's, ranked slowest; a WT visit timed out makes the round's other ratios
upper bounds, and both timed out give 1. Each arm's `TIMEOUT` count is printed per form and metric.

**`VOID`** (a visit, kept in the rows with its reason) is a machine fault only: the relay's guard p99 above 1 ms; any
core above 95 % busy over the visit; check 1, 2 or 3 failing; a crash of the relay, the server or the browser. A form
with more than 25 % `VOID` reports its strict and round-paired readings.

**The noise rule and the verdict.** Per form, metric and arm: the round-paired ratios to WT judged by
`lab/scripts/aa_rule.py run1.json --confirm run2.json --bar 0.05` against WT′, which prints `worse` (the arm
slower than WT), `better`, `tie`, `not conclusive` or `undecided`: `worse` and `better` must hold in both runs; `tie`
is judged on run 1's A/A spread. "The HTTP arms" are H2 and H3. Outcome A, B-H2, B-H3 or C (§1) per form from F, J
and G (and JF for B), and only where both runs agree. WS is reported on the same rule and decides nothing of §1: it
is ours.

**Where the host saturates.** The TUN above 100 Mbit/s (every form at 20); Chromium's receive path at ~100 MB/s
([`../../rig-limits.md`](../../rig-limits.md) §1). The busiest core's median and maximum are printed per form. Nothing
is claimed for a rate, a core count or a browser the run did not have.

**Owed by the build** (the run's row, on this branch; lab only, `scripts/check_lab_absent.sh` green): the driver from
`claude/transport-arms:lab/transport-arms/` brought onto the release (arms WT, WT′, WS, H2 on nginx, H3 on the quinn
`GET` path), the jump to frame 40, the resume from the first byte not received, metric G, the five checks and their
mutants; for H2, nginx serving the series as one file of stored frames and the client an index of each frame's byte
offset and length; a `Range` carrier in the fetch carrier (`claude/transport-arms`' carrier asks the `GET` path by frame
index, `lab_get.rs` `route`), and `Range` on the quinn `GET` path, both for "the first byte not received"; the `GET`
endpoint's controller in check 1's banner; the TUN plane's drop log (check 2: one line per model drop, its direction
and its arrival index in that direction), with its mutant; the relay per visit and its seed in the row; if it runs on
GitHub runners, a workflow file of its own as
`claude/work-ledger:docs/queue-measure-2026-12-22.md` §Rules of this file sets it.

## 9 · Fixtures and limits, set now

* **Bytes**: `dbts_b1` frames 0–15 (34 277 351 B) and 40 (2 123 432 B), HTJ2K lossless; one series of one dataset
  (`docs/FIXTURES.md`).
* **Links**: a userspace relay's model, assumed and not fitted to a radio; loss independent of load; no reordering, no
  jitter, no handover, no loaded queue past 100 ms.
* **Machines**: 4-vCPU cloud machines without a GPU, headless Chromium (the version printed), never a phone, Firefox or
  Safari.
* **Controllers**: BBRv1 in two implementations (quinn's, Linux's); nothing here says what CUBIC or BBRv3 would do.
* **H3's shape**: the fill shape only. On random loss a shape with several frames in flight may do better (§2's second
  source); if H3 is slower than WT on G on an `r` form, that is reported as a limit of the arm, not as a verdict
  against HTTP/3, and the frame shape is the follow-up.
* **The link, not the decode, binds** in every cell by construction (the metrics end at the last byte); whether a
  phone's decode binds first at 20 Mbit/s is not measured.

## 10 · For the owner, in plain words

We want to know whether our own way of sending the exact images (WebTransport) does better than an ordinary web
server on the kind of link a phone has: a round trip of 40 or 150 ms, with 1 or 3 % of packets lost, either one at a
time or a few in a row. Earlier tests either had no loss, used a different setting in our server than the one we
ship now, or raced servers that each used their own congestion control, which a published study shows mostly
measures that control and not the protocol. So here every contender uses the same kind of congestion control, and we
time three things a reader feels: how long the whole 34 MB load takes, how long a jump to a far image takes in the
middle of a load, and the longest wait between one image and the next. The expectation, before anything is run, is
that the ordinary server ties us on all three, at most losing a little when losses come in bursts on the long round
trip. An ordinary HTTP/2 server would tie only with two settings made where it runs; an HTTP/3 contender is a path
inside our own server, so its tie would say HTTP/3 can carry the images, not that we can drop our server. A load that
stalls counts against whoever stalled; it is not thrown away. If that holds, our server's advantage for these images
would rest only on what is already measured elsewhere; if
it does not, we will know on exactly which links it earns its place. Nothing has been run yet.
