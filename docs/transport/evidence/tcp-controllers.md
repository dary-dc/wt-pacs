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
  [`the-window-from-the-delivered-rate.md`](https://github.com/dary-dc/wt-pacs/blob/bd137bdb5/docs/transport/evidence/the-window-from-the-delivered-rate.md) §9 (measured, the same rig).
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
core over a visit at most 0.39; rows in `lab/tcp-controllers/rows/pilot/` at `bd137bdb5`), plain / jump in s:* `c40` 44.1 / 59.6 ·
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

## 10 · Results, 2026-12-23 (measured)

**Run.** Run [51258674562](https://github.com/dary-dc/wt-pacs/actions/runs/51258674562) at `1b10625d1`, every row naming
this page at `13306dc75` (the pilot's timeouts amended in, pushed before the run). Twelve jobs (six forms × two runs),
ten rounds, six arms × plain and jump: **1 440 visits, none VOID, none TIMEOUT, every frame exact.** Rows and tables:
[`lab/tcp-controllers/rows/counted/`](../../../lab/tcp-controllers/rows/counted/) (the files that name the runner's checkout path, which the release's personal-path check refuses, stay at `bd137bdb5`) (`summary.md` from `summary.py`,
`aa_rule.py`'s inputs in `summary/`). **Fixtures:** GitHub `ubuntu-24.04` runners, 4 cores, kernel 7.0.0, Chrome
158.0.8127.88 headless, the relay's TUN plane as §4 and §8. **Saturation:** the busiest core over a visit at most 0.57
(`r1-60-50`), median 0.04–0.12 per form; two visits had one second at a full core; relay self-timing p99 at most
0.38 ms. Not reached; nothing is claimed past 50 Mbit/s or one reader.

**Medians in s** (F, G and J of 20 visits; J90 the jump's p90) **and verdicts** (`W` worse, `B` better, `T` tie, `n`
not conclusive; run 1 ÷ run 2 median ratios in `summary.md`):

| form | WT | WT-cubic | WT-delivered | WS | WS-cubic | F: cubic÷bbr, WT · WS | F: WS÷WT, bbr · cubic |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `c40` | 14.52 | 14.43 | 14.52 | 14.69 | 14.45 | 0.99 T · 0.98 B | 1.01 W · 1.00 W |
| `r1-40` | 14.51 | 88.75 | 14.46 | 14.80 | 91.90 | 6.1–6.2 W · 6.2–6.3 W | 1.02 W · 1.02–1.04 W |
| `b1-40` | 14.54 | 48.83 | 14.42 | 14.82 | 40.68 | 3.2–3.4 W · 2.6–2.7 W | 1.02 W · 0.81–0.84 T |
| `r1-60-50` | 6.02 | 125.21 | 6.00 | 6.39 | 131.41 | 20.5–20.8 W · 20.5 W | 1.06–1.07 W · 1.06 W |
| `c40-q400` | 14.41 | 14.44 | 14.37 | 14.70 | 14.47 | 1.00 T · 0.98 B | 1.02 W · 1.00 T |
| `c40-police` | 14.52 | 16.12 | 14.42 | 14.87 | 14.98 | 1.11 W · 1.01 W | 1.02 W · 0.93 B |

| form | G: WT · WT-cubic · WS · WS-cubic | G: WS÷WT, bbr · cubic | J: WT · WT-cubic · WS · WS-cubic | J: WS÷WT, bbr · cubic |
| --- | --- | --- | --- | --- |
| `c40` | 1.00 · 0.97 · 1.13 · 0.90 | 1.13 W · 0.93 B | 1.80 · 1.88 · 1.77 · 1.77 | 0.98 B · 0.94 B |
| `r1-40` | 1.02 · 7.01 · 1.13 · 7.28 | 1.07–1.13 n · 1.04–1.08 n | 1.90 · 9.37 · 1.78 · 12.14 | 0.93 B · 1.27–1.30 W |
| `b1-40` | 1.16 · 5.17 · 1.14 · 4.00 | 0.96–0.99 n · 0.69–0.77 B | 1.92 · 5.02 · 1.78 · 5.57 | 0.81–0.96 n · 1.03–1.29 n |
| `r1-60-50` | 0.92 · 9.77 · 0.56 · 10.62 | 0.55–0.60 B · 1.03–1.13 n | 1.81 · 13.80 · 0.72 · 16.80 | 0.39–0.43 B · 1.23–1.30 n |
| `c40-q400` | 0.95 · 1.23 · 1.13 · 1.18 | 1.18 W · 0.96 B | 1.83 · 1.97 · 1.77 · 1.77 | 0.95–0.98 n · 0.90 B |
| `c40-police` | 1.12 · 1.14 · 1.14 · 0.95 | 1.00–1.03 n · 0.82–0.84 B | 1.93 · 1.82 · 1.79 · 1.82 | 0.91–0.93 B · 0.97–1.00 n |

**Bytes and CPU** (plain visits, medians): B 1.04–1.09 for every arm but quinn's `bbr` at `b1-40` (WT′ 1.15),
`r1-60-50` (2.11, 26 805 packets dropped toward the reader a fill) and `c40-police` (2.27, its resent bytes 41.0 MB, more
than the 34.3 MB a plain visit owes), and `bbr-delivered` there (1.69); the kernel's `bbr` 1.06 there with 0.8 MB resent. The server's CPU a fill: WS 70–180 ms, WT
165–1 100 ms, so WS 0.11–0.43 of WT's under the same family (the kernel's TCP against quinn in user space).

**The predictions.**

* **P1 held on the lossy forms, not on the policer.** The fill follows the controller: CUBIC ×6.1–6.3 of BBR at `r1-40`
  (predicted ×3–9; Mathis' ×5.7), ×20.5–20.8 at `r1-60-50` (predicted ×10–20, just over), ×2.6–3.4 at `b1-40`
  (predicted ×1.5–5), ties at `c40` and `c40-q400`. The crossed pairs sit at ×0.81–1.07 there, every one nearer 1 than
  its controller pair. At `c40-police` it is refuted by the letter: WS÷WT under `bbr` ×1.021–1.025 (`worse`) is further from 1
  than the kernel's own CUBIC÷BBR ×1.01, and quinn's `cubic-restart` alone is slowed there (×1.11). All of it within 11 %.
* **P2 held in what it predicted for the transport, not in its letter.** The crossed pairs' G verdicts are not all
  `tie` or `not conclusive`, but they split both ways (WS `worse` under BBR at `c40` and `c40-q400`, `better` under
  CUBIC at four forms and under BBR at `r1-60-50`), and on no lossy form is WS `worse` under both families: the refutation
  did not occur. G follows the controller (CUBIC 4–11 s against BBR's 1 s on the lossy forms). Where the BBR pair
  differs, the senders differ, not the streams (theory): quinn's `bbr` overflowing the queue at 50 Mbit/s lengthens WT's
  gaps, `bbr-delivered` halves them (0.45 s) to the kernel's 0.56.
* **P3: the blocking does not show under both families; under CUBIC it may.** WS's J is `better` than WT's under BBR at
  three forms (quinn's `bbr` keeps more in flight ahead of the ask, §2), and under CUBIC `worse` at `r1-40` (12.1 s
  against 9.4, ×1.27–1.30, confirmed), `not conclusive` at `r1-60-50` (×1.23–1.30) and `b1-40` (×1.03–1.29). *Theory, not
  measured:* over a WebSocket the server finishes writing the fill frame in hand before the asked one (one byte stream,
  WIRE.md §An ask during a fill), which is half a 2.1 MB frame on average, about 2.4 s at CUBIC's 3.5 Mbit/s and 0.4 s at
  20; over WebTransport the asked frame's stream outranks it. That is a frame's head-of-line wait, not a packet's: it
  grows with the frame and shrinks with the rate.
* **P4 partly.** B 1.04–1.07 at `c40` as predicted; WT not above WT-delivered on `c40-q400` (both 1.04: no overflow at
  40 ms); on the policer quinn's `bbr` resends 120 % of what is owed (41.0 MB) and the kernel's 2.4 % (0.8 MB), against the 3–20 %
  predicted for both (refuted: the two BBRv1 programs differ by fifty times there); the CUBIC arms under 0.5 %. CPU as
  predicted.
* **P5 held:** WT′ against WT `tie` or `not conclusive` on every metric of every form.

**§1's outcome.** For the fill, **the controller**, though not by the letter: the crossed pairs are not all `tie` (under BBR
WS fills 1–7 % behind WT on every form, the clean ones too, as measured before; under CUBIC it is 7 % ahead on the policer,
`better`, a `tie` at ×0.81–0.84 on bursty loss, and ×1.00–1.06 elsewhere), but no crossed pair approaches its
controller pair, and *the transport* outcome is not met anywhere. Head-of-line blocking **does not show** by §1's rule
(WS `worse` under both families on two lossy forms): its benefit is unproven on these frames, and the small-frame cell
is owed (§8). Under CUBIC alone the ask is where the byte stream costs, as P3 says.

**Found beside them, each with its action.**

* **The product's WebSocket runs on the host's default controller.** The deploy sets none (no `TCP_CONGESTION`, no
  sysctl), and a stock Linux host's default is `cubic`, so the fallback's fill at 1 % loss would be WS-cubic's, ×6–21 of
  WS's under `bbr` here. Action: a fix row, queued 2026-12-23 (the server's WebSocket sockets set to `bbr`, read back).
* **WS-cubic re-dials on bursty loss** (*derived*): at `b1-40`, in 17 of 40 WS-cubic visits the last socket carried
  0.06–0.92 of the bytes owed, so an earlier connection carried the rest; no WS visit under `bbr` and none elsewhere. The
  likeliest cause (theory) is the downloader's 3 s silence rule firing during TCP's retransmission backoff. The 8 such
  plain visits filled in a median 47.5 s against 37.3 s for the other 12. The rows do not log dials; the fix row adds it.
* **WT's fill after a jump takes ×1.16–1.27 WS's** (JF, every form): the jump's fill frames written twice, its fix already
  queued ([`the-window-from-the-delivered-rate.md`](https://github.com/dary-dc/wt-pacs/blob/bd137bdb5/docs/transport/evidence/the-window-from-the-delivered-rate.md) §9).

## 11 · For the owner, in plain words

**Can a WebSocket run BBR and the others?** Yes. The server's kernel chooses a TCP connection's controller, per
connection or for the whole machine; we ran the WebSocket under the kernel's BBR and its CUBIC and read the choice back
from every connection. Today the product sets nothing, so a WebSocket gets whatever the host's default is, usually CUBIC;
a fix is queued.

**Is QUIC faster, or the same, depending on loss?** For filling a series, close, and not always in QUIC's
favour. Under BBR, WebTransport finished 1–7 % ahead of the WebSocket on every link, with or without loss. Under CUBIC
the WebSocket finished 7 % ahead on the policed link, 16–19 % ahead on bursty loss (within the noise, so a tie), and 0–6 %
behind on the rest. What loss changes is the controller: at 1 % random loss CUBIC took six times as long as BBR at 20 Mbit/s and twenty times at 50 Mbit/s, over
either transport. So for the fill the controller moved the time by ×2.6 to ×21, the transport by ×0.81 to ×1.07.

**Did QUIC's freedom from head-of-line blocking show?** Not in how long a frame waits: our frames are about 2 MB, and the
one round trip a lost packet costs is small beside a frame's own time, on either transport. It may show when you ask for
a frame during a fill under CUBIC: the WebSocket must finish the frame it is sending first, so the asked frame came
about 3 s later there (one of three lossy links decided it). Under BBR the WebSocket answered the ask faster, because
quinn's BBR keeps more data queued ahead of it. Small frames, such as the view series' few tens of kB, are not measured.

## 12 · The WebSocket's controller set by the server (protocol, 2026-12-23)

**The decision.** Whether the server's own `TCP_CONGESTION` (`--ws-congestion`, `bbr` by default, set on the listener
and inherited by each accepted socket) gives the WebSocket fallback `bbr`'s fill on a host whose default is `cubic`, as
§10 found the deploy would be; and whether the downloader's 3 s silence rule is what re-dials a WebSocket under `cubic`
on bursty loss. *Outcomes:* the product arm fills ahead of the asked-`cubic` arm on both forms, and its sockets read
`bbr` → the change stands as the default. A tie → the setting does not reach the sockets or does not matter; the change
is withdrawn. Re-dials that follow a live socket the downloader gave up on after ≥ 3 s of silence → the rule fires during
TCP's backoff, its cost is reported and any change to it is **proposed to the owner, not made**; re-dials that follow a
socket that had already ended → the rule is not the cause.

**Arms** (the server's change cherry-picked onto this rig; the server's namespace default `cubic` for all three, a
stock host): `WS-host-cubic`, the product's default (the server asks for `bbr`); `WS-host-cubic'`, its A/A;
`WS-asked-cubic`, `--ws-congestion cubic`. Check 1 reads each visit's sockets (`ss -i`): `bbr` for the first two,
`cubic` for the third, else VOID. All three through `lab/htj2k-transports/ws-dials.ts` (at `bd137bdb5`), the product's WebSocket carrier
with each dial and each close posted to the page (a close carries `live`, the socket still open when the downloader
closed it, and `quietMs`, the silence since its last byte); the row's `wire` and `redials`.

**Cells** `b1-40`, `r1-40` (§4). Readings F, G, J (§5), bytes, the server's CPU, re-dials. **Rule** §7's `aa_rule.py`,
bar 5 %, two runs of ten rounds, Williams order, plain then jump visits; timeouts §10's (`lab/tcp-controllers/timeouts.json`).
Smoke first (one round a form), not counted. **Fixtures** §10's: GitHub `ubuntu-24.04` runners; a core over 95 % voids.

**Predictions (theory, from §10's measured WS-cubic ÷ WS), and what refutes each.**

* **Q1.** Every `WS-host-cubic` visit's sockets read `bbr`, every `WS-asked-cubic` one's `cubic`. *Refuted* by one visit
  otherwise.
* **Q2.** F, `WS-asked-cubic` ÷ `WS-host-cubic`: ×4–9 at `r1-40`, ×1.5–5 at `b1-40`, `worse` in both runs. *Refuted* by a
  `tie` or `better` on either form.
* **Q3.** Re-dials: `WS-asked-cubic` at `b1-40` in 10 to 25 of its 40 visits (§10: 17 of 40, derived); `WS-host-cubic` in
  at most 2 of 40 a form. Each re-dial follows a `live` close with `quietMs` ≥ 3 000 (the silence rule; the second
  silence of a session is 6 000, the rule doubling). *Refuted:* re-dials following closes that are not `live` (the
  socket ended first), or none under `cubic` at `b1-40`.
* **Q4** (a reading, not a verdict). Within `WS-asked-cubic`, plain visits with a re-dial fill later than those without
  (§10: 47.5 s against 37.3 s, medians).
* **Q5.** `WS-host-cubic'` against `WS-host-cubic`: `tie` or `not conclusive` on every metric.

### 12.1 · Results, 2026-12-23 (measured)

**Run.** Run [51286339376](https://github.com/dary-dc/wt-pacs/actions/runs/51286339376) at `c3fd44dab`, every row naming
this page at `299119a2c` (pushed before the smoke run, 51283781013, whose rows are in `rows/smoke/` and count for nothing).
Four jobs (two forms × two runs), ten rounds, three arms × plain and jump: **240 visits, none VOID, none TIMEOUT, every
frame exact.** Rows and tables: [`lab/ws-controller/rows/counted/`](../../../lab/ws-controller/rows/counted/) (the files that name the runner's checkout path, which the release's personal-path check refuses, stay at `bd137bdb5`) (`summary.md`
from `lab/ws-controller/summary.py`). **Fixtures:** §10's: GitHub `ubuntu-24.04` runners, Chrome 158 headless, the relay's
TUN plane, 20 Mbit/s and 40 ms; the server's namespace default `cubic` for every arm. **Saturation:** the busiest core over
a visit at most 0.20; not reached. Nothing is claimed past 20 Mbit/s, one reader, or these two loss forms.

| form | F s: host-cubic · A/A · asked-cubic | F: asked ÷ host, run 1 / 2 | G, J: asked ÷ host | A/A, every metric | visits re-dialled: host · A/A · asked |
| --- | --- | --- | --- | --- | --- |
| `r1-40` | 14.83 · 14.82 · 93.96 | 6.37 / 6.27 `worse` | ×6.8–6.9 · ×6.9–7.0 `worse` | `tie`, G `not conclusive` | 0 · 0 · 0 of 40 |
| `b1-40` | 14.84 · 14.85 · 41.61 | 2.82 / 2.79 `worse` | ×3.8–5.2 · ×2.8–3.2 `worse` | `tie` | 1 · 1 · 18 of 40 |

* **Q1 held.** Every `WS-host-cubic` visit's sockets read `bbr` on a namespace whose default was `cubic`, and the banner
  `ws_congestion=bbr`; every `WS-asked-cubic` visit's read `cubic`, the banner `ws_congestion=cubic`.
* **Q2 held.** F ×6.27–6.37 at `r1-40` (predicted ×4–9; §10's ×6.2–6.3), ×2.79–2.82 at `b1-40` (predicted ×1.5–5; §10's
  ×2.6–2.7), `worse` in both runs. The server's own setting gives the product `bbr`'s fill on a `cubic` host.
* **Q3 held.** Under `cubic` at `b1-40`, 19 re-dials in 18 of 40 visits (predicted 10–25; §10 derived 17 of 40); under the
  product's `bbr`, one in 1 of 40 in each copy; none at `r1-40` in any arm. **Every one of the 21 followed a `live` close:
  the downloader gave up on a socket still open after 3.0 s without a byte (once 6.0 s, the rule's doubled second
  silence).** None followed a socket that had ended. So the 3 s silence rule is what re-dials; that the socket was in
  TCP's retransmission backoff at the time is *derived* (an open connection, data owed, no byte for 3 s on a link whose
  losses come in runs), not read from the server's socket.
* **Q4, the cost of a re-dial** (readings, not verdicts). The new socket took a median 1.15 s from dial to open (max
  4.3 s) against 0.13 s for every first dial: the bursty link's losses land on its handshake as well; that the old
  connection's queued bytes compete with it is *theory*. Bytes: the re-dialled plain visits offered the link 1.05–1.20 ×
  the bytes owed (median 1.09) against 1.05 for the arm (B counted at the relay; the row's `B` counts only the last
  socket's and reads low on a re-dialled visit, so its `better` at `b1-40` run 1 is that artifact, not a saving). Their
  fills: median 44.3 s against 38.2 s for the visits without one; the visits that met the worse loss both re-dial and fill
  later, so the 6 s is not the re-dial's alone.
* **Q5 held.** The A/A `tie` on every metric but `r1-40`'s G, `not conclusive`.

**§12's outcome.** The change stands as the default: on a `cubic` host the product's WebSocket now fills at `bbr`'s pace
and re-dials in 1 of 40 visits on bursty loss, where `cubic` re-dialled in 18. The silence rule fires during TCP's silences, mostly under `cubic`; with
`bbr` set it fired in 2 of 160 product visits here. **For the owner (proposed, not made):** no change to the rule now; if a
host refuses `bbr` (the banner's `ws_congestion=` says so), a longer first silence for the WebSocket alone is the option
theory points at (TCP recovers on its own where a re-dial pays a new handshake), unmeasured.
