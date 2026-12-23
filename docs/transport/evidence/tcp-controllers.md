# Each transport under each controller: does QUIC's missing head-of-line blocking show, or the controller?

*Opened 2026-12-23 by the session that builds and runs it, from the owner's two questions of 2026-12-23: can a WebSocket
run BBR and the others, to compare; and is it right that, with no lost packet holding up the rest, QUIC is faster or the
same depending on loss. Pre-registered here before the first counted visit; the commit that carries this section is
cited in §10.* Labels: **theory**, **derived**, **measured**, **source**.

## 1 · The decision

Which of the two moves a reader's wait on a lossy link: the transport (QUIC's streams against TCP's one byte stream) or
the congestion controller (CUBIC or BBR, each in two programs). Outcomes, and what each leads to:

* **The controller** (§7's rule, F): the controller pairs differ and the crossed pairs (one family, two transports) tie.
  Then the fill's speed is not a reason to keep QUIC; the controller choice (`bbr-delivered` proposed, design.md §Open)
  is what to decide, and the WebSocket fallback costs a reader no fill time under the same family.
* **The transport** (F): a crossed pair differs on two or more lossy forms by more than its controller pair. Then QUIC
  is faster for the fill on its own account, and the WebSocket fallback has a measured price.
* **Head-of-line blocking shows** (G or J): WS is `worse` than WT under the same family on two or more lossy forms and
  ties on `c40`. Then one stream a frame (WIRE.md §Media streams) earns its place by measurement; **it does not show**:
  its benefit is unproven on these frames, and a cell with small frames is owed (§8).

## 2 · Known, not re-run

* HTTP/2 under the kernel's BBR beside our WT under quinn's BBR, twenty forms, 20 Mbit/s:
  [`exact-frames-under-loss.md`](exact-frames-under-loss.md) §11 (measured): WT fills ahead of WS by ×1.01–1.06 at 40 ms,
  WS jumps in ×0.47–0.98 of WT's time; the QUIC arms overflow the queue at 150 ms, the TCP arms do not, so that page could
  not tell the transport from the sender. One family (BBRv1) only; nothing under CUBIC.
* A WebSocket under the kernel's BBR on clean links up to 1 Gbit/s: [`fast-link.md`](fast-link.md) §7 (measured).
* quinn's `bbr` sends about twice what a 150 ms path holds; `bbr-delivered` holds it to 1.04–1.25:
  [`the-window-from-the-delivered-rate.md`](the-window-from-the-delivered-rate.md) §9 (measured, the same rig).
* The shared stream's loss tail is a tie, QUIC against TCP under one controller (frame gap p99 1 368 ms against 1 522
  at 1 % loss, measured, [`../../design/wire.md`](../../design/wire.md)); since 2026-12-11 each frame has its own stream,
  and that tail is not measured. This page measures it.

*Missing, which this page adds:* the product's client over both transports under loss with the controllers crossed, and
quinn's `bbr-delivered` beside them.

## 3 · Arms

The transports rig as it is ([`lab/htj2k-transports/`](../../../lab/htj2k-transports/README.md): the release's downloader
and the series-server, a fresh server, relay and browser a visit, a Williams order a round), six arms:

| arm | transport | controller |
| --- | --- | --- |
| WT | WebTransport (QUIC, one uni stream a frame) | quinn's `bbr` |
| WT′ | the same, a second copy: the A/A | quinn's `bbr` |
| WT-cubic | the same | quinn's `cubic-restart` (Cubic, slow start restarted after a silence) |
| WT-delivered | the same | quinn's `bbr-delivered` (its window held to 2 × the BDP a round delivered) |
| WS | WebSocket (TCP, one byte stream) | the kernel's `bbr` |
| WS-cubic | the same | the kernel's `cubic` |

The kernel's controller is the server namespace's default (`net.ipv4.tcp_congestion_control`, written per visit before
the server starts, `tcp_notsent_lowat` 16384 beside it) and **read back from each of the server's sockets** (`ss -tin`,
the kernel's own per-socket name); a visit whose sockets read another is VOID (check 1). The server is not changed to
call `setsockopt(TCP_CONGESTION)`: a new socket takes the namespace's default (theory, `tcp_init_congestion_control`),
and the read-back is per socket either way. Every arm keeps the server's other settings (quinn's initial window, GSO).

**Crossed pairs**, the only ones that may speak of the transport: WS against WT (BBRv1, two programs), WS-cubic against
WT-cubic (CUBIC, two programs). The kernel's and quinn's controllers are different programs: a difference inside a
crossed pair is the transport's **or** its programs', never the transport's alone; a difference that appears in both
crossed pairs with the same sign is the transport's more likely than either program's (theory).

## 4 · Cells

All through the relay's TUN plane (`lab/scripts/link_impair.py`), the queue tail-drop, 100 ms unless named:

| form | link | loss |
| --- | --- | --- |
| `c40` | 20 Mbit/s, 40 ms | none (the control) |
| `r1-40` | 20 Mbit/s, 40 ms | 1 %, independent |
| `b1-40` | 20 Mbit/s, 40 ms | 1 % in bursts (Gilbert–Elliott, mean run 4) |
| `r1-60-50` | 50 Mbit/s, 60 ms | 1 %, independent |
| `c40-q400` | 20 Mbit/s, 40 ms, **400 ms queue** (the deep queue) | none |
| `c40-police` | 20 Mbit/s, 40 ms, **10 ms queue** (25 000 B) | none: the policer |

**The policer** (derived): a token bucket of B bytes filled at R and a tail-drop queue of B bytes served at R drop the
same packets, since the queue's backlog is always B minus the bucket's tokens; the queue only delays what it passes, by
at most B/R, 10 ms here. So `c40-police` is a policer of a 25 000 B bucket, its packets up to 10 ms late.

## 5 · Readings, kept apart

Per visit (`lab/htj2k-transports/checks.mjs`): **F**, the fill's end (frames 0–15, plain visits); **G**, how long a frame
waits, the longest gap between two consecutive frames' completion in a fill (the 15 gaps kept); **J**, an asked frame
during a fill (frame 40 asked as frame 4 lands, jump visits) and **JF** that fill's end. Beside them: **B**, the server's
IP bytes sent ÷ the envelope bytes owed, and **resent**, its retransmitted bytes (quinn's lost bytes, the kernel's
`bytes_retrans`); the relay's drops each way (loss and overflow); the server process's CPU ms over a visit.

## 6 · Predictions (theory), and what refutes each

* **P1, the fill follows the controller.** `c40`: every arm within ×0.97–1.06 of WT (the link binds; measured WS ×1.01–1.06
  there before). `r1-40`: the CUBIC arms ×3–9 of WT (Mathis et al.'s 1.22 · MSS ÷ (RTT · √p) gives 3.5 Mbit/s at 40 ms and
  1 %, ×5.7 the link's time; BBR filled in 0.11–0.12 of Cubic's time on the relay before, ×8–9), the BBR arms ×0.95–1.10.
  `r1-60-50`: the CUBIC arms further behind (the same formula, 2.4 Mbit/s against 50, about ×10–20). `b1-40`: the CUBIC
  arms behind by less than at `r1-40` (a burst is mostly one cut), ×1.5–5. `c40-q400`: F ties (the link binds).
  `c40-police`: the CUBIC arms behind (each bucket overflow is a cut), the BBR arms near the link's time. Inside a family,
  the crossed pairs tie or are not conclusive. *Refuted* if, on a lossy or policed form, a crossed pair's verdict is
  `worse` or `better` with its median ratio further from 1 than its controller pair's.
* **P2, a frame's wait shows no head-of-line blocking here.** A lost packet costs its frame about one round trip and a
  half on either transport (the loss is noticed and the packet resent); on WS it also holds every byte behind it, but the
  frame behind is still arriving: a frame is about 2.1 MB, 0.86 s at 20 Mbit/s, against a 40–60 ms repair. So G follows
  the frame's size and the controller's rate, and any transport effect is at most one repair, under 7 % of G at 40 ms.
  *Predicted:* crossed pairs `tie` or `not conclusive` on G everywhere; G follows the controller on the lossy forms.
  *Refuted* if WS is `worse` than WT on G under both families on two lossy forms.
* **P3, the ask is where head-of-line blocking could show.** WT's asked frame goes on its own stream ranked above the
  fill; WS's asked bytes go behind the fill bytes already in the socket (16 384 B unsent plus a window in flight, about a
  BDP, 100 000 B at 20 Mbit/s and 40 ms). At 1 % loss that window holds a lost packet about half the time (derived: 70
  packets), so WS's J has about one repair more in about half its visits: about +40–60 ms at the median, more in its tail.
  Against that, quinn's `bbr` keeps more in flight ahead of the ask (§2: WT jumped slower than WS before). *Predicted:*
  crossed pairs within ±0.3 s on J at the 40 ms forms; on `c40-q400` the CUBIC arms' J at least 0.3 s over WT's (the
  queue they fill sits ahead of the ask); WS's J under each family at most as fast as at `c40` plus 0.1 s. *Refuted* (the
  blocking shows) if WS is `worse` than WT on J under both families on two lossy forms and `tie` on `c40`.
* **P4, bytes and CPU.** B at 1.00–1.10 on every arm at `c40` (measured 1.04 before); WT above WT-delivered on
  `c40-q400`; on `c40-police` the BBR arms resend 3–20 % (BBRv1 does not cut on loss), the CUBIC arms under 3 %. The
  server's CPU a fill: WS and WS-cubic a third to a tenth of the WT arms' (measured 155 against 275–1 795 ms before; the
  kernel's TCP against quinn in user space).
* **P5, the A/A.** WT′ ties WT on every metric of every form. A form where it does not is read as noise for that metric.

## 7 · The rule, fixed before any counted row

`lab/tcp-controllers/summary.py` on the counted rows: per form, metric and pair (*arm* against *ref*), the round-paired
ratios arm ÷ ref against the A/A's WT′ ÷ WT by `lab/scripts/aa_rule.py --bar 0.05`, run 1 confirmed by run 2 (`worse`,
`better`, `tie`, `not conclusive`). The A/A is one pair, QUIC under `bbr`: its spread stands for every arm's, a limit (§8).
Pairs: the controller's — WT-cubic : WT, WT-delivered : WT, WS-cubic : WS; the transport's — WS : WT, WS-cubic : WT-cubic,
and WS : WT-delivered beside them; the A/A, WT′ : WT. Metrics F, G (plain), J, JF (jump), B. With them per form and arm
the medians of F, G, J, B, resent bytes, the relay's drops toward the client and the server's CPU ms, and G's p99 over
every gap.

**VOID**, as the rig's checks: a crash, check 1 (an arm's controller not read back), check 2 (the drop log against the
tally), the count check, the relay's self-timing p99 over 1 ms, or **a core over 95 % busy over a visit**: the runner
saturated, and that visit claims nothing. A form over 25 % VOID is read twice, strict and round-paired, and a verdict
that differs between the two is not read. A TIMEOUT visit takes the time at its limit (the pilot's slowest arm's median
× 3, amended into `timeouts.json` and here before the counted run). *Amended 2026-12-23 from the pilot (run 51253934236, two rounds a form, 144 visits, none VOID or TIMEOUT, the busiest
core over a visit at most 0.39; rows in `lab/tcp-controllers/rows/pilot/`), plain / jump in s:* `c40` 44.1 / 59.6 ·
`r1-40` 282.5 / 350.7 · `b1-40` 133.1 / 166.0 · `r1-60-50` 397.7 / 507.2 · `c40-q400` 44.1 / 59.2 · `c40-police` 48.2 / 66.1.
The CI mutant run is not repeated: check 1's per-arm controller is the new code, its test fails under both mutants
(`checks.test.mjs`, the arm's controller read as `bbr`; the form's rate fixed), and the smoke's 72 visits read `cubic`
on every WS-cubic socket and `bbr` on every WS one.

**Order and seed:** a Williams order over the six arms a round, plain visits then jump visits, 10 s idle between visits;
each visit's loss seed from form, run, round, arm and kind. Ten rounds a run, two runs a form: 240 visits a form.

## 8 · Fixtures and limits, set now

GitHub's `ubuntu-24.04` runners, 4 cores, no GPU; the runner's own headless Chrome; Playwright 1.56.1; `dbts_b1` HTJ2K
lossless, frames 0–15 (about 2.1 MB each) and 40; the relay in user space on a TUN, one core. Times are a runner's and
compared only between arms interleaved in one job. Not covered: a phone, a real link, Wi-Fi's loss, small frames (the
AV1 view series' frames are a few tens of kB, where one repair is a larger share of a frame: P2's limit), BBRv2 or v3,
the kernel's `cubic` beside `cubic-restart`'s restart, more than one reader, more than 50 Mbit/s, Firefox or Safari.

## 9 · One lost packet's life (theory, for the owner)

**On WebTransport (QUIC).** The server sends frame 7's bytes on frame 7's own stream, in numbered packets. One packet is
lost on the link. The browser keeps receiving the packets after it and acknowledges them, listing the missing number as a
gap. When three later packets have been acknowledged past the gap (or about one and an eighth round trips have passed),
the server declares it lost, tells its controller, and sends those bytes again in a new packet with a new number. Until
they arrive, frame 7 cannot be finished, but frame 8's bytes, on their own stream, are handed to the page as they come.
The controller decides how fast to go on: quinn's Cubic cuts its window by about a third; quinn's BBR barely changes its
pace, since it steers by the delivery rate it measures, not by losses.

**On WebSocket (TCP).** The server writes frame 7 and then frame 8 into one byte stream; the kernel cuts it into
segments. One segment is lost. The browser's kernel receives the later segments but cannot hand any of them to the page,
because the page must see the bytes in order: everything behind the hole waits, frame 8 included. It acknowledges with
duplicate acknowledgements and selective-acknowledgement blocks; after three of them (or a timer, RACK), the server's
kernel resends the segment, and on its arrival the whole held backlog is released at once. The kernel's CUBIC cuts its
window by 30 %; its BBR, like quinn's, keeps its pace.

**What differs for a reader** (theory, P2 and P3): about one round trip, held either inside the frame that lost the
packet (QUIC) or for every byte behind it as well (TCP). With frames of 2 MB that round trip is small beside a frame's
own time, which is why the controller's reaction is predicted to matter more than the transport's.

## 10 · Results

Not run.
