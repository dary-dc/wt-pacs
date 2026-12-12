# Transport — what was measured, what was chosen, what is open

What the transport measured and chose, why each change exists, and what is still open. One entry
per decision, not per commit; the code carries a one-line pointer here and this file carries the
reason.

**The tree as it builds.** Every frame on its own stream, asks ranked above the fill (no `--stream-mode` since
2026-12-02, [`../adr/stream-shape.md`](../adr/stream-shape.md) §Asks first), the controller to Cubic with
slow start restarted after a silence (`cubic-restart`, §3), the opening ask to on (§3 *The bytes the viewer needs anyway, pushed at session open*), and
every flow-control window to quinn's default. A frame goes to quinn as the reader's own buffer
(`media/frame_pool.rs`), the only send path. The release profile is `lto = "fat"`, one codegen unit.
Three crate patches are on by default through `[patch.crates-io]` — wtransport's SETTINGS in the
handshake flight and quinn-proto's probe of every space, whose reasons are
[`../ARCHITECTURE.md`](../ARCHITECTURE.md) §Early SETTINGS, and quinn's GSO cap of 24 segments a `sendmsg`
(`patches/quinn-0.11.11-mtu-gso.patch`, §4, the default since 2026-10-14). A profile-guided build
(`scripts/pgo_build.sh`, §4) is a **build-time opt-in**. Every other lever below is a flag at quinn's default.

**The target**, set with the owner 2026-09-14: a browser on a mobile, lossy wireless link, thousands
of sessions per server. In numbers: at 20 Mbit a 250 KB frame is 100 ms on the wire, so bytes and
round trips outweigh anything the server does per frame; 20 Mbit is ~2.5 MB/s, about 0.4 % of a
core (0.7 % measured on a container's core, §4 *Many fills at once*), so no session is heavy and at thousands of sessions the cost is CPU per byte; and the round
trip is 30–80 ms, so a 28 ms tail that dominates loopback is half a round trip there.
*Corrected 2026-10-13 (queue row LINKREAL): the 20 Mbit and 30–80 ms were assumptions, and 20 Mbit is the slow
tail.* Measured by others, a phone reaches a near server at ~100 Mbit/s median on cellular (p10 18) and ~220 on Wi-Fi,
and one stream to an off-net server at 27–85 Mbit/s by country; idle round trips are 16–55 ms, but under a
saturating transfer 0.7–0.8 s median on cellular. The profiles, their sources and the verdicts resting on the old
band are in [`link-conditions.md`](link-conditions.md).

**How to read the numbers.** Variants are interleaved inside every round unless a row says otherwise;
figures are medians; "5/7" is rounds won, paired round against round. The userspace relay
`lab/scripts/link_impair.py` is the impaired link in a container; what it cannot model is
[`../rig-limits.md`](../rig-limits.md) §3. Rejected variants (`copy` / `split` send paths,
`--ask-priority`, MTU and socket knobs) were deleted from `server/`, not hidden behind a feature;
the campaigns that rejected them, with method, reviews and TSVs, are on tag
`archive/transport-lab-2026-09`:

```bash
git show archive/transport-lab-2026-09:docs/transport/transport-conclusions.md   # read, do not restore
git checkout archive/transport-lab-2026-09 -- lab/transport                      # the campaign drivers
```

The variants measured below and retired on 2026-10-02 — the bounded BBR, the early slow-start exit
(HyStart), the idle restart, NewReno, the fixed stream pool and the prefault hop — are in the history
at `6e9c126`.

---

## The answer

| decision | verdict |
| -------- | ------- |
| **Congestion controller** | *Corrected 2026-12-11: **`bbr` is the default**, adopted with ranked streams ([`../adr/stream-shape.md`](../adr/stream-shape.md) §Adopted); what follows is the reading before it, the blink and clean-cell costs not re-measured under it.* **Cubic, restarting slow start after a silence (`cubic-restart`, the default from 2026-10-02: −4.6 to −6.6 s a fill after a dropped blink, a tie otherwise, §3 *After a blink*). BBR stays opt-in.** Congestive loss → Cubic, random loss → BBR, both by large margins (§1). Through the whole product on lossy links, BBR fills in 0.04–0.76 of `cubic-restart`'s time on both codecs but costs +2–13 % on some clean and jitter cells, so it is not adopted (§1 *Through the whole product, on a lossy link*; the owner's call, §9 item 2). In a browser under 1–3 % random loss BBR fills 12–19× faster (§1 *Priced in a browser*); on phone-like profiles it ties or beats Cubic by 1.0–2.3× (§1 *Link profiles close to a phone*). Its price is the queue: ~45 % of its datagrams overflow a 120 ms buffer, it stands 27–294 ms of queue, and it takes 99 % from TCP Cubic behind a shallow FIFO — a neighbour cost fq_codel removes, though not its own queue (§1 *A neighbour behind fq_codel*). An ask's loss slope is the controller's on QUIC and kernel TCP alike (§5 *The ask's loss sensitivity*). Through the product's client, 1–5 % loss: BBR 0.04–0.74 of the fill, Cubic with or without the restart the same; not adopted, 1.01–1.04 on clean 5 Mbit (§1 *Under 1–5 % loss, the product's client*). A bounded BBR was built and retired (§1 *A bounded BBR, retired*); v3's loss bound is built opt-in as `bbr-bound` and fails its pre-registered rule: 2.3–3.2 % of its packets meet CoDel against a 2 % bar, +375 ms on an ask at 4 % loss against +73 (§1 *The bound, measured*); it stays opt-in. Beyond both, a Cubic that skips the cut on loss met by no queue is the candidate with loss tolerance and a short queue, unmeasured (§1 *Beyond Cubic and BBR*) |
| **Stream shape** | **One shared stream.** Per-frame + FIFO lost 5.76× at 250 KB on a real path; with ask-order priority it is level, and a fixed pool is closed and retired (§2, [`../adr/stream-shape.md`](../adr/stream-shape.md)) |
| **Initial congestion window** | **quinn's default — but the "≤ 7 %" that used to be the reason is corrected (2026-09-19).** That cell averaged many asks on one session and never measured the first ask, the only place the window matters. On the first ask of an idle session 32 packets is **−28 to −33 %**, and flat at −16…−33 % behind any queue of 20 packets or more; it loses in one cell (+11.8 %, 250 KB / 80 ms / 10-packet queue) and buys nothing on top of the push at session open, which is the larger lever and the default (§3) |
| **Send path** | **The reader's buffer handed to quinn** as `Bytes`, one copy of four gone: −3 to −8 % CPU per ask in every cell, nothing against (§4). It also bounds what a stalled client costs (§3) |
| **GSO segment cap 10 → `65527 / mtu`** | **The default build at a ceiling of 24 since 2026-10-14** (row 192; *corrected 2026-10-24*: was opt-in, the owner's call). −16 to −21 % CPU per ask, 6/6, and +10 to +30 % throughput where the pipe is full — and at 250 KB, depth 1, four sessions it takes p99 from ~2 ms to ~28 ms, reproduced twice. A follow-up (§5 *Why a drop takes the tail*) found that tail to be the rig client's receive queue, which a browser does not share, and a ceiling of 24 that keeps two thirds of the win with no tail seen. Ship 24, or 45 behind the product's buffer: the owner chose 24 (§4, §5, §9 item 6) |
| **Profile-guided build** | **Opt-in, per release build.** −8.6 to −10.6 % CPU per ask on top of the plain build of the same source, no cell against (§4) |
| **Flow-control windows** | **quinn's defaults.** A client that asks for 25 MB and stops reading costs the server **180 kB** on this send path (§3) |
| **Runtime shape** | **One endpoint on the multi-thread runtime.** One endpoint per core won every single-session cell and most saturation cells, and **12 of 16 NAT rebinds kill the session** on it. Parked at `d9ebe32` (§6) |

`--congestion cubic | bbr`, `--initial-window-bytes`, `--initial-rtt-ms`
and `--opening-ask false` are flags, each for the cell named where it is measured below.
`--packet-threshold`, `--persistent-congestion-threshold` and `--ack-frequency-max-delay-ms` were
removed with their variants once closed (§3, [`../CLIENTS.md`](../CLIENTS.md) §ACK frequency, by browser);
code: `git show archive/arms-2026-10-03:server/src/transport/tuning.rs`.

---

## 1 · Controller: two answers, which applies is measurable

Every flip in this work happened because a campaign sat in one loss regime and the result
was read as general. The two regimes were run side by side, each verified by queue-drop
counters.

**Congestive** (queue overflow is the only loss) — Cubic wins, and the margin is at high
RTT. At 600 ms / 8 Mbps: Cubic 941 ms vs BBR 1535 ms (BBR is n = 2; Cubic's worst repeat
still beats BBR's best). BBR also drops 30–100× more packets at the bottleneck.

**Exogenous** (1 % radio loss, queue never drops) — BBR wins by roughly half at both RTTs
(−48 % at 50 ms / 20 Mbps; −44 % at 600 ms / 8 Mbps).

5G, satellite and WiFi have both kinds. The diagnostic is: is loss correlated with
queueing delay? RTT rising before loss → congestive → Cubic; loss with RTT flat → radio →
BBR.

**Default Cubic** (since 2026-10-02 with slow start restarted after a silence, §3) until that mix is measured: it is the incumbent; it is the safer error
(63 % worse if wrong, against 48 % the other way); and BBRv1's queue-drop excess is
inflicted on other traffic sharing the link.

That neighbour cost is measured. Two flows, one shared 5 Mbps bottleneck, the cloud rig:

| bottleneck buffer | our flow | competing TCP Cubic | our share |
| --- | --- | --- | --- |
| shallow, ≈48 ms | QUIC BBR | 0.03 Mbps | 99.4 % |
| shallow, ≈48 ms | QUIC Cubic | 1.46 Mbps | 70.0 % |
| deep, ≈1.2 s | QUIC BBR | 2.12 Mbps | 55.1 % |
| deep, ≈1.2 s | QUIC Cubic | 1.07 Mbps | 76.8 % |

The same TCP flow takes 4.5 Mbps alone against the shallow bottleneck — BBR starves it
150×. In a shallow buffer (an access link) BBR takes essentially everything. Cubic is not
innocent (70–77 % from a flow that can take 90 % alone). *Partly corrected 2026-10-01 (through the relay,
below):* that rig's TCP flow started 1.5 s after ours; through the relay the same lag takes a QUIC
Cubic from 51.8 % to 67.4 % of a deep buffer against another QUIC Cubic, so most of the 77 % is the
late start, not the protocol.

**Through the relay, 2026-10-01 (queue row NBR, `87df230`, `07bda80`).** The same table through
`link_impair.py`, whose `--udp` pairs share one queue and one clock each way:
[`neighbour_cells.sh`](../../lab/scripts/neighbour_cells.sh), 5 Mbit down, 56 ms, two 30 s native
fills at depth 8 from two servers, 7 rounds by `order.py`, `--self-timing` (6 of 84 runs `VOID`).
**The neighbour is quinn's Cubic, a proxy for Linux TCP Cubic**: it paces and has no HyStart. Our
flow's share, median:

| buffer | our flow : neighbour | `netem`, the rig | relay, 20 / 500 packets | relay, 10 packets |
| --- | --- | --- | --- | --- |
| shallow | QUIC Cubic : QUIC Cubic | 55.6 % | 47.8 % | 54.0 % |
| shallow | QUIC BBR : QUIC BBR | 48.5 % | 50.5 % | 55.3 % |
| shallow | QUIC BBR : TCP Cubic / the proxy | **99.4 %** | **94.0 %** | **95.6 %** |
| deep | QUIC Cubic : QUIC Cubic | 50.4 % | 50.9 % | |
| deep | QUIC BBR : QUIC BBR | 27.6 % (noisy) | 50.5 % | |
| deep | QUIC Cubic : the proxy, 1.5 s late | 76.8 % | 67.4 % | |
| deep | QUIC BBR : TCP Cubic / the proxy | **55.1 %** | **15.2–15.8 %** | |

**Within ±10 points in every cell but the deep BBR ones, so the shallow verdict on BBR against TCP is
admissible through the relay.** BBR starves the proxy 16–22× where the rig's TCP was starved 150×.
The deep cell's gap was the proxy, not the relay: against kernel TCP it reads 49.6 % (*A neighbour behind fq_codel*, below).
The retired bounded BBR starved itself behind the proxy: 17.6 % of a 20-packet queue, 2.5 % of a
500-packet one.

### A neighbour behind fq_codel

*2026-10-02, queue row FQC.*

`2d087f2`, `2694235`. Does BBR's neighbour cost survive RFC 8290's fq_codel, now in the relay
([`rig-limits.md`](../rig-limits.md) §3)? [`fq_neighbour_cells.sh`](../../lab/scripts/fq_neighbour_cells.sh)
runs on the TUN plane, so the neighbour is **kernel TCP Cubic** under the same queue and loss. Per
run the neighbour starts, then our fresh session makes 20 asks of 64 KB one at a time, then a 30 s
fill at depth 8 runs beside it. The relay table's 5 Mbit, 56 ms link with a shallow (20-packet) or deep
(500-packet) buffer, and the phone profiles' LTE-loaded (*Link profiles close to a phone*, below); FIFO and fq_codel (5:100) hold the same total. 7 rounds
by `order.py`, `--self-timing`, 1 of 126 runs `VOID`. Medians; a queue is the flow's median sojourn:

| profile | variant | ask p50 / p99 ms | share | our queue ms | the neighbour's queue ms |
| --- | --- | --- | --- | --- | --- |
| shallow | Cubic, FIFO | 289 / 401 | 44.8 % | 35.5 | 34.2 |
| | Cubic, fq | 278 / 319 | 50.1 % | 6.5 | 5.5 |
| | BBR, FIFO | 257 / 543 | **98.8 %** | 44.0 | 29.7 |
| | BBR, fq | 274 / 330 | **49.9 %** | 27.1 | 4.3 |
| deep | Cubic, FIFO | **2 159 / 4 262** | **13.1 %** | 1 077 | 1 028 |
| | Cubic, fq | 277 / 330 | 50.6 % | 6.4 | 5.5 |
| | BBR, FIFO | 1 045 / 3 438 | 49.6 % | 1 058 | 1 014 |
| | BBR, fq | 302 / 405 | 49.7 % | **102.6** | 4.7 |
| LTE-loaded | Cubic, FIFO | 871 / 2 530 | 51.7 % | 881 | 504 |
| | Cubic, fq | 351 / 540 | 50.6 % | 9.3 | 8.5 |
| | BBR, FIFO | 602 / 2 327 | 66.8 % | 833 | 467 |
| | BBR, fq | 271 / 539 | 59.6 % | **196.1** | 8.5 |

**BBR's neighbour cost does not survive fq_codel; its own queue does.** Behind a shallow FIFO BBR
leaves kernel TCP 1.2 %; behind fq_codel the split is 49.9 / 50.1 in every round, and the neighbour's
queue is 4–9 ms in every fq_codel variant whatever our controller does. BBR ignores CoDel's drops (14–26 %
of its packets, Cubic's 0.6–1.4 %), so its fill stands 27–196 ms in its own flow queue, which its asks
share. With real TCP the deep FIFO reads 49.6 % (the rig 55.1 %), and a deep FIFO starves quinn's
paced Cubic against Linux's: 13.1 % in every round, a 2.2 s ask; fq_codel gives it 50.6 %. Every
steady ask's p99 falls behind fq_codel (−81 ms to −3.9 s); BBR's shallow p50 alone rises, +17 ms. The
retired bounded BBR's starvation was a FIFO's (18 → 50 % shallow, 25 → 50 % deep, 7/7). Whether a
user's bottleneck runs fq_codel is not measured. No default changed.

### Why two answers and not one

Picking one and moving on was rejected: whichever is picked is ~50 % wrong on half the users, and
nothing in the transport says which half. **What would make the second answer academic:** client
telemetry showing the mix is overwhelmingly one kind.

**The prior may be inverted — unverified, and the owner's to weigh (2026-09-19).** Published
link-layer figures put the residual loss a transport sees on LTE / 5G near 10⁻⁵: the radio's own
retransmission turns radio loss into delay. What a phone then loses is queue overflow in the radio
network — congestive, Cubic's case — and handover gaps (§3, after a blink). So the 1–3 % random loss
behind every BBR win below may describe an edge rather than the median. Wi-Fi was not covered.

**The server's half of the question is already logged.** Once per session, from quinn's counters:
`session path mtu=… rtt_us=… cwnd=… sent=… lost=… congestion_events=… datagrams_tx=…`
(`lab/server-telemetry/src/path.rs`). `lost` against `congestion_events` and the round trip is the
server-side reading; the client half — the round-trip trend in the second before each loss — is
not built.

### Priced in a browser, on a lossy link

*2026-09-24, queue row CC1.*

A native run (queue row L3, 2026-09-18, [`../rig-limits.md`](../rig-limits.md) §3) found BBR 5–9× faster than
Cubic at 1–3 % loss and left it to be priced in a browser.
[`../../lab/scripts/controller_browser_cells.sh`](../../lab/scripts/controller_browser_cells.sh):
headless Chromium, the downloader through `link_impair.py` at **20 Mbit and 80 ms**, a 200-packet
queue (120 ms) unless stated, one server per run, variants rotated inside every round, **7 rounds**. A
fill is 20 × 428 KB; an ask is one 428 KB frame on a fresh session. Lost and overflowed are shares
of the server's datagrams (its `session path` line, the relay's queue counter); the queue is the
smoothed round trip at the session's end less 80 ms. Median [range], rounds won against Cubic:

| cell | fill: Cubic | Cubic + restart | BBR | ask: Cubic | BBR |
| --- | ---: | ---: | ---: | ---: | ---: |
| 1 % loss | 45.1 s [39.6–48.3] | 42.7 s, 3/7 | **3.8 s** [3.7–3.8], 7/7 | 807 ms | **338**, 7/7 |
| 3 % loss | 75.5 s [71.1–82.5] | 78.0 s, 2/7 | **3.9 s** [3.8–4.1], 7/7 | 2 360 | **380**, 7/7 |
| radio: ordered ±10 ms, Gilbert–Elliott | 6.4 s [4.0–15.0] | 5.2 s, 2/7 | **3.9 s** [3.8–4.0], 6/7 | 624 | **484**, 7/7 |
| a 500 ms blink, no loss | **4.54 s** [4.52–4.56] | 4.85 s, 0/7 | 4.89 s, 0/7 | 553 | **315**, 7/7 |
| 1 % loss, 1 500-packet queue | 43.4 s [38.5–49.2] | — | **3.8 s** [3.7–3.8], 7/7 | 795 | **344**, 6/7 |

| what BBR costs | Cubic | BBR |
| --- | ---: | ---: |
| datagrams lost, 1 % / 3 % / radio | 1.1 / 3.0 / 0.7 % | **46.4 / 47.1 / 40.6 %** |
| of which the queue overflowed | 0 | **45.3 / 44.0 / 40.1 %** |
| standing queue, 200 packets | 4–11 ms | **43–77 ms** |
| standing queue, 1 500 packets (no overflow) | 5 ms | **294 ms** |

*Re-taken 2026-09-24 on an idle box*; a first run shared the cores with runaway servers and agreed in
every verdict.

**The browser confirms the native run and widens it**: under random loss BBR fills **12× (1 %) to 19× (3 %)
faster** and answers a fresh ask **1.3 to 6.2× sooner**, 6/7 or 7/7 in every lossy cell. **Its price
is the queue, both ways.** Against a 120 ms buffer it sends about twice the fill's bytes and the
bottleneck drops half; against a 900 ms buffer it stops overflowing and **stands 294 ms of queue** in
front of everything else the phone does. After one blink with no loss it is 7.8 % slower than Cubic
(0/7). The restart (§3, after a blink) as first built tied Cubic in every lossy cell.

**Not the cause of the overflow: quinn's pacer.** It sends `1.25 × window / RTT` and never reads BBR's
pacing rate (`connection/pacing.rs`, 0.11.18), but a prototype pacing a controller at its own rate
overflowed as much (57.6 % against 47.8 %, 3 rounds, 1 %). The excess is BBR's own estimate or window.

**Neither, as they stand.** Cubic is an order of magnitude wrong for random loss; quinn's BBRv1 buys
that back with the queue and a neighbour's share. What would change the default treats random loss as
noise *and* bounds its queue (*quinn's BBR against BBRv3*, below). Every fill is link-bound (BBR's 3.8 s is 18 Mbit of goodput), so
latency and completion are quoted, not throughput. The relay's loss is exogenous by construction, and
a phone's receive path is not modelled.

### Through the whole product, on a lossy link

*2026-10-08, queue row LOSSCC.*

The lossy-link codec comparison's cells (queue row LOSSLINK) through the downloader and both codecs, with the controller as the variant: today's
`cubic-restart` against `bbr`. Headless Chromium 141, the 10-bit tomosynthesis volume, HTJ2K and the
optimized AV1 payload (0.943 of its bytes). Frames 0–3 are filled, then 4–7 asked one at a time. Links are
5/20/50 Mbit at 40 ms and `lte-good`, each with no loss, 1, 2 or 5 % (iid; Gilbert–Elliott bursts on
`lte-good`), or ±20 ms of ordered jitter, at 1× and 4×. Williams-ordered, with every visit refusing a
server whose banner names another controller. 28 rounds, the last 16 topping up the cells VOID left short:
3 416 visits, 1 281 `VOID`. **27 328/27 328 frames exact.** n = 10–19 a cell and variant, except BBR's AV1
variant on `lte-good` at 4× with no loss (8) and HTJ2K's with jitter (9).

The VOIDs rose from 11 % of a round to 40–80 % on `lte-good` as the host's steal time rose (≈6 000 ticks
a round). That is the relay's self-timing refusing what it cannot time, so the kept visits are clean but
fewer.

HTJ2K's fill under `cubic-restart` in s; BBR's fill over `cubic-restart`'s for the same codec (the median
of round-paired ratios; in brackets, rounds where BBR was slower, shown only when there were any); an
ask's p50/p95 in ms over both codecs. Each cell is 1× · 4×:

| link | impairment | HTJ2K fill, `cubic-restart`, s | BBR ÷ `cubic-restart`, HTJ2K | BBR ÷ `cubic-restart`, AV1 | ask p50/p95, `cubic-restart` | ask p50/p95, BBR |
| --- | --- | --- | --- | --- | --- | --- |
| 5 Mbit | none | 3.78 · 3.83 | 1.03 (4/6) · 1.03 (8/8) | 1.03 (11/11) · 1.02 (9/10) | 971/990 · 1074/1111 | 975/989 · 1069/1115 |
|  | 1 % | 5.37 · 4.82 | 0.71 (1/9) · 0.74 (1/13) | 0.76 (1/10) · 0.69 | 1602/2219 · 1715/2370 | 984/1021 · 1068/1139 |
|  | 2 % | 8.52 · 8.95 | 0.46 · 0.46 | 0.45 · 0.49 | 2319/3015 · 2319/3012 | 987/1151 · 1085/1187 |
|  | 5 % | 13.7 · 14.0 | 0.30 · 0.29 | 0.28 · 0.30 | 3600/4429 · 3635/4476 | 1006/1424 · 1094/1423 |
|  | ±20 ms | 3.84 · 3.88 | 0.98 (2/8) · 1.01 (5/8) | 0.99 (3/10) · 1.01 (6/9) | 988/1020 · 1076/1127 | 1003/1081 · 1079/1144 |
| 20 Mbit | none | 1.08 · 1.16 | 0.91 · 0.90 | 0.91 · 0.90 | 305/324 · 353/457 | 308/378 · 423/521 |
|  | 1 % | 4.31 · 4.05 | 0.24 · 0.26 | 0.25 · 0.31 | 1486/1934 · 1487/1993 | 317/369 · 401/491 |
|  | 2 % | 7.60 · 7.20 | 0.14 · 0.15 | 0.14 · 0.17 | 2035/2690 · 2060/2744 | 327/487 · 442/536 |
|  | 5 % | 12.2 · 12.5 | 0.09 · 0.09 | 0.09 · 0.11 | 3229/3873 · 3257/4039 | 361/651 · 461/799 |
|  | ±20 ms | 1.19 · 1.23 | 1.03 (6/9) · 1.07 (5/7) | 1.02 (5/8) · 1.01 (4/7) | 320/365 · 418/480 | 326/511 · 432/552 |
| 50 Mbit | none | 0.63 · 0.67 | 0.85 · 0.90 | 0.90 (1/15) · 0.94 (2/9) | 172/193 · 224/332 | 184/273 · 298/425 |
|  | 1 % | 4.14 · 3.70 | 0.13 · 0.16 | 0.14 · 0.17 | 1433/1877 · 1373/2029 | 209/285 · 327/409 |
|  | 2 % | 7.82 · 7.29 | 0.07 · 0.08 | 0.07 · 0.11 | 1965/2596 · 2063/2613 | 216/286 · 328/436 |
|  | 5 % | 12.5 · 12.1 | 0.04 · 0.05 | 0.05 · 0.07 | 3159/3797 · 3320/3946 | 247/393 · 347/463 |
|  | ±20 ms | 0.78 · 0.82 | 1.13 (6/7) · 1.13 (7/9) | 1.00 (3/5) · 1.12 (8/9) | 186/215 · 277/356 | 197/289 · 266/423 |
| `lte-good` | none | 1.14 · 1.19 | 0.99 (1/5) · 0.89 (1/9) | 0.88 (1/7) · 0.92 (1/3) | 270/437 · 387/483 | 299/434 · 394/508 |
|  | 1 % | 1.31 · 1.43 | 0.88 (2/8) · 0.62 | 0.72 (1/9) · 0.60 | 697/1360 · 727/1689 | 303/443 · 404/571 |
|  | 2 % | 4.01 · 3.04 | 0.32 · 0.32 | 0.21 · 0.56 (1/7) | 1290/2118 · 1312/2351 | 314/442 · 404/569 |
|  | 5 % | 11.1 · 9.37 | 0.11 · 0.16 | 0.12 · 0.12 | 2676/10699 · 2759/10193 | 343/1946 · 412/675 |
|  | ±20 ms | 1.24 · 1.28 | 0.97 (2/7) · 1.02 (3/5) | 1.06 (7/8) · 0.97 (2/7) | 342/437 · 408/558 | 314/440 · 395/566 |

* **Under loss BBR is the larger lever by far, on both codecs.** It takes 0.04–0.76 of the fill's time on
  every loss cell, and no 1 % or 2 % cell on a fixed rate came out slower in more than 1 of 9–13 pairs.
  At 5 % the fill no longer depends on loss: 0.55–1.1 s at 20 and 50 Mbit against 12.1–12.5 s, and the link's
  rate is the clock again. An ask's median falls from 1.4–3.6 s to 0.21–1.1 s. On `lte-good` at 5 %, the
  p95 falls from 10.2–10.7 s to 0.7–1.9 s: the probe-timeout tail the lossy-link codec comparison found is gone.
* **Where nothing is lost it can cost.**
  * At 5 Mbit with no loss: +2–3 %, slower in 8/8 and 11/11 pairs.
  * At 50 Mbit with ±20 ms jitter: +12–13 %, in 6/7, 7/9 and 8/9 pairs; AV1 at 1× ties.
  * At 20 Mbit with jitter: +1–7 %, mixed pairs.
  * An ask on a clean fixed rate at 4×: p50 +70 ms at 20 Mbit (353 → 423) and +74 ms at 50 Mbit
    (224 → 298).
  * Clean 20 and 50 Mbit fills, and `lte-good` without loss, are 0.85–0.99 for BBR.
  * *Added 2026-10-10:* every clean cell here also compares a 240 kB initial window with Cubic's 12 kB; how much of
    each figure that explains is unmeasured (*The way out, surveyed*, R1).
* **`cubic-restart` reproduces the lossy-link codec comparison** within one loss event's spread: 1 % at 5 Mbit 5.37 s against
  5.82, 5 % at 50 Mbit 12.5 s against 12.4.
* **Not adopted, by the round's rule**: a controller may not regress a clean cell, and BBR does (above).
  The neighbour cost and standing queue measured in a browser, behind fq_codel and on the phone profiles (above) stand unmeasured here. **Whether
  loss's 4–25× outweighs that is the owner's call** (§9 item 2). v3's loss bound (below) is
  the candidate that would aim at both.

### A bounded BBR, retired

*Queue rows BB2 (2026-09-25) and BBF (2026-10-01, `3a221e5`).*

Could BBR keep its loss tolerance without its queue? A cap held quinn's BBR window to g × (the best delivery rate of the last ten round trips ×
the minimum round trip), over the public `Controller` trait. *Priced in a browser*'s link and cells, 7 rounds rotated;
then ordered jitter and no loss, a 40 × 428 KB fill, 7 rounds in a Williams order,
`--self-timing` (`controller_browser_cells.sh jitter10 | jitter20`). Medians:

| cell | Cubic | BBR | bound ×1.25 |
| --- | ---: | ---: | ---: |
| fill, 1 % / 3 % loss | 43.0 / 74.7 s | 3.88 / 3.87 s | **3.86 / 3.92 s** |
| fill, a 500 ms blink | **4.54 s** | 4.94 s | 4.91 s |
| datagrams overflowing 200 packets, 1 % / 3 % | 0 / 0 % | 43.4 / 44.5 % | **0 / 0 %** |
| standing queue, 200 / 1 500 packets | 4 / 4 ms | 50 / 309 ms | **13 / 16 ms** |
| fill, ±10 ms jitter | 7.54 s | 7.37 s | 8.06 s |
| fill, ±20 ms jitter | 7.62 s (3 valid) | all `VOID` | **79.9 s** [12.6–281.4], 4 of 7 on the floor |

**On a link whose round trip stays near its minimum the bound kept BBR's fill at Cubic's queue; on a
jittery one it collapsed.** It multiplies by quinn's all-time minimum round trip, so held at its cap
its next cap is 1.25 × window × min ÷ srtt: it shrinks whenever srtt exceeds 1.25 × min, and the
4-packet floor is absorbing. Jitter lowers the minimum and raises the mean. A 10 s windowed minimum did
not rescue it (−4.6 s, 4/7, still 4 of 7 on the floor): a jitter trough recurs inside any window. It
also starved itself behind a neighbour (through the relay, above; LTE-loaded, below: 1 %), and paid 77–104 ms on every
steady ask (§5 *The controller's tax on a steady ask*). **Retired 2026-10-02.** A cap that jitter cannot ratchet down needs a round-trip
floor not set by the lowest sample; the candidate now is v3's loss bound (below).

### Link profiles close to a phone

*2026-10-02, queue row PROF.*

`2cf0354`, `e2190d0`. [`profile_cells.sh`](../../lab/scripts/profile_cells.sh) runs eight profiles
through the relay: a rate trace, a base round trip, Gilbert–Elliott loss in bursts of 3.5 packets, a
FIFO sized in ms at the trace's mean (or CoDel 5:100 on top), and in two of them a quinn Cubic
neighbour. The LTE traces are mahimahi's (GPL-3.0, fetched, never committed): `TMobile-LTE-short`
sha256 `4f33dce8dd811b57…`, `Verizon-LTE-short` `c918436fbd6246af…`, `TMobile-LTE-driving`
`d48ff134fc29c36c…`, from their start; the Wi-Fi traces are steps. **The loss rates, burst length and
depths are picks, not fitted to any measurement.** Each run: a 250 KB first ask on a fresh session,
then a 30 s fill at depth 8 with a 20 ms probe whose extra round trip is the standing queue. 5 rounds
by `order.py`, `--self-timing`, 10 of 120 runs `VOID`. Medians, the neighbour profiles' share in
brackets:

| profile | Cubic: ask ms · fill Mbit/s · queue ms | BBR: ask · fill · queue | BBR's fill × Cubic's |
| --- | --- | --- | --- |
| control: 20 Mbit, 50 ms, 1 % uniform, 120 ms FIFO | 408 · 2.59 · 0.8 | 202 · 18.91 · 109 | 7.29× (5/5) |
| LTE-good: 50 ms, 0.01 %, 500 ms | 314 · 16.18 · 360 | 212 · 15.84 · 382 | 0.97× (0/3) |
| LTE-good + CoDel | 317 · **8.26** · 4.7 | 211 · 15.15 · 200 | 1.83× (5/5) |
| LTE-loaded: 60 ms, 0.1 %, 1 s, a neighbour | **6 101** · 2.12 (45 %) · 731 | 2 208 · 3.07 (67 %) · 702 | 1.42× (4/4) |
| LTE-moving: 70 ms, 0.3 %, 500 ms, a 200 ms held outage | 418 · 5.12 · 57 | 200 · 6.69 · 703 | 1.29× (3/3) |
| Wi-Fi home: 30 ms, 0.5 %, 300 ms | 231 · 10.45 · 1.6 | 223 · 23.07 · 85 | 2.12× (4/4) |
| Wi-Fi home + CoDel | 232 · 10.04 · 1.5 | 239 · 22.60 · 77 | 2.26× (5/5) |
| Wi-Fi busy: 40 ms, 1 %, 300 ms, a neighbour | 756 · 4.78 (51 %) · 8.0 | 717 · 9.63 (85 %) · 199 | 2.01× (5/5) |

**BBR ties or beats Cubic on every profile, 1.0–2.3× (7.3× on uniform loss), and its first ask is
sooner on every LTE profile, every round.** Loss in bursts, not the trace, decides Cubic: 0.5 % on
Wi-Fi home holds it at 10.4 of the trace's 22 Mbit. **CoDel halves Cubic on LTE-good** (16.2 → 8.3
Mbit/s, queue 360 → 4.7 ms) while BBR ignores its drops (6.6 % of its packets) and keeps 200 ms, so a
managed queue widens BBR's lead and makes its queue the neighbour's problem. LTE-loaded is bufferbloat
for every variant (0.6–0.7 s of queue). One trace each, from its start: a profile's verdict, not a
carrier's. No default changed (§9 item 2).

#### A home Wi-Fi link, measured: the first phone run's servers

*2026-11-12, queue row LINK-CALIBRATION. Read from the servers' rows only; no cell was run.*

The phone run of 2026-11-11 (`docs/phone-rows/README.md` on `claude/phone-rows`) gives the first measured link under
a phone: the server wired to a home router, the phone on its Wi-Fi, and USB tethering beside it as the control. Each
optimal-quality server sampled its path every 250 ms and traced each congestion event; one series
(`dbts_b1-q8-g8`, 23.2 MB), 11–12 counted fills per link and controller.
[`lab/phone/link.py`](../../lab/phone/link.py) reads them:

| link | controller | minimum RTT (the loss trace's), median [range] | smoothed RTT while sending, p50 / p90 | queue at a congestion event, p10 / p50 / p90 [max] | fastest 250 ms sent, median [range] |
| --- | --- | --- | --- | --- | --- |
| tether | `cubic-restart` | 0.72 ms [0.61–0.78], 3 sessions | 6.7 / 13.7 ms | 14 / 18 / 26 ms [26], 12 events | 267 Mbit/s [263–275] |
| tether | `bbr` | no event to read it from | 2.7 / 8.4 ms | no event | 262 Mbit/s [245–276] |
| Wi-Fi | `cubic-restart` | 2.0 ms [1.8–2.5], 9 sessions | 23.1 / 41.9 ms | 22 / 40 / 96 ms [151], 89 events | 179 Mbit/s [103–361] |
| Wi-Fi | `bbr` | 1.6 ms [1.5–2.0], 10 sessions | 16.2 / 32.3 ms | 11 / 21 / 36 ms [50], 75 events | 599 Mbit/s [136–636] |

**The profile, "home Wi-Fi, server wired"**, from these rows: a base round trip of **~2 ms**; a bottleneck of **at
least ~600 Mbit/s** (`bbr`'s fastest 250 ms, a lower bound that includes the phone's receive path, which these rows
cannot separate from the radio); a **tail-drop queue that loses at 22–96 ms** of standing delay (40 ms median), about
20 bandwidth-delay products; and **no random loss**: by the Amendment's rule all 89 of Cubic's events were
congestive. In the relay's terms that is `--delay-ms 1 --rate-kbit 600000 --queue-ms 40` with no `--loss`. Jitter is
not in the rows (one sample per 250 ms of a smoothed estimate), nor is the uplink. The tether, as a control: ~0.7 ms,
~265 Mbit/s for both controllers (the USB path's ceiling), a queue that loses at 14–26 ms, under Cubic only.

**Against the lab's profiles it differs on every axis.** The lab's *Wi-Fi home* (above) is 30 ms, 15–40 Mbit/s,
0.5 % Gilbert–Elliott loss and a 300 ms FIFO; this link is 15× shorter, 15–40× faster, loses nothing at random and
drops at an eighth of that queue. Its loss is the congestive kind, for which §1 already found Cubic the answer, and the
run agrees: `cubic-restart` was faster on this Wi-Fi in 9 of 10 quads (README). *Wi-Fi home*'s 2.12× for BBR rests on
the random loss it picked, and this link has none. The picks above were never fitted; this is one link fitted once.

**Why the same cable's "min RTT" read 6.1 ms under Cubic and 2.2 ms under BBR** (README, *Round trip and wire
time*): that column is not a minimum of the path. A path row's `min_rtt_us` is the smallest of its 250 ms samples
of quinn's *smoothed* RTT, and the smoothed RTT stops moving when the fill does — nothing is acknowledged after it
(session 2 of `srv-4433` holds 7 086 µs from its third row to its eightieth). A fill is two or three rows long, so the column is the
smoothed RTT of the fill's last moments: Cubic's standing queue (~6 ms over a 0.7 ms path) against BBR's paced one
(~1.5 ms). Quinn's own minimum, in the loss trace, is 0.61–0.78 ms on the cable, and the exact servers' sessions,
which send one frame, read 1.0–1.8 ms in the same column. The difference is the controllers' queues, which is real;
calling it the minimum was the error.

**What cannot run it.** The relay was checked to 100 Mbit (`--tun`) and guarded at ~20 Mbit on its UDP plane
(`docs/rig-limits.md` §3); 600 Mbit/s is ~52 000 datagrams a second through one Python thread, unverified, and a
2 ms base round trip sits on its 0.4 ms floor and its sub-millisecond lateness. `netem` holds the profile as written
(`delay 1ms rate 600mbit`, a limit of ~2 000 packets for 40 ms), on a host with the cores for it; the cloud rig's
2 vCPUs were never taken past ~58 Mbit. A scaled form (the same 2 ms and 40 ms at 60 Mbit) keeps the queue's depth
and the loss mix but makes the fill wire-bound, which on this phone it was not (the wire is 0.5–1.0 s of a
2.4–3.3 s fill): it may decide a controller's queue, never a fill time.

**Limits.** One phone, one access point, one evening, one series; the rows are the server's view only; the fastest
250 ms is coarse by the row and counts retransmissions (Wi-Fi `bbr` lost 1.9 %); Wi-Fi's minimum comes from sessions
that lost something, and the tether's from Cubic's three. Cellular is not in it.

### Under 1–5 % loss, the product's client

*2026-10-08, queue row LOSSCC, first run.*

`3fe414f`. The three controllers the server ships
(`--congestion`), on the lossy-link codec comparison's cells (queue row LOSSLINK; [`../../lab/av1/delivery/total-time/README.md`](../../lab/av1/delivery/total-time/README.md)
§Row LOSSCC) — the 10-bit tomosynthesis volume as HTJ2K and as the optimized AV1 payload, frames 0–3 filled
then 4–7 asked one at a time, through the downloader in headless Chromium 141; 5/20/50 Mbit and
`lte-good` × clean, ±5/±20 ms ordered jitter, 1/2/5 % loss × 1× and 4×. Six variants (codec × controller)
interleaved in every cell, cells in a Williams order, 10 rounds and 3 more on the clean and jitter cells;
2 879 of 3 312 visits kept (433 `VOID`), **n = 5–13 kept a variant and cell** (103 of 288 under 10),
26 496/26 496 frames exact, no ask failed. The server's own startup line is checked against the variant's
controller every visit. Fill time is frame 0's issue to frame 3 on the page; ratios are median of
rounds paired:

| link | impairment | Cubic-restart fill s, HTJ2K · AV1 (1× / 4×) | BBR ÷ Cubic-restart, HTJ2K · AV1 (1× / 4×) | Cubic ÷ Cubic-restart | ask p50 ms, Cubic-restart → BBR (HTJ2K 1× · 4×) |
| --- | --- | --- | --- | --- | --- |
| r5000 | clean | 3.78 · 3.59 / 3.83 · 3.72 | 1.03 · 1.04 / 1.03 · 1.01 | 1.00–1.00 | 987 → 986 · 1036 → 1036 |
|  | j5 | 3.79 · 3.60 / 3.83 · 3.73 | 0.99 · 1.00 / 0.99 · 0.99 | 1.00–1.00 | 989 → 991 · 1035 → 1061 |
|  | j20 | 3.83 · 3.65 / 3.88 · 3.78 | 1.00 · 1.00 / 0.99 · 1.01 | 1.00–1.00 | 1003 → 1006 · 1051 → 1052 |
|  | l1 | 6.17 · 5.22 / 5.23 · 5.71 | 0.63 · 0.71 / 0.68 · 0.67 | 0.94–1.02 | 1823 → 996 · 1796 → 1039 |
|  | l2 | 9.11 · 8.02 / 8.66 · 8.31 | 0.43 · 0.48 / 0.46 · 0.45 | 0.97–1.01 | 2412 → 993 · 2525 → 1052 |
|  | l5 | 14.03 · 13.19 / 14.06 · 12.98 | 0.27 · 0.28 / 0.29 · 0.30 | 0.99–1.02 | 3745 → 1025 · 3675 → 1055 |
| r20000 | clean | 1.08 · 1.06 / 1.17 · 1.24 | 0.92 · 0.95 / 0.91 · 0.92 | 1.00–1.01 | 292 → 292 · 340 → 343 |
|  | j5 | 1.09 · 1.08 / 1.15 · 1.26 | 0.93 · 0.94 / 0.94 · 0.93 | 0.99–1.01 | 296 → 300 · 344 → 348 |
|  | j20 | 1.19 · 1.18 / 1.24 · 1.33 | 0.96 · 0.96 / 0.98 · 1.02 | 1.00–1.01 | 312 → 318 · 355 → 418 |
|  | l1 | 4.32 · 4.28 / 4.97 · 5.00 | 0.21 · 0.23 / 0.24 · 0.22 | 0.92–1.04 | 1622 → 299 · 1673 → 363 |
|  | l2 | 8.09 · 7.50 / 7.61 · 7.96 | 0.13 · 0.13 / 0.15 · 0.17 | 1.00–1.04 | 2186 → 325 · 2200 → 376 |
|  | l5 | 12.92 · 11.84 / 12.67 · 12.35 | 0.08 · 0.09 / 0.09 · 0.10 | 0.99–1.05 | 3418 → 349 · 3448 → 409 |
| r50000 | clean | 0.61 · 0.64 / 0.68 · 0.80 | 0.86 · 0.82 / 0.86 · 0.92 | 0.95–1.00 | 151 → 156 · 199 → 245 |
|  | j5 | 0.61 · 0.63 / 0.67 · 0.81 | 1.04 · 0.95 / 1.00 · 0.97 | 1.00–1.03 | 157 → 161 · 205 → 280 |
|  | j20 | 0.78 · 0.79 / 0.83 · 1.04 | 1.03 · 0.98 / 1.11 · 0.98 | 0.99–1.01 | 171 → 192 · 222 → 229 |
|  | l1 | 4.18 · 3.98 / 4.53 · 4.22 | 0.12 · 0.15 / 0.13 · 0.21 | 1.00–1.05 | 1534 → 206 · 1631 → 245 |
|  | l2 | 6.45 · 7.32 / 7.77 · 7.67 | 0.08 · 0.08 / 0.08 · 0.11 | 0.96–1.00 | 2090 → 190 · 2153 → 260 |
|  | l5 | 12.43 · 11.90 / 12.73 · 11.78 | 0.04 · 0.05 / 0.05 · 0.07 | 0.97–1.00 | 3313 → 224 · 3236 → 279 |
| lte-good | clean | 1.14 · 1.13 / 1.21 · 1.26 | 0.90 · 0.88 / 0.90 · 0.94 | 0.97–1.01 | 269 → 279 · 315 → 351 |
|  | j5 | 1.16 · 1.14 / 1.20 · 1.26 | 0.92 · 0.90 / 0.88 · 0.98 | 0.98–1.00 | 260 → 293 · 314 → 319 |
|  | j20 | 1.24 · 1.21 / 1.39 · 1.35 | 0.97 · 1.05 / 0.97 · 1.05 | 0.95–1.00 | 314 → 306 · 326 → 328 |
|  | l1 | 1.81 · 1.34 / 1.30 · 1.57 | 0.54 · 0.74 / 0.61 · 0.49 | 0.99–1.11 | 971 → 299 · 806 → 333 |
|  | l2 | 4.39 · 4.50 / 4.01 · 4.35 | 0.24 · 0.23 / 0.26 · 0.58 | 0.97–1.18 | 1597 → 302 · 1552 → 342 |
|  | l5 | 11.63 · 8.69 / 8.73 · 9.27 | 0.10 · 0.12 / 0.11 · 0.14 | 1.08–1.27 | 3293 → 334 · 2795 → 370 |

**Under loss BBR is the only controller that is not the clock**: it fills in 0.04–0.30 of Cubic's time
on the fixed links at 1–5 % (0.49–0.74 on `lte-good`'s bursts at 1 %), wins every paired round but
a handful, and holds an ask near its clean time (3 313 → 224 ms at 5 % on 50 Mbit) where Cubic's grows
with the loss rate — the lossy-link codec comparison's 20–22× is Cubic's, not the link's. **It is not adopted, because it
regresses where loss is absent:** 1.01–1.04 of Cubic's fill on clean 5 Mbit (faster in 0 of 15 paired rounds at 1×, 3 of 14 at 4×),
1.03–1.11 with ±20 ms jitter on 50 Mbit HTJ2K, and an ask on clean 50 Mbit at 4× 199 → 245 ms; the
round's rule wants no clean cell worse. On clean 20/50 Mbit and `lte-good` it is 0.82–0.95. Its queue
and neighbour cost (*Priced in a browser*, *A neighbour behind fq_codel*) were not re-measured here. **Cubic restarting after a silence ties plain
Cubic on every cell** (pooled 0.997–1.016): random loss is not a silence, so the restart neither helps
nor hurts here, and stays the default for the blink it was built for (§3 *After a blink*). The two codecs move
together under every controller. The client in the tree carries the per-ask deadline's resume on a frame
timeout (queue row ASKDEADLINE, `ba8f394`); one container, the relay on its own core.

### quinn's BBR read against the published BBRv1, 2026-09-15

A public report called quinn's BBR broken without naming a cause, so `congestion/bbr` (651 lines) was
read against the published BBRv1 before any cell. **Faithful** in its four modes and transitions, its
constants (high gain 2.885, pacing cycle `[1.25, 0.75, 1×6]`, startup growth target 1.25, three rounds
without growth to leave Startup, cwnd gain 2.0), the gain-cycle seed and the recovery window. **Three
departures.** The minimum round trip is all-time, not v1's 10 s window: on expiry `on_ack` re-reads
`RttEstimator::min`, which never rises, so ProbeRtt drains the pipe and refreshes nothing, at
0.75 × BDP rather than 4 packets (*corrected 2026-10-02, against BBRv3 below:* the first reading called the model
faithful and missed this). The pacer ignores BBR's pacing rate (not the overflow's cause, *Priced in a browser*). And
`exiting_quiescence` is never set, so BBR enters ProbeRtt on the first ACK after ≥ 10 s idle. The
window ignores loss in Startup (`window()`, line 488), as v3 does, so that is not a departure to fix.
*Corrected 2026-10-10* (*The way out, surveyed*, below): three more departures were missed — a 240 000-byte
initial window (Cubic's is 12 000), ProbeRtt entered at the first acknowledgement not application-limited, and a
bandwidth estimate that is the all-time maximum of per-acknowledgement rates.

### quinn's BBR against BBRv3

*2026-10-02, queue row BB3.*

`0052dc4`. An answer from sources, nothing measured: the CCWG draft's editor's copy
(`draft-ietf-ccwg-bbr-latest`, sha256 `f0304976…`), the BBRv3 branch of Linux's `net/ipv4/tcp_bbr.c`
(sha256 `04ba1e8b…`) and quinn-proto 0.11.18 `congestion/bbr`. A figure not quoted from a row is
derived.

| | quinn 0.11.18 (v1) | v3 (draft; Linux where it differs) |
| --- | --- | --- |
| loss in Startup | ignored by the window; Startup ends after a round without +25 % growth while in recovery | ignored by the window; Startup ends when a round loses > 2 % in ≥ 6 ranges, `inflight_hi` := max(BDP, last round's delivery) |
| loss after Startup | one round of packet conservation, floored at in-flight + acked; the model never moves | a probe round losing > 2 %: `inflight_hi` := the in-flight where loss crossed 2 %, ≥ 0.7 × BDP; any lossy round: short-term rate and volume := max(last round's, 0.7 × previous), reset each probe cycle |
| probing | `[1.25, 0.75, 1×6]`, one min RTT a phase, window 2 × BDP + aggregation throughout | DOWN 0.9 → CRUISE (cap 0.85 × `inflight_hi`) → REFILL → UP 1.25 (`inflight_hi` grown 1, 2, 4… packets a round); next probe in 2–3 s or min(BDP in packets, 63) rounds |
| min RTT, ProbeRTT | all-time; every 10 s, 0.75 × BDP for 200 ms | 10 s window; every 5 s, 0.5 × BDP for 200 ms |
| ECN | quinn hands CE to the controller as 0 lost bytes: ignored | draft: CE is congestion, response unspecified; Linux: only at min RTT ≤ 5 ms |
| pacing | computed, unused — quinn paces 1.25 × window / srtt (*Priced in a browser*) | the gains are v3's main queue control |

**On quinn's pacer any BBR is window-limited**, so v3's pacing gains do nothing unless the pacer reads
the controller's rate, and its queue is whatever its window caps leave. ECN is out of reach on a phone
path. Each measured cost, and whether v3 removes it:

| cost (where measured) | v3 | why |
| --- | --- | --- |
| CoDel's drops ignored, 200 ms kept (phone profiles) | **removes the ignoring** | 6.6 % is 3.3× its threshold, and every lossy round cuts the short-term volume to what the round delivered; where it settles is not derived |
| a 500 ms buffer overrun, 24 000–41 000 packets lost (the deep-buffer fill, §3) | **removes the loss** | a probe overshoots for about one round, ≤ ~275 packets, every 2–3 s: ≤ 2 000–3 300 lost in a 22 s fill. Not the queue: CRUISE's 0.85 × (BDP + buffer) stands ≈ 410 ms, Cubic's 423 |
| a small share against TCP in a deep buffer (through the relay) | does not | quinn's window on the all-time minimum carries 2R₀ / (R₀ + Q) of its rate behind a neighbour's queue Q, 9–13 % derived against 15–16 % measured; v1's windowed minimum is what would size it. Against kernel TCP the cell reads 49.6 % (behind fq_codel), so the cost may be the proxy's |
| the jitter floor (the bounded BBR) | does not | v3 keeps the window form at g = 2; with ±J on 80 ms it can shrink once srtt > 160 − 4J, 80 ms at ±20 — a necessary condition, not a prediction |
| the ask's flat loss slope (+1 ms a percent, §5) | may lose it | one 3.5-packet burst in an 82-packet round is 4.3 %, past the 2 % bound; at the 0.7 × BDP floor a 256 KB ask goes 171 → 244 ms, at most +73 ms, flat beyond |

**The smallest build.** Three shapes, by what each removes:

| build | size | removes | does not |
| --- | --- | --- | --- |
| **v3's loss bound alone**, a cap over quinn's BBR as the retired bound was: a round losing > 2 % sets `inflight_hi` := max(in-flight, 0.7 × BDP); the window ≤ 0.85 × `inflight_hi`, regrown 1, 2, 4… packets a clean round | ~150 lines and tests | CoDel ignored, the overrun's loss, the shallow neighbour (derived) | the deep queue (≈ 410 ms on the deep-buffer fill's `flat`), the deep-buffer share (needs the minimum inside quinn's BBR) |
| **a full v3** as a quinn `Controller`, plus a pacer patch | ~2 000 lines, a third carried quinn patch | the first three; the queue only with the pacer patch | the jitter floor |
| **an existing Rust implementation** | one BBRv3 under Apache-2.0, ~2 000 lines with its rate sampler; two BBRv2s, Apache-2.0 and BSD-2-Clause, 5 000–7 000 | as a full v3 | — it is a port, not a dependency |

The loss bound fits quinn's trait with one approximation: `on_congestion_event` gives the lost bytes
and the newest lost packet's send time, so the 2 % is a round's rate rather than the draft's
per-packet `InflightAtLoss`. The full v3 and every existing implementation need a per-packet record of
delivered and in-flight at send, which quinn does not hand over. All three licences are
MIT-compatible.

**The cell that decides it**: the phone profiles' LTE-good + CoDel, variants `bbr`, the loss bound and `cubic`,
≥ 5 rounds by `order.py`, `--self-timing`. The bound passes if under 2 % of its packets meet CoDel and
it stands under 50 ms while keeping ≥ 0.9 × BBR's 15.15 Mbit/s. §5's loss-sensitivity cells at 1 % and 4 % guard the
slope (≤ +73 ms over `bbr` at 4 %), and the deep-buffer fill's `flat` at 500 ms its loss (< 3 300).

*Built since (2026-10-09, queue row BB3):* `--congestion bbr-bound` (`server/src/transport/loss_bound.rs`), the first
shape above, opt-in; the default unchanged. A round ends with the first acknowledgement of a packet sent after it
began; its loss is the bytes quinn declared lost during it over those plus the bytes acknowledged, and its in-flight
the last `on_end_acks` value. The run that decides it is fixed, before any data, in
[`bb3-protocol.md`](bb3-protocol.md).

**Predictions for the bound as built**, per cost; *derived* from the rules above, or *not derived*:

| cost | predicted on the protocol's cell | |
| --- | --- | --- |
| CoDel ignored (phone profiles) | under 2 % of its packets meet CoDel and its queue stands under 50 ms: a lossy round caps the window at 0.85 of the in-flight that filled CoDel's queue | derived |
| | its fill ≥ 0.9 × `bbr`'s: where the cap settles between 0.85 × in-flight and the regrowth is not derived | not derived |
| the overrun's loss (the deep-buffer fill's `flat`, 500 ms) | < 3 300 lost: the cap regrows 1, 2, 4… packets a round, so from 0.85 × (BDP + buffer), ≈ 1 330 packets here, it takes ~8 rounds of ~0.5 s to overshoot again, by at most the last step, ≤ 256 packets: ≈ 5 overshoots in a 22 s fill, ≲ 1 300 lost, plus Startup's one overshoot of at most a round's excess, ≲ 1 330: ≲ 2 600. The queue stays ≈ 0.85 of the buffer, as v3's CRUISE does | derived |
| the ask's loss slope, 4 % | ≤ +73 ms over `bbr`: the 0.7 × BDP floor bounds what one capped round costs a 256 KB ask | derived (§1's table) |
| the product's lossy cells (`l1`–`l5`) | at 2 % and 5 % iid loss most rounds lose over 2 %, so the cap sits near its floor, 0.85 × 0.7 ≈ 0.6 BDP, and a link-bound fill takes up to ~1.7 × `bbr`'s time; over 1.10 × on `l2` and `l5` wherever the wire is the clock, within it on `l1` | derived, the size not |
| the product's clean and jitter cells | `bbr`'s own time, so `bbr`'s +2–13 % over `cubic-restart` stays — unless those costs are BBR's own overflow, which a lossy round would cap: the product's lossy-link run did not attribute them | not derived |

So the bound is predicted to pass the protocol's first three cells and not to become the default.

---

### The bound, measured

*2026-10-09, queue row BB3MEASURE.*

[`bb3-protocol.md`](bb3-protocol.md) run as written on one release build of `claude/av1-unified`; every visit's raw
output is in [`lab/bb3`](https://github.com/dary-dc/wt-pacs/blob/e0dd6d4fbcba596f78ea97c604422b2615970308/lab/bb3/README.md). `VOID` is the relay's own timing rule; medians [range over rounds],
ratios the median of round-paired ones. Host: 4 cores; load 0.2–4.2 and steal 0.7–1.3 % median (max 5.8 %) across
the cells. *Not as written:* cells 1–3 ran beside a build pinned to the fourth core at the lowest priority (load up
to 4.2), and cell 4 ran 6 of its 10 rounds, the row's five-hour budget.

**Cell 1, the phone profiles' LTE-good with CoDel** (7 rounds; **16 of 21 visits `VOID`**, every `bbr` and `bbr-bound` visit, so
none of theirs is kept; counted):

| arm | met CoDel | standing queue | fill | first ask |
| --- | ---: | ---: | ---: | ---: |
| `bbr` | 6.54 % [6.14–7.18] | 206 ms [173–213] | 15.29 Mbit/s [15.02–15.56] | 213 ms [181–250] |
| `bbr-bound` | **2.82 %** [2.27–3.23] | 49.9 ms [38.3–60.8] | 14.27 Mbit/s [14.13–14.47], ×0.933 of `bbr`'s [0.908–0.964] | 217 ms [194–232] |
| `cubic-restart` (5 kept) | 0.33 % [0.12–0.38] | 4.6 ms [4.4–5.2] | 7.92 Mbit/s [6.55–8.81] | 316 ms [311–321] |

**Cell 2, the loss-sensitivity cells at 1 % and 4 %** (9 rounds; asks 2–30; runs kept/`VOID`): at 1 % `bbr` p50 331 ms, p99 1 045 (8/1),
`bbr-bound` 330 and 1 006 (7/2), `cubic-restart` 697 and 1 664 (9/0); **at 4 %** `bbr` 327 and 5 200 (6/3),
**`bbr-bound` 713 and 6 099 (8/1), +375 ms over `bbr` paired, lower in 0 of 5 rounds**, `cubic-restart` 1 505 and
9 046 (8/1). No ask failed but one of `bbr-bound`'s at 4 %.

**Cell 3, the deep-buffer fill's flat link, 500 ms queue** (7 rounds; 4 `VOID`): fill 23.50 s `bbr`, 23.53 `bbr-bound`, 23.65
`cubic-restart`; standing queue p50 497, 340 and 423 ms; packets lost, kept, **927 for `bbr-bound`** (all seven
0–4 782, median 1 297), 17 401 for `bbr` (0–40 676), 1 681 for `cubic-restart`.

**Cell 4, the product's lossy-link cells** (rounds 0–5; 1 440 visits, **603 `VOID`**, 11 520/11 520 delivered frames exact,
6 696 of them in kept visits): `bbr-bound`'s time to every frame on the page over `bbr`'s on the lossy cells and over
`cubic-restart`'s on the clean and jitter cells, `VOID` dropped (n kept pairs in brackets; **bold** over the rule's bar):

| codec | CPU | cell | r5000 | r20000 | r50000 | lte-good |
| --- | --- | --- | --- | --- | --- | --- |
| htj2k | 1× | clean ÷ cubic-restart | **1.031** [1.03–1.03] (3) | 0.895 [0.88–0.91] (4) | 0.876 [0.75–0.95] (4) | — |
| htj2k | 1× | j20 ÷ cubic-restart | 0.982 [0.98–0.98] (1) | **1.038** [1.01–1.07] (2) | 0.936 [0.94–0.94] (1) | 0.973 [0.97–0.97] (1) |
| htj2k | 1× | l1 ÷ bbr | 1.096 [0.99–1.11] (4) | 1.052 [0.99–2.15] (5) | 1.089 [1.05–1.46] (3) | **1.157** [1.11–1.20] (2) |
| htj2k | 1× | l2 ÷ bbr | **1.210** [1.21–1.21] (1) | **1.969** [1.97–1.97] (1) | **1.492** [1.18–1.80] (2) | **1.223** [0.95–3.34] (5) |
| htj2k | 1× | l5 ÷ bbr | **1.781** [1.53–2.03] (2) | **4.196** [3.99–4.40] (2) | **2.691** [2.27–3.11] (2) | — |
| htj2k | 4× | clean ÷ cubic-restart | **1.027** [1.02–1.05] (4) | — | 0.925 [0.81–0.98] (6) | 0.885 [0.88–0.88] (1) |
| htj2k | 4× | j20 ÷ cubic-restart | **1.040** [1.04–1.04] (1) | **1.123** [1.12–1.12] (1) | **1.032** [0.91–1.32] (3) | — |
| htj2k | 4× | l1 ÷ bbr | 1.074 [0.98–1.22] (4) | **1.316** [1.18–1.58] (3) | 0.973 [0.76–2.21] (4) | **1.355** [1.36–1.36] (1) |
| htj2k | 4× | l2 ÷ bbr | 1.056 [0.99–1.12] (2) | **2.704** [2.61–2.80] (2) | **2.404** [1.25–2.52] (3) | — |
| htj2k | 4× | l5 ÷ bbr | **2.024** [1.63–2.42] (2) | **4.049** [3.35–4.75] (2) | **8.341** [4.54–10.86] (3) | **2.969** [2.21–9.68] (3) |
| AV1 | 1× | clean ÷ cubic-restart | **1.024** [1.02–1.02] (1) | 0.956 [0.96–0.96] (1) | 0.857 [0.85–0.97] (3) | 0.876 [0.88–0.88] (1) |
| AV1 | 1× | j20 ÷ cubic-restart | 1.002 [1.00–1.00] (1) | 0.944 [0.85–0.97] (3) | 0.959 [0.96–0.96] (1) | **1.365** [0.97–1.76] (2) |
| AV1 | 1× | l1 ÷ bbr | 1.083 [1.07–1.10] (3) | **1.121** [0.98–1.13] (3) | 1.007 [0.85–1.77] (5) | **1.432** [1.43–1.43] (1) |
| AV1 | 1× | l2 ÷ bbr | **1.129** [1.07–1.25] (3) | **1.823** [1.36–2.29] (2) | **1.417** [1.22–2.34] (5) | **1.193** [1.02–1.37] (2) |
| AV1 | 1× | l5 ÷ bbr | **2.182** [2.18–2.18] (1) | — | **4.576** [1.20–11.84] (4) | **6.210** [3.35–9.07] (2) |
| AV1 | 4× | clean ÷ cubic-restart | 0.985 [0.97–1.00] (2) | 0.875 [0.84–0.90] (3) | 0.951 [0.76–1.15] (4) | 0.924 [0.92–0.92] (1) |
| AV1 | 4× | j20 ÷ cubic-restart | 0.980 [0.97–0.99] (2) | **1.036** [0.97–1.10] (2) | **1.129** [0.96–1.30] (2) | 0.870 [0.87–0.87] (1) |
| AV1 | 4× | l1 ÷ bbr | **1.189** [1.17–1.21] (2) | 1.082 [0.96–2.16] (3) | **1.256** [0.85–3.22] (5) | — |
| AV1 | 4× | l2 ÷ bbr | **1.187** [0.98–1.38] (3) | **1.854** [1.68–2.02] (2) | **1.314** [1.15–1.48] (2) | 0.982 [0.98–0.98] (1) |
| AV1 | 4× | l5 ÷ bbr | **1.823** [1.67–1.98] (2) | **4.086** [2.63–5.55] (2) | **4.812** [4.81–4.81] (1) | **2.742** [2.28–3.20] (2) |

44 of the 73 cells with a kept pair are over the bar with `VOID` dropped, 45 with it counted (`lab/bb3/rule4.py` (removed; at `e0dd6d4fb`)): 34
of 44 lossy cells, up to ×8.3 at 4× on 50 Mbit/s with 5 % loss, and 10 of 29 clean or jitter cells. Most cells hold
1–5 kept pairs, short of the protocol's 10 rounds.

**By the rule: the bound does not pass** — cell 1's CoDel share is 2.27–3.23 % in every visit against the 2 % bar
(its queue, 49.9 ms, and its fill, ×0.933, are inside theirs), and cell 2's 4 % ask p50 is +375 ms against +73; cell 3
passes. **`cubic-restart` stays the default and `bbr-bound` opt-in**; cell 4 could not have changed that, and it also
misses both of its own bars on most cells. Every `bbr` and `bbr-bound` visit of cell 1 was `VOID`, so its verdict
rests on visits the relay's timing flags; nothing in cells 2–4 depends on that.

### The bound, reviewed

*2026-10-09, queue row EVENREVIEW.*

The build's predictions (above, *Predictions for the bound as built*) against *The bound, measured*:

| prediction | held? | why |
| --- | --- | --- |
| under 2 % of its packets meet CoDel, its queue under 50 ms (derived) | **refuted** on CoDel: 2.27–3.23 % in all 7 rounds; the queue held at the bar, 49.9 ms [38.3–60.8] | *likely, not measured:* the cap is set from a round's loss rate, not v3's per-packet `InflightAtLoss`: by the round a > 2 % loss is seen, the in-flight that overfilled CoDel is already sent, so the bound cuts after the drops it was meant to prevent |
| its fill ≥ 0.9 × `bbr`'s (not derived) | held, ×0.933 [0.908–0.964] | |
| < 3 300 lost on the deep-buffer fill's `flat` (≲ 2 600 derived) | held, 927 kept (1 297 over all seven) | the overrun arithmetic holds where the buffer, not random loss, stops the window |
| ≤ +73 ms over `bbr` on the 4 % loss-sensitivity ask (derived) | **refuted**: +375 ms, lower in 0 of 5 rounds | *likely, not measured:* at 4 % iid loss nearly every round loses > 2 %, so the cap stays near its 0.6 BDP floor through the ask; the derivation counted one capped round, not a cap that never lifts |
| over 1.10 × `bbr` on `l2`, `l5`; within it on `l1` (side derived, size not) | held on `l2`, `l5` (up to ×8.3, far past the ~1.7 sketched); **not** on `l1`, 7 of 15 cells over | *likely:* the same cap that never lifts, at 1 % iid already; 1–5 pairs a cell |
| clean and jitter cells at `bbr`'s own time (not derived) | untested as stated (no `bbr` arm on them); 10 of 29 over 1.01 × `cubic-restart` | |

**Conclusive for the decision, not for every number.** The bound fails its rule on cell 2 alone — 8 kept runs, no
`VOID` dependence — so `cubic-restart` stays the default and `bbr-bound` opt-in whatever cell 1 says. Cell 1's CoDel
share rests on visits every one of which is `VOID` for `bbr` and `bbr-bound`, so the strict reading has no data
there and the round-paired one alone refutes it: not conclusive on this host by itself, and not needed. Cell 4 holds
1–5 pairs a cell and decides nothing. **What it now decides:** the controller's default stays `cubic-restart`; a
round-rate approximation of v3's bound does not deliver v3's guarantee. **What the owner still chooses:** whether
`bbr-bound` stays in the product as an opt-in nobody should pick, or is retired as the bounded BBR was; and whether a
per-packet bound — which needs quinn to hand over each packet's delivered and in-flight at send — is worth
proposing upstream or porting (§1, the ~2 000-line v3; §9 item 2).

### The way out, surveyed

*2026-10-10, queue row CCTHEORY. Theory only: from sources and this file's own runs, nothing built or timed.*

**The question.** Under loss the controller is the clock — BBR fills in 0.04–0.76 of `cubic-restart`'s time (*Through
the whole product*) — but BBR costs +2–3 % at 5 Mbit clean, +12–13 % at 50 Mbit with ±20 ms jitter and +70 ms on a
clean ask at 4×, and a bounded BBR failed twice (*A bounded BBR, retired*; *The bound, reviewed*). Where does that
cost come from, and which way out keeps the gain without it?

**Read.** Each was fetched on 2026-10-10 and pinned by its sha256 (first 12 hex):

* draft-ietf-ccwg-bbr-06 (`ba4f90e93d83`), with the IETF 117 and 120 CCWG BBRv3 slides (`cd4cfb79433a`,
  `3043a9812fe0`) and the IETF 121 ICCRG "Promises and potential of BBRv3" slides (`3a1b8811a391`).
* RFC 9002 (`3a8a54eea1ad`), RFC 9406 HyStart++ (`43e3ddc1d344`), RFC 9438 CUBIC (`baa4dd77295e`), RFC 9330 and 9331
  L4S (`31ebe0cc2b40`, `92de982f553f`) and RFC 9265 on FEC and congestion control (`b180b4a8dcfe`).
* draft-swett-nwcrg-coding-for-quic-04 (`0c805258225b`) and draft-michel-quic-fec-01 (`74a772a20615`); QUIC-FEC,
  arXiv 1904.11326 (`83d3aa9122d4`); FlEC, arXiv 2208.07741 (`8f27452958af`).
* Sprout, NSDI 2013 (`8369c0ab1587`); Copa, NSDI 2018 (`95de571ee90a`); PCC Vivace, NSDI 2018 (`8c71ac85b096`);
  Pantheon, USENIX ATC 2018 (`b6bb4e9f214e`).
* Cao et al., "When to use and when not to use BBR", IMC 2019 (`cd1a7d8d4fe4`), and its replication by Datta and Fund,
  IMC 2023 (`88bb703be296`).
* Cen, Cosman and Voelker, "End-to-end differentiation of congestion and wireless losses", MMCN 2002
  (`a616c20f20e8`).
* Meta's engineering post on Copa for live video, 2019-11-17, and Cloudflare's on CUBIC and HyStart++ in quiche,
  2020-05.
* quinn-proto 0.11.18 `congestion/` and `connection/paths.rs` from the crate the build pins, and wtransport 0.7.2's
  `endpoint.rs` (the crate checksums in `scripts/patch_crate.sh`).
* The W3C WebTransport Editor's Draft of 2026-10-10 (`60b3f0bd378f`).

**Not read**, so not cited: the BBR paper in ACM Queue (2016; the host refused, 403), Huang et al.'s LTE study
(SIGCOMM 2013; TLS refused), Verus (SIGCOMM 2015; ACM refused), any Akamai report (none found), and Chromium's QUIC
source on ECN.

#### Where BBR's clean-link cost comes from

**Nothing is lost on the cost cells.** The bound's cell 4 (`lab/bb3/cell4-losscc.jsonl` (removed; at `e0dd6d4fb`), 12 visits per arm and cell,
`VOID` included: these are counts, not timings) ran `bbr` and `cubic-restart` on the clean and ±20 ms cells.

* On every fixed-rate cell, for every controller, the relay dropped no datagram (`s2c`, median 0, max 0); on
  `lte-good` the max was 6.
* BBR sent at most 1 % more datagrams than `cubic-restart` (r5000 clean: 3 139 against 3 114).

So the cost is not overflow, loss or retransmission. It is the window's timing, and three departures of quinn's BBR,
read from source, are where it can come from. None of the three is in the earlier reading (*quinn's BBR read against
the published BBRv1*; corrected there).

1. **Its initial window is 240 000 bytes**: `BbrConfig::default` is 200 × 1 200 (`K_MAX_INITIAL_CONGESTION_WINDOW`).
   Cubic's is 12 000. The server sets neither unless `--initial-window-bytes` is given, so **every BBR against Cubic
   comparison in this file also compares a 20× initial window.**

   Derived: Cubic's slow start from 12 kB to one BDP at 40 ms wastes ~21 ms at 5 Mbit, ~87 at 20 and ~137 at
   50 Mbit. That predicts BBR ×0.99, ×0.92 and ×0.78 of the clean fills; measured 1.01–1.04, 0.90–0.95 and 0.82–0.94 (both runs above).
   It fits at 20 Mbit, leaves 5 Mbit's cost to departure 2 and overstates at 50, where the pacer's first flight before an RTT sample is not modelled.

   Likely, not measured: BBR's clean-link *gains* at 20–50 Mbit are its initial window, which §3 measures as a
   lever of its own (*A 32-packet initial window*).
2. **It enters ProbeRTT at the first acknowledgement that is not application-limited.**
   `probe_rtt_last_started_at` starts at `None`, which `is_min_rtt_expired` reads as expired. ProbeRTT then holds
   the window at 0.75 × the BDP for at least 200 ms and a round, and does so again every 10 s.

   Derived for r5000 clean: about 25 % of the link for about 240 ms, so ≈ 60 ms (+1.6 %) against the measured
   +2–3 %. That is about half the cost; the rest is not derived. Whether the first estimate is set when ProbeRTT
   binds decides its size, and only a trace shows that.
3. **The bandwidth estimate is the all-time maximum of per-acknowledgement rates.** `BandwidthEstimation::on_ack`
   offers the windowed max filter only samples above its current maximum, so the window's expiry never runs. A
   sample is the smaller of two instantaneous rates: the last two sends, and the last two acknowledgements. It is not
   a delivery rate over a packet's flight. With the all-time minimum RTT (already known), the window
   2 × max bw × min RTT can fall when min RTT does, and never when bandwidth does.

   Derived, the jitter cell: ±20 ms on 40 ms gives a minimum near 20 ms, so the window holds about 40 ms of data at
   the estimate against a mean round trip of 40 ms and more. The window binds whenever the round trip exceeds twice
   the minimum, which is the +12–13 % cell's condition. Not derived: why 5 Mbit with the same jitter escapes (0.99–1.01).

**The clean ask at 4×** (+70 ms; in cell 4, also +78 ms at 1× on 50 Mbit) is **not derived.** After a lossless fill,
Cubic never left slow start, so its window is whatever the fill grew. BBR's is 2 × the estimate × a trough minimum,
plus aggregation, and a throttled client acknowledges in bursts. The trace in proposal R1 decides it.

**What each published variant removes.** BBRv3 (draft-06, §5.3–§5.6) fixes 1 to 3 as a design:

* a 10 s windowed minimum;
* ProbeRTT every 5 s at 0.5 × the BDP, about 2 % of throughput;
* a delivery-rate sampler;
* Startup cwnd gain 2.0 (IETF 117 slide 8).

But its loss response is the point that matters here. A probe round losing more than 2 % (`BBR.LossThresh`) cuts
`inflight_longterm`, and every lossy round outside probing trims the short-term bounds to 0.7 × the previous. The
draft's design goal is loss "of up to 1 %" (§3.1). Derived from that: on `l2` and `l5`, v3 gives up the 0.04–0.30
that quinn's v1 buys, as `bbr-bound` did (up to ×8.3 of `bbr` on `l5`, *The bound, measured*).

Google reports v3 against v1 only — retransmits −12 %, latency −0.2 %, throughput within 1 % on YouTube (IETF 117
slides 10–11) — with no loss regime, no network type and no number against CUBIC. The ICCRG study (100 Mbit, 1 and
16 × BDP) finds v3 "struggles to co-exist with loss-based CCAs", worse in shallow buffers. CUBIC with HyStart++ (RFC
9406) targets slow-start overshoot, not random loss: −50 % bytes retransmitted on a 1-BDP buffer. The early
slow-start exit built here was retired (§3).

#### The ways out, ranked for the target

Mobile, lossy wireless; the lossless fill and the on-demand ask both count. "Size" is the code over quinn's public
`Controller` trait, judged against `restart.rs` (345 lines with tests) and `loss_bound.rs` (265).

| # | option | mechanism and sources | cost on a clean link | size in quinn | risks | decided by |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | **Cubic that skips the cut on a loss classed random** | Cubic runs unchanged. A congestion event whose losses met no queue — the round trip at the loss under min RTT + q* — skips the multiplicative decrease; persistent congestion and CE always cut. RFC 9265 §6.3 names "replacing the congestion control by one that ignores a portion of the encountered losses" as the baseline FEC must beat; Cen et al. compare such classifiers | **none by construction**: with no loss the code path is `cubic-restart`'s | a wrapper like `restart.rs`, ~150 lines and tests | a loss classed random that was congestive: bounded, since the queue it builds crosses q* and the next loss cuts. A deep queue on a lossy link (LTE-loaded's 0.6–0.9 s) classes every loss congestive: no gain there, no loss either. Jitter above q* blurs it | R2, then R3 |
| 2 | **Choose the controller after the first round trips, or switch mid-connection** | the same classifier; on loss with a flat round trip the wrapper swaps Cubic for BBR, and back on loss after a queue | none until a switch | ~250–350 lines: the switch below | after the switch, BBR's queue and shallow-FIFO share (98.8 %, *A neighbour behind fq_codel*), and 1–3 above | R2, then R4 |
| 3 | **quinn's BBR without its three departures** | the initial window at Cubic's, no ProbeRTT before a first estimate, a windowed bandwidth filter | removes what 1–3 explain (R1 says how much) | a carried quinn-proto patch, ~30–60 lines, or upstream | does nothing for BBR's standing queue (2 × BDP) or its neighbour's share | R1 |
| 4 | **BBRv3 in full** | draft-06 | unknown; Google's "within 1 %" has no regime | ~2 000 lines and a pacer patch (*quinn's BBR against BBRv3*) | gives up the gain above ~1–2 % loss, by design | not proposed |
| 5 | **A delay-based controller** (Copa, PCC Vivace) | Copa's target rate is 1/(δ·queue delay) and it is "largely insensitive to stochastic loss" (Copa §5.4). Vivace's utility tolerates random loss up to its c; c = 11.35 for 5 % (Vivace §5). Sprout needs a receiver that forecasts, which a browser is not: excluded | unknown on jitter. Pantheon: which scheme is best "varies by path", by direction and in time (Findings 1–3) | a new controller, several hundred lines (*not derived*) | Copa needs a competitive mode against Cubic and switches wrongly under churn (§5.1). Vivace in latency mode is "entirely dominated" by Cubic (§4.4). Meta's Copa had 4–5× Cubic's retransmissions in the tail | not proposed before R3 |
| 6 | **FEC** | repair symbols, not reaction; [`delivery-prior-art.md`](delivery-prior-art.md) §6 | 3–15 % bytes (FlEC, Figs 8–9); ×1.5 at code rate 2/3 (QUIC-FEC) | needs the receiver to decode: no browser's QUIC does; over WebTransport, datagrams and an application decoder | RFC 9265 recommendation 1: a recovered packet still counts as lost to the controller, which "does not apply to the usage of FEC on a path that is known to be lossy", so it does not stop Cubic's cut without option 1's classifier | not proposed |

**Telling radio loss from congestion loss — what is known of accuracy.** The one comparison of classifiers read here is
a 2002 ns simulation (Cen et al., a simulated CDMA link, TFRC flows):

* **Wireless last hop:** inter-arrival classifiers misclass 6 % of wireless losses as congestion, and 0 % of
  congestion losses as wireless, alone on the link. Under competition the second share "increases dramatically",
  giving 8–11 % congestion loss.
* **Delay-based classifiers (Spike, ZigZag):** keep that second share at 0.7–1.2 % but misclass 58–65 % of wireless
  losses.
* **Verdict:** "no single base algorithm performs well across all topologies and competition."
* **No measured accuracy on cellular or Wi-Fi traces was read.**

What a wrong call costs differs by option:

* Under 1, classing radio loss as congestion costs exactly today's behaviour, and classing congestion as radio costs at
  most q* of queue before the next loss cuts.
* Under 2, a wrong switch to BBR costs BBR's queue and its neighbour's share.

So option 1's errors are bounded where §1's 63 % / 48 % (picking one controller for all) is not. ECN would settle a
congestive loss where it is present: quinn sends ECT(0) and hands a CE mark to the controller as a congestion event.
Whether phone bottlenecks mark, and whether browsers echo counts, is not known. RFC 9330 §6.3 says an L4S response to
loss on radio links "has to be as drastic as a Classic response".

**Switching inside quinn, from its source.** `ControllerFactory::build` gets only `now` and the MTU. wtransport 0.7.2's
`IncomingSession` reaches quinn's `Incoming` only through the default accept, so the controller cannot be chosen per
peer at accept without a fourth carried patch. Even then it would see an address and not a client: the session's URL
arrives one round trip after the controller is built.

**A choice "from the client's history" is therefore a switch after the handshake.** It needs the same wrapper as a
switch on the link's own evidence, which needs nothing external. `restart.rs` already swaps its inner controller
through the trait. What a switch must carry:

| state | carried how | if not |
| --- | --- | --- |
| window | the new controller's config `initial_window` := the old window | Cubic restarts slow start from 12 kB, about 4 round trips to a 50 Mbit BDP at 40 ms |
| slow-start threshold (to Cubic) | one synthetic `on_congestion_event(now, now, false, 0)` right after building. That leaves 0.7 × the carried window, ssthresh, `w_max` and a recovery epoch at `now`, in congestion avoidance | `ssthresh = u64::MAX`: Cubic doubles from BBR's 2 × BDP and overflows |
| min RTT | nothing: both read quinn's `RttEstimator` | — |
| bandwidth estimate (to BBR) | cannot be injected; BBR starts in Startup from the carried window | a Startup overshoot of up to 2.885× the window, whose loss BBR ignores, and a ProbeRTT at once (departure 2) |
| recovery epoch | the wrapper drops congestion events for packets sent before the switch, as `restart.rs` does after a silence | the new controller cuts for the old one's losses |
| pacing rate | nothing: quinn paces 1.25 × window / srtt for any controller | — |

#### The deciding fact: the loss mix, and how to get it

* **The server sees the downlink itself.** The round trip it samples on every acknowledgement includes the downlink's
  queue, and a recording wrapper sees `now`, `sent`, `RttEstimator::get`, `conservative` and `min` on every ACK and
  every congestion event. So "the round-trip trend before each loss" needs no client half for the fill's direction.
  Built as a wrapper that changes nothing (*Why two answers and not one*: one line a session today), it gives, per
  loss, the queue delay at loss and its trend over the prior second, plus CE. It cannot give ground truth: what it
  reads is the classifier's own signal.
* **The client's `getStats()`** (WebTransport Editor's Draft: `packetsLost`, `smoothedRtt`, `minRtt`, `rttVariation`)
  counts the client's own sends: asks, the uplink. Chromium 141 returned no `packetsReceived` (row ASKDEADLINE).
* **Public traces** do not carry it. Mahimahi's (GPL-3.0, used for the phone profiles) are delivery opportunities, not
  losses. The Pantheon archive holds packet traces of real cellular paths, but the paper states no licence; it would
  have to be read and checked before use. A trace of other schemes' traffic shows those schemes' losses.
* **A field pilot** with the recording wrapper on real phones is the only source of the target's mix. Who is recorded,
  where and for how long is the owner's.

#### Proposed rows (not queued)

Each states its predictions and rule before any data; queued, each runs in a session given only the protocol and the
rule.

* **R1 CCATTRIB — what BBR's clean cost is.** A recording wrapper logs the inner controller's `metrics()` (window,
  pacing rate) per ACK batch. Arms:
  * `bbr`;
  * `bbr --initial-window-bytes 12000`;
  * `cubic-restart`;
  * `cubic-restart --initial-window-bytes 240000`.

  Cells: r5000, r20000 and r50000 clean, and r50000 ±20 ms, at 1× and 4×; ≥ 10 rounds Williams-ordered, the two
  readings per §Protocol. Predictions:
  * P1: BBR at 12 kB is ≥ 0.97 × `cubic-restart` on clean r20000 and r50000, and `cubic-restart` at 240 kB is
    ≤ 0.95 there.
  * P2: a ProbeRTT inside the first second in ≥ 9 of 10 BBR visits, and its window ≤ 0.8 × the delivered rate × srtt
    for ≥ 150 ms.
  * P3: on r50000 ±20 ms, BBR's window ≤ in-flight-needed (rate × srtt) for ≥ 30 % of the fill.

  Rule: if P1 holds, every BBR-against-Cubic clean cell in this file is restated with the confound named. If P1 and
  P2 together leave ≤ 1 % of the r5000 cost, option 3 is proposed as a quinn patch. Otherwise option 3 is dropped.

  *Measured (row CCATTRIB, 2026-10-11; [`lab/av1/delivery/total-time`](../../lab/av1/delivery/total-time/README.md)
  §Row CCATTRIB).* The 10-bit volume's first 8 frames as the product's HTJ2K, 4 filled then 4 asked, headless
  Chromium in a container; the arms differ in controller and initial window alone (each row carries the server's
  `transport=` line). 12 Williams-ordered rounds, 384 visits, 106 `VOID`, 3 072/3 072 frames exact. Fill ÷
  `cubic-restart`'s, strict | round-paired:

  | cell | `cubic-restart` 240 kB | `bbr` | `bbr` 12 kB |
  | --- | --- | --- | --- |
  | r5000 1× | 0.991 \| 0.992 | 1.029 \| 1.030 | 1.033 \| 1.033 |
  | r5000 4× | 0.999 \| 0.994 | 1.015 \| 1.015 | 1.025 \| 1.029 |
  | r20000 1× | 0.906 \| 0.903 | 0.923 \| 0.909 | 1.036 \| 1.016 |
  | r20000 4× | 0.906 \| 0.912 | 0.954 \| 0.929 | 1.164 \| 1.075 |
  | r50000 1× | 0.719 \| 0.721 | 0.871 \| 0.862 | 0.937 \| 0.937 |
  | r50000 4× | 0.803 \| 0.803 | 0.846 \| 0.871 | 0.996 \| 0.995 |
  | r50000 ±20 ms 1× | 0.676 \| 0.681 | 0.947 \| 1.009 | 1.757 \| 1.721 |
  | r50000 ±20 ms 4× | 0.707 \| 0.703 | 0.986 \| 1.058 | 1.445 \| 1.443 |

  Strict n = 3–12 a cell, round-paired 12. The trace's terms were fixed before the data (`ccattrib.py`): the
  delivered rate is the most the visit delivered in any 100 ms, "needed" is that rate × the row's srtt.
  * P1 **fails, on one cell**: `cubic-restart` at 240 kB is ≤ 0.95 on all four (0.72–0.91), and BBR at 12 kB is
    ≥ 0.97 on r20000 at both throttles and r50000 4×, but 0.937 on r50000 1× in both readings.
  * P2 **fails on its second half**: quinn's BBR enters ProbeRtt at its first batch of acknowledgements in 96/96
    visits (its unit test in `cc_trace.rs` shows the same). Its window is ≤ 0.8 × needed for ≥ 150 ms in only 61/96
    visits, with a median run of 244 ms (4–534).
  * P3 **holds**: on r50000 ±20 ms, BBR's window is ≤ needed for a median 0.68 of the fill at 1× and at 4×
    (0.54–1.00).

  By the rule, option 3 is **dropped** in both readings, and the clean cells need no restatement, because P1
  failed. Outside the rule: what is left of the r5000 cost once the windows are swapped (+3.3 % at 1×, +2.5–2.9 % at
  4×) is about the share of the fill that ProbeRtt's window leaves idle (3.6–3.7 %). And on every clean 20 and
  50 Mbit cell, Cubic with BBR's 240 kB window fills faster than BBR. The review row weighs both.
  *Reviewed (row CCREVIEW, 2026-10-11).* **Conclusive for the rule, both readings: option 3 is dropped and nothing
  changes in the product.** The host voided 106 of 384 visits (28 %, over the 20 % bar), so strict n is 3–12 a cell, but
  every verdict-carrying number agrees between the readings (re-derived from `rows-ccattrib.jsonl`, the table above
  reproduced to the third decimal). P1's miss rests on one cell, `bbr` 12 kB on r50000 1× (0.937 | 0.937, strict n = 8,
  faster in 11 of 12 pairs), 0.03 past the bar: a clear miss, not a tie. P2's second half fails by count (61/96 against
  9 in 10), and the rule's ≤ 1 % test fails by itself: swapping the windows left BBR +3.3 % at r5000 1×, more than it
  removed (1.029 → 1.033). What the rule's conjunction hides:
  * **The confound is real on its own.** P1's first half held with a wide margin (0.72–0.91, 12 of 12 pairs on every
    cell), and BBR at Cubic's window gives up its gain at 20 Mbit and at 50 Mbit 4× (0.995–1.164). Read against these numbers, the
    earlier clean BBR-against-Cubic cells measure mostly the initial window, as *Where BBR's clean-link cost comes
    from* already says; the rule asked for no restatement, and that sentence stays the reading.
  * **Not refuted:** a patch removing ProbeRtt's first entry alone. The residual r5000 cost matches ProbeRtt's idle
    share (3.3 % against 3.6–3.7 %), but no arm ran without it. It matters only if BBR were a candidate default, and
    no row proposes that.
  * **The default stays `cubic-restart`.** Its initial window is the lever these cells move (0.72 at r50000, 0.68–0.71
    with ±20 ms), and it is §3's open question (*What the numbers support, by session shape*: the window stays the
    owner's call). A 240 kB first flight is about 200 datagrams; §3's queue-depth table already sees a 26-datagram
    flight lose 11.8 % on a 10-packet queue, and no shallow-queue or lossy cell ran here, so these cells widen no
    default.
  * **For R3's cells:** its `bbr` arm, run as built, carries quinn's 240 kB window against the others' 12 kB — a second
    difference (§Protocol, arms differ in the lever alone). R3 names it in its cells, or runs `bbr` at 12 kB, whose
    ±20 ms cells this run puts at 1.44–1.76; R3's rule compares the wrapper with `cubic-restart`, which share a window,
    so its verdict does not depend on this. P3 (BBR's window short for 0.68 of the jittered fill) and BBR at 12 kB
    collapsing there (1.72–1.76 against 0.95–1.01 at 240 kB, 1×) say R3's jitter bar is the one where `bbr` is least comparable.
* **R2 LOSSCLASS — whether loss can be classed here.** The relay with a known cause:
  * overflow only (20- and 500-packet FIFOs);
  * iid 1/2/5 % and Gilbert–Elliott bursts, each on a 20- and a 500-packet queue;
  * ±5 and ±20 ms of jitter;
  * the LTE profiles.

  The recording wrapper runs under `cubic-restart` and `bbr`. Every loss is labelled from the relay's own counters,
  so the truth is the relay's and not the classifier's. Report both error shares for q* ∈ {max(4 ms, min RTT/8) (RFC
  9406's threshold), 10, 20 ms}. Predictions:
  * congestion classed radio ≤ 5 % on every overflow cell, since a FIFO only drops when full;
  * radio classed congestion ≤ 20 % on shallow-queue random cells under Cubic, whose window collapses;
  * > 50 % on deep-queue random cells, since Cubic fills the queue before each loss.

  Rule: a q* with congestion-as-radio ≤ 5 % on every overflow cell and radio-as-congestion ≤ 30 % on every
  shallow-queue random cell goes to R3 and R4. Without one, options 1 and 2 close.
  *Run (row LOSSCLASS, 2026-10-11).* [`lab/loss-class`](../../lab/loss-class/README.md): the relay's drop log
  against a per-event loss trace, 252 visits, 8 `VOID`, both readings alike. **By the rule no q* passes, so options 1
  and 2 close as written.** RFC 9406's q* misses only on `bbr`'s shallow random cells: BBR keeps the 20-packet FIFO
  full, so its random losses meet a queue (R→C 30–41 % against 30 %). 10 ms misses on `bbr`'s overflow cell (C→R
  25 %), and 20 ms on every overflow cell (100 %). Predictions 1 (at RFC 9406's q*) and 2 held. Prediction 3 failed
  under Cubic: random loss keeps its window under any queue (2.9 Mbit on 20), so R→C is 0–14 % on deep FIFOs, not
  > 50 %.
  *Review.* Conclusive for the rule, and narrower than it reads:
  * **Every miss is BBR's.** Under `cubic-restart`, the controller option 1 wraps, RFC 9406's q* meets both bars on
    every judged cell: C→R 0 % on `of-q20` (n 36), R→C 1–2 % on the six shallow random cells (n 116–364).
  * **The deep overflow cell is untested.** The fill is capped at 512 KB in flight, which never fills a 500-packet
    FIFO at 20 Mbit (0 drops, 19.3 Mbit). Option 1's worst case, a congestive loss behind a deep queue classed radio,
    had no event here, and `of-q20`'s 36 events are few.
  * **So R2 closes option 2 on evidence** (it runs BBR after a switch, and BBR is what fails). It closes option 1 by the
    rule's conjunction over controllers, not by a measured miss under Cubic. Reopening option 1 would take a
    Cubic-only rule, fixed before data, and an `of-q500` run with ≥ 1 MB in flight. That is the owner's call; nothing
    is queued. The product does not change.
* **R3 LOSSIGNORE — option 1.** Arms `cubic-restart`, `bbr` and the wrapper with R2's q*. Cells:
  * row LOSSCC's grid: r5000, r20000, r50000 and `lte-good` × clean, ±20 ms, 1, 2, 5 % × 1× and 4×;
  * *A neighbour behind fq_codel*'s shallow and deep FIFO cells;
  * the phone profiles' LTE-good + CoDel.

  Predictions:
  * clean and jitter cells within 0.99–1.01 × `cubic-restart`, and the ask's p50 within ±10 ms;
  * fills ≤ 0.6 × `cubic-restart` on 1 % and 2 % at fixed rates, and ≤ 0.5 at 5 %;
  * on `lte-good`'s bursts at 500 ms of buffer, ≥ 0.8: the queue classes them congestive;
  * the neighbour's share within 5 points of `cubic-restart`'s;
  * CoDel met ≤ 2 × `cubic-restart`'s 0.33 %.

  Rule: default if no clean or jitter cell is over 1.01, every fixed-rate 1–2 % cell is ≤ 0.75, and both neighbour
  bars hold, in both readings. Otherwise it stays opt-in or goes.
* **R4 CCSWITCH — option 2, only if R3 misses its fill bar.** Arms `cubic-restart`, `bbr` and the switch. Cells:
  R3's. Predictions:
  * no switch in ≥ 95 % of clean visits, and clean cells ±1 %;
  * on 1–5 % at fixed rates, ≤ 1.15 × `bbr` from the first switch.

  Rule: default if clean cells ≤ 1.01, lossy fixed-rate cells ≤ 0.75, and the shallow-FIFO neighbour keeps ≥ 40 %.
* **R5 FIELD — the loss mix.** The recording wrapper in a pilot; the owner's (above). It decides between 1 and 2 only
  where R3 and R4 both pass.

**What this decides now:** nothing changes in the product. What it changes is how the earlier BBR-against-Cubic clean
cells read: as two controllers *and* two initial windows. The way out most likely to keep the gain without the clean
cost is a classifier in front of Cubic's cut (option 1), and R2 decides first whether one can be trusted on this rig.

### Beyond Cubic and BBR

*2026-10-14, queue row CCNEXT. Theory: nothing built or timed. A figure marked (D) is printed by
[`../native/cc_next.py`](../native/cc_next.py), a fluid Cubic of RFC 9438 on row LINKREAL's links, whose `check()`
fails under each of twelve mutations of its terms.*

**The question.** Beyond Cubic and BBR, what congestion control fits a phone's lossy link with a deep queue, across
row STREAMSWIDE's range, and what else must be weighed? For each candidate: the fill, an ask's wait (asked first,
row STREAMSMEASURE's arm), the standing queue, the share left to a neighbour, and what a phone run must measure.

**The answer, short.** The target asks two things of a controller, and neither incumbent gives both:

* **No cut on random loss.** Cubic's cut holds the fill to its loss bound: 17.6 Mbit/s of the cellular median's 103 at
  0.1 %, 5.7 at 1 % (D).
* **No deep standing queue.** A phone's cellular queue is its own, so the queue a fill stands is what its own asks
  wait behind: Cubic stands 379 ms at 103 Mbit/s with nothing lost (Chromium's 6 MiB stream credit binds before the
  725 ms buffer), and an ask asked first waits 474 ms (D).

BBR has the first and not the second (27–294 ms measured, *Priced in a browser*). **The candidate with both, from
sources and the model, is Cubic with a loss classifier, plus a delay cut where the queue is the user's own.**

* **The classifier alone** (row CCTHEORY's option 1, Cubic only) fills 99–101 Mbit/s of 103 at 0.01–1 % with 2–3 ms
  of queue (D). It is Cubic, buffer and all, when nothing is lost.
* **Adding a delay cut** (Linux's CDG shape) holds the queue at 2 ms clean too. The ask falls 474 → 98 ms. The cost is
  3–4 % of a clean fill, and it yields to any loss-based flow sharing its queue.
* **BBRv3** tolerates the target's common loss (a probe round overshoots its 2 % bound with probability 0.000–0.003 at
  0.1 %, 0.03–0.19 at 1 %; D), but its queue needs a pacer quinn lacks, and it is ~2 000 lines.
* **Copa** has both properties on paper and has never run against a phone's link noise here.
* **Ruled out as controllers:** Vegas, LEDBAT, HyStart++, L4S, pacing, FEC and several connections. Each fails on one
  property or is dominated.
* **Nothing changes in the product.** Two rows are proposed, unqueued, and the phone run's five measurements decide
  between them (below).

**Read.** Each fetched 2026-10-14 and pinned by sha256 (first 12 hex); those already pinned by row CCTHEORY match
their pins:

* draft-ietf-ccwg-bbr-06 (`ba4f90e93d83`, still the latest);
* RFC 9406 (`43e3ddc1d344`), RFC 6817 LEDBAT (`6092aa1a98af`) and draft-irtf-iccrg-ledbat-plus-plus-01
  (`6092f6c39020`);
* RFC 9438 (`baa4dd77295e`), RFC 9002 (`3a8a54eea1ad`);
* RFC 9330 (`31ebe0cc2b40`) and RFC 9331 (`92de982f553f`), draft-briscoe-iccrg-prague-congestion-control-04
  (`d888115efb55`);
* RFC 9332 (`4412ad8d1196`), RFC 8290 (`2cff1a614876`), RFC 2914 (`9fcf305067fd`);
* Copa, NSDI 2018 (`95de571ee90a`); Sprout, NSDI 2013 (`8369c0ab1587`);
* Høiland-Jørgensen et al., "Ending the Anomaly", USENIX ATC 2017 (`a05c497a41cd`);
* Sander et al., "ECN with QUIC: Challenges in the Wild", IMC 2023, arXiv 2309.14273v1 (`40dcd66f82cc`);
* Pan et al., "The Role of L4S" in 5G-Advanced, arXiv 2407.20852v1 (`8b6ebf610ffc`);
* Apple's "Testing and Debugging L4S in Your App" (`e114481e80f7`);
* Linux v6.12 `net/ipv4/tcp_cdg.c` (`5e9382786db0`), after Hayes and Armitage, IFIP Networking 2011;
* the QUIC WG list's "Update for ECN feedback over QUIC", 2024-05-08 (`57e787028a60`);
* Chromium 141.0.7390.54's `net/socket/udp_socket_posix.cc` (`ff5bac8e1529`) and `net/quic/quic_session_pool.cc`
  (`48daa34881fd`);
* the W3C WebTransport Editor's Draft (`60b3f0bd378f`), the WICG Network Information draft (`0e287090317b`);
* quinn-proto 0.11.18 from the crate the build pins (`a9746dbde176`).

**Not read**, so not cited: Hayes and Armitage's paper itself (the IFIP link served HTML), 3GPP TS 23.501 §5.37.3, any
carrier's L4S deployment beyond a blog's mention, and Firefox's release notes for its ECN fix.

#### The two properties, on the target's links

The model runs four of row LINKREAL's links. The buffer is the loaded RTT less the idle one:

* the cellular median: 103 Mbit/s, 26 ms, 725 ms of buffer;
* the cellular p10: 18 Mbit/s, 52 ms, 725 ms;
* the Wi-Fi median: 218 Mbit/s, 10 ms, 240 ms;
* a far server behind a shallow queue: 46 Mbit/s, 92 ms, 20 ms.

What is in flight is capped by Chromium's 6 MiB stream credit. The classifier skips the cut when the queue at the loss
(srtt less the minimum) is under RFC 9406's threshold, max(4 ms, min(min RTT ÷ 8, 16 ms)). The delay cut also cuts
by 0.7 once the queue reaches it.

The model's limits:

* the link's rate is constant, and the classifier reads the queue exactly;
* loss is iid, which bursts change by ~√b in Cubic's favour (§9.6 of quic-compared);
* quinn's BBRv1 column is its window cap only; measured, it overflows and stands more (*Priced in a browser*).

Fill Mbit/s · standing queue ms (D):

| link | loss | Cubic | Cubic + classifier | + delay cut | quinn's BBRv1 (cap) |
| --- | --- | ---: | ---: | ---: | ---: |
| cellular p50 | 0 | 103 · **379** | 103 · **379** | 100.0 · 2 | 103 · 26 |
| | 0.1 % | **17.6** · 0 | 100.1 · 2 | 99.9 · 2 | 102.9 · 26 |
| | 1 % | **5.7** · 0 | 99.0 · 2 | 99.0 · 2 | 102.0 · 26 |
| cellular p10 | 0 | 18.0 · **587** | 18.0 · **587** | 17.3 · 2 | 18.0 · 52 |
| | 0.1 % | **8.9** · 0 | 17.5 · 4 | 17.3 · 2 | 18.0 · 52 |
| | 1 % | **2.8** · 0 | 17.2 · 2 | 17.1 · 2 | 17.8 · 52 |
| Wi-Fi p50 | 0 | 218 · 175 | 218 · 175 | 217.9 · 2 | 218 · 10 |
| | 0.1 % | **46.2** · 0 | 217.7 · 2 | 217.7 · 2 | 217.8 · 10 |
| far, shallow | 0 | 45.5 · 12 | 45.5 · 12 | 44.8 · 6 | 46.0 · 20 |
| | 0.1 % | **5.8** · 0 | 44.8 · 6 | 44.8 · 6 | 46.0 · 20 |

Plain Cubic reproduces §9.6 of quic-compared, which used RFC 9438's response function: 50.7, 17.6 and 5.7 Mbit/s at
0.01, 0.1 and 1 % against 53.6, 17 and 5.4.

An ask asked first during the fill, ms (D):

| link | loss | Cubic | classifier | + delay cut | BBRv1 (cap) |
| --- | --- | ---: | ---: | ---: | ---: |
| cellular p50 | 0 | 474 | 474 | 98 | 121 |
| | 1 % | 824 | 98 | 98 | 121 |
| cellular p10 | 0 | 936 | 936 | 360 | 400 |
| | 1 % | 1 673 | 363 | 363 | 403 |
| Wi-Fi p50 | 0 | 215 | 215 | 42 | 50 |

**Why the classifier settles at q\*, derived.** Each loss is judged by the queue it meets:

1. While the queue is under q\*, every random loss is skipped, so the window grows.
2. Once the queue reaches q\*, the next random loss cuts it by 0.7.
3. At 0.01 % and 103 Mbit/s a loss arrives about once a second (D), so the queue hovers near q\*. The sawtooth's dip
   below one BDP is what costs the last 1–4 %.

**The classifier's errors are bounded where it fails.** A loss classed congestive wrongly is today's behaviour. A
congestive loss classed random costs at most q\* of queue before the next loss cuts. Only a link that loses nothing
lets it stand a deep queue, and there it is Cubic.

**Against a loss-based neighbour in a FIFO it is Cubic.** The neighbour holds the queue over q\*, so every loss is
classed congestive and the share is Cubic's, 44.8–51.7 % measured (*A neighbour behind fq_codel*).

**The delay cut trades a clean fill for the ask.**

* It is −3 % at the cellular median, −4 % at p10 and −1.5 % on the far server (D). A 0.7 cut from one BDP plus 4 ms
  falls under the BDP.
* For that, the ask falls 376–576 ms on cellular and 173 ms on Wi-Fi.
* Behind a shared FIFO it yields: it cuts on a queue the neighbour builds. That is Vegas's known failure;
  `tcp_cdg.c`'s shadow window and ineffective-backoff test exist to counter it.
* **On cellular the neighbour is the phone itself.** "Most (in fact, all, to our knowledge) deployed cellular
  wireless networks enqueue each user's traffic in a separate queue" (Sprout §2), so what it yields goes to the
  user's own other flows.
* On Wi-Fi, Linux access points share airtime per station and run fq_codel per flow on drivers that use mac80211's
  queues ("Ending the Anomaly", accepted into mainline Linux), so a neighbour's queue is not ours there either. A
  plain FIFO home router's is.
* RFC 9330 §6.3: on radio links it is "desirable to hold a standing queue that can utilize sudden increases of
  capacity". A 2 ms queue cannot, and the model's constant link does not price that: not derived.

#### Each candidate

| candidate | mechanism (source) | fill under loss | ask, asked first | standing queue | neighbour | net? | size in quinn | a phone run must measure |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **BBRv3** | a lossy round outside probing cuts the rate by the loss rate ("reduce the sending rate by X%", draft-06 §5.5.10, Beta 0.7 floor); only a probe round losing > 2 % cuts `inflight_longterm`; CE is congestion (§3.7) | link-bound to ~1 %: a probe overshoots with probability 0.000–0.003 at 0.1 %, 0.03–0.19 at 1 %, 0.92–1.00 at 5 % (D); above 2 % gives the gain up by design, as `bbr-bound` did (×1.2–8.3, *The bound, measured*) | ~1 RTT and a probe's ¼ BDP with a pacer at BBR's rate, 1 BDP without (cwnd gain 2): not derived | CRUISE paces at the estimate, UP at 1.25 for a round each 2–3 s, but only if the pacer reads the rate: quinn's does not | the ICCRG study: "struggles to co-exist with loss-based CCAs" (row CCTHEORY's sources) | net against v1 on the queue if paced; a trade-off against the classifier above 1 % | ~2 000 lines, a per-packet sampler quinn does not hand over, and a pacer patch (*quinn's BBR against BBRv3*) | the loss rate per round on the phone's links: ≤ 1 % keeps v3 whole |
| **Cubic + classifier** (row CCTHEORY's option 1, Cubic only) | skip the cut on a loss that met under q\* of queue (RFC 9406's q\*); CE and persistent congestion always cut | 99.0–101.1 of 103 Mbit/s at 0.01–1 %, ×2–17 Cubic's (D) | 98 ms at 1 % against 824 (D) | q\*, ~2–4 ms, when anything is lost; Cubic's when nothing is | Cubic's in a shared FIFO | **net by construction on clean links**; row LOSSCLASS met both bars under Cubic (C→R 0 %, R→C 1–2 %) | ~150 lines, a wrapper like `restart.rs` | the queue at each loss against the link's own RTT noise: noise over q\* classes random loss congestive, which is today's Cubic |
| **+ delay cut** (Linux `tcp_cdg`: probabilistic back-off by 0.7071 on a rising delay gradient, a loss tolerance option off by default) | cut by 0.7 at q\* with no loss | as the classifier (D) | **98 ms clean, against 474** (D) | ~2 ms always | **yields** in a shared FIFO; on cellular only to the user's own flows | **a trade-off**: −1.5 to −4 % clean fill for −173 to −576 ms an ask (D) | +~50 lines over the classifier (not derived) | whether the phone's bottleneck queue is its own (a concurrent download on the phone during a fill), and how fast its rate swings |
| **Copa** | target rate 1/(δ·d_q); queue 1.25/δ̂ = 2.5 packets for one flow at δ = 0.5 (§2); "a 5% non-congestive packet loss rate should decrease the throughput by 5%, not by 5×" (§5.4) | loss-insensitive | ~1 RTT | ~2.5 packets; "slightly less throughput than BBR" (Copa, on BBR) | a competitive mode, which needs the queue to empty every 5 RTTs to leave; mis-switches under churn (row CCTHEORY) | unknown on a phone's link noise | a new controller, several hundred lines; no Rust one read | as the delay cut, plus whether the queue empties every 5 RTTs on a cellular link |
| **Vegas, LEDBAT, LEDBAT++** | a queue target (Vegas a few packets; LEDBAT ≤ 100 ms, RFC 6817 §2.5; LEDBAT++ 60 ms); halve on loss (RFC 6817 §2.4.2) | Reno's bound: 17.0 Mbit/s at 0.1 %, 5.4 at 1 % on the cellular median (D), Cubic's problem kept | — | LEDBAT stands its 60–100 ms target | LEDBAT yields by design, a scavenger | **excluded**: fails the first property | — | — |
| **HyStart++** (RFC 9406) | ends slow start when a round's RTT rises by q\* | — | — | slow start's overshoot only; congestion avoidance still fills the buffer | — | **dominated**: retired here as a tie (§3; behind 1 000 ms it stood 239–454 ms less queue in four cells). The 6 MiB credit binds before the 725 ms buffer above ~69 Mbit/s (D), so on the cellular median slow start never overflows it | — | — |
| **L4S and ECN** | a marking bottleneck, a receiver that echoes, a sender with a scalable response (RFC 9330, Prague draft-04) | does not help random loss: on radio links "an L4S response to loss has to be as drastic as a Classic response" (RFC 9330 §6.4.3) | low where a bottleneck marks | ~1 ms where L4S marks | DualQ isolates Classic flows (RFC 9332) | **not reachable today**, see below | ECT(1) and a scalable response: a quinn patch (it sends ECT(0) only, `connection/mod.rs`) | CE marks and ECN validation per session, on the carrier and on home Wi-Fi |
| **Pacing** | quinn paces every controller at 1.25 × window ÷ srtt | — | — | Cubic is already paced; BBR's rate is not read (*Priced in a browser*) | — | **nothing to gain alone**; a pacer patch matters only for v3 | — | — |
| **FEC, or the tail sent twice** | repair symbols (no browser's QUIC decodes them, row CCTHEORY option 6); or a duplicate of an ask's last packet, which QUIC permits | — | a lone ask whose last packet is lost waits a PTO, not 9/8 RTT: mean 0.07 / 0.68 / 6.8 ms at 0.01 / 0.1 / 1 % on a 751 ms srtt (D); the p-th of asks pays ~PTO − RTT | — | — | **a trade-off of the tail only**: one packet an ask (0.26 % of 550 kB) against p of asks' PTO | a quinn patch (no API) | the loss rate (as the classifier) |
| **Per-session choice** | the server's own min RTT, loss at a flat RTT, CE; the client's `navigator.connection.type`, `effectiveType`, `rtt`, `downlink` (WICG Network Information; in Chrome on Android; not checked for Firefox) in the session URL, a round trip after the controller is built (*Switching inside quinn*) | as the chosen one | as the chosen one | as the chosen one | the choice can keep the delay cut off where a neighbour shares the queue | **the way to field the delay cut**: on where `type` is `cellular`, off elsewhere | the switch table above, ~250–350 lines | how often `type` is right about whose queue it is |
| **Several connections** | k controllers; WebTransport's `allowPooling` defaults to false, so k sessions are k connections (Editor's Draft §6.9) | §9.6 of quic-compared: 1 · 2 · 4 · 8 Cubic connections at 1 % and 103 Mbit/s fill 13.6 MB in 35.9 · 18 · 9.0 · 4.5 s; the classifier's one connection 1.1 s (D) | the ask's connection still waits behind its own queue | k × each | on cellular, from the user's own flows (per-user queues); on a shared FIFO, k shares, against RFC 2914 §4.2's old two-connection guidance | **dominated** by one loss-tolerant connection | the fill split across sessions: structural (§9.4 of quic-compared) | — |

**L4S and ECN, what is in place.** Every party needs it, and only parts are known:

* **The bottleneck.** 3GPP Release 18 makes L4S marking available at the gNB or the UPF (Pan et al.); whether the
  owner's carrier marks is unknown. fq_codel marks ECN-capable packets rather than dropping them (RFC 8290 §5.2.6),
  so a home router running it gives Classic ECN. No Wi-Fi L4S deployment was found.
* **The receiver.** Chromium 141 turns on reading the TOS byte for every QUIC socket and fails the session if it
  cannot (`quic_session_pool.cc`, `SetRecvTos`). So it reports ECN counts unless a recv path without `recvmsg` is in
  use (`udp_socket_posix.cc`'s TODO). This is read from source, not observed; in 2024 it was rolling out behind a flag
  (the QUIC WG list). Firefox's bug 1902065 is fixed, release not found. Apple's QUIC always echoes, but it is not the
  target's phone.
* **The sender.** quinn sends ECT(0) and hands a CE to the controller as a congestion event with no bytes lost
  (`process_ecn`); its stats count no CE.
* **Measured in the wild:** under 2 % of QUIC hosts pass ECN validation (Sander et al.).

**What ECN would buy here is a classifier input, not a controller.** On a path that marks, a congestive loss is "very
likely to have been preceded by a period of ECN marking". Prague's authors name "a downward trend in ECN marking and/or
delay as a heuristic to temper the response to loss" (draft-04 §3.2). A loss with no CE in the round before it, on a
path that has marked, is then random by a second witness.

#### What the phone run must measure

For `docs/devices.md` D2 and D3. The recording wrapper of row CCTHEORY's R5 sees all but the fourth from the server:

1. **The queue at each loss** (srtt less min RTT), and its trend over the second before. This decides whether RFC
   9406's q\* clears the link's own RTT noise. If it does not, the classifier is today's Cubic and gains nothing.
2. **The standing queue a Cubic fill builds** on cellular and on Wi-Fi, and whether the credit or the buffer binds.
   This decides the delay cut's worth: 474 → 98 ms predicted at the cellular median (D).
3. **Whether another flow shares that queue.** A download on the same phone during a fill, then on another device on
   the same Wi-Fi. This decides what the delay cut yields.
4. **The delivery rate per 100 ms during a fill.** This decides what a 2 ms queue leaves unused on a link whose rate
   swings, which the model does not price.
5. **CE marks and ECN validation per session.** A congestion event with no bytes lost is a CE in the wrapper's log.
   This decides whether ECN can witness for the classifier.

#### Proposed rows (not queued)

Each fixes its predictions before data, as row CCTHEORY's did. Rows LOSSCLASS's review asked that option 1 be
reopened only by a Cubic-only rule with a deep-overflow cell; these are that rule.

* **CLASSIFY — option 1, Cubic only.** `--congestion cubic-classify`, a wrapper over `cubic-restart` at RFC 9406's q\*.
  * Cells: row LOSSCLASS's `of-q500` with the browser's credit (≥ 1 MB in flight), so a deep overflow finally happens;
    row LOSSCC's grid; *A neighbour behind fq_codel*'s FIFO cells.
  * Predictions (D): clean and jitter cells equal `cubic-restart` (no code path differs); 1 % and 2 % fixed-rate fills
    ≤ 0.2 × `cubic-restart`'s; the neighbour's share within 5 points of `cubic-restart`'s; `of-q500`'s congestive
    losses classed congestive ≥ 95 %.
  * Arms `cubic-restart` and `cubic-classify` differ in the classifier alone (both at Cubic's 12 kB initial window);
    `bbr` rides along as a reference, its 240 kB window named in every cell. ≥ 10 Williams-ordered rounds by
    `order.py`, `--self-timing`, strict and round-paired readings per the queue's protocol; every frame exact.
  * Rule: default if no clean or jitter cell is over 1.01, every 1–2 % fixed-rate cell is ≤ 0.75, and the share holds,
    in both readings. This is the protocol row CCMEASURE runs; DELAYCUT waits on its verdict.
* **DELAYCUT — the delay cut over CLASSIFY, opt-in, only after CLASSIFY passes.**
  * Cells: deep FIFO alone and with a kernel-TCP neighbour; the deep-buffer fill's `step` and `step40` links (a rate
    that swings).
  * Predictions (D): clean fill −1.5 to −4 %; the ask during a fill −376 ms at 103 Mbit/s behind 725 ms; the
    neighbour's share over 70 % (it yields; not derived); on `step40`, a fill slower than CLASSIFY's by more than
    4 % (not derived).
  * Rule: no default. It is fielded per session where the device run shows the queue is the phone's own (measurement
    3); that is the owner's call on the trade.

**What this decides now:** nothing changes in the product. It restates the controller question as two properties.
It names a candidate with both, at ~200 lines over quinn's public trait, beside a v3 that needs ~2 000 and a pacer
patch. And it says which five device measurements decide it.

#### Measured: CLASSIFY, 2026-10-14

*Queue row CCMEASURE, run by a session given only the protocol and rule above;*
[`lab/cc-classify`](../../lab/cc-classify/README.md) *has the commands, the rows and the checks.*
`--congestion cubic-classify` (lab only: `lab/cc-classify/src/lib.rs` since row 264, in a server built with `--features lab-classify`) wraps `cubic-restart` and skips the cut
when the last acknowledged packet's round trip was under min RTT + max(4 ms, min RTT/8); CE marks and persistent
congestion always cut. Both Cubic arms start at 12 000 B and differ in nothing else; `bbr` rides along at its 240 000 B.
Ten rounds, 03:35–07:09 UTC, each running three rigs in an order that rotates by round, each Williams-ordered inside:

* **the browser grid** — row LOSSCC's rule cells, headless Chromium 141 at 1× and 4×, the 10-bit tomosynthesis
  volume's first 8 frames as HTJ2K, a fill of 4 then 4 single asks. Its 5 % cells, `lte-good`'s lossy cells and its
  AV1 variant were not run: no prediction or rule term names them;
* **deep overflow** — row LOSSCLASS's rig at 2 MiB asked ahead (its 512 KB never overflowed a 500-packet FIFO);
* **the neighbour's FIFO cells** — *A neighbour behind fq_codel*'s, the neighbour kernel TCP Cubic.

**Every frame exact**: 6 720 of 6 720. **This host voids most visits**: 605 of 840 grid visits, 56 of 60 overflow
visits and 84 of 90 neighbour visits had the relay's p99 lateness over 1 ms. So strict pairs are 0–7 a cell and
most cells are judged round-paired only; the readings are both given and agree. Fill time (every frame on the page),
`cubic-classify` ÷ `cubic-restart`, median of rounds paired, **bold** past the rule's bar:

| link | impairment | 1×: round-paired [range] · strict (n) · `bbr` | 4×: the same |
| --- | --- | --- | --- |
| r5000 | clean | 0.998 [1.00–1.00] · 0.996 (1) · 1.010 | 1.000 [0.99–1.01] · 0.992 (1) · 1.005 |
| r5000 | ±20 ms | 1.000 [0.99–1.01] · — (0) · 1.026 | 1.003 [0.99–1.01] · — (0) · 1.011 |
| r5000 | 1 % | **0.838** [0.62–1.00] · **1.005** (1) · 0.624 | **0.855** [0.66–0.95] · — (0) · 0.672 |
| r5000 | 2 % | **0.765** [0.71–0.87] · — (0) · 0.424 | 0.684 [0.54–0.94] · 0.638 (2) · 0.443 |
| r20000 | clean | 0.993 [0.93–1.12] · — (0) · 0.899 | **1.030** [0.97–1.06] · 0.980 (1) · 0.943 |
| r20000 | ±20 ms | 1.000 [0.98–1.02] · 0.984 (1) · 0.976 | **1.016** [0.96–1.10] · **1.013** (2) · 1.037 |
| r20000 | 1 % | 0.303 [0.20–0.52] · 0.256 (1) · 0.241 | 0.294 [0.18–0.67] · 0.434 (2) · 0.230 |
| r20000 | 2 % | 0.165 [0.14–0.33] · — (0) · 0.123 | 0.278 [0.15–0.48] · 0.407 (1) · 0.148 |
| r50000 | clean | 1.009 [0.95–1.04] · 1.002 (7) · 0.860 | 0.991 [0.88–1.05] · 1.007 (3) · 0.911 |
| r50000 | ±20 ms | 0.989 [0.78–1.08] · — (0) · 1.131 | 1.007 [0.94–1.03] · **1.019** (2) · 1.102 |
| r50000 | 1 % | 0.145 [0.10–1.62] · 0.137 (3) · 0.117 | 0.151 [0.10–0.37] · — (0) · 0.141 |
| r50000 | 2 % | 0.082 [0.07–0.13] · 0.076 (4) · 0.071 | 0.117 [0.09–0.35] · — (0) · 0.093 |
| lte-good | clean | 0.988 [0.87–1.10] · — (0) · 0.885 | 0.980 [0.89–1.14] · — (0) · 0.888 |
| lte-good | ±20 ms | 0.979 [0.89–1.07] · — (0) · 0.940 | 0.993 [0.92–1.04] · 0.920 (1) · 0.995 |

In milliseconds at 1×: 2 % at 50 Mbit fills in 651 against 7 908 (clean 646), at 20 Mbit 1 323 against 8 172 (clean
1 112), at 5 Mbit 6 617 against 9 006 (clean 3 788; `bbr` 3 878). The ask after the fill follows: p50 223 against
2 121 ms at 50 Mbit, 1 662 against 2 401 at 5 Mbit.

**The neighbour's share** (ours ÷ ours and the neighbour's, median of 10, all visits; strict has 0–1 a cell): shallow
77.1 against `cubic-restart`'s 75.5 %, deep 17.6 against 16.0, **LTE-loaded 43.4 against 50.5** (`bbr` 98.6, 54.6,
68.9). **Deep overflow** at 2 MiB in flight: 30 of 30 congestion events under `cubic-classify` on `of-q500` met a
queue at RFC 9406's q\* (0 % classed radio; 67 on `of-q20`, 1 %); every drop log matched the relay's tally; the fill
is the link's in both Cubic arms (19.27 Mbit).

**The predictions:**

* *Clean and jitter cells equal `cubic-restart`*: **held within the rig's spread, not to 1 %** — 0.979–1.030
  round-paired, two of sixteen over 1.01 (r20000 at 4×, clean and ±20 ms), each cell's own range ±5–14 %.
* *1 % and 2 % fixed-rate fills ≤ 0.2 × `cubic-restart`'s*: **held at 50 Mbit** (0.08–0.15) and on 20 Mbit's 2 % at
  1× (0.165); **failed elsewhere**: 0.28–0.30 at 20 Mbit, 0.68–0.86 at 5 Mbit.
* *The neighbour's share within 5 points*: **held behind the shallow and the deep FIFO, failed on LTE-loaded** (−7.1).
* *`of-q500`'s congestive losses classed congestive ≥ 95 %*: **held**, 100 % (30, all visits; 3 strict).

**Rule: not default, in both readings.** It fails three ways: 5 Mbit's lossy cells (three of four over 0.75), two
clean or jitter cells over 1.01, and LTE-loaded's share. `cubic-classify` stays a lab flag; DELAYCUT, which waited on
this verdict, does not start.

*Review.* Conclusive for the rule — every term fails in the round-paired reading at n = 10, and the strict reading,
thin as it is, fails the same terms where it judges. The theory's mechanism held where it said it would: a loss behind
no queue is radio, and skipping its cut gives back the clean fill at 20–50 Mbit, within 1.16–1.29× `bbr`'s time and without `bbr`'s
starvation of a shallow-FIFO neighbour (77 % against 99 %). Where it failed is the deep-buffer case the classifier
cannot see through: at 5 Mbit the relay's 200-packet FIFO holds ~0.4–0.5 s, Cubic fills it, so a random loss meets a queue,
is classed congestion and cuts — row LOSSCLASS's untested worst case, now measured, and the same reason LTE-loaded's
share moved. The two clean cells over 1.01 are within each cell's own spread, and say only that the bar is tighter
than this host's noise.

## 2 · One shared stream

**The binary defaults to `shared`; `per-frame` is a product flag.** The decision, the
three campaigns behind it and every retraction are
[`../adr/stream-shape.md`](../adr/stream-shape.md). In short:

* **Per-frame + FIFO lost to retransmit deferral.** quinn's `retransmit()` re-queues a lost stream
  with `push_pending`, behind every already-queued stream; on one stream recovery goes out ahead of
  newer data. 3.5× (64 KB) and 8.5× (250 KB) in simulation, **5.76× at 250 KB on a real path, 3/3**,
  and the absolute penalty matched across rigs to 1.6 %. The deciding cell was fixed before it ran,
  with the rule "if it separates, flip the default" — a contested default is settled by the
  measurement named in advance, not by adjudication.
* **Ask-order priority repaired that and did not beat `shared`.** `per-frame` now ranks its streams
  by ask order. Natively (2026-09-15) no per-frame interval excludes zero at any loss level; in
  Chromium through the relay (queue row HOL1, 2026-09-25, Cubic, 128 KB) it moves nothing past 6 %.
* **A fixed pool is closed, and retired.** `pool:2` cost ~75 % on the p95 with no loss;
  in the browser `pool:2` asks were +23 % at 1 % and 3 %, and `pool:4` / `pool:8` fills +268 to +583 %.
* **The variants are byte-identical at depth 1**, so the question has teeth only where the client keeps
  more than one ask outstanding.
* `send_fairness(true)` was worse than FIFO in every cell and is gone from the product crate.
* Bursty loss degrades `shared` by 38 % where scattered loss of the same 0.5 % mean degrades it by
  9 %, and no stream variant changes that: the loss's shape points at the controller (§1), not at the
  streams.

### A closed-loop reader cannot see head-of-line blocking

Four early campaigns compared stream shapes with a reader that blocked on each frame, so the
transport could never fall behind: **0.00 MB stranded**, where the open-loop reader strands
18.31 MB in the same cell. They measured a rig property. `window-harness --reader-mode open` is
that reader; `closed` is still the harness default, and **no stream-shape result from `closed` is
admissible**. A campaign cell whose open-loop reader strands nothing is void, a gate rather than
something to notice afterwards.

---

## 3 · Send path, windows, and the controller's knobs

Send-path and window cells were measured on loopback, never through a path simulator that forwards
datagram by datagram and destroys GSO batching. The controller knobs were measured through
`link_impair.py`.

The pooled hand-off's CPU numbers are §4. A per-frame prefault hop cost 10 % throughput and 14–34 %
CPU per byte with a warm cache, and its flag is retired. `aws-lc-rs` for `ring`, re-measured
2026-09-10 on VAES / AVX-512 hardware: +3–5 % CPU at 32 KB (4/4), a tie at 250 KB, +10–18 % peak RSS
— ring stays (a plain dependency feature since 2026-10-14, no longer the `crypto-ring` feature). *Corrected 2026-10-03:* this said the `crypto-aws-lc-rs` feature remained for
other hardware; its build no longer compiled, and it was removed (code: `git show c9fce63^:server/Cargo.toml`). ACK frequency, socket buffers and the
initial MTU: ≤ 3 % or nil.

### Flow-control windows — the 180 kB property

"Bound the windows for memory at thousands of viewers" was carried on arithmetic: quinn's
`send_window` defaults to 10 MB, and 10 MB × 5 000 is 50 GB. **Measured, it is not a risk on this
send path.** `window-harness --mode stall` asks 400 frames (25 MB) then stops reading: the server
holds **180 kB**, 11 % more than a client that merely reads slowly and 50× below the ceiling. The
withheld bytes queue on the *client* (2.20 MB), because a stalled peer's stack still ACKs and the
server frees what is acknowledged. On the old `copy` + per-frame path the same client cost
**6.8 MB** — the arithmetic worry was right for the send path the project used to ship, and the
chunked path is what removed it. `RssAnon` and total RSS agree within 1.2 % in every variant, so this is
not a file-backed blind spot. Windows stay at quinn's defaults.

With the pooled hand-off quinn holds the reader's own buffer until the peer acknowledges it, so a
peer that never reads pins it. `lab/scripts/stall_memory_cell.sh`, peak `RssAnon` over the hold
minus the settled baseline (a different instrument from the 180 kB, not comparable to it): at
250 KB, before the pool 3 584 KiB and with it 3 364; at 32 KB, 2 364 against 2 152. **The pool
does not add to what a stalled client costs.**

**What would overturn it:** a client that widens its own receive window on a high-BDP path, where
the in-flight window rather than the peer's credit bounds the server. *A browser is one*
(2026-10-02, *A fill ten times the buffer*, below): Chromium let a fill put a 2.75 MB buffer plus the path's BDP in flight,
where the rig's quinn client stops at 1.25 MB. What that costs the server's memory is unmeasured.

### The first ask on an idle session, 2026-09-19

*Queue row W1.* One frame, asked as the first thing a session asks for, through
[`../../lab/scripts/link_impair.py`](../../lab/scripts/link_impair.py) at 40 and 80 ms round
trip. `lab/scripts/first_ask_cells.sh`, five rounds a cell, medians in ms at 40 / 80 ms; "trips" is
the median over the link's round trip. The link has no rate limit, so nothing here is the link.

| session state | 50 KB | trips | 250 KB | trips |
| --- | ---: | ---: | ---: | ---: |
| **fresh** — nothing sent yet | 127.5 / 248.2 | 3.1 | 234.5 / 454.7 | 5.8 |
| **filled** — after eight frames | 51.8 / 98.6 | 1.3 | 55.5 / 104.3 | 1.3 |
| **lossy** — a fill through a 300 ms blackout | 103.8 / 190.8 | 2.5 | 220.1 / 430.8 | 5.4 |
| **rebound** — a fill, then the relay changes its source port | 49.4 / 93.9 | 1.2 | 52.0 / 101.1 | 1.3 |

**The first ask is slow start.** A 250 KB frame costs **5.8 round trips on a fresh session against
1.3 on a warmed one** — 4.4 of them the window opening; 12 KB doubling to 250 KB is exactly six
flights. At 50 KB it is 3.1 against 1.3. A warmed session is **4.2× faster** at 250 KB and 2.5× at
50 KB, at both round trips. quinn keeps a grown window through silence (below), so a warmed session
stays warm.

**"After a lossy fill the ask is slower than on a fresh session" did not reproduce**: the lossy variant
lands *between* fresh and filled (−6 % against fresh at 250 KB, −23 % at 50 KB), because the
blackout collapses the window without taking it below where it started.

**A source-port change keeps the warmed window; a new address resets it** (queue row PUSH, 2026-10-02,
`fa694ee`). quinn-proto 0.11.18 keeps the congestion and RTT state when the peer's port changes on the
same IPv4 address, because that "looks like a NAT rebinding" (`migrate`, `connection/mod.rs` ~:3077).
`first_ask_cells.sh rebind` at 250 KB, 9 rounds Williams-ordered, `--self-timing`, the relay's
`REBOUND` line required: **a port-only rebind reads as warmed**, 50.6 / 102.5 ms against warmed
52.7 / 104.9 and fresh 234.6 / 454.0, every paired round, on the warmed window (1.14–1.18 MB); **a
rebind to a new address** (`--rebind-ip 127.0.0.2`) **reads as fresh**, 223.6 / 442.7, on a fresh
window. *Corrected in place:* the session-shape run (2026-09-20, below) read a port-only rebind as fresh (236.7 / 454.7 at
250 KB) and this row was changed to match; it ran before the relay could change the address, and what
produced that reading is not known. Not tested: whether a real mobile NAT keeps the address.

#### The bytes the viewer needs anyway, pushed at session open

`--opening-ask`: the session URL carries `?ask=fill:0-k`, so the series's first frames are moving when
the control stream opens. The TypeScript client sends it (`openingAsk`), on by default since 2026-10-02; the design and its
browser measurement are [`../ARCHITECTURE.md`](../ARCHITECTURE.md) §The opening ask. Pushing 1, 2, 4 and 8
frames before one more is asked takes that ask at 250 KB / 80 ms from 454.7 ms to 204.0, 157.2,
127.6 and **103.9 — the filled variant's 104.3**; at 50 KB, 248.2 to 165.9, 124.8, 108.5 and 98.1. **It
reaches the warmed session's speed**, most of the way at 1 MB.

#### A 32-packet initial window

`--initial-window-bytes 38400` against quinn's 12 000. On the unshaped link it is free: fresh
50 KB 85.8 / 165.5 ms (**−33 %**), 250 KB 167.7 / 319.5 (**−28 to −30 %**), zero loss and zero
congestion events, and no effect once the session is warm. **But an uncongested link cannot punish a
burst.** On 10 Mbit with a 20-packet queue — shallower than the window itself — both levers still
win the asked frame (default 324.2 / 578.2 ms at 40 / 80 ms, 32 packets 266.6 / 432.5, a 1 MB push
248.7 / 305.7) and both pay in loss: at 80 ms datagrams lost go from 2.1 % of the session to 6.5 %
with the wider window and 11.7 % with the push, most of it the push's own bytes.

#### Which default for which session shape

*2026-09-20, queue row LD.*

*Queue row W1b.* The cells the first-ask table lacks, on the same probe and relay: the two levers together, a warmed session
left idle, and the wide first flight against the queue depth. Seven rounds a cell, variants interleaved
inside every round with the order reversed every other round, wins counted round against round;
`lab/scripts/first_ask_cells.sh together|idle|queue`. The box carried other lanes, so every figure
reads 3–8 % slower than the first-ask table's and only within-cell comparisons are claimed.

**The two levers do not stack.** Ask to last byte, 40 / 80 ms:

| variant | 50 KB | 250 KB | wins vs fresh |
| --- | ---: | ---: | ---: |
| fresh | 133.8 / 255.9 | 244.0 / 463.3 | |
| 32-packet window | 89.7 / 171.8 | 182.3 / 333.4 | 7/7 |
| push 4 frames | 57.5 / 109.9 | 69.2 / 137.9 | 7/7 |
| **push + 32-packet window** | 58.5 / 110.7 | 65.8 / 132.5 | 7/7 |
| warmed (the ceiling) | 55.0 / 102.2 | 53.9 / 109.4 | 7/7 |

Against the push alone the combined variant is −4.9 to +1.7 %, on ranges
that overlap in all four cells. The push leaves no slow start for a wider first flight to skip.

**A warmed window survives a silence, on both controllers.** Eight frames, then 0, 10 or 30 s of
silence, then the ask, with the keep-alive pair of [`../adr/transport-idle-sessions.md`](../adr/transport-idle-sessions.md) in
every variant (without it the native session died at 30 s in 2 of 2 rounds; a browser pings every 15 s).
After 30 s, 50 / 250 KB at 80 ms: Cubic 99.4 / 111.1 ms against 103.3 / 108.0 with no silence, BBR
94.8 / 107.3 against 97.2 / 105.1. The worst cell is 250 KB at 40 ms, Cubic +9 % and BBR +17 %; every
variant ends on the window it had before the silence, and 56 of 56 rounds served the ask. quinn 0.11.18
has no window restart after idle, and `cubic-restart` does not count an idle spell as an outage (§After a blink).
A link that slowed during the silence does not change that verdict (§The window through a silence).

**The wide first flight fails at one queue depth, not gradually.** A 32-packet window is ~26
datagrams; by the relay's queue on a 10 Mbit link (`default → 32 packets`, 7/7 for the wider window
except where marked):

| queue | 50 KB, 40 ms | 50 KB, 80 ms | 250 KB, 40 ms | 250 KB, 80 ms |
| --- | ---: | ---: | ---: | ---: |
| 10 pkt (12 ms of buffer) | 149.5 → 113.0 | 268.9 → 205.2 | 354.5 → 346.0 | 557.3 → **623.3, 0/7** |
| 20 pkt | 150.5 → 102.8 | 270.0 → 182.9 | 334.2 → 275.0 | 600.1 → 456.4 |
| 40 pkt | 149.0 → 102.6 | 271.7 → 183.0 | 359.3 → 291.1 | 498.7 → 373.4 |
| 100 pkt | 149.5 → 102.7 | 269.9 → 182.9 | 325.3 → 272.1 | 499.5 → 373.5 |

From 20 packets up the win is flat — −31…−33 % at 50 KB, −16…−25 % at 250 KB. At 10 packets the 250
KB / 80 ms cell **loses by 11.8 %**: the burst is chopped at the queue, and the wider variant ends the
session on 44 kB against the default's 87 kB having lost *fewer* datagrams (3.0 against 10.4) — it
pays a round trip to lose half its window.

#### What the numbers support, by session shape

**A session that opens with a fill is warmed by the fill** and needs neither lever. **An ask-only
session is not**, and pays 4.4 round trips, 4.2× at 250 KB, once per session and again after every
new client address (not after a port-only rebind). For it the push and the wider window are
**alternatives, not a pair**. **After a path reset the window lever is re-applied and the push is
not**: on a new address the 32-packet window gives 167.0 / 321.1 ms against a fresh session's
167.6 / 323.4 with the same window, while the push rides the session URL and is spent at open (above).
A per-client jump start from a saved window was proposed (2026-09-24) and not built: at 80 ms the push
recovers the same (130 against 134 ms of 462). **The push is the default since 2026-10-02**
(`--opening-ask`); the window stays the owner's call.

#### The idle radio: its penalty, a wake, a keep-alive

*2026-10-01, queue rows IDL and I1.*

`ece7e89`, `e534009`, `2fbcd2e`. The relay's `--idle-promote S:P` ([`../rig-limits.md`](../rig-limits.md)
§3) holds both directions for P ms on the first packet after S s of quiet: one radio's idle state. A
filled session, 80 ms, the keep-alive pair, 7 interleaved rounds, every relay `--self-timing` and
`VOID` runs dropped; a lead is the paired median over the unpromoted ask (103–110 ms).
`first_ask_cells.sh wake | late | keep`:

| cell | lead |
| --- | --- |
| S = 5, P = 80 or 300, 6 s quiet, one datagram sent L ahead of the ask (`--wake-lead-ms`), 250 and 50 KB | **max(0, P − L) within 4 ms**: at P = 300 and L = 0 / 50 / 100 / 200 ms, +300 / +246 / +199 / +98 |
| S = 5, P = 200 / 400 / 1 000 / 1 900, after 6 and 10 s, the next ask sent at once (`--next-ask`) | **P within 3 ms**, no packet lost; the next ask 100–104 ms, unpromoted |
| S = 5, P = 400, 10 s quiet: a server keep-alive, or one datagram ahead | keep-alive every 3 s −399 (4/4), 5 s −398 (4/4), 10 s +2 (0/4); a datagram 100 / 300 ms ahead −100 / −301 |

**The promotion costs P, once, and nothing else; a wake sent L ahead takes L off it, and a keep-alive
at ≤ S keeps it off the ask.** The hold delays the client's ask, so the inflated round-trip sample
lands on the client; the server, which sends the frame, takes none. Mutants: the probe without its
datagram reads +299 to +301 at every lead; a probe left quiet before its next ask pays P on it. **This
proves the plumbing, not a radio**: S, P, how much of a promotion a gesture's lead overlaps, and what a
wake or a keep-alive costs in energy are a device's. The page's `pointerdown` wake is not built;
nothing on the server reads datagrams, and a control-stream message would end a running fill
([`../WIRE.md`](../WIRE.md) §An ask during a fill).

### The window through a silence, when the link slowed meanwhile

*2026-10-01, queue row STW.*

`fe9994e`. A step trace slows the link inside the silence: eight 250 KB frames fill at 40 Mbit, 8 s of
silence, the link at 8 Mbit, then one 250 KB ask; 60 ms, a 50-packet queue, the keep-alive pair,
`first_ask_cells.sh stw`, nine interleaved rounds, `--self-timing` (5 of 45 runs `VOID`):

| variant | ask ms | paired against Cubic | wins |
| --- | ---: | ---: | ---: |
| Cubic, 40 → 8 Mbit | **340.9** (338–345) | | |
| Cubic, 8 Mbit throughout | 382.8 (362–386) | +41.2 | 0/7 |
| Cubic, 40 Mbit throughout | 130.2 (129–134) | −209.7 | 7/7 |
| `cubic-restart` as first built, 40 → 8 | 831.8 (800–915) | +489.6 | 0/5 |
| `cubic-restart` fixed (§After a blink), 40 → 8, 15 rounds | | −1.4 | 4/7 |

**The kept window wins, and by more than it would lose**: the stale window's ask is faster than a
session warmed at 8 Mbit (7/7), and the derived loss storm (~145 of 200 packets) did not happen.
`cubic-restart` first misfired here — an idle spell's overflow looked like its outage test, so it
rebuilt at the initial window and the ask paid slow start (2.4×, a 17.7 kB window against 194) — and
is fixed (§After a blink). Slow start restarted after idle (RFC 5681 §4.1's restart window) bought
nothing, bimodal and never ahead of Cubic, and is retired. One step, one
depth, one size.

### The slow-start exit, an outage and the first timeout, 2026-09-19

*Queue row W2.* `lab/scripts/controller_cells.sh`, three rounds a cell, through
[`../../lab/scripts/link_impair.py`](../../lab/scripts/link_impair.py) at 80 ms round trip and
20 Mbit; the fill is 40 frames of 64 KB. `lost` and `cong` are per session.

**The early slow-start exit is a tie, and retired.** RFC 9406's detector over the public `Controller`
trait was within 5 % of Cubic in all six cells — a 20-
and a 1 500-packet buffer, no jitter, ±2 and ±10 ms — and behind a deep queue tied on time while
often halving the queue (*A fill ten times the buffer*).

**Reordering, not jitter — corrected 2026-09-19 (queue row N2).** These cells first read Cubic **8.6×**
slower at ±2 ms of jitter and **25×** at ±10 ms, where BBR took 1.05× and 2.9×. The relay's jitter
was independent per packet and reordered across up to seven of them. With `--jitter-mode ordered`
— the same wobble delivered in sequence, which is what one LTE, 5G or Wi-Fi leg does
([`../rig-limits.md`](../rig-limits.md) §3) — `lab/scripts/radio_link_cells.sh`, five rounds, deep
queue, against each controller's own no-jitter fill:

| variant | ±2 ms reordering | ±2 ms ordered | ±10 ms reordering | ±10 ms ordered |
| --- | ---: | ---: | ---: | ---: |
| Cubic | **8.22×** | **1.01×** | **23.68×** | **1.03×** |
| BBR | 1.02× | 0.99× | 2.65× | 1.17× |

**On a link that delivers in sequence there is no effect left to measure**, and most of BBR's 2.9×
was the reordering too. The reordering cells stand as what a multi-leg path would do; nothing in
them supports "Cubic cannot take a radio's jitter", and §1, which rests on loss, is untouched.

**The reordering threshold is not the mechanism — a prediction refuted.** `--packet-threshold`
exposed quinn's setter (default 3, unchanged; flag and variants removed 2026-10-03, code:
`git show archive/arms-2026-10-03:lab/scripts/radio_link_cells.sh`). Under reordering jitter, fill ms at thresholds 3 / 6
/ 12 / 48: ±2 ms 11 880 / 6 124 / 6 135 / 6 124; ±10 ms 34 217 / 30 214 / 31 094 / 31 428. At ±2 ms
raising it removes the spurious losses (21 per session become 0 or 1) and still leaves **4.2×**,
because *one* congestion event is worth that much: every round that declared one ended on an 84 ms
smoothed RTT and a 6.1 s fill, every round that declared none on ~140 ms and 1.44 s. At ±10 ms the
largest possible overtake is ~34 packet numbers, under a threshold of 48, yet ~140 packets a session
are still declared lost and the relay dropped nothing. **What declares them is unattributed**;
quinn's other detector is the 9/8 × RTT time threshold. A qlog cell owes the answer.

The blink run's "a megabyte of standing queue" (queue row W3) behind a deep buffer was the rig client's stream credit, not the
buffer (*A fill ten times the buffer*).

#### A fill ten times the buffer

*2026-10-02, queue row W4b.*

`eaafef8`, `d95c305`. [`deep_queue_cells.sh`](../../lab/scripts/deep_queue_cells.sh): a 61 MB fill
(237 × 265 kB) at 80 ms through a buffer of 500 or 1 000 ms at the link's 22 Mbit mean, on four links
of that mean: `flat`; `step`, home Wi-Fi's 15/40/10/30/15 Mbit of 12 s each; `step40`, entered so the
fill crosses 40 → 10; `burst`, a 1 ms grant every 10 ms. 7 rounds, 13 on `step40` and `burst`, by
`order.py`, `--self-timing` (91 of 400 runs `VOID`, 41 % of `burst`'s). The standing queue is smoothed
less minimum RTT, sampled every 100 ms.

**The rig's client never let the buffer fill**: `first_ask` at quinn's default credit has ~1.25 MB in
flight on the shared stream, a 348 ms queue on `flat` at both buffers. **A browser grants more**:
headless Chromium's downloader fills either buffer to its limit (median 422 / 840 ms on `flat`), as
`first_ask --stream-recv-window 16000000` does (423 / 890), so every cell below is at that credit
([`../rig-limits.md`](../rig-limits.md) §6). Against wide-credit Cubic, paired by round:

| link, buffer | Cubic queue p50 ms | BBR fill | BBR queue |
| --- | ---: | ---: | ---: |
| flat, 500 ms | 423 | −158 ms, 5/6 | +75, 2/6 |
| flat, 1 000 ms | 890 | −159, 7/7 | **−292, 6/7** |
| step, 500 ms | 478 | −28, 4/6 | **−228, 6/6** |
| step, 1 000 ms | 672 | −23, 5/6 | **−282, 6/6** |
| step40, 500 ms | 222 | **−425, 11/11** | +51, 1/11 |
| step40, 1 000 ms | 454 | **−442, 11/11** | +75, 4/11 |
| burst, 500 ms | 433 | −190, 4/7 | +56, 0/7 |
| burst, 1 000 ms | 926 | −65, 2/4 | +34, 1/4 |

**The fill is the link's whichever controller** (17.1–24.1 s, every variant within 2.5 % of Cubic); what a
deep buffer costs is the wait of anything asked behind the fill, up to the whole buffer (2.1–2.2 s at
`step40`'s 10 Mbit step). **BBR overruns a 500 ms buffer**: 24 000–41 000 of ~51 000 packets declared
lost where Cubic loses ~1 600, an overflow the link's other users pay for, not the fill. The retired
slow-start exit tied on time in all eight cells, lost no packet behind 1 000 ms, and stood 239–454 ms
less queue than Cubic in four. With no exogenous loss no verdict of §1 moves.

#### An outage: the threshold is not the lever

Fill ms through a blackout, persistent-congestion threshold 3 (default) / 6 / 12 (flag and variant removed
2026-10-03; code: `git show archive/arms-2026-10-03:lab/scripts/controller_cells.sh`), against 1 437
with no outage: 500 ms 6 836 / 6 881 / 6 871; 1 s 7 503 / 7 508 / 7 626; 2 s 8 704 / 9 058 / 9 092.
**Raising the persistent-congestion threshold changes nothing**: one congestion event and 3 to 11
lost datagrams per session, so persistent congestion is never declared. The outage costs **+5.4 s**
of fill at 500 ms, +6.1 s at 1 s and +7.3 s at 2 s. **"The cost is the probe-timeout ladder" was
wrong — corrected 2026-09-19 (*After a blink*), below.** The cost is the window's regrowth from a window the
outage halved; the ladder is only the difference between the three rows.

#### The first timeout, at 1 % loss

200 cold connects a variant, 80 ms round trip, 1 % loss each way:

| `initial_rtt` | p50 | p95 | p99 |
| --- | ---: | ---: | ---: |
| 333 ms (quinn's default) | 252.3 | 417.6 | **1 335.1** |
| 100 ms | 252.3 | **255.6** | **637.8** |
| 50 ms | 252.3 | 334.4 | 502.4 |

One cold open in a hundred waits 1.3 s where the median waits 0.25 — the 999 ms first probe timeout,
three times a 333 ms assumption. `--initial-rtt-ms 100` halves the p99 and leaves the median alone.
**50 ms is worse at p95**: the first probe fires before an 80 ms path could have answered.
Twenty-four connects showed none of this; the tail needs a couple of hundred. **Not changed**: the
right number is the target's round trip, which this rig cannot stand in for — 100 ms is right at
80 ms and wrong at 300. *Read again 2026-10-11 (*A 100 ms initial RTT, read from sources*, below):* the three arms
ran one after another, and the client stayed at quinn's 333 ms, so only the server's assumption moved.

### A 100 ms initial RTT, read from sources, 2026-10-11

*Queue row INITRTT. Theory only: from sources, the code and this file's own runs; nothing built or timed.*

**The question.** Should the server assume a 100 ms round trip before it has measured one? The lab reading behind it
is *The first timeout, at 1 % loss* above: `lab/scripts/controller_cells.sh` S10, `edd006f` (row W2, 2026-09-19).
Two things about that run bound what it says. Its three arms ran one after another, not interleaved. Its client,
`cold_open`, is quinn at its own 333 ms default, so only the server's assumption moved.

**Read.** Fetched 2026-10-11, pinned by sha256 (first 12 hex) or commit:

* RFC 9002 (`3a8a54eea1ad`, the same file row CCTHEORY pinned) and RFC 9000 (`f88aae47f8b1`).
* Langley et al., "The QUIC Transport Protocol", SIGCOMM 2017 (`e0e622044a20`).
* quinn-proto 0.11.18 (`connection/mod.rs`, `paths.rs`, `spaces.rs`, `pacing.rs`, `transport_parameters.rs`), the
  crate `scripts/patch_crate.sh` pins (`a9746dbde176`), with the carried probe-every-space patch.
* Google's quiche `c8b1052` (`quic_constants.h`, `quic_sent_packet_manager.cc`, `quic_config.cc`,
  `transport_parameters.cc`) and Chromium `2fb66b0` (`net/quic/quic_session_pool.cc`, `quic_context.h`,
  `dedicated_web_transport_http3_client.cc`).
* The defaults of neqo `cce5f8f`, ngtcp2 `b9fc4d5`, msquic `52d3fb9`, Cloudflare quiche `b60aff9`, s2n-quic
  `8eb095f`, picoquic `42ca373` and lsquic `1d0876d`.

**Not read:** RFC 6298 itself (cited through RFC 9002), Firefox's own configuration of neqo, Safari's QUIC (Network.framework
is closed), and any per-country mobile RTT survey newer than 2017 (none fetched).

#### The mechanism

* **Before any sample, the PTO is three initial RTTs.** quinn's `RttEstimator::new` sets `var = initial / 2`, and
  `pto_base` is `rtt + 4 × var`. Initial and Handshake add no `max_ack_delay` (`Connection::pto`). That gives
  **999 ms at 333 ms and 300 ms at 100**: the +1.0 s tail of S10 and the +1.001 s probe the swallow trace saw
  ([`../ARCHITECTURE.md`](../ARCHITECTURE.md) §The losing phase, removed). RFC 9002 §6.2.2 chose 333 ms to match TCP's
  1 s initial RTO.
* **The first sample replaces the assumption entirely.** `RttEstimator::update` sets `smoothed = latest`,
  `var = latest / 2` (RFC 9002 §5.3). So the assumption governs one thing only: the server's PTO on its first flight
  until the client's first ACK arrives. Pacing is untouched, because quinn's pacer bursts at least 10 packets
  (`MIN_BURST_SIZE`, "doesn't slow down the handshake"), more than the flight's 2–4 datagrams.
* **Where it decides the time.**
  * *The datagram that carries the server's Initial is lost* (probability ≈ the downlink loss): the client cannot
    decrypt the rest, so no ACK comes back. quinn does not use the client's repeated Initial to resend early (RFC 9002
    §6.2.3 makes this a MAY). Chrome repeats at +300 ms and "quinn answers none" (the swallow trace). The server's
    PTO is the only clock, and 100 ms saves **3 × 233 = 699 ms** on each such open.
  * *The client's ClientHello is lost:* the client's own PTO decides, not ours. Chromium's dedicated WebTransport client
    builds its config with `InitializeQuicConfig` and never calls `ConfigureInitialRttEstimate`, so it runs at
    `kInitialRttMs = 100`, a 300 ms PTO (quiche's `kPtoMultiplierWithoutRttSamples = 3`). neqo's default is the same
    100 ms ("Defined in -recovery 6.2 as 333ms but using lower value"). The lab's quinn client waits 999 ms, so in S10
    about 1 % of opens kept a 1 s wait in every arm.
  * *The client's ACK and Finished are lost:* the client already has a sample. Its PTO, about 3 RTT, resends the
    Handshake flight before either server arm fires at 80 ms.
* **The amplification limit caps the probe.** Before the client's address is validated, the server sends at most
  3 × what it received (RFC 9000 §8.1). If it cannot send at all, quinn disarms the PTO
  (`set_loss_detection_timer`). The development certificate's flight is 1 338 B in 2 datagrams; the ECDSA chain's is
  2 810 B in 4 ([`../ARCHITECTURE.md`](../ARCHITECTURE.md) §What production adds). Against a single-datagram ClientHello
  of ~1 250 B (Chromium; not traced here), that is ~3 750 B, so a whole repeated flight fits for the development
  certificate and not for the ECDSA chain. The chain's probe then waits for the client's own repeat, which raises the
  budget. Whether that costs anything at 100 ms is untraced, because Chrome's repeat leaves at the same +300 ms.
* **Chromium's own hint does not reach us.** Over plain HTTP/3, Chromium sends a cached smoothed RTT (or 1 200 ms on
  2G, 400 ms on 3G) in Google's `initial_round_trip_time` transport parameter, `0x3127`. A quiche server adopts it,
  clamped to 10 ms – 1 s and untrusted. quinn ignores unknown parameters, and the WebTransport client does not send
  it anyway: there is no hint to read.

#### What a 100 ms assumption costs on a slower link

If the handshake round trip exceeds ~300 ms, the 100 ms server probes before the ACK can arrive. A spurious probe:

* **Bytes:** it repeats data of the oldest in-flight packet per space (`maybe_queue_probe`), with the probe-every-space
  patch in every space. That is at most one flight (1.3–2.8 KB) per backoff round, within the amplification budget:
  probes at +300 ms and +900 ms on a 1 s path.
* **The controller:** a PTO is not a congestion event in quinn. The originals are acknowledged, and duplicates still
  in flight when Initial and Handshake keys are discarded leave bytes-in-flight without being declared lost (RFC 9002
  §6.2.2). The first RTT sample comes from the original's ACK, which leaves first, so it is not shortened. Derived,
  not traced.
* **Time:** none expected, since the original was not lost.

How often a target link is that slow:

* Google's 2017 fleet saw **> 20 % of connections with a minimum RTT over 150 ms and 10 % over 300 ms**, and a mean
  minimum of 38 ms in South Korea, 50 ms in the USA and 188 ms in India (SIGCOMM 2017, Fig. 8, Table 3). A minimum
  RTT is a lower bound on the handshake's.
* On this rig's phone profiles, an idle LTE or Wi-Fi link sits at 30–70 ms. A loaded one (LTE-loaded, 731 ms of queue,
  *Link profiles close to a phone*) is past 300 ms on every cold open made beside other traffic.
* The radio's idle-to-connected promotion (190–396 ms on 4G by report, §9 item 4) delays the ClientHello, not the
  server's flight, so it moves the client's PTO (Chrome's 300 ms), not ours.

**What deployed stacks choose:**

| initial RTT | stacks |
| --- | --- |
| 333 ms | quinn, ngtcp2, msquic (settable `InitialRttMs`), Cloudflare quiche, s2n-quic, lsquic |
| 250 ms | picoquic |
| 100 ms | Google's quiche and Chromium (`kInitialRttMs`), neqo |

quiche also seeds a server from the client's hint or from cached network parameters; none of those apply here. The
browsers already run 100 ms on their side, so a 100 ms server matches the clock the client uses on the same handshake.

**Alternatives, by size:**

1. **`--initial-rtt-ms 100`**: a flag that exists and is tested (`tuning.rs`).
2. **Answer a duplicate client Initial once with the unacknowledged flight** (RFC 9002 §6.2.3): a quinn-proto patch.
   It is clocked by the client's own PTO, so it is RTT-agnostic, and spurious only when the client's repeat is.
3. **A per-address cache of the last smoothed RTT** (RFC 9002 §6.2.2 "MAY"): state and a policy for phones that
   change address. Not proposed.

Measured, 1 is the smallest change that would be kept; 2 is the fallback if 1's slow-link cost shows.

#### Proposed row: IRTTMEASURE, with predictions and a rule

**Arms.** `series-server` unset (333 ms) against `--initial-rtt-ms 100`: the same binary and the same certificate,
with every other setting printed. Each cell runs twice: once on the development certificate, once on the ECDSA chain.
Arms alternate within every round (`lab/scripts/order.py`), and both readings are reported per §Protocol.

**Cells.**

* **A, the first flight lost:** `lab/scripts/swallow_cells.sh` drops exactly the server's first flight. 40, 80 and
  150 ms; headless Chromium 141, Firefox (`lab/firefox-dial` (removed; at `e0dd6d4fb`)) and `cold_open`; n = 20 a cell and arm.
* **B, random loss:** 1 % each way, 80 ms, Chromium and `cold_open`, ≥ 1 000 cold opens an arm. Report:
  * the share of opens whose server sent a probe before the first ACK (the server's `session path` line:
    `datagrams_tx` over the clean cell's);
  * those opens' session-ready time;
  * p50 / p95 / p99 with bootstrap intervals.
* **C, slow clean links:** 300, 400, 600 and 1 000 ms with no loss, plus the LTE-loaded profile; Chromium and
  `cold_open`; n = 20. Report:
  * server datagrams and bytes before the first ACK;
  * session-ready time;
  * `rtt_us` and `cwnd` at the session's end;
  * `congestion_events`.

**Predictions.**

* **P1 (A):** the 100 ms arm is ready 699 ± 50 ms sooner at every RTT and with every client, on both certificates.
* **P2 (B):** 0.6–1.5 % of opens wait for a server probe. Their wait falls from ≈ 1 000 ms + 1 RTT to ≈ 300 ms + 1 RTT,
  and the median moves ≤ 5 ms. S10's p95 gap (418 → 256 ms) is not explained by this model, so there is no
  prediction for it: report it.
* **P3 (C):**
  * ≤ 250 ms: no extra server datagram in either arm.
  * 400 and 600 ms: the 100 ms arm sends one probe round per open; the 333 ms arm sends none.
  * 1 000 ms and LTE-loaded: the 100 ms arm sends up to two rounds; the 333 ms arm sends ≤ one.
  * In every C cell: session-ready medians within ± 10 ms, `congestion_events` 0 in both arms, `cwnd` equal, and
    `rtt_us` within 10 % of the path's RTT.

**Rule.**

* **Adopt 100 ms as the server default** if all of these hold, in both readings:
  * P1 within ± 50 ms on every client;
  * in B, the median within ± 5 ms and the probe-waiting opens ≥ 500 ms sooner;
  * in C, no cell's median over + 10 ms and no congestion event in any visit.
* **If C fails:** keep 333 ms and queue alternative 2 as a quinn patch with this row's cells A and C.
* **If P1 fails on the ECDSA chain only:** the amplification budget is the clock. Trace it before choosing.

#### Measured: IRTTMEASURE, 2026-10-11

*Queue row 139*, run from the protocol and rule above only: [`lab/irtt`](https://github.com/dary-dc/wt-pacs/blob/e0dd6d4fbcba596f78ea97c604422b2615970308/lab/irtt/README.md), raw rows in
`lab/irtt/raw/` (removed; at `e0dd6d4fb`). One `series-server` binary (sha256 `5c29b21a…`), `cubic-restart` in both arms, the arms differing only
in `initial_rtt_ms=100`; quinn 0.11.11, quinn-proto 0.11.18, wtransport 0.7.2. The dev certificate (one P-256 leaf)
and an ECDSA chain (leaf and intermediate, 2 091 B). Chromium 141.0.7390.37 headless, Firefox 157.0.1 headless,
`cold_open`. A visit is its own relay (`--self-timing`) and tap; (client, arm) units Williams-ordered every round.
10 000 visits, 843 `VOID` (A 117 of 1 200, C 48 of 800, B 678 of 8 000); 305 Chromium dials returned no result
(146 and 159 by arm: a harness fault of the long-lived browser, fixed mid-B by restarting it), so a
cell's n is its complete pairs. Leads are 333 − 100, the median of round-paired differences, *strict* (neither visit
`VOID`) · *round-paired* (all).

**A, the first flight lost** (n = 10–20 pairs strict, 18–20 round-paired), ms the 100 ms arm is ready sooner:

| client | certificate | 40 ms | 80 ms | 150 ms |
| --- | --- | ---: | ---: | ---: |
| Chromium | dev · chain | +700 · +700 | +701 · +700 | +700 · +700 |
| `cold_open` | dev | +699 · +699 | +698 · +698 | +698 · +698 |
| `cold_open` | chain | **+739 · +739** | **+780 · +780** | **+850 · +850** |
| Firefox | dev | +697 · +697 | +695 · +697 | **+625 · +641** (497–751) |
| Firefox | chain | +696 · +696 | +703 · +700 | +690 · +686 |

`cold_open` on the chain gains 699 ms plus about one round trip: its 333 ms arm is ready at 1 208 / 1 408 / 1 759 ms
against 1 125 / 1 246 / 1 456 on the dev certificate, while its 100 ms arm costs the chain only the chain's bytes.
Firefox's 100 ms arm spreads 840–1 040 ms in that cell, against 604–898 at 80 ms.

**B, 1 % each way at 80 ms** (1 000 rounds; complete pairs 1 000 for `cold_open` and 855–884 for Chromium
round-paired, 819–848 and 727–742 strict). Medians, both readings: 164.9–167.2 ms in both arms, leads ±0.1 ms. A
server probe before the first ACK (the tap: a second round of server datagrams before the client's first reply) in
**0.80 % of `cold_open`'s opens in the 100 ms arm (8 of 1 000 a certificate) and in none of the 333 ms arm's, nor in
any Chromium open**. Those 16 opens were ready at 548 (dev) and 629 ms (chain) against 1 245 and 1 409 in the same
rounds' 333 ms arm. The tails, p99 [95 % bootstrap interval], round-paired:

| client | certificate | 333 ms | 100 ms | p95 333 · 100 |
| --- | --- | ---: | ---: | ---: |
| `cold_open` | dev | 1 170 [792–1 246] | 796 [742–1 165] | 327 · 261 |
| `cold_open` | chain | 1 165 [792–1 409] | 792 [657–1 165] | 420 · 420 |
| Chromium | dev | 471 [415–1 167] | 468 [416–470] | 329 · 330 |
| Chromium | chain | 471 [419–1 167] | 468 [419–469] | 331 · 330 |

The protocol's other count, `datagrams_tx` over the clean 80 ms cell's median, reads 96–100 % of `cold_open`'s opens in
both arms and 5–9 % of Chromium's: it counts every retransmission of the session, not a probe, and decides nothing.

**C, slow clean links and LTE-loaded** (n = 13–20 strict, 17–20 round-paired). Every 300–1 000 ms cell: leads within
±1 ms (the widest single pair −28 ms), 0 congestion events in every visit, `cwnd` 12 000 in both arms, `rtt_us` within
0.5 % of the path. Probe rounds before the first ACK, opens of 40 per arm, 333 · 100:

| client | 300 ms | 400 ms | 600 ms | 1 000 ms | LTE-loaded |
| --- | ---: | ---: | ---: | ---: | ---: |
| `cold_open` | 0 · 22 | 0 · 40 | 0 · 40 | 1 · 40 | 0 · 37 |
| Chromium | 0 · 0 | 0 · 0 | 38 · 40 | 40 · 40 | 0 · 1 |

No open had more than one probe round. Chromium's at 600 and 1 000 ms are in both arms: its own repeated Initial,
reaching the server before its first ACK, draws a second server flight. The clean 40, 80 and 150 ms cells had no
probe round in any open. LTE-loaded leads −12 to +11 ms (spread −1 302 to +2 633), with congestion events in **both
arms**: 9 of 80 visits in the 333 ms arm and 11 of 80 in the 100 ms arm, 17 events each; `cwnd` 12 000, `rtt_us`
497–574 ms on a 60 ms base (the loaded queue).

**Predictions.**

* **P1: held on Chromium (both certificates), on `cold_open` with the dev certificate and on Firefox but one cell;
  refuted on `cold_open` with the chain** (+739 to +850, outside ±50 at every RTT, ≈ 699 ms plus one round trip), and
  on Firefox with the dev certificate at 150 ms (+625 strict, +641 round-paired).
* **P2: held for `cold_open`, refuted for Chromium.** 0.80 % of `cold_open`'s opens waited for a server probe; their
  wait fell from 1 245–1 409 to 548–629 ms (≈ 1 000 + 1 RTT → ≈ 300 + 1 RTT, with the 165 ms handshake); medians
  moved ≤ 0.1 ms. No Chromium open waited for a server probe. S10's p95 gap does not appear: p95 ties in every cell
  but `cold_open` on the dev certificate (327 → 261); `cold_open`'s p99 falls 1 165–1 170 → 792–796.
* **P3:** ≤ 250 ms no extra datagram: **held**. 400 and 600 ms, one probe round in the 100 ms arm and none in 333:
  **held for `cold_open`** (40/40 against 0/40), **not for Chromium** (none at 400 ms in either arm; at 600 ms in both,
  by its own repeat). 1 000 ms and LTE-loaded, the 100 ms arm up to two rounds and 333 ≤ one: **held** (one at most).
  In every C cell medians within ±10 ms, no congestion event, `cwnd` equal, `rtt_us` within 10 %: **held on the slow
  links; refuted on LTE-loaded**, whose congestion events come in both arms and whose round-paired lead reads −12 ms
  (Chromium, dev certificate).

**The rule does not pass**: P1 is outside ±50 ms for `cold_open` on the ECDSA chain at every RTT and for Firefox on the
dev certificate at 150 ms, in both readings; and C's "no congestion event in any visit" fails on LTE-loaded, in both
arms. B's clauses hold. By the rule, a C failure keeps 333 ms and queues alternative 2 as a quinn patch; P1 fails on
the chain for one client and not only on the chain, so its tracing clause applies to `cold_open` alone, where the 333 ms
arm's extra round trip is the amplification budget's signature. Whether LTE-loaded's congestion events, which the 333 ms
arm meets as often (9 and 11 visits of 80), count against the 100 ms arm is the review's call. The default is unchanged by this row.


### Answering a repeated Initial, 2026-10-13

*Queue row INITIALREPLY (187). Theory: quinn-proto 0.11.18 read as carried here, and row 139's measurements above;
nothing built or timed. The protocol below is for a separate session given it and its rule only.*

**The question.** Does answering a client's repeated Initial with the unacknowledged server flight cut a lost first
flight's wait, with nothing sent on clean links? This is alternative 2 above.

**Today.** A client Initial that repeats CRYPTO data the server already has is not a duplicate packet: it has a new
packet number. `read_crypto` inserts its bytes as a no-op (`src/connection/mod.rs:2097`). `process_early_payload`
then only marks an immediate ACK (`:2736–2740`). That is the "second round of server datagrams" row 139 counted on
Chromium at 600 and 1 000 ms. The server's lost flight is resent only by its own PTO
(`on_loss_detection_timeout`, `:1658–1693`). The carried probe-every-space patch extends that PTO to every space with
data in flight. At the default 333 ms the PTO fires at 999 ms.

**The change.** On the server, while handshaking, at most once per connection: when an Initial brings no new CRYPTO
data and the server has Initial or Handshake data in flight, queue one probe in each space with data in flight. That
is `on_loss_detection_timeout`'s `loss_probes`, without `pto_count` or the timer. The probe goes out with the
immediate ACK already owed. RFC 9002 §6.2.3 allows it ("MAY … for a limited number of times per connection … earlier
than the PTO expiry, subject to the address validation limits").

**Predictions, by case:**

* **The server's first flight lost** (row 139's cell A). Chromium and neqo run a 100 ms initial RTT, so their PTO
  repeats the Initial at +300 ms (above). The reply leaves the moment that repeat lands. The client is then ready at
  about 300 ms + 1 RTT + the handshake, against today's 999 ms + 1 RTT: **+699 ± 50 ms on Chromium and Firefox,
  both certificates.** On the ECDSA chain the repeat itself lifts the amplification budget by 3 × its ≥ 1 200 B. So
  the whole 2 810 B flight fits, and the chain is predicted at +699 too, where the 100 ms arm's own probe waited for
  budget on `cold_open` (+739 to +850). For `cold_open` (a quinn client, 333 ms) the repeat comes at +999 ms, with the
  server's own PTO: **+0 ± 50.**
* **Random loss, 1 % each way** (cell B). The opens that today wait for a server PTO (0.8 % of `cold_open`'s, none of
  Chromium's in row 139) gain only where the client repeats first: Chromium and Firefox. Medians ± 1 ms.
* **Slow and clean** (cell C). Nothing is sent unless the client repeats. Chromium repeated in 0 of 40 opens at 300
  and 400 ms and in 38–40 of 40 at 600 and 1 000 ms. So no extra server datagram at ≤ 400 ms. *Corrected by
  INITIALMEASURE: read from the packets, Chromium repeats in nearly every open at 300 and 400 ms too; row 139's count
  took those repeats for ACKs.* At 600 and 1 000 ms,
  one spurious flight of 1.3–2.8 KB an open, answering a repeat that was itself spurious; `cold_open` at 1 000 ms
  only. No time change, no congestion event (a probe is not one in quinn, above), `cwnd` equal.
* **With the 100 ms arm** (alternative 1). The server's PTO (300 ms after its send) and the client's repeat (300 ms
  after its own, landing RTT/2 later) fire within one-way delay of each other. So for the browsers the reply adds
  **nothing over the 100 ms arm**: ± 50 ms in cell A.

**Net or a trade-off.** Against today it is predicted **net**: the browsers' lost first flight 0.7 s sooner. Nothing
is sent on links under ~400 ms, and only bytes on slower ones, where the client already sent a spurious repeat. Its
cost is code: a second carried patch to quinn-proto, with a unit test. **Against the 100 ms arm** it is predicted equal
for the browsers. It is better only where the 100 ms arm is weak: `cold_open` on the chain, a lab client, and the
probes the 100 ms arm sends `cold_open` on slow links. So it is the owner's fallback, as row 139 placed it, if the
owner declines the 100 ms default (an open owner call: row 139 left it to a review that has no row). Both together buy nothing more.

**Protocol, for a separate session (the measuring row):**

* **Build**, a lab flag `--reply-repeated-initial` (off by default), as the change above in a patch beside
  `patches/quinn-proto-0.11.19-probe-every-space.patch`, applied by `scripts/patch_crate.sh`. Its unit test must fail
  without it: a server whose first flight is dropped, then the client's repeated Initial. The server must resend its
  CRYPTO before its PTO, once, and a second repeat must draw only an ACK.
* **Arms:** today (333 ms), today again (A′), R (333 ms + the flag), H (`--initial-rtt-ms 100`), in
  `lab/scripts/order.py`'s order, both certificates. Every other setting is printed and equal.
* **Cells:** row 139's A (40, 80, 150 ms, the first flight swallowed; Chromium 141, Firefox 157, `cold_open`; n = 20),
  B (1 % each way at 80 ms, ≥ 1 000 opens an arm, Chromium and `cold_open`) and C (300, 400, 600, 1 000 ms and
  LTE-loaded). The same reports as row 139, plus server datagrams and bytes from the repeat to the first ACK. Both
  readings where `VOID`s occur.
* **Rule:**
  * **R is net against today** if, in both readings:
    * cell A puts R ahead by 699 ± 50 ms on Chromium and Firefox, both certificates;
    * no C cell has a server datagram beyond today's where the client sent no repeat;
    * every C and B median is within the A/A spread, with no congestion event beyond today's.
  * Then **R against H** goes to the owner with both readings. If R ties H on the browsers (± 50 ms in A), the choice
    is a setting against a carried patch, and this row recommends H unless the owner refuses H's slow-link probes.
  * If R misses cell A on a browser, the repeat is not the clock: say which client and close it.

#### Measured: INITIALMEASURE, 2026-10-14

*Queue row 189*, run from the protocol and rule above only: [`lab/irtt`](https://github.com/dary-dc/wt-pacs/blob/e0dd6d4fbcba596f78ea97c604422b2615970308/lab/irtt/README.md) `--row reply`, raw rows
in `lab/irtt/raw/reply-{a,b,c}.jsonl.gz` (removed; at `e0dd6d4fb`). The build is `5b5d68c3`: `patches/quinn-proto-0.11.18-reply-repeated-initial.patch`
behind `--reply-repeated-initial`, off by default, and two tests in `server/src/transport/server.rs` that fail with the
flag off, with the once-a-connection guard removed and with every CRYPTO frame counted as new. One `series-server`
binary (sha256 `336cb2c8…`) for all four arms, today (T), today again (A′), the reply (R) and `--initial-rtt-ms 100`
(H), each printing `initial_window=38400,congestion=cubic-restart` and its own lever alone; quinn 0.11.11, quinn-proto
0.11.18, wtransport 0.7.2; the same clients, certificates and pins as IRTTMEASURE. 20 000 visits, 1 843 `VOID`
(A 238 of 2 400, C 138 of 1 600, B 1 467 of 16 000), 703 dials with no result. A repeated Initial is now read from the
packets: the tap counts a client datagram holding only Initial packets, before the client's first datagram that holds
anything else (its reply to the server's flight), as a repeat. Leads are T − R, the median of round-paired differences,
*strict* · *round-paired*.

**A, the first flight lost** (n = 9–19 pairs strict, 16–20 round-paired), ms R is ready sooner than T:

| client | certificate | 40 ms | 80 ms | 150 ms |
| --- | --- | ---: | ---: | ---: |
| Chromium | dev | +699.5 · +699.7 | +700.9 · +701.0 | +700.5 · +700.4 |
| Chromium | chain | +700.3 · +700.3 | +700.7 · +700.7 | +700.5 · +700.4 |
| Firefox | dev | +691.0 · +695.0 | +678.0 · +673.0 | +699.5 · +692.5 |
| Firefox | chain | +670.0 · +664.0 | **+639.0 · +641.5** | +687.0 · +688.5 |
| `cold_open` | dev | +0.1 · −0.0 | +0.1 · +0.1 | +0.1 · +0.4 |
| `cold_open` | chain | +80.8 · +42.1 | +1.1 · +3.0 | +1.8 · +1.0 |

A/A (T − A′) medians are within ±0.7 ms on Chromium and `cold_open` and −9.0 to +7.5 on Firefox, whose single pairs
spread −83 to +59. H against R (H's ready − R's): Chromium −0.2 to +1.0 ms, Firefox −27.0 to +13.5, `cold_open`
−695 to −849 (H's own probe at 300 ms; R waits for `cold_open`'s repeat at 999 ms, beside today's PTO). From the repeat
to the client's reply the server sent a browser, median per open, 8–10 datagrams and 2.8–3.8 KB in T (an ACK per repeat, then
the PTO's flight) and 3–4 datagrams, 1.3–2.6 KB in R. Firefox's chain cell at 80 ms, traced in 5 more rounds with the
tap's log kept: its repeat reaches the server at 296–333 ms and its reply leaves at 379–418 ms under R, 1 082–1 087 ms
under T, so the wire gains 697 ms there too; Firefox then takes 350–480 ms more to `ready` under R and H, against
300–320 under T.

**B, 1 % each way at 80 ms** (1 000 rounds; complete quadruples 489–687 strict, 711–1 000 round-paired). Medians
164.7–167.1 ms in all four arms, T − R and T − A′ within ±0.1 ms in both readings; congestion events T · A′ · R
round-paired 39 · 38 · 36 (Chromium, chain), 24 · 23 · 26 (Chromium, dev), 124 · 129 · 130 and 73 · 74 · 73
(`cold_open`), `cwnd` 38 400 in all. The relay's seed is the round, so the same 8 rounds a certificate lose part of the
server's first flight in every arm: Chromium then repeats at once, and those opens were ready at **248–252 ms in R**,
1 166–1 174 in T and 467–471 in H; `cold_open` repeats at 999 ms in those rounds and ties T (1 245–1 414 ms) but in 2 of
8 chain rounds, while H probes first (548–636). Chromium's p99, round-paired, T · R · H: 532 · 414 · 468 (chain), 467 ·
415 · 467 (dev).

**C, slow clean links and LTE-loaded** (n = 8–18 strict, 16–20 round-paired). Every R median within the A/A pair's
spread in both readings (R leads −12.2 to +2.6 ms, A/A −10.5 to +6.4), 0 congestion events in every visit of every arm,
LTE-loaded included, `cwnd` 38 400 and `rtt_us` alike. In the 163 visits whose client sent no repeat (nearly all `cold_open`'s below
1 000 ms) R sent one server round before the client's reply in all 163, the same 2–5 datagrams as T and A′; H sent a
second round in 135 of them. **Chromium repeated in 18–20 of 20 visits of every C cell, 300 and 400 ms included**, and R
answered each with one flight, median 1.3 KB (chain) to 2.0 KB (dev) an open, which T and A′ do not send; H's probes
sent 1.9–6.6 KB.

**Predictions.**

* **Cell A: held on Chromium** (+699.5 to +701.0, both certificates, both readings); **on Firefox but one cell**: the
  chain at 80 ms, +639.0 · +641.5, outside 699 ± 50 by 8–10 ms in both readings, where H reads +651.5 · +635.0. The
  trace puts the shortfall after the handshake, in Firefox's own time to `ready`, not on the wire. `cold_open` +0 ± 50:
  held on dev, refuted on the chain at 40 ms (+80.8 strict, +42.1 round-paired).
* **Cell B: held.** Medians ±0.1 ms; the gain lands where the client repeats first, Chromium: 0.8 % of its opens,
  1 166 → 250 ms.
* **Cell C: "no extra server datagram at ≤ 400 ms": refuted** for Chromium, which repeats at 300 and 400 ms as at 600
  and 1 000 (its 300 ms probe fires as the flight lands; row 139's timing cut-off read those repeats as ACKs), so R
  sends one spurious flight a Chromium open on every slow link. No time change, no congestion event, `cwnd` equal:
  held.
* **R against H on the browsers: held**, ± 50 ms in every A cell.

**The rule does not pass**: its first clause asks 699 ± 50 on Firefox on both certificates, and the chain at 80 ms is
+639 · +641.5 in both readings. B's and C's clauses hold: medians within the A/A spread, no congestion event beyond
today's, no server datagram beyond today's where the client sent no repeat. By the rule's last line the row closes on
Firefox. The trace says the repeat *is* Firefox's clock (on the wire it gains 697 ms, as Chromium's does); the miss is
Firefox's variable time from its reply to `ready`, which H's arm meets alike. The flag stays in the build, off by
default. Two readings are for the owner: against H, R ties the browsers in A and loses `cold_open` by 0.7–0.85 s; in
B it is 220 ms ahead of H on the 0.8 % of Chromium opens that lose part of the first flight.

*The owner's reading, 2026-10-14:* H over R — the same browser gain from a setting, not a carried quinn-proto patch.
Proposed, not merged: draft #41 (`7b4519c5`) makes 100 ms the default and removes R's flag, patch and tests; its test
dials with the first flight swallowed and fails at quinn's 333 ms. Until the owner adopts it the server keeps quinn's
333 ms and R stays a flag, off by default; `git cherry-pick 7b4519c5` restores the proposal. The A/A caveat stands: R's cells A and C ran every
arm at a 38 400-byte initial window, against today's 12 000; IRTTMEASURE's H ran at 12 000.

### After a blink, 2026-09-19

*Queue row W3.* [`../../lab/scripts/blink_cells.sh`](../../lab/scripts/blink_cells.sh), five rounds a cell,
variants interleaved within every round, on the slow-start exit's link: 80 ms, 20 Mbit, a 1 500-packet queue, a fill of
40 × 64 KB. `wins` counts rounds beaten against Cubic.

**The window says where the time goes.** Sampled every 50 ms from the server's path telemetry, a 1 s
blink fired as the fill is requested: the session holds the 12 000 B initial window through the
outage, takes one congestion event, drops to **8 400 B — 0.7 × 12 000 — and opens by one MTU every
second round trip**, a measured 0.51 packets per round trip for 3.4 s. It never re-enters slow
start, and the fill takes 7 659 ms where a clean one takes 1 440. The cost is regrowth from a window
that was tiny when the blink hit, so **the blink's position prices it, not its length**.

| the blink | Cubic | Cubic + restart | wins | BBR |
| --- | ---: | ---: | ---: | ---: |
| none | 1 440 | 1 437 | 2/5 | **1 222** |
| 500 ms, at the fill's start | 6 915 | **2 116** | 5/5 | **1 897** |
| 1 s, at the fill's start | 7 659 | **2 891** | 5/5 | **2 802** |
| 2 s, at the fill's start | 9 326 | **4 409** | 5/5 | **4 352** |
| 1 s, at frame 20 of 40 | 2 444 | 2 175 | 2/5 | 2 880 |
| 1 s, at frame 36 of 40 | 1 445 | 1 441 | 3/5 | 1 230 |

**A blink is expensive only in a fill's first round trips**: +5.5 to +7.9 s at the start, +1.0 s at
frame 20, nothing measurable at frame 36 (where the remaining bytes already sit in the relay's
queue, which a blackout does not drop).

**Restarting slow start after a silence is worth about five seconds.**
`server/src/transport/restart.rs` is `--congestion cubic-restart`: a wrapper over the public
`Controller` trait that, when a congestion event's lost packets all predate a silence of four round
trips, replaces the inner Cubic with a fresh one — quinn's only way back into slow start. It takes
**4.8 to 4.9 s off every start-of-fill row, 5/5**. It is the default since 2026-10-02 (the restart sized, below). Its first form
compared only the two most recent acknowledgements and missed the 500 ms outage, because quinn
declares the loss an acknowledgement or two *after* the one that ended the silence; the silence is
now remembered until a congestion event spends it, and measured against the RTT estimate from
*before* it.

**BBR through the same blink** beats Cubic 5/5 at the fill's start and is **worse** mid-fill (0/5).
Across every blink cell the three variants send within 1 % of each other and lose the same.

**A blink across an ask costs ~2 s and the restart does not help.** One 250 KB ask on a warmed
session, the blink fired as it goes out: Cubic 2 099 ms, restart 2 312 (1/5), BBR **1 859** (5/5),
against 195 clean. A warmed window has no regrowth to save; what is left is the client's own request
retransmitted through the outage.

**The misfire check.** At 1 % loss with no blackout the restart first read 4 387 ms against Cubic's
10 774, 3/5, with a four-fold spread: the detector firing where a whole flight went missing. *Sized
below: no misfire at 0.1–1 % loss; the spread was five rounds' noise.* A blink is a *slow-start*
problem: large at the start of a session or a fill, nothing to win anywhere else.

**A blackout that holds instead of dropping costs the outage and nothing else (queue row N2).**
`link_impair.py` dropped both directions through a blackout, where a radio's link layer usually
buffers and delivers late. `--blackout-mode hold` freezes each direction's rate clock instead;
`radio_link_cells.sh outage`, five rounds interleaved, fill ms against a 1 445 ms undisturbed fill:
Cubic held **1 943 / 2 475 / 3 449** against dropped 6 984 / 7 727 / 8 920 at 0.5 / 1 / 2 s, BBR
held 1 822 / 2 371 / 3 392 against 1 970 / 2 720 / 4 362; holding wins 5/5 in all six cells. Held,
there is **no congestion event and no lost datagram**, and the fill is the undisturbed fill plus the
outage to within 30 ms. Every number above it — the regrowth, the threshold that does nothing, the
restart's win — belongs to the dropping model. **A predicted second-blink penalty is refuted**:
held, a second 1 s blink three seconds or 200 ms after the first costs its own length (+1 003 / +1
097 ms), with zero congestion events. **Which model a radio follows is unverified** — no primary
source for the link layer's discard timer was found — and it decides whether the outage work has a
target at all.

**The restart sized, 2026-10-02** (queue row W5b, `60e0a63`, `f8fc7de`). `blink_cells.sh w5b`: the same link
and fill, Gilbert–Elliott loss at 0.1, 0.3 and 1 %, a 0.5 or 2 s blink at the fill's start held or
dropped, 15 rounds Williams-ordered, `--self-timing` (76 of 675 runs `VOID`); the next ask is one
64 KB frame right after the fill. Paired leads against Cubic, the restart with its idle fix:

| cell | Cubic fill ms | `cubic-restart` | wins | next ask |
| --- | ---: | ---: | ---: | ---: |
| no blink, 0.1 / 0.3 / 1 % | 1 438 / 1 438 / 2 162 | −0.5 / −1.2 / +4.7 | 6/12, 8/14, 5/11 | tie |
| 0.5 s held, 0.1 / 0.3 / 1 % | 1 925 / 1 929 / 2 122 | −0.8 / −4.7 / −21.1 | 7/11, 9/14, 7/13 | tie |
| 2 s held, 0.1 / 0.3 / 1 % | 3 494 / 3 497 / 3 632 | +4.8 / +0.3 / −18.5 | 5/11, 7/15, 7/12 | tie |
| **0.5 s dropped**, 0.1 / 0.3 / 1 % | 6 839 / 7 422 / 8 244 | **−4 694 / −5 289 / −6 164** | 9/9, 13/13, 6/6 | −57 to −61 |
| **2 s dropped**, 0.1 / 0.3 / 1 % | 8 871 / 10 264 / 10 990 | **−4 551 / −6 166 / −6 608** | 12/12, 11/11, 9/11 | −12 to −72 |

**The restart keeps its whole win under loss and costs nothing without a blink**: 4.6–6.6 s off every
dropped blink, the next ask back to the clean 109 ms where Cubic's is 121–184, and within 21 ms of
Cubic with no blink or a held one. The fix — the gap measured from the first send after nothing was in
flight (two tests, two mutants caught) — took the slowed-link silence's misfire from +491.5 to −1.4 ms without touching
the win. **`cubic-restart` became the default controller 2026-10-02**; the idle restart, never
resolvably ahead (+96 to +120 ms behind a dropped 0.5 s blink at 0.3–1 %), is retired. Whether a radio
drops or holds through an outage still decides whether the restart has a target at all.

### The fill's order, 2026-09-19

*Queue row O1.* A fill asked coarse to fine — every 8th frame, then every 4th, then every 2nd, then the rest
— against sequential, each frame asked once at the same depth. `lab/scripts/fill_order_cells.sh`,
200 frames of 64 KB, depth 4, variants interleaved with the order reversed every round. Every 8th frame
is in hand at **1 043 ms against 5 688** at 80 ms / 20 Mbit (n = 3; fill 5 826 against 6 032), and
at 27 against 183 ms on loopback with every frame a miss (n = 12; fill 189 against 190).

**Time-to-scrubbable moves 5.5× and the fill moves by nothing.** Under `--force-pool-reads` the
permuted order costs the read path 0.3 %, warm 1.9 % — a stride of eight moves the read head half a
megabyte, nothing to an NVMe, something to a spinning disk or a cold object store. **No server
change**: ask order is already the client's priority, and what the order should be depends on what
the viewer does with a partly-filled series.

### Firefox's dial on a slow link, 2026-10-09

**Firefox 157 never got a session through a 5 Mbit/s link, and lost most at 10–20: the server's
early SETTINGS were ours to fix** ([`../../lab/firefox-dial/README.md`](https://github.com/dary-dc/wt-pacs/blob/e0dd6d4fbcba596f78ea97c604422b2615970308/lab/firefox-dial/README.md)).
Firefox's ClientHello is 1 841 B and spans two Initial datagrams (a post-quantum key share); Chromium
141's fits its first. The server starts its HTTP/3 driver on the connection's first datagram so SETTINGS
leave with the handshake flight ([`../ARCHITECTURE.md`](../ARCHITECTURE.md) §Early SETTINGS); when the
second datagram arrives after the driver has asked to open its control stream, the stream budget is
still 0, and quinn-proto 0.11.18 raises it from the client's transport parameters (`StreamsState::set_params`)
without the event that wakes `open_uni`. The QUIC handshake completes, the server never writes SETTINGS,
Firefox holds its CONNECT for them, and the downloader's 5 s deadline closes the dial. A slower link spaces
the two datagrams further apart, hence the rate dependence. **Fix:** the driver starts once the
ClientHello is whole (`Connecting::handshake_data`), in
[`../../patches/wtransport-0.7.2-settings-in-handshake.patch`](../../patches/wtransport-0.7.2-settings-in-handshake.patch);
`a_client_hello_in_two_datagrams_still_gets_its_session` fails without it. Firefox's bare dial, 20 ms
each way, a 200-packet queue, 30 rounds, (link × build) Williams-ordered:

| link | settled, before | settled, after | median, after |
| --- | --: | --: | --: |
| 5 Mbit/s | 0/30 | **30/30** | 197 ms |
| 10 Mbit/s | 4/30 | **30/30** | 190 ms |
| 20 Mbit/s | 12/30 | **30/30** | 183 ms |
| 50 Mbit/s | 21/30 | **30/30** | 200 ms |

Not the relay, not the browser: the server's trace shows every client datagram and a completed
handshake, and Firefox waits for SETTINGS before an extended CONNECT as RFC 9220 §3 requires. The missing
wake is quinn-proto's and is not reported upstream from here; the product no longer depends on it. The
Firefox visits that never dialled in [`../../lab/av1/delivery/total-time`](../../lab/av1/delivery/total-time/README.md)
and [`../../lab/av1/delivery/grey-420`](../../lab/av1/delivery/grey-420/README.md) were this.

### Firefox's 6 s stall: the half-RTT flight, 2026-10-14

**Ours, and fixed: Firefox dropped the fifth datagram of the server's half-RTT flight, and its loss held the fill
near the initial window for seconds** (AV1 queue row 203). Row 182 saw Firefox 157's last byte come 7.4–8.4 s after
the fill's issue in 9 of 240 visits, against 1.2–2.5 s otherwise ([`link-conditions.md`](link-conditions.md)
§Re-measured, *FASTCLOCK*). Reproduced on the same rig (Firefox 157.0.1, `dbt10_ea1141` HTJ2K, 50 and 103 Mbit/s,
23 ms each way, 1×): 2 of 17 visits, then 3 of 23 with quinn's packet trace on.

**What the server saw.** Its controller trace (`--cc-trace`) shows one congestion event ~95 ms in: 47 bytes lost,
the window cut from its initial 12 000 B to 8 400 and slow start over. Cubic then grows from there, ~1 packet a round
trip at first: the window was 175 kB after 8.5 s, against a 600 kB bandwidth-delay product at 103 Mbit/s, and the
13.6 MB fill took 8.4 s instead of 1.4. The first frame is already ~1 s late, so it is a crawl from the start, not a
pause before the last byte. No other packet was lost, and the relay forwarded every one.

**The lost packet.** quinn's trace (`RUST_LOG=quinn_proto=trace`) shows the half-RTT flight that follows the
handshake: packet 0 with seven NEW_CONNECTION_IDs, then the HTTP/3 control stream in four packets of 1, 1, 1 and 22
bytes: its stream type, the SETTINGS frame's type and length, its payload. Firefox acknowledged 0–3 and never 4.
neqo v0.31.1 (`965bea0`, Firefox 157's) keeps at most four datagrams it cannot decrypt yet and drops the rest
(`SavedDatagrams::CAPACITY`, `neqo-transport/src/saved.rs:30`, "not saving" from `:52`); these arrive before
Firefox can decrypt 1-RTT packets. The fifth is gone, and quinn declares it lost by its time threshold, a congestion
event at a window nothing can have overflowed.

**Why only sometimes, and why ours.** `patches/wtransport-0.7.2-settings-in-handshake.patch` sends the control
stream in the half-RTT ([§ Firefox's dial on a slow link](#firefoxs-dial-on-a-slow-link-2026-10-09)), and wtransport
0.7.2 writes it in four pieces. They leave as one packet when the writes finish before quinn's connection driver runs,
and as four when the driver runs beside the writer. In the traced run 20 visits sent the flight in one or two
datagrams and none stalled; 3 sent five, and all 3 stalled. Chromium 141 never showed it in row 182. Not measured:
whether Chromium keeps more undecryptable datagrams, and why Firefox cannot decrypt them on arrival.

**Fix.** The patch writes the control stream's header and SETTINGS in one write (`upgrade_with_frame`, wtransport's
`driver/streams/mod.rs`), so the half-RTT flight is at most two datagrams. Same bytes, same order, one STREAM frame.
`the_half_rtt_flight_fits_what_a_client_keeps_undecrypted` dials 40 times through a relay that holds the client's
second ClientHello datagram 3.4 ms, as Firefox's arrived here, and fails if any first flight carries 1-RTT packets in
more than two datagrams. Mutated: the unfixed patch fails it 5 of 5 runs (flights of 3 to 5), and a yield between the
header and SETTINGS 3 of 3; with the fix it passed 15 of 15. Without the 3.4 ms gap the unfixed patch passed 10 of 10,
so the gap is what lets the driver run beside the writer here.

**Measured after.** Firefox 157.0.1, the same cells, 20 rounds, the two builds and the two links in `lab/scripts/order.py`'s
order each round, nothing else running; the builds differ in the patch alone. **Stalls (the first congestion event at
the initial window): unfixed 1 of 40, fixed 0 of 40**; with the earlier runs, unfixed 6 of 80 (17 untraced, 23 traced,
40 here) and fixed 0 of 80 (40 traced, 40 here; Fisher's exact p ≈ 0.03). Last byte, median: 2 471 and 2 468 ms at
50 Mbit/s, 1 426 and 1 420 at 103, unfixed and fixed; the unfixed stall took 8 418. 1 920 / 1 920 frames exact, 16
visits `VOID`. In every fixed visit the control stream left as one 25-byte STREAM frame, and no fixed visit lost a
packet before the slow-start exit (its first loss at packet 256 or later). Not claimed: the A/B's other early
cuts (a first congestion event before 400 ms at a window of 365–394 kB, 12 unfixed and 4 fixed visits) are not this
mechanism, and their difference is untested.

**Seen and not explained.** Firefox opens two QUIC connections per visit; one carries ~7 kB and no session. Both
browsers' fills lose packets at the slow-start exit (120–460 a visit by quinn's count) that the relay's counters never
show, with no UDP receive or backlog drop counted by the kernel; they come in every visit and both arms alike.

### Will a browser update break the server? Drafts and `reset_stream_at`, 2026-10-11

**Not the next releases: every shipping and preview Chromium and Firefox build dials today's server on draft-02, and
the two moves under way fall back to draft-07, which the server also offers and Chromium has dialled exact. The risks
are a browser dropping draft-07 too, and Safari, whose draft could not be read or run here.** Read from each engine's
source at the commit its channel ships, then measured with
[`../../scripts/wtcompat.py`](../../scripts/wtcompat.py): each browser dials the server through a recording relay,
asks for frame 0 and checks its codestream against the source file's bytes, and the dial is decrypted from the browser's
TLS key log ([`../../scripts/quic_peek.py`](../../scripts/quic_peek.py), RFC 9001 §5, its Appendix A vectors pass) to read
both sides' SETTINGS and transport parameters.

**What the server speaks.** wtransport 0.7.2 sends `SETTINGS_ENABLE_WEBTRANSPORT` (`0x2b603742`, draft-02) = 1 and
`WEBTRANSPORT_MAX_SESSIONS` (`0xc671706a`, draft-07) = 1, `H3_DATAGRAM` (`0x33`), `ENABLE_CONNECT_PROTOCOL`; so a client
may negotiate either draft. It ignores the client's SETTINGS, ignores an unknown transport parameter (RFC 9000 §7.4.2),
and refuses a CONNECT whose `:protocol` is not `webtransport` (`wtransport-proto` `session.rs`). quinn-proto 0.11.18 has
no `reset_stream_at`; neither has quinn's `main` (`38b9f52`, 2026-10-08), nor wtransport's `master` (`b16674e`) a newer
draft.

**What each engine speaks,** measured 2026-10-11 (one dial each, frame 0 exact in every row; `wtcompat.py --fetch`):

| browser | source read | offers | `reset_stream_at` (TP) | negotiated |
| --- | --- | --- | --- | --- |
| Chrome for Testing 155.0.8059.39 (stable), 156.0.8078.12 (beta), 157.0.8097.0 (canary); Chromium 141 | quiche `0b2bc13`, `a162819`, `541aa2a` per each channel's `DEPS`; `net/quic/dedicated_web_transport_http3_client.cc` | draft-02; draft-07 behind `EnableWebTransportDraft07`, disabled by default in all three, absent from the field-trial testing config | not offered: quiche knows it (`0x17f7586d2cb571`, frame `0x24`) but only `SetReliableStreamReset(false)` is called outside tests | draft-02 (Chrome's net log agrees: `webtransport_http3_version` draft-02) |
| the same canary with `--enable-features=EnableWebTransportDraft07` | as above | draft-02, draft-07 | not offered | **draft-07, frame exact, 3/3 by net log** |
| Firefox 157.0.1 (release) | neqo v0.31.1 (`965bea0`) | draft-02 only (`0x2b603742`) | offered (`0x1d`), not required of the server | draft-02 |
| Firefox 160.0a1 (nightly, build 20261010192814); 158 (release branch) and 159 (beta) carry v0.31.1 and v0.32.0 | neqo v0.32.0 (`28cacc8`) | draft-02 only | offered, not required | draft-02 |
| Safari 26.4 and later | WebKit `56118d9`: the protocol is Apple's Network.framework, closed | not readable; WebKit sets `wt-available-protocols` and the initial stream limits, names from draft-13 on | not readable | **not measured**: no WebKit runs in a container ([`../CLIENTS.md`](../CLIENTS.md) §On WebKit) |

**Where each engine is going.** The IETF draft is at -16 (2026-07-06, in WG last call): the server sends
`SETTINGS_WT_ENABLED` (`0x2c7cf000`, a codepoint per draft until the RFC, §7.1), the CONNECT carries `:protocol:
webtransport-h3`, and *both* ends must offer an empty `reset_stream_at` (`0x1d`, draft-ietf-quic-reliable-stream-reset-11,
frame `0x24`). *Chromium:* no change between stable and canary, and no public date found (Chromium's tracker not
searched). *Firefox:* neqo's branch `users/jesup/ietf_draft_15_support` (`c3d983e`, 2026-09-03, 42 commits not on
`main`) speaks draft-15, accepts draft-07, and stops recognising draft-02 by design (its test
`legacy_draft02_webtransport_setting_is_not_recognised`); Bugzilla 1981483 (the meta, no milestone) and 2033974 say
the same. Against today's server it would negotiate draft-07 on the `0xc671706a` the server already sends — the path the
flagged canary row exercised. *A near miss already happened:* neqo v0.31.0 (#3756) made the *peer's* `reset_stream_at`
a requirement for WebTransport; it failed every WebTransport platform test, its Firefox uplift was backed out (Bugzilla
2065405), and v0.31.1 (`5bbaf9b`, #3918) went back to tolerating a peer without it. A release with that requirement
would refuse this server, since quinn cannot offer the parameter.

**The check.** `scripts/wtcompat.py --fetch DIR` fetches the newest Chrome for Testing stable, beta and canary and Firefox
release and nightly (Firefox against Mozilla's published SHA-256s; Chrome's printed), dials from each, and exits 1 when a
dial or frame 0 fails, when the key log does not decrypt the dial, or when the drafts, SETTINGS or `reset_stream_at` that
either side offers, or the draft negotiated, differ from [`../../scripts/wtcompat.json`](../../scripts/wtcompat.json).
`NAME=BINARY` arguments dial named builds; `--flags NAME=...` passes a browser arguments. About 3 min for five browsers,
by hand or on a schedule. Mutated: Chromium with draft-07 enabled, an expectation without Firefox's `reset_stream_at`, frame
1's bytes in place of frame 0's, and a wrong Initial salt each fail it, by name; the five builds above pass.

**The captures also answer §9 item 1's side question.** `min_ack_delay`: the server offers it at `0xff04de1b` (1 000 µs),
Firefox at `0xff02de1a` (1 000 µs), an older draft's codepoint, and Chromium not at all, so no browser here negotiates
ACK frequency with the server ([`../CLIENTS.md`](../CLIENTS.md) §ACK frequency, by browser). `max_udp_payload_size`:
Chromium 1 472, the server 1 472, Firefox none (the default, 65 527).

**Proposed, not built: what following draft-15 or later needs.** (1) quinn-proto: `reset_stream_at`, the transport
parameter and the frame, sent for a uni stream reset after its header so the header still arrives — the change that
matters, since a browser that requires it of the server cannot be met any other way. (2) wtransport: send
`0x2c7cf000`, read the client's draft codepoints and keep the highest shared per connection, accept `webtransport-h3`
when draft-15 is chosen; keep `0x2b603742` and `0xc671706a` beside them while any browser needs them. (3) Leave the
per-session flow-control SETTINGS (`0x2b61`, `0x2b64`, `0x2b65`) unsent, so only quinn's windows bound a session (§9
item 1). Each is upstream work in quinn and wtransport, or a patch here in the shape of `patches/`. Not measured: the
draft-07 path's stream resets, datagrams and session close, beyond one dial and one frame.

---

## 4 · CPU per byte: segments per `sendmsg`, a profile-guided build, one copy fewer

**Why.** A 250 KB frame cost about 340 µs of CPU under load — ~2 µs per 1 452-byte datagram, over
AES-GCM, quinn's packet assembly, four copies of every byte (page cache → buffer → quinn → packet →
kernel) and the kernel's per-segment work. quinn sends at most 10 datagrams per `sendmsg`. None of
this is a lever a lossy link cares about; every item is **sessions per core**, the target's
constraint at thousands of viewers.

**Four candidates, one interleaved A/B** (server on two cores, driver on the other two, one client
socket per session, six repeats paired): the MTU-derived GSO cap −16 to −21 % CPU per
ask, 6/6, in every cell above 100 B; PGO −9 to −26 %; the pooled hand-off 0 to −10 %; **mimalloc
ties or loses everywhere but the 100-byte cell and is not taken.** The three kept are independent
mechanisms.

**What each is.**

- **The GSO cap** — `patches/quinn-0.11.11-mtu-gso.patch`, applied at build time to the crates.io
  tarball (`scripts/patch_crate.sh quinn`, `patched/quinn`): segments per `sendmsg` are
  `min(platform, 65527 / mtu, 24)` — the MTU term alone is **45 at 1 452 bytes, 44 at 1 472** (an earlier
  write-up said 44 at 1 452), the ceiling it was measured with below — and the driver may emit 64 datagrams per
  poll instead of 20. quinn 0.11.11 and upstream
  `main` hard-code 10 with no `TransportConfig` knob (quinn-rs/quinn#2189, the shape that would
  remove the patch). Never raise the cap from `max_gso_segments()` alone: over 65 527 bytes returns
  `EINVAL` and `quinn-udp` disables offload for that socket permanently. **The default build since 2026-10-14**
  (queue row 192, the owner's yes to FASTCLOCK's rule): `quinn = { path = "patched/quinn" }` under
  `[patch.crates-io]`, the ceiling 24 — 45 cost the depth-1 tail below, 24 none in FASTCLOCK's cells
  ([`link-conditions.md`](link-conditions.md) §Re-measured, *FASTCLOCK*). `server/tests/gso_cap.rs` fails unless
  the default build batches exactly 24 (stock quinn: 10; the ceiling at 64: 45); the gate runs
  `scripts/patch_crate.sh quinn --check`. A stock-quinn arm is this tree with that `quinn` line removed. What
  still carries the patch: quinn has no knob for it (quinn-rs/quinn#2189). Refresh: bump the version in
  `scripts/patch_crate.sh` and `patched/quinn/Cargo.toml`, retarget the hunks, `--check`.
- **PGO** — `scripts/pgo_build.sh` instruments, trains on the cells this section measures, and
  rebuilds. A profile is bound to its source, so the script runs per release build and
  `cargo build --release` stays the plain build; a stale profile is worse than none. It doubles the
  release build.
- **The pooled hand-off** — `media/frame_pool.rs`: both readers hand the frame off as `Bytes` over
  their own buffer and take the next from a pool; `Link` gives quinn head and body with
  `write_all_chunks`, and the buffer returns when quinn drops it after acknowledgement. One copy of
  four gone. The pool is shared, not thread-local, because a work-stealing runtime does not promise
  a buffer returns to the thread that read it; a thread-local variant measured a tie on every column
  (0.1–0.8 %, 2–3/6), so the shared shape buys the invariant, not speed.

**First measured 2026-09-18, after one false alarm.** The first check on the stock multi-thread
runtime read −38 % throughput: the revert of §6 had left `#[tokio::main(flavor = "current_thread")]`,
so every variant was single-threaded — CPU per ask down, context switches down, throughput down reads
like lock contention and is equally what one worker looks like. Restored, six repeats paired, all
6/6: sixteen sessions at depth 4 +13.5 % asks/s at 250 KB and +23.2 % at 32 KB, a 250 KB fill
+73.9 %, one session at depth 1 p50 −32.5 % and −6.9 %. Over 24 cells of depth × sessions
(`lab/scripts/depth_session_matrix.sh`) CPU per ask fell in all 24, 6/6 each, by −5.9 to −45.3 %;
**one cell was materially worse, 250 KB at depth 1 with four sessions: p99 2.2 → 27.8 ms**, a probe
timeout (`srtt + 4·rttvar` plus the peer's 25 ms `max_ack_delay`), and the GSO cap is the whole of it
— the frame's size against the client's 212 KB receive queue, not the session count (§5 *Why a drop takes the tail*).

**Re-checked on this tree, 2026-09-23.** Four release binaries of the same source — `base` (before
the merge), `pool` (the hand-off, the default build), `gso` (`pool` + the patch), `pgo` (`gso`
through the script) — in one `lab/scripts/runtime_ab.sh` run, server on cores 0–1 and driver on 2–3
of a 4-core laptop shared with other jobs, loopback, six repeats reversed every repeat,
paired against `base`:

| cell | `pool` | `gso` | `pgo` | CPU per ask, `pool` · `gso` · `pgo` |
| ---- | -----: | ----: | ----: | ---: |
| 250 KB, 16 sessions, depth 4 — asks/s | +7.4 % (6/6) | **+25.8 % (6/6)** | +27.8 % (6/6) | −7.7 · −16.9 · −19.6 % (6/6) |
| 32 KB, 16 sessions, depth 4 — asks/s | +2.3 % (4/6) | **+26.8 % (6/6)** | +41.8 % (6/6) | −6.0 · −23.3 · −32.0 % (6/6) |
| 250 KB, 4 sessions, depth 1 — **p99** | −3.1 % (4/6) | **+1 390 %, 1.9 → 27.5 ms (0/6)** | +1 380 % (0/6) | −3.2 · −7.3 · −19.6 % |
| 250 KB, 1 session, depth 1 — p50 | −4.6 % (5/6) | −15.5 % (5/6) | −19.1 % (5/6) | −5.8 · −35.7 · −42.5 % |
| 32 KB, 1 session, depth 1 — p50 | −2.3 % (5/6) | −4.3 % (6/6) | −8.1 % (6/6) | −3.0 · −28.8 · −37.4 % |
| 250 KB fill, 80 frames — asks/s | +7.9 % (6/6) | +27.5 % (6/6) | +34.2 % (5/6) | −6.5 · −25.8 · −33.0 % (6/6) |

The pooled hand-off holds in every cell with nothing against it, so it is the send path. The GSO cap
holds its win **and its regression reproduces**, to within 1 % of 2026-09-18, so it was an opt-in (*since
2026-10-14 the default at a ceiling of 24, which FASTCLOCK measured without the regression; above*).
PGO re-run **without** the cap (`base` · `pool` · `pgo`, same rig, n = 6): CPU per ask against
`base`, the hand-off included, −13.4 to −19.6 % in every cell and the four-session depth-1 p99
**−11.8 % (5/6)** — no cell against. The host saturates at the two server cores in the depth-4 and
fill cells; nothing is claimed past them.

**A browser does not see it.** Headless Chromium, `lab/scripts/browser_cell.py`, variants interleaved,
wall per frame, n = 6: 32 KB on demand −0.8 % (2/6, a tie), 250 KB +3.2 % (1/6, ranges overlapping).
At 250 KB Chromium's receive path is ~1.7 ms per frame and is the ceiling
([`../rig-limits.md`](../rig-limits.md) §1): its network-service IO thread runs at 82–85 % of a core
through a fill whichever server sends. 44 datagrams per `sendmsg` did not worsen that browser's
socket overflow (866 → 852 per run, 3/6), so burst size is not what sheds them. With the
downloader's wire ring (three decoders, ring of 8, 87 × 512² 16-bit frames, eight rounds) `base`
against `pool`: fill-and-decode 394.2 → 394.9 ms, renderer peak 256.4 → 255.5 MB, 87/87 bit-exact —
no interaction. **The case for this section is cost per session, measured and large; it is not a
latency win for a browser on this rig**, and should not be read as one.

**Costs.** A 64 KB batch holds the connection lock ~30 µs longer than a 14 KB one, which widens a
fill's inter-arrival p99. quinn holds the reader's buffer until acknowledged: memory per session is
unchanged in total, since quinn held a copy before, and the pool keeps at most 64 buffers in all
(*corrected 2026-10-06*: not per thread; what large frames leave resident is in
[`disk-access.md`](../adr/disk-access.md) §11, *Frames past 250 kB*).

**What would overturn it:** a CPU-bound cell on the production target where the combined binary does
not beat the plain one on CPU per ask; a quinn upgrade that moves the batching itself. Re-run with
`lab/scripts/runtime_ab.sh` (`SERVER_CPUS` / `CLIENT_CPUS` pin the two sides) and
`lab/scripts/runtime_ab_pair.py`, one binary per variant; between variant builds `git checkout Cargo.lock`,
because a `--config` patch the lock cannot take is only a warning and the next build may resolve
quinn to a newer crates.io release.

**LTO is in the release profile** (2026-09-10): server CPU per frame −3.7 to −8.4 %, 4/4 in every
cell, binary −26 %, release rebuild 10 → 39 s. A later campaign on this tree read +7 % p50 (6/6) at
32 KB, depth 1, one session, against −3 to −6 % CPU at saturation; if large frames ship at depth 1,
that is the cell to weigh.

**An in-kernel L7 fast path is not a candidate** (read 2026-10-29; argued, not measured). Beeper (Brandner et al.,
LPC 2026, `github.com/lerboe/beeper`, GPL-3.0) parses HTTP/1.1 and HTTP/2 in eBPF. It runs a DFA that it builds in
user space, attaches it to `sk_msg` or `sk_skb` behind strparser or kTLS, and needs kernel 6.8 or newer. Its
static-asset fast path answers 32 KB requests from the kernel: 3.0× the throughput on HTTP/1.1 and 3.4× on HTTP/2,
with a cost of 12–18 % on the requests that fall back to user space. None of this reaches this server:

* **The frames go over QUIC.** QUIC runs on UDP, and quinn encrypts each packet in user space. A socket hook sees only
  ciphertext, and QUIC has no kTLS.
* **A frame's cost is per byte, not parsing** (above: AES-GCM, the copies, the segments). An ask is a short JSON
  message on the control stream, and the answer is the frame itself, so there is no small response to answer from
  the kernel.
* **The WebSocket fallback is TCP, but Beeper cannot answer on it.** *Corrected 2026-10-29: this bullet said only
  that the path needs kTLS and that Beeper does not parse WebSocket.* The path has four obstacles, in order:
  * TLS ends in rustls, so the kernel sees ciphertext until kTLS takes the records on both directions.
  * RFC 6455 §5.3 masks every client frame with a fresh 4-byte key. An ask therefore never appears as fixed bytes
    for a DFA to match.
  * An ask's answer is not one response. A `stream_frames` fill pushes many frames, and an ask ends the fill, so the
    planner would move into the kernel ([`../WIRE.md`](../WIRE.md) §An ask during a fill).
  * A frame is 32 kB–16 MB, against `sk_skb`'s 16 KB reply and a cache in BPF maps.

  Parsing would save nothing even if it worked, because what a frame costs on TCP is still bytes: the copy into
  rustls and the encryption.
* **The static host is under 1 % of a session's bytes.** The viewer's 21 HTML and JS files total 107.6 kB, or
  43.6 kB gzipped (measured on this tree). The decoder WASM is not built here and not counted. This is once per page
  open, against a fill of 61 MB. Beeper's gain is a web server's throughput at saturation, and no page-open rate this
  product serves comes near it (argued, not measured). In this deployment Beeper would also need an nginx module
  and kTLS, since nginx terminates TLS. If static serving ever becomes a cost, nginx has its own levers, all of them
  configuration:
  * pre-compressed files (`gzip_static`), so `sendfile` is not defeated by on-the-fly gzip;
  * kTLS (`ssl_conf_command Options KTLS`);
  * hashed file names under an `immutable` cache, so a page open stops revalidating.
* **Licence and deployment.** Beeper's GPL-3.0 sits against this repository's MIT. Attaching to a sockmap needs
  `CAP_BPF` and `CAP_NET_ADMIN`, and `deploy/compose.yml` grants only the io_uring seccomp profile.

**What would reopen it:** QUIC in the kernel with a hook that sees plaintext, or a frame path carried over HTTP.

**The kernel lever the WebSocket path does have is kTLS with `sendfile`**, without eBPF. The server would write a
message's 2–10-byte head itself, and then `sendfile` the chunk from the bundle's page cache into a kTLS socket. This
removes the copies through the buffer and rustls, and the encryption leaves user space (onto the NIC where it offloads
TLS: [`../ingest/link.md`](../ingest/link.md) §2). The FoD reads stay in tungstenite. `sendfile`'s "never" in
[`../levers.md`](../levers.md) is QUIC's reason ("QUIC copies in user space anyway") and does not hold here. It is not
proposed, because the fallback is off by default and serves the few networks that impair UDP (§9 #10). Nobody has
measured its CPU per byte. That measurement would decide it.

### Many fills at once: fills per core

*2026-10-07, queue row 81.*

**How many concurrent fills one server core carries before it, not the links, is the clock**
(`lab/server-load` (removed; at `e0dd6d4fb`)). The server on one core of a 4-vCPU container, N native sessions
(`fill_load`) on the other three, each on its own socket, all asking the whole 10-bit tomosynthesis
volume at once — 24 × 678×1727, 13.6 MB as HTJ2K, 13.0 MB as the optimized AV1 payload. Each session
reads as fast as it can, or at 20 or 50 Mbit by pacing its reads, so flow control holds the server
back on loopback: no loss, no queue. A fresh server per cell, warmed by one fill; 10 rounds of 54 cells
in Williams order and 10 more of 10 cells around the knee: 640 runs, **1 012 320/1 012 320 frames
byte-identical** to the payloads ingest decoded back to the source's checksum (a flipped reference byte
failed every run). Container-measured.

Per-session fill time over the single-session figure (HTJ2K / AV1), the server's cores and its
resident set over the warmed server:

| sessions | 20 Mbit: fill | cores | 50 Mbit: fill | cores | RSS over warm |
| --: | --: | --: | --: | --: | --: |
| 1 | 5.46 / 5.19 s | 0.01 | 2.18 / 2.08 s | 0.02 | 1 MB |
| 32 | ×1.00 | 0.19 | ×1.00 | 0.45 | 131–141 MB |
| 64 | ×1.00 | 0.39–0.41 | **×1.00** (worst session ×1.01–1.02) | 0.98–0.99 | 239–305 MB |
| 80 | | | **×1.25** | 0.99 | 365–379 MB |
| 96 | | | ×1.55–1.57 | 0.99 | 440–459 MB |
| 128 | ×1.00 | 0.84–0.89 | ×2.12–2.19 | 0.99 | 575–614 MB |
| 160 | **×1.03** | 0.95–0.96 | | | 715–754 MB |
| 192 | ×1.30 † | 0.70 | | | 838–876 MB |
| 256 | ×1.72–1.75 † | 0.65–0.71 | ×4.30–4.39 † | 0.68–0.70 | 1.06–1.11 GB |

* **One core delivers about 400 MB/s of fills, and a fill departs from its single-session time where
  the sessions' rates sum past it**: between 64 and 80 sessions at 50 Mbit (400 → 500 MB/s asked), at
  about 160 at 20 Mbit. Past the knee every fill stretches alike, to N × series ÷ ~380–400 MB/s;
  unpaced, the server is the clock from two sessions on (one: 0.98 cores, 33 / 31 ms).
* **2.0–3.1 ms of server CPU a MB**, the same for both codecs — the server sends bytes, and AV1's 5 %
  fewer is its whole difference. A 20 Mbit fill costs **0.7 % of a core** (0.84–0.89 cores over 128).
* **3.7–4.8 MB resident a concurrently filling session** — what quinn holds in flight under its 10 MB
  send window; 256 at once is 1.1 GB.
* **Where the host saturates**: the server's core, in every cell past the knee; the host is 58–60 %
  busy there, the clients 1.3 of their 3 cores. † The rig's own client sockets drop datagrams even with
  4 MB receive buffers — a few hundred a run from 64 sessions, 26–38 k at 128, 125–132 k at 256: at 192 and 256 the server falls to 0.65–0.71 cores, so those cells are the rig's
  clock as much as the server's, and nothing is claimed past 160. Nothing is claimed for more than one
  core: the multi-thread runtime across cores is §6's scale cell, still unmeasured.

On the target this is ~160 phones filling at once per core at 20 Mbit; viewers that are not filling
cost a session, not a core (§9 item 9).

---

## 5 · Depth and the depth-1 tail: where latency and throughput part

Measured 2026-09-12 on the 4 vCPU VM, client on the box and unpinned, six repeats paired and variant
order reversed unless a row says otherwise; loss is read from the client socket's
`Udp: RcvbufErrors` (`runtime_ab.sh` carries the column), never assumed.

**Depth.** One session, `server_ab`, medians of three sweeps. At 32 KB, depth 1 / 2 / 4 / 8 / 16:
p50 148 / 204 / 241 / 436 / 757 µs, asks/s 6 241 / 8 618 / 13 710 / 15 007 / 18 252, CPU per ask
96 / 69 / 56 / 49 / 49 µs. At 250 KB, depth 1 / 2 / 4 / 8: p50 495 / 790 / 1 443 / 3 085 µs, asks/s
1 855 / 2 306 / 2 614 / 2 380, CPU 373 / 338 / 345 / 369 µs.

Throughput is depth over latency, and the table is where the division stops paying: at 32 KB, 1 → 4
is 2.2× the asks for 1.6× the p50 and −42 % CPU per ask; past 4 the p50 grows and the throughput
barely. At 250 KB one session saturates its thread at depth 2. The depth that takes the link's
throughput at the least queueing is
[`../adr/client-window-depth.md`](../adr/client-window-depth.md)'s `D_min`. Disk look-ahead is
already the server's and independent of how the client asks (`TILE_SLOTS`, a fill's one
frame ahead, `ASKS_AHEAD`); network depth belongs to the client. **Depth 1 is `D_min`'s answer when `Tf ≫ RTT`**
— a large frame on a slow link — and that is the case the tail below has to survive, because "just
ask two" is then the wrong latency trade.

**A lost tail at depth 1 costs a probe timeout.** 250 KB, depth 1, four and sixteen sessions: p99
28–31 ms against a p50 of 1–3 ms, with 22–81 datagrams dropped on the client socket per run (212 KB
default buffer). A lost last datagram with nothing behind it waits quinn's PTO — `srtt + 4·rttvar`
plus the peer's `max_ack_delay`, 25 ms by default and in Chromium; a loss mid-frame is found by the
packets behind it within an RTT. With the client's receive buffer at 1 MiB the drops and the tail go
to zero (p99 30.7 → 8.5 ms at sixteen sessions, 28.1 → 2.5 at four). The buffer is the rig's; the
mechanism is the product's on any lossy link at depth 1. **Priced for the target**: on a 50 ms path
a tail loss is ~95 ms to detect against ~55 ms for a mid-frame loss; only a frame's last few packets
can be a tail, so at 1 % loss it averages under a millisecond per 250 KB frame. Real, and small —
large on loopback only because the RTT there is 0.1 ms.

**The 44-segment batch makes a drop a tail loss.** The patch at 44 against the same source clamped
to 10, 250 KB:

| cell | drops / run, 44 → 10 | p99 | asks / s | CPU / ask |
| ---- | -------------------: | --: | -------: | --------: |
| depth 1, 4 sessions | 24 → 56 | 28.1 → 2.9 ms (**−90 %**, 6/6) | +24 % (6/6) | +10 % (5/6) |
| depth 1, 16 sessions | 86 → 196 | 30.7 → 9.0 ms (**−71 %**, 6/6) | +4 % (5/6) | +10 % (6/6) |
| depth 4, 16 sessions | 226 → 670 | +9 % (5/6) | **−5 % (6/6)** | **+11 % (6/6)** |
| depth 1, 1 session | 0 → 4 | +6 % — tie | −7 % — tie | +20 % (6/6) |

Ten segments drop more often and lose ten packets each time; forty-four drop less often and lose the
frame's tail in one event. **Derived from source, not measured:** quinn's pacer caps a burst at
`window × 2 ms / RTT`, clamped to 10–256 packets, so on a 20 Mbit / 50 ms path (window ~125 KB) the
burst is the 10-packet floor and the 44 never forms; on a LAN at 1 ms it does. §4's CPU win is a
loopback and LAN figure.

### Why a drop takes the tail, and what keeps the win

*2026-09-24, queue row GS1.*

The mechanism is the client's receive queue; the segment cap only chooses which frame sizes meet it.
Five builds in one `runtime_ab.sh` run: `base` (crates.io quinn, 10 per `sendmsg`), `gso` (the
patch, 45), the patch with its ceiling at 24, 16 and 10 (`cap10` isolates the patch's other change,
64 datagrams per poll). Cloud container, 4 vCPU, server on cores 0–1, `server_ab` on 2–3, loopback,
ten repeats reversed every repeat, the client socket at the kernel's default 212 992 bytes; server
lost and datagrams per `sendmsg` from its `session path` line. 250 KB, depth 1, four sessions:

| variant | datagrams / `sendmsg` | client drops / run | server lost / run | p99 | CPU / ask |
| --- | --: | --: | --: | --: | --: |
| `base` | 9.4 | 53.5 | 535 | 2.4 ms | — |
| `gso` | 34.8 | 8.5 | 340 | **27.7 ms (0/10 lower)** | −9 % (7/10) |
| `cap24` | 19.7 | 32.5 | 769 | 2.8 ms, −3 % (6/10) | **−16 % (9/10)** |
| `cap16` | 13.9 | 41.5 | 659 | 2.3 ms, −2 % (5/10) | −11 % (7/10) |
| `cap10` | 9.3 | 57.0 | 569 | 2.6 ms, +4 % (4/10) | −3 % (7/10) |

*Server lost ≈ drops × datagrams per send.* The client is quinn, which turns on `UDP_GRO`, so the
kernel queues each GSO send as one buffer and a full queue drops all of it — 10 packets in `base`,
about 40 in `gso`. A tail loss follows when the dropped send is the frame's last. The capture shows
it (`tcpdump -s 64` on `lo`, sends after more than 15 ms of silence on their connection): `gso` has
14, at a median 26.3 ms — the PTO — each after a ~60 KB batch; `base`, `cap16` and `cap24` have none
despite 20–60 drops a run. On loopback the pacer's burst limit is 256 packets and no variant reached it.

**Every cap has the cliff; the size of a send sets how wide it is.** Twenty frame sizes from 100 KB
to 1 MB, 4–10 repeats; below 200 KB nothing drops. The p99 is a PTO (≥ 15 ms) at **12 of 20 sizes
for `gso`** (210–240, 250, 275, 300, 350, 400, 700 KB), at 225 KB only for `cap16`, at 240 KB for
`base` — quinn's own 10 has the cliff too — and at **none for `cap24`** (worst 3.9 ms, at 240 KB).

At 1 MB every variant drops, mid-frame. With the receive buffer at 1 MiB every drop and every tail went,
and `gso` kept −11 to −19 % CPU per ask. **So the regression that keeps the patch opt-in is the rig
client's, not the product's**: Chromium sets `SO_RCVBUF` 1 MiB on its QUIC socket and no `UDP_GRO`
(strace of Chromium 141 here); the kernel caps that at `net.core.rmem_max` and doubles it, so a drop
there costs one datagram, not a batch. The browser at depth 1 was not measured.

**What keeps the win.** Where the two server cores saturate, asks/s and CPU per ask against `base`,
`gso` then `cap24`: 250 KB at sixteen sessions, depth 4, +13 / −13 % and +10 / −9 % (10/10 each);
32 KB there +12 / −13 % (7/8) and +9 / −14 % (8/8); a 250 KB fill +30 / −29 % and +24 / −21 %.
At 250 KB, depth 1, 16 sessions `cap24`'s p99 is −25 % (9/10) where `gso`'s is +200 % (0/10). None
of this proves 24 has no cliff — a size not swept can hold one. **Clamping to 10 everywhere is not
the answer**: it has the cliff too, and spends the CPU on a LAN to buy a tail that exists only when
nothing follows the frame. What removes the cliff at every cap is a receive buffer larger than a
frame, which the product's client already has; what removes the tail itself is a packet after the
frame — the next ask at depth ≥ 2, or an ACK-eliciting probe after an isolated frame (not built).

**A payload above 1 472 bytes is closed for browsers.** Chromium advertises 1 472 and quinn takes
the smaller bound: through the relay with the server's bound at 4 000 and 8 972, no datagram above
1 472 in 85 k (2026-09-10). It was worth −35 % CPU with a quinn peer on a jumbo-frame LAN, the only
taker left ([`../adr/disk-access.md`](../adr/disk-access.md) §8). quinn's own discovery stops at
1 452; the 20 bytes between are open (§9). `quinn-proto` 0.11.18 also fixed a black-hole detection
that pinned the MTU at 1 200 for 60 s after one ACK revealing four holes, which this project had
seen twice.

### The controller's tax on a steady ask, against an ideal TCP

*2026-10-01, queue row TAX.*

`d6068e9`. Depth-1 asks of 131 072 B on a fresh session, 30 a run, through the relay at 60 ms with a
50-packet queue (`lab/stream-shape/run.mjs --tax`, headless Chromium, the raw TS client, a Williams
order, `--self-timing`, 8–14 rounds a variant after `VOID` runs). The `ws` variant, the WebSocket through the
relay's TCP plane with no loss and no window, is an **ideal-TCP floor**, not a TCP reference
([`../rig-limits.md`](../rig-limits.md) §3). Tax is the median of asks 2–30 over RTT + size / rate:

| variant | 15 Mbit (floor 129.9 ms) | tax | 25 Mbit (floor 101.9) | tax |
| --- | ---: | ---: | ---: | ---: |
| `ws`, ideal TCP | 131.6 | +1.7 | 103.6 | +1.6 |
| Cubic | 132.3 | +2.4 | 115.6 | +13.7 |
| Cubic, `--initial-window-bytes 38400` | 132.3 | +2.4 | 117.1 | +15.2 |
| bounded BBR, retired | 235.7 | +105.8 | 197.0 | +95.1 |

**Cubic's tax is under 2 % where an ask is longer than a round trip's worth of link, and 13 % where it
is not** (at 25 Mbit 131 KB is 0.7 of the BDP; paired against `ws` 7/7) — consistent with quinn pacing
an app-limited window at 1.25 × window / RTT, inferred, not measured. The initial window is spent on
the first ask (284 → 197 ms at 15 Mbit) and changes nothing after it. A floor variant dialled past the
relay (the mutant) reads −128 ms, below arithmetic.

### The ask's loss sensitivity, QUIC against kernel TCP

*2026-10-02, queue row ASKL.*

`6c681d1`. On the workstation one ask's median grew 130 → 609 ms from 0 to 4 % loss; whether that is
QUIC's or any reliable transport's was not measurable there. Through the packet-layer relay
([`../rig-limits.md`](../rig-limits.md) §3) kernel TCP meets the same loss: depth-1 asks of
256 000 B on a fresh session, 30 a run, the raw TS client in headless Chromium over QUIC
(`series-server`) or the WebSocket fallback; 80 ms, a 24 / 12 Mbit step trace down and 20 Mbit up, a
100-packet queue, Gilbert–Elliott loss both ways in bursts of 3.5. `ws:<cc>` sets the server sockets'
controller (`lab/stream-shape/tcp_cc.c`). Williams order, 9 rounds, `--self-timing` (33 of 180 runs
`VOID`); `lab/scripts/askl_cells.sh`, summarised by `lab/stream-shape/askl.py`; p50 · p99 over asks
2–30:
| loss | QUIC Cubic p50 · p99 | TCP Cubic | QUIC BBR | TCP BBR |
| --- | ---: | ---: | ---: | ---: |
| 0 | 176 · 415 | 255 · 1 188 | 337 · 514 | 210 · 477 |
| 0.5 % | 370 · 1 506 | 434 · 1 182 | 329 · 746 | 249 · 4 642 |
| 1 % | 752 · 1 585 | 571 · 1 595 | 331 · 553 | 260 · 802 |
| 2 % | 1 052 · 2 810 | 907 · 6 357 | 325 · 2 668 | 260 · 694 |
| 4 % | 1 549 · 11 031 | 1 675 · 11 596 | 338 · 3 645 | 298 · 4 674 |
| **per 1 %, p50 · p99** | **+339 · +2 606** | **+354 · +2 841** | **+1 · +865** | **+18 · +627** |

**The slope is the controller's, not QUIC's**: with the same controller QUIC and kernel TCP grow
alike, Cubic +339 against +354 ms a percent at the median, BBR +1 against +18. For QUIC Cubic at 1 %
(path telemetry every 50 ms) the first loss ends slow start at ~42 KB and the window then sits at
20–56 KB for the run where the path holds 120–240 KB, so a 256 KB ask takes ~8 round trips; kernel BBR
holds 186–312 packets through the same losses. `--congestion bbr` flattens it and costs the lossless
ask +160 ms paired; it wins from 1 %. At 4 % asks fail on the client's 15 s timeout (44 over 8 TCP
Cubic runs, 23 over 2 QUIC Cubic runs), partly the relay's model: Gilbert–Elliott steps once a
packet, so a silence does not leave the bad state. During a 40-frame fill at 1 % the fallback's
head-of-line cost ties QUIC's shared stream (frame gap p99 1 522 against 1 368 ms, 9 rounds).
*Retracted the same day:* a first campaign read QUIC 20× steeper than TCP; its `ws` variant took the
container's default controller, BBR, so it compared controllers, not transports.

### A frame's tail sent twice, 2026-10-11

*Queue row TAILDUP. Theory only: nothing here is built or timed; every number is keyed to its source, and a derived
one says so.*

**Dropped for now.** Under the default Cubic, sending a frame's last packets twice saves at most one probe timeout
(PTO, ~0.1 s on the lab's fixed links, derived), on 1–10 % of asks at 1–5 % loss. That is 2–8 % of row LOSSLINK's
ask p95 and inside its spread. Whether such loss is common on the target is not known. On the relay's bursts, a
duplicate sent back to back is lost with the original 71 % of the time. Two things would reopen it, both at once:
the field pilot (§1 *The deciding fact*) shows ≥ 1 % random loss on a real share of target sessions, and the default
controller no longer makes loss the ask's clock. Under BBR a PTO is 25–75 % of a lossy ask on 20 and 50 Mbit (LOSSCC).

**Where only a timer recovers a loss.** RFC 9002 §6.1 detects a lost packet when a later one is acknowledged: by
packet threshold (3, quinn's default, `config/transport.rs:381`) or by time threshold (9/8 of the round trip,
`:382`). Anything after the lost packet that arrives will reveal it within about one round trip. Only a packet with
nothing delivered after it waits for the PTO: `smoothed_rtt + max(4·rttvar, 1 ms) + max_ack_delay` (§6.2.1; quinn
`paths.rs:331`, `ack_frequency.rs:62`). Chromium's `max_ack_delay` is 25 ms (quiche `kDefaultPeerDelayedAckTimeMs`,
`quic_constants.h:148` at `c8b10520`). When the PTO fires, quinn sends two probes. Each carries new data if there is
any, otherwise the oldest unacknowledged packet's data (`spaces.rs` `maybe_queue_probe`). Each further PTO doubles
(`mod.rs:1843`). So a lost tail adds one PTO to the frame, and more if the probes are lost too. That is already TCP's
TLP (RFC 9002 §4.7, RFC 8985 §7). The RTO-sized tails of Flach et al. 2013 (77 % of losses recovered by timeout,
median RTO 6× the RTT, before TLP) are not this server's starting point. What is left is PTO against zero.

* **An ask on an idle session** is one burst with nothing after it. Its last packet is lost with probability *p*.
  A retransmission that goes out after the last new packet, and is lost again, is a second tail. So per ask
  P(timer) runs from *p* toward 2*p*. It reaches the upper end when the last flight holds ≥ ~1/*p* packets: a
  51 kB frame (~36 packets) at 5 % is 0.05 + 0.84 × 0.05 ≈ 9 %. Frame size matters only through that second term.
  Derived, iid loss.
* **A fill** sends frame after frame on one stream. A frame's lost tail is revealed by the next frame's packets, so
  only the fill's last frame (and any pause where the pipeline drains) is a tail.
* **An ACK lost** delays no frame: the data arrived. The PTO then sends one packet of spurious retransmission.
* **The ask itself** (client → server, one packet) is the browser's tail, recovered by the browser's PTO. The server
  cannot shorten it, and a page cannot duplicate a packet. Out of this row's reach.
* **Bursts.** `link_impair.py`'s Gilbert–Elliott drops every packet in its bad state and leaves it with r = 1/3.5 per
  packet (`lab/av1/delivery/total-time/run.mjs` `ge`). So a copy sent right after a lost packet is lost with
  probability 1 − r = 0.71, and two copies with 0.51. The state moves only when a packet passes, so a silence does
  not end a burst (§5 *The ask's loss sensitivity*). Both probes after the PTO meet the same burst. That is part of
  row LOSSLINK's 8–15 s p95 on `lte-good` at 5 % (`docs/av1/README.md` §Under loss and jitter), and part of it
  belongs to the model. Copies spaced in time would beat a burst on a real radio, whose bursts are in time. In the
  relay they cannot, because its bursts are counted in packets. A rig limit, so no lab cell can price that version.

**The gain at the target links** (row LOSSLINK's iid cells, 40 ms base round trip; derived, not measured). Cubic's
window sits below the path under loss (§5 *The ask's loss sensitivity*: 20–56 KB), so the queue stays short and
srtt is 40–60 ms with rttvar 5–15 ms. That makes the PTO 85–145 ms. With P(timer) between *p* and 2*p*:

| loss (iid) | asks that wait a PTO | p95 | p99 | against row LOSSLINK's ask p95 (Cubic) |
| --- | --- | --- | --- | --- |
| 10⁻⁵ (residual LTE/5G by report, §1) | ~10⁻⁵ | — | — | nothing |
| 1 % | 1–2 % | — | ≤ 1 PTO | 1.8–2.4 s: one PTO is ≤ 8 % |
| 2 % | 2–4 % | — | ≤ 1 PTO | 2.5–3.3 s: ≤ 6 % |
| 5 % | 5–10 % | ≤ 1 PTO | ≤ 1 PTO | 3.8–4.4 s: ≤ 4 % |

Under Cubic the ask's loss slope is the controller's: +339 ms at p50 and +2 606 at p99 per 1 % (§5). A PTO is a small
share of that, and one loss event spans a second of row LOSSLINK's spread (n = 8–15 a cell), so no cell would show
the gain. Under BBR the lossy ask on 20 and 50 Mbit stays at 190–349 ms (§1 *Under 1–5 % loss*), where one PTO is 25–75 % of it. The
lever would matter there, but BBR is not the default.

**The cost where nothing is lost.** One copy of the last packet is 0.25 % of a 570 kB frame (~395 packets) and 2.8 %
of a 51 kB one. A fill pays it once, at its end. The duplicate needs no client change: QUIC receivers must accept
duplicated stream data (RFC 9000 §2.2). The controller pays more:
* When both copies arrive, both are acknowledged and nothing is lost.
* When one copy is lost and the other arrives, the lost copy is declared lost and Cubic halves its window for data
  that was delivered. To avoid that, the copy would be excluded from the loss signal, as quinn already excludes a
  lost MTU probe (`mod.rs:1738`). FlEC (Michel et al., IEEE/ACM ToN 2023, arXiv 2208.07741) sends its tail repair
  symbols only within the congestion window, "without additional link pressure".
* quinn does not know where a frame ends. So it needs a patch to both quinn and quinn-proto: an API on the send side
  that marks a frame's end, and a copy kept out of the congestion signal. The wire is unchanged, but it is a third
  carried transport patch.

**Cheaper neighbours.** One ack-eliciting PING after a frame's last packet (§9 item 7) turns a lost tail into a
loss the time threshold catches. It costs one packet of 21–41 bytes a frame and saves PTO − 9/8 RTT ≈ 4·rttvar + 25 ms − RTT/8:
20–80 ms at the lab's links (derived). The duplicate saves the whole PTO at about 35× the bytes. Both fail when the
burst that took the tail also takes what follows it. FEC over the tail, as FlEC does, recovers any one loss among k
packets with one repair symbol. In FlEC's bulk evaluation that is "similar results as previous works", from simulated
loss at 0.1–8 % and 10–200 ms. On a real Starlink link it took a lossy 50 kB upload's median from 272 to 247 ms, with
430 of 20 150 uploads lossy. It needs a receiver that decodes, which no browser has.

**Switched on only where loss is seen.** The session's `lost_packets` and `sent` are already read once a session
(`lab/server-telemetry/src/path.rs`). A per-connection flag, raised once the running loss exceeds 0.5 % over the last
1 000 packets, would keep the copy off clean sessions. That is zero cost there, and the first loss takes ~1/*p*
packets to show, one or two frames. This meets the owner's third criterion (costs little elsewhere). It does not meet
the first or the second.

**The owner's criteria, applied.** (1) *Common on the target:* not shown. The target's loss mix is unknown and the
field pilot is the only source (§1). By report, residual loss on LTE/5G is near 10⁻⁵, where tail events are 10⁻⁵ of
asks. The Wi-Fi profiles' 0.5–1 % are picks (§1 *Link profiles close to a phone*). (2) *Works there:* on iid loss
yes, leaving *p*² of tails. On the relay's bursts back to back, 29 %. On a radio's bursts in time, unknown and not
measurable in this rig. (3) *Little cost elsewhere:* yes once gated by detection, but it is a patch carried in two
crates. Fail on (1). On (2), fail on bursts under the relay's model; on a radio's timed bursts, unknown.

**If reopened** (not queued): the 2- and 5 % iid cells and `lte-good`'s 2 % bursts of row LOSSLINK, through the
product's client, depth-1 asks of the 10-bit volume, arms `bbr` and `bbr + tail copy`, Williams-ordered, ≥ 10 rounds,
the server's startup line naming the arm every visit, and every other setting printed and equal.
* *Predictions:* ask p95 at 5 % iid falls by 60–150 ms (one PTO, less what the copy's own loss leaves). p50 does not
  move (±10 ms). Bytes on clean cells rise ≤ 0.3 % at 570 kB. On bursts, a back-to-back copy recovers ≤ 35 % of the
  iid gain.
* *Rule:* adopt behind detection only if p95 falls ≥ 50 ms at 5 % iid in ≥ 7 of 10 paired rounds, no clean cell's
  fill or ask worsens by > 1 %, and the copy never triggers a congestion event (qlog). Otherwise drop for good. The
  PING variant runs in the same campaign as a third arm, under the same rule.

*Sources read 2026-10-11 (sha256 of each fetch):* RFC 9002 (`3a8a54ea…`) §4.7, §6.1, §6.2; RFC 8985 (`5b947b1d…`)
§7.2; RFC 9000 (`f88aae47…`) §2.2; draft-dukkipati-tcpm-tcp-loss-probe-01 (`99b45d7b…`); Flach et al., "Reducing Web
Latency: the Virtue of Gentle Aggression", SIGCOMM 2013 (the authors' PDF, `66900afa…`) §2–5; Michel et al., "FlEC",
arXiv 2208.07741 (`8f274529…`) §III and §V; quiche `quic_constants.h` at `c8b10520` (`8b38b35a…`); quinn-proto 0.11.18
with this tree's patch (`scripts/patch_crate.sh quinn-proto`). No QUIC tail-loss field study was found beyond these.

---

## 6 · One endpoint per core — parked

**Not in `server/`.** The work is whole at `d9ebe32`, an unmerged branch's tip. It was
`--workers N`: N OS threads, each a `current_thread` runtime owning its own endpoint on an `SO_REUSEPORT` socket,
so the kernel hashes a client's 4-tuple to one thread for the life of the session.

**Why it was built.** On one endpoint on the multi-thread runtime a frame crosses five tasks and
tokio hands each wake to whichever worker is idle; at depth 1 a 250 KB frame took **28 context
switches**, and the server spent more CPU on it (790 µs) than the round trip took (630 µs).

**What it measured.** Against the stock tree, six repeats paired (4 vCPU VM, then an 8-core
workstation): one session **−23 to −40 % p50 on demand and −39 to −64 % CPU per ask, 6/6 in every
cell**; 16–32 sessions at depth 4, +8 to +17 % asks/s on six of eight cells, two ties, and the 32 KB
tail on four shared cores +23 % (6/6). A browser saw a tie with media in the round trip and −25 %
(6/6) with none: the server's slice of a browser's depth-1 round trip is about a quarter at 32 KB.

**Why it is parked.**

* **A 4-tuple change kills the session.** The wrong endpoint drops the packets in silence, so the
  client freezes and dies of `connection timed out` at quinn's 30 s idle timeout: **12 of 16 rebinds
  at `--workers 4`, the `(W−1)/W` the hash predicts, against 0 of 6 at `--workers 1`** (T6,
  2026-09-18). This file said "answers with a stateless reset: the session drops and the client
  reconnects" until then; both halves were wrong. A browser page has no connection migration to lose
  ([`../ARCHITECTURE.md`](../ARCHITECTURE.md) §Session survival), so the product's cost is a NAT
  rebind, not a handover — on a mobile target that is a correctness cliff, not a tuning trade.
* **Placement is a lottery, and count balance is the wrong statistic.** At four sessions on the
  workstation per-core read −14 % (4/6 worse), its floor inside the band one worker gives. A
  deliberate collision (`server_ab --one-socket`, sixteen sessions on one 4-tuple) cost per-core
  **−32 % asks/s and 2.4× the p50** where the multi-thread runtime lost 5 %. At a thousand sessions
  the counts even out; the load does not — a few fills among many idle viewers — and a UDP front
  forwarding from one source port makes the collision permanent.
* The scale case was never measured: 16–32 sessions on 2–4 cores with the clients on the box.

`--workers` above the core count is a small-N hedge for the lottery (four sessions share a thread
58 % of the time on four endpoints, 5 % on sixty-four), not a scale plan. Yielding the serving loop
after every frame (`yield_now`) was measured on this shape and rejected: +7 % p50 and −9 % asks/s at
32 KB depth 1 (6/6). §4's per-byte work does not depend on any of this.

**It returns if** a steering answer exists (reuseport steering on the connection ID; not here) and a
scale cell passes: 64–256 sessions with the client off the box, a few fills looped beside the
on-demand sessions, against one endpoint on the multi-thread runtime — keep per-core unless the
multi-thread variant wins throughput by more than 10 % or p99 by more than 30 % on the heavy-tail cell.
`lab/scripts/runtime_ab.sh` is the instrument.

---

## 7 · Larger levers, above this layer

On a real-looking link a third to a half of steps wait on the network, and these outweigh everything
above: **bytes per displayed frame** — a truncated HTJ2K prefix, resolution rungs and the stride law
([`../adr/resolution-fitting-for-large-frames.md`](../adr/resolution-fitting-for-large-frames.md),
[`../adr/stride-is-bandwidth-conservation.md`](../adr/stride-is-bandwidth-conservation.md)); on the
target the wire binds first, so fewer bytes is the only lever above ~2×, and abandoning a frame's
tail with `RESET_STREAM_AT` is not carried by quinn or wtransport yet. **Ask window depth** —
[`../adr/client-window-depth.md`](../adr/client-window-depth.md): in a browser a fixed window of 4
against serial asks is −26.6 % per frame at 250 KB and −59.4 % at 32 KB (6/6), the largest latency
lever measured, and the client's — measured on the harness's page path; the window went with that path
on 2026-10-03, and behind the downloader, which asks every frame at once, it is unmeasured. **Cache size** — a 64-frame cap on a 500-frame series costs +65 %
offered load for +2.8 pp of misses.

---

## 8 · Confidence

**Strong**: the controller's dependence on the loss regime (the 600 ms congestive cell is n = 2 for
BBR); BBR's 12–19× under random loss in a browser, and its queue cost; the shared stream, on real
hardware and in a browser; the first ask as slow start and its levers, within cell on one relay and
one address; CPU per ask from the GSO cap, PGO and the hand-off, 6/6 in every saturation cell on
three boxes; the depth-1 tail as the rig client's receive queue, on loopback. **Moderate**: the
windows never approached (loopback, N ≤ 16); per-core endpoints at saturation; the phone profiles
(picked, not fitted). **Weak or unmeasured**: which regime the deployment mix is in; which outage
model a radio follows; anything on the target, on a phone, or in a browser at depth 1.

What would overturn the shipped defaults: a cell where per-frame separates in its favour (none
found), or client telemetry showing the loss mix is overwhelmingly radio (which would reopen the
Cubic default, not the stream default).

---

## 9 · What is open

Ranked for the target. *By report* marks a claim from specifications and public reports read
2026-09-14, unverified here.

1. **Draft compatibility — gating; Chromium and Firefox measured, Safari not.** wtransport 0.7.2 speaks the legacy draft-02 and the
   draft-07 SETTINGS with the `webtransport` token. *Measured 2026-10-11, was "by report":* Chrome for Testing stable,
   beta and canary and Firefox release and nightly each negotiate draft-02 and fetch a frame exact, and Chromium's
   draft-07 path works too; the risk is the day a browser drops draft-07 or requires `reset_stream_at`, and Safari,
   unread and unmeasured (§3 *Will a browser update break the server?*, `scripts/wtcompat.py` the check). Still owed
   from Safari: one session and one frame, capturing the SETTINGS and transport parameters it sends. Advertise neither draft-14 nor any WebTransport
   flow-control SETTING, so only quinn's two windows bound a session; by report a WebKit browser
   offered draft-14 without `WT_MAX_DATA` capsules hangs, and its certificate-hash pinning fails in
   some releases. A failure is a release blocker.
2. **The loss mix** (§1): client telemetry, the round-trip trend in the second before each loss; until
   then, one calibration of `link_impair.py` against `netem`. On phone-like profiles BBR ties or beats
   Cubic (§1 *Link profiles close to a phone*); behind fq_codel it costs a neighbour nothing but keeps 27–196 ms of its own queue
   (§1 *A neighbour behind fq_codel*); an ask's loss slope is the controller's on either transport (§5 *The ask's loss sensitivity*). In the product's client under 1–5 % loss it fills in 0.04–0.74 of Cubic's time and is 1.01–1.04 of it on a clean 5 Mbit link (§1 *Through the whole product, on a lossy link*). The candidate is v3's
   loss bound over quinn's BBR, built opt-in as `bbr-bound` and decided by [`bb3-protocol.md`](bb3-protocol.md) (§1 *quinn's BBR against BBRv3*).
   The ways out, ranked, and the rows that would decide them — what BBR's clean cost is (it also carries a 20× initial
   window), whether loss can be classed here, a Cubic that skips the cut on loss classed random — are §1 *The way out,
   surveyed*; the loss mix is read best from the server's own round-trip samples, in a field pilot that is the owner's.
   **The owner's calls:** whether loss's 4–25× through the product outweighs BBR's cost where nothing is lost,
   its standing queue and its neighbour's share (§1 *Through the whole product, on a lossy link*); whether
   `bbr-bound` stays as an opt-in nobody should pick or is retired, and whether a per-packet bound is worth
   proposing upstream or porting (§1 *The bound, reviewed*).
3. **The first ask's defaults**: the push at session open is on by default since 2026-10-02; the
   32-packet initial window is *proposed, opt-in* (`--initial-window-bytes 38400`): IWDEEP's rule adopts it
   ([`link-conditions.md`](link-conditions.md) §Re-measured, proposed), and the owner keeps it as an experimental
   proposal, not merged (row 191, 2026-10-13); the default is quinn's 12 000. A port-only rebind keeps quinn's window,
   and a new address resets it, which re-applies the window lever but not the push (§3 *The first ask on an idle session*). Not
   tested: whether a real mobile NAT keeps the address.
4. **Hold or drop**: which a radio does through an outage, from a device trace — it decides whether the
   restart (§3 *After a blink*) has a target. What declares ~140 losses a session under ±10 ms reordering (a qlog
   cell: quinn's `qlog_stream` reads pacing, flow-control blocking and recovery instead of inferring
   them). Delivery-trace replay in the relay. **The idle radio**: by report carriers drop a radio to
   idle after 5–10.5 s without traffic, and promotion costs 190–396 ms on 4G and 341–1 907 ms on 5G;
   neither a browser's 15 s ping nor the 20 s keep-alive ([`../adr/transport-idle-sessions.md`](../adr/transport-idle-sessions.md))
   comes often enough to prevent it. On the relay it costs P once, a wake sent L ahead takes L off it,
   and a keep-alive at ≤ S keeps it off the ask (§3 *The idle radio*); S, P, the gesture's lead and the
   energy are a device's.
5. **`--initial-rtt-ms`**, at the target's real round trip (§3): proposed row IRTTMEASURE (§3 *A 100 ms initial RTT*).
6. **The GSO cap: 24, the default build since 2026-10-14** — the owner's yes to FASTCLOCK's rule (row 182: −14 to −21 %
   server CPU a MB, fills and asks a tie; [`link-conditions.md`](link-conditions.md) §Re-measured; built by row 192,
   §4). 45 behind the product's buffer is not pursued. Owed: 44 against
   10 on CPU per ask at 20 Mbit / 50 ms and 100 Mbit / 30 ms, with a 1 Gbit / 1 ms control that must
   separate; within 5 % means inert on the target, kept only for a LAN deployment. **The packet
   size**: where a browser advertises `max_udp_payload_size` ≥ 1 472, raise
   `MtuDiscoveryConfig::upper_bound` to 1 472 for IPv4 peers — 1.4 % fewer packets, never above what
   the peer advertises.
7. **The depth-1 tail.** Headless Chromium 141 does not advertise `min_ack_delay`
   ([`../CLIENTS.md`](../CLIENTS.md) §ACK frequency, by browser); one run on 148 closes that, with
   the server's request restored from `archive/arms-2026-10-03`. Sending the tail twice: dropped for now
   (§5 *A frame's tail sent twice*). **A PING after the tail** (queue row TAILPING, 2026-10-22; theory only,
   nothing built or timed, every number derived). *Corrected:* this item said the PING would work "if quinn's
   packet builder can place it after the tail"; read in source, it cannot without a patch.
   * *What quinn does.* quinn-proto's public `Connection::ping` sets `ping_pending` in the highest space
     (`connection/mod.rs:1305`), and the next packet built writes the PING first, ahead of any stream data
     (`populate_packet`, `:3181`). Called while a frame is still queued, it rides the frame's next packet,
     not its last. Unlike a PTO probe, it is congestion-controlled and paced (`:604–:637`), so behind a full
     window it waits for an ACK. quinn 0.11.11 does not expose it: `quinn::Connection` has no `ping`, and
     quinn-proto's `is_pending` is crate-private, so nothing above quinn-proto knows when a frame's last
     byte left. The shape that works is a quinn-proto patch: when the data space's stream queue drains, queue
     one PING that bypasses the window as a loss probe does. Under `shared` stream mode the drain after an
     isolated ask is the ask's end, so no frame boundary is needed. Not built.
   * *What it saves.* If the tail is lost, the PING arrives to a gap, and a receiver SHOULD acknowledge it
     at once (RFC 9000 §13.2.1); Chromium does when the gap is new (quiche `HasNewMissingPackets`). The
     ACK then declares the tail lost by time threshold, 9/8 · max(srtt, latest RTT) after it was sent
     (RFC 9002 §6.1.2, `mod.rs:1700`). Today it waits a PTO, srtt + max(4·rttvar, 1 ms) + 25 ms
     (§5 *A frame's tail sent twice*). The saving is 4·rttvar + 25 ms − RTT/8 per lost tail, taking
     rttvar at RTT/8–RTT/4 on a wireless link (an assumption; a loaded queue raises it):

     | RTT | wait today (PTO) | with the PING | saved |
     | --- | --- | --- | --- |
     | 10 ms | 40–45 ms | 11 ms | 29–34 ms |
     | 40 ms | 85–105 ms | 45 ms | 40–60 ms |
     | 100 ms | 175–225 ms | 113 ms | 62–112 ms |
     | 200 ms | 325–425 ms | 225 ms | 100–200 ms |

     An isolated ask waits a timer with probability *p* to 2*p* (§5); with the PING, only when the PING is
     lost too: *p*² on iid loss, 0.71 of lost tails on the relay's bursts (§5), so bursts keep 29 % of the
     gain. At 5 % loss that is 5–10 % of asks, so p95 and p99 move; at 1 %, p99 only; at 10⁻⁵, nothing.
     Under Cubic a lost tail also halves the window either way, and the ask's loss slope (+2.6 s at p99
     per 1 %, §5) buries 40–60 ms; under BBR, at 190–349 ms a lossy ask, it is 11–32 %.
   * *The cost.* One packet of 21–41 bytes (header, a 0–20-byte connection ID, PING, padding for header
     protection, a 16-byte tag; 49–89 on the wire) each time the queue drains: 0.1–0.2 % of a 51 kB ask,
     ≤ 0.02 % of 570 kB, and next to nothing in a fill, which seldom drains. No client change and no change
     to the loss signal: the tail is declared lost by the same rule, earlier.
   * *The owner's criteria.* (1) *Common:* not shown. It needs ≥ 1 % loss on idle asks, and the target's
     loss mix is the field pilot's (item 2). (2) *Effective:* on iid loss, yes, all but *p*² of tails; on
     packet-counted bursts 29 %; on a radio's bursts in time, an immediate PING likely shares the burst,
     unknown. (3) *Cheap elsewhere:* in bytes yes, about 35× less than the duplicate; in code it is a
     third carried quinn-proto patch. (4) *Switched on by detection:* yes, by the same per-connection flag
     as the duplicate (§5), at zero cost on clean sessions.
   * *Pre-registered protocol* (not queued; after items 1–3). Arms `off` and `tailping` (the patch, on for
     every session), alternated ABBA in each round, the server's startup line naming the arm, every other
     setting printed and equal. Controllers Cubic and BBR. Cells through `link_impair.py` at 20 Mbit: iid
     0, 1 and 5 % at 40 and 200 ms; 5 % at 10 ms; `lte-good`'s 2 % bursts. The shape: one depth-1 ask of
     51 kB or 570 kB on a session idle ≥ 1 s, nothing else in flight; ≥ 10 rounds of 200 asks a cell and
     arm. Read from qlog: each lost tail's wait from send to retransmission, PTOs and congestion events per
     ask.
     * *Predictions*, each with what contradicts it: a lost tail's median wait falls to ≤ 9/8 RTT + 5 ms
       (contradicted above PTO − half the saving); at 5 % iid under BBR, p99 falls 40–60 ms at 40 ms and
       100–200 ms at 200 ms (contradicted under half that); under Cubic no cell moves outside its spread
       (contradicted by a fall larger than the saving, which would mean something else changed); p50
       within ±5 ms everywhere; clean cells' fill and ask within 1 % and bytes ≤ 0.2 %; on bursts ≤ 35 %
       of the iid gain (contradicted above 50 %); congestion events per ask unchanged.
     * *Rule:* adopt behind detection if at 5 % iid under BBR p99 falls by ≥ half the saving at both round
       trips in ≥ 7 of 10 paired rounds, the wait prediction holds, and no clean cell worsens by > 1 %.
       If it pays only under BBR, it waits on item 2. Otherwise drop for good.
     * *Where this host saturates:* nothing is claimed above the cells' 20 Mbit ([`../rig-limits.md`](../rig-limits.md) §3);
       a round whose relay p99 is over 1 ms is `VOID`, 1/29 of the smallest saving.

   *Sources read 2026-10-22 (sha256 of each fetch):* RFC 9002 (`3a8a54ea…`) §6.1.2, §6.2.1, §6.2.4;
   RFC 9000 (`f88aae47…`) §13.2.1, §19.2; quinn-proto 0.11.18 (`a9746dbd…`, the crate) `connection/mod.rs`,
   `spaces.rs`, `config/transport.rs`, and its docs.rs page (`4b14f0c5…`); quinn 0.11.11 (`0c1a41e4…`) and
   its docs.rs `Connection` page (`d9c3f1fb…`), no `ping`; quiche `quic_received_packet_manager.cc` at
   `main` (`bf75062c…`) `MaybeUpdateAckTimeout`.
8. **Two upstream quinn items, drafted, not posted**:
   [`upstream-quinn-ack.md`](upstream-quinn-ack.md) (the patch is carried, off; whether it removes
   the session-open probe in a browser is unmeasured) and the probe-every-space companion in
   [`upstream-wtransport-settings.md`](upstream-wtransport-settings.md).
9. **A thousand stalled sessions.** `window-harness --mode stall` at 1 000 sessions on the rig, RSS
   and fds per session from `/proc`: under 300 kB and 3 fds, and the deployment manifest
   ([`../adr/disk-access.md`](../adr/disk-access.md) §6) is enough; otherwise an accept cap. There
   was no admission control at accept until 2026-12-06; the admission bound now refuses a dial past 1024
   sessions or 64 from one address before its handshake ([`../WIRE.md`](../WIRE.md) §How many sessions a server
   admits). The stall run that would size it was not made: both numbers are guesses.
10. **Reachability.** By report 3–5 % of networks impair UDP. A WebSocket carrying the same wire
    exists behind `--websocket` ([`../ARCHITECTURE.md`](../ARCHITECTURE.md) §The TCP fallback); the
    field failure rate that decides whether it is enabled is unmeasured.
11. **Stream shape under BBR**: the browser run under loss (§2, queue row HOL1) ran Cubic only
    ([`../adr/stream-shape.md`](../adr/stream-shape.md)).
12. **WebKit**: every browser number here is Chromium ([`../CLIENTS.md`](../CLIENTS.md) §On WebKit).
13. **A load that crawls for ten minutes without closing** (*dated 2026-12-12*, queue row SLOW-LOAD-CAUSE; the reading:
    `claude/work-ledger:docs/queue/SLOW-LOAD-CAUSE/read.py` and `read.txt`). In HOST-OUTAGE-LONG's run 2 (2026-12-11, one
    GitHub-hosted runner in westus3, headless Chromium, `jump.mjs` cell O at `22f54af48`, 15 frames of `dbts_b1`; the lab host
    at `claude/release-v0` `621caeaa5`, so **`cubic-restart`**, BBR not yet the default; the host's path about 53 Mbit/s),
    2 of 148 visits with no cut active never ended: rounds 98 and 151, killed by the harness at 600 s.
    * *Measured* (the server's path rows, sessions 279 and 334): a steady crawl from the first row to the client's death. Each
      minute: 32–41 kB/s, 6.0–7.9 % of packets lost, the window 3.7–16.8 kB, RTT 159–200 ms against a 159 ms floor. Over the
      whole session 6.9 % lost, 923 and 946 congestion events (5.8 and 6.0 % of packets), median window 7.7 and 7.6 kB, no
      black hole, MTU 1 452. (*corrected 2026-12-12, row SLOW-LOAD-CAUSE-FIX*: `congestion_events` is not the number of window cuts. quinn-proto 0.11.19
      `connection/mod.rs` adds one on every batch of lost ack-eliciting packets, "if lost_ack_eliciting {
      self.stats.path.congestion_events += 1;", and `congestion/cubic.rs` `on_congestion_event` returns without a cut
      while "sent <= recovery_start_time". The counter is an upper bound on cuts, not a loss-event rate: session 209 of
      the same jobs counted 857 in 41 s and kept a 1.5 MB median window.) Already in the first second: 5 of 57 and 6 of 40 packets lost. The 129 sessions of the same jobs
      that sent over 30 MB carried 33–43 MB each with a median window of 1.9 MB, at 0.2–24 % loss, over the same RTT. (*corrected 2026-12-12, row SLOW-LOAD-CAUSE-FIX*: why the same loss did not crawl there, *measured*,
      `claude/work-ledger:docs/queue/SLOW-LOAD-CAUSE-REVIEW/review.txt`: those sessions lost in bursts, 0.08–0.20 counted
      events per lost packet and 1.5–3.1 k packets lost in one second, at rates above the path's, an overflow they made
      themselves; the six that lost 8–23 % after their first 5 s kept 1.5–14.5 MB median windows. The two crawls lost evenly:
      0.84 and 0.87 events per lost packet, every second, at 0.3 Mbit/s, far below the path. √(1.5/p) below holds for spread
      loss only: a burst costs one cut, however many packets it drops.) The visit before
      each crawl and the visit after it were normal (session 280 sent 18.7 MB in its first 4.6 s) (*corrected 2026-12-12, row SLOW-LOAD-CAUSE-FIX*:
      wrong twice. Session 334, round 151, was run 2's last visit, with none after it. The visit after 279, round 99, session
      280, was c3's 60 s cut visit, not a normal one: `outage.jsonl` `"session": 280`, fill 81.8 s, a `failedUtc`. Its first
      4.6 s at full speed stand.), and the runner counted no
      socket-buffer drop (`rcvbuf_errors=0 0`).
    * **What holds the session at a crawl** (*derived*): Cubic's response to the loss. RFC 9438 §4.3 quotes [FHP00]: "the
      average congestion window size of AIMD(α, β)" is √(α(1+β) / (2(1−β)p)), and Cubic's Reno-friendly region matches Reno's
      AIMD(1, 0.5), so the window is √(1.5/p) packets, p being "the packet loss rate". At the measured 6.9 % that is 4.7
      packets, 6.8 kB, or 40 kB/s at 171 ms. At the loss-event rate, 5.8 %, it is 5.1 packets, 7.4 kB, or 43 kB/s. The
      measured values are a 7.6–7.7 kB median window and 37 kB/s. (*corrected 2026-12-12, row SLOW-LOAD-CAUSE-FIX*: 5.8 % is the counter's rate, an upper
      bound on cuts, not a loss-event rate; the 6.9 % figure stands, and fits because these losses were spread.)
    * **Why nothing closed it** (code reading at `621caeaa5`, *theory*): the client re-dials only after silence. `watch()` in
      `client/transport/downloader.js` treats "No byte for `quietMs` while frames are owed" (3 s) as a dead path, and "A frame
      slower than the wait still moves bytes". At 37 kB/s a byte arrives every few tens of milliseconds. QUIC's idle timer
      likewise never fires while packets flow. Each session closed 30.0 s after the harness killed the browser, which matches
      quinn-proto 0.11.19's default (`max_idle_timeout: Some(VarInt(30_000))`, "30 second default recommended by RFC 9308 §
      3.2"). Whether wtransport keeps that default was not read.
    * **Candidates the rows exclude**: flow-control credit (a sender held back by credit keeps its window; these windows were
      cut 923 and 946 times; *corrected 2026-12-12, row SLOW-LOAD-CAUSE-FIX*: the counter bounds cuts from above, so the exclusion rests on the 7 kB
      window itself); the flow's own queue (the RTT stayed within 41 ms of its floor at 0.3 Mbit/s); the runner's socket
      buffer (zero drops); a cut left on the host (`egress-profile clear` deletes the root qdisc, `profile.csv` reads
      `cleared`, and the next session ran at full speed).
    * **What the rows cannot tell**: where the steady ~7 % comes from. Two candidates fit and neither is tested. (a) A load
      balancer on the path that hashes the 5-tuple onto one lossy member. RFC 2992 §1: "performing a hash (e.g., CRC16) over
      the packet header fields that identify a flow", so one source port keeps its path while the next visit's port does not.
      (b) Spurious losses from reordering on that one flow. RFC 9002 declares a packet lost "kPacketThreshold packets before an
      acknowledged packet" (3), or after 9/8 of an RTT. The rows count losses, not duplicates arriving. Both crawls began in the
      settle phase of a 300 s cut (319 s and 182 s after the link returned). Run 1's two such phases had none, and two events
      cannot separate this from chance.
    * **Whether it happened before**: no other host job's server rows hold a session with a median window under 30 kB for over
      30 s (16 jobs, about 350 sessions, 12-09 to 12-12, BBR-HOST-THREE's five profiles included). HOST-OUTAGE-LONG run 1:
      0 of 167; HOST-OUTAGE's uncut reference: 0 of 389. H2-ARM-RUN and H2-ARM-EXT have no clean-profile visit slower than 10×
      its cell's median in 6 069 rows; their outliers are all under netem loss of 1 and 3 %. TCP-IDLE-ADOPT's and
      TCP-IDLE-CHECK's rows hold no error.
    * **Proposed check** (not run): about 300 uncut cell-O visits against the current release (BBR, the default since
      RANKED-ADOPT). Each visit records its UDP source port and the browser's QUIC counters (duplicates received). When a
      visit's rate stays under a tenth of the median for 30 s, the harness opens a second session from the same runner at once,
      runs a 30 s capture of that 5-tuple on the host, and takes the host's qdisc and `nstat` drop counters. A crawl the second
      session does not share, with packets leaving the host, points at (a); duplicates at the client point at (b). *Prediction*
      (theory, §1 "random loss → BBR"): BBR does not cut on loss alone, so the same 7 % flow should fill rather than crawl. A
      client rule that re-dials a session whose bytes still flow but far below its peers would escape (a) but not (b). That is
      a floated idea, owed a comparison, not a build.

**Closed — reopen only on new evidence.** A payload above 1 472 bytes for browsers (§5). 0-RTT and
TLS resumption: a browser never resumed a WebTransport session in 216 dials, and the draft forbids
CONNECT in 0-RTT. Connection pooling, and the browser's `congestionControl` hint, which shapes only
its send side, which carries only asks. A 10-segment clamp everywhere (§5). Per-frame without
priority, `send_fairness`, a fixed stream pool (§2). `yield_now`, `--workers` above the cores, per-core
endpoints until §6's conditions (§6). The persistent-congestion and reordering thresholds as levers
(§3). The bounded BBR, the slow-start exit and the idle restart, retired (§1, §3). `aws-lc-rs`,
mimalloc (§3, §4). Window equalisation
([`../adr/transport-quic-stream-receive-window-defaults.md`](../adr/transport-quic-stream-receive-window-defaults.md)).

---

## Proposed: the congestion controller, on real links

*2026-10-20, a design review for the owner. Theory and this file's own rows: nothing built or timed. A figure marked
(D) is derived, not measured; every other figure names the row it comes from.*

**The question.** The server ships one controller by default and four by flag; three proposals (#37, #40, #41) wait
for phone runs. What does each controller do with its window, what has been measured and under which link, what can
the lab not show, and what must the real-link run carry so that it decides them?

### Background: what a controller decides

QUIC sends only while *bytes in flight* (sent, not yet acknowledged) are under the **congestion window**. The
controller is the code that moves the window: up as acknowledgements arrive, down when a loss says "too much". It
decides nothing else; quinn picks what to send and paces it.

```
 server                                                       phone
 ┌──────────────┐  frames  ┌───────────┐  ≤ window in flight   ┌────────────┐
 │ fill / asks  ├─────────►│ quinn     ├──── paced at ────────►│ radio link │──► browser
 └──────────────┘          │ send loop │  1.25 × window / srtt │ + its queue│      │
                           └─────▲─────┘                       └────────────┘      │
                                 │ window                                          │
                           ┌─────┴──────┐  on_ack (bytes, rtt sample)               │
                           │ controller │◄──────────────────────────────────────────┘
                           └────────────┘  on_congestion_event (a loss, or a CE mark)
```

Two signals reach it, and the whole question is what each means on a phone's link:

* **a round-trip sample per acknowledgement**: its rise over the minimum is the queue in front of the phone;
* **a loss**: either the queue overflowed (*congestive*, sending less helps) or the radio dropped a packet
  (*random*, sending less does not help, §1 *Controller: two answers*).

### The mechanism today, controller by controller

| `--congestion` | how the window moves | on a loss | what it costs |
| --- | --- | --- | --- |
| `cubic` | slow start doubles it each round trip from 12 000 B; then grows along a cubic curve back to the window of the last loss and past it | ×0.7 on every loss event, whatever the cause | random loss holds the fill to its loss bound: 5.7 of 103 Mbit/s at 1 % (D, *Beyond Cubic and BBR*) |
| **`cubic-restart`, the default** | as `cubic` | as `cubic`; but a loss whose packets all predate a silence of four round trips replaces the inner Cubic with a fresh one, back in slow start (`server/src/transport/restart.rs`) | nothing measured: a tie off the blink (row LOSSCC, *Under 1–5 % loss*) |
| `bbr` | quinn's BBRv1: window = 2 × the highest delivery rate ever seen × the lowest round trip ever seen; starts at 240 000 B | ignored | stands its own queue: 43–77 ms behind 200 packets, 294 behind 1 500 (row CC1, *Priced in a browser*); 94–99 % from a TCP neighbour behind a shallow FIFO (rows NBR, FQC) |
| `bbr-bound` | `bbr` capped by v3's loss bound, at a round's loss rate (`server/src/transport/loss_bound.rs`) | over 2 % in a round cuts the cap | failed its rule (rows 103–107, *The bound, reviewed*) |
| `cubic-classify` (lab build) | as `cubic-restart` | skipped when the last acknowledged packet's round trip was under min RTT + q\*, q\* = max(4 ms, min RTT ÷ 8); CE and persistent congestion always cut (`lab/cc-classify/src/lib.rs`) | blind behind a deep queue its own fill built (*Measured: CLASSIFY*) |

```
window   cubic / cubic-restart          bbr                    cubic-classify
  ▲      /\    /\    /\                ┌──────────────          /\        ← cut only when the
  │     /  \  /  \  /  \     loss      │  2 × bw × min RTT     /  \  /‾‾    loss met ≥ q* of queue
  │    /    \/    \/         ×0.7      │  (loss ignored)      /    \/      (random losses pass)
  └──────────────────────► time        └──────────────►      └──────────────►
```

**Which build runs which.** The default build runs `cubic-restart` at quinn's 12 000 B initial window and 333 ms
initial RTT, quinn's pacer and send window, every flow-control window at quinn's default (*The tree as it builds*).
`cubic-classify` exists only with `--features lab-classify`; the controller trace (`lab/server-telemetry/src/cc_trace.rs`,
the window per batch of ACKs and every congestion event) only with `--features telemetry`. **Why `cubic-restart`:**
it is Cubic, the safer error when the loss mix is unknown (63 % worse if wrong against 48 %, §1), plus −4.6 to −6.6 s
a fill after a dropped blink and a tie elsewhere (row W3, *After a blink*). BBR is not the default because it
regresses clean cells (+2–3 % at 5 Mbit, +12–13 % at 50 Mbit with ±20 ms jitter, row LOSSCC) and because of its queue
and neighbour cost; whether loss's 4–25× outweighs that is open, §9 item 2.

### What the repository has measured, and through what

All through `lab/scripts/link_impair.py` (iid or Gilbert–Elliott loss, a FIFO or CoDel, rate traces), mostly headless
Chromium 141 in a container; fill time, so throughput is not also quoted.

| claim | number | source |
| --- | --- | --- |
| under random loss BBR is the larger lever | 0.04–0.76 of `cubic-restart`'s fill at 1–5 %, both codecs | row LOSSCC, §1 *Through the whole product* |
| the classifier gives most of it back where the queue is shallow | 0.08–0.30 at 1–2 % on 20 and 50 Mbit; **0.68–0.86 at 5 Mbit** | row CCMEASURE, *Measured: CLASSIFY* |
| … and keeps a neighbour's share | 77.1 % against 75.5 % shallow, 17.6 against 16.0 deep; **43.4 against 50.5 on LTE-loaded** | the same |
| it ties clean cells within the rig's spread, not to 1 % | 0.979–1.030, two of sixteen cells over 1.01 | the same |
| most of BBR's clean gain is its 240 kB initial window | Cubic at 240 kB: 0.72–0.91 of the fill; BBR at 12 kB: 0.94–1.16, 1.44–1.76 with ±20 ms | row CCATTRIB, *The way out, surveyed* R1 |
| a 38 400 B initial window speeds a fresh ask | −26 to −38 %; +12 to +25 % on a 250 KB ask behind a 10-packet queue | row 181, [`link-conditions.md`](link-conditions.md) §Re-measured, *IWDEEP* |
| … and adds nothing after the opening ask | −5.6 to +1.0 % on the push-opened control | the same |
| a 100 ms initial RTT saves a lost first flight's wait | +695 to +701 ms in Chromium and Firefox; rule failed on `cold_open` with the chain and on LTE-loaded's congestion events (both arms) | row 139, §3 *Measured: IRTTMEASURE* |
| BBR ties or beats Cubic on picked phone-like profiles | 1.0–2.3× the fill (7.3× on uniform loss) | row PROF, *Link profiles close to a phone* |

**Where the host saturates.** The relay delivers 17.6, 98.9 and 181.6 Mbit/s at 18, 103 and 309 (row 181): nothing
above ~180 Mbit/s is claimed. The browser's receive path costs ~9.8 ms of CPU a MB on the workstation, near 100 MB/s
([`../rig-limits.md`](../rig-limits.md) §1). Row CCMEASURE's host voided most visits (605 of 840 grid visits), so its
strict pairs are 0–7 a cell.

### What loopback and emulation cannot show

* **The receiver bound.** On loopback the browser's receive thread is the clock, so no sender lever moves a fill there
  (BBR was 8.5× *slower*, [`../rig-limits.md`](../rig-limits.md) §1). A phone's receive path is slower again,
  unmeasured. Where the phone, not the link, binds, every controller ties by construction.
* **Real radio loss is not the relay's random loss.** The relay drops independently of rate and delay. A radio
  retransmits at its own layer, which by report leaves ~10⁻⁵ residual loss and turns the rest into **delay**
  (§1 *Why two answers*: unverified); it fades and hands over in bursts; it swings its rate; and on cellular each user
  has a deep queue of their own (Sprout §2, *Beyond Cubic and BBR*). A delay spike reads as queue to the classifier,
  which then cuts: the safe error, today's Cubic. Whether real losses meet a queue under q\* is the deciding fact,
  and no emulated row can supply it.
* **The phone's own ACKs.** Chromium builds ACKs in user space and yields every 32 packets or 2 ms
  ([`../rig-limits.md`](../rig-limits.md) §1), and does not advertise `min_ack_delay`, so the server cannot ask it to
  ACK sooner ([`../CLIENTS.md`](../CLIENTS.md) §ACK frequency, by browser; headless 141 only). A phone under load, or
  a Wi-Fi link that aggregates frames, ACKs in bursts: BBR's bandwidth sample (the lesser of two send and two ACK
  rates) and the classifier's latest round trip then read the phone's CPU or the air's scheduling, not the queue. Not
  measured anywhere.
* **Blink: hold or drop.** The restart's win is the dropping model's; held, an outage costs only its length (row N2,
  *After a blink*). Which a radio does is a device's (§9 item 4).

### The levers, and what decides each across the band

The band is the direction's: Wi-Fi to cellular, RTT 10–200 ms, loss 0–5 %. Every lever below is a flag today
(configuration, not structure) except `cubic-classify`, which is a lab feature.

| lever | today | if the link is… | then | decided by |
| --- | --- | --- | --- | --- |
| **controller** | `cubic-restart` | clean, or loss mostly congestive | `cubic-restart` (the classifier is the same code path) | the queue at each real loss, and its trend in the second before |
| | | random loss behind a shallow queue (the queue at the loss under q\*) | `cubic-classify`: 0.08–0.30 of the fill, no neighbour cost (CCMEASURE) | the same |
| | | random loss behind a deep queue its own fill built (cellular's 725 ms buffer, (D)) | only `bbr` gains, paying its own 27–294 ms queue in front of the asks | the same, plus whether that queue is the phone's own (a second flow on the phone) |
| **initial window** | 12 000 B | an ask-only session, buffer ≥ 20 packets | 38 400 B: −26 to −38 % (#37) | how shallow the shallowest real buffer is (10 packets loses) |
| | | a session opened by a fill | either: the push already skips slow start | — |
| **initial RTT** | 333 ms | a first flight lost (≈ the downlink's loss rate of opens) | 100 ms: −700 ms on those opens (#41) | how often a real open loses its first flight; handshake RTT over ~300 ms costs one spurious probe |
| **pacing** | 1.25 × window ÷ srtt, every controller | — | nothing alone: a prototype pacing at BBR's own rate overflowed as much (57.6 % against 47.8 %, 3 rounds, row CC1) | only a BBRv3 port would need it |
| **ACK frequency** | not requested | — | unreachable: no browser measured advertises `min_ack_delay` | a browser that does (Chromium 148 unchecked) |
| **send window** | quinn's 10 MB | any | does not bind one session: Chromium's 6 MiB stream credit binds first above ~69 Mbit/s (D); a stalled client costs 180 kB | a smaller window would cap the queue by capping what is sent, which the direction excludes (no server caps) |

`cubic-classify`'s q\* drops RFC 9406's upper clamp: the RFC's threshold is max(4 ms, min(min RTT ÷ 8, 16 ms)), the
lab crate's has no 16 ms ceiling, so it differs above a 128 ms minimum RTT (25 ms at 200). Inside the band's top end
only; it is the code CCMEASURE measured.

### What a real-link run needs

[`../devices.md`](../devices.md) D2 (the phone's own links) has no controller arm; D3 (the controlled grid) has
`cubic-restart` and `bbr`, at their own initial windows. Neither carries the controller trace or `cubic-classify`.
What a controller block needs:

* **Devices:** the Samsung on Android 16, Chrome and Firefox (D0 records the versions); the Oracle machine as the
  server (two burstable cores: no server-CPU claim, medians only, [`../rig-limits.md`](../rig-limits.md) §9); the
  local machine's Chrome on the same Wi-Fi as the control that separates the phone's receive path from the wire.
* **Build:** one `series-server` with `--features telemetry,lab-classify`, every arm on its own port, each printing
  its banner, and the trace written per arm. A lab-featured build on the Oracle machine is a choice (question 2).
* **Links**, recorded, never chosen for the result: home Wi-Fi; cellular at rest; cellular with a video playing in
  another app (whether the phone's queue is its own). Pre-flight per block: idle RTT and a clean fill's rate; an arm
  at the phone's receive ceiling ties by construction and says so.
* **Arms, each differing from `cubic-restart` in one lever:** `cubic-restart`; `cubic-classify`; `bbr` at
  `--initial-window-bytes 12000` (CCATTRIB: as shipped, `bbr` mostly measures its window). The window and RTT levers
  stay D2's and D4's own arms, not crossed with these.
* **Protocol:** Williams-ordered, interleaved inside every round, n ≥ 10; the product's downloader; a fill with an ask
  during it, then a fresh ask; every frame exact or the pair is void; both readings where voids exceed the bar.
* **Read from the trace, per session:** the queue (srtt less min RTT) at each loss and over the second before it; the
  standing queue a fill builds; CE marks; the delivery rate per 100 ms. These are *Beyond Cubic and BBR*'s
  measurements 1, 2, 4 and 5; 3 is the video arm.

### The options

| # | option | what it changes | what it costs |
| --- | --- | --- | --- |
| A | **observe first**: D2's `cubic-restart` arm on the telemetry build, nothing else | reads the queue at each real loss: whether the classifier could fire on these links at all | a feature flag on the field build; one more trace file per session; no new arm |
| B | **a controller block in D2** (the arms above) | the paired fill and ask per link class; decides #40 on a real link | an evening per link class; the `lab-classify` build in the field |
| C | **`cubic-classify` into the product** (#40, rebuilt) | the default on lossy shallow-queue links, 0.08–0.30 of the fill | ~105 lines of code and 70 of tests from `lab/cc-classify/src/lib.rs` into `server/`; a flag back to `cubic-restart`; LTE-loaded's −7 points |
| D | **retire `bbr-bound`** | 261 lines fewer, one flag fewer; nobody should pick it (*The bound, reviewed*) | a retired idea's code goes to history, as the bounded BBR's did |
| E | status quo | nothing | the 4–25× under random loss stays unclaimed until a run |

**Not proposed again:** BBRv3 in full (~2 000 lines and a pacer), a controller switch mid-connection (closed by row
LOSSCLASS), FEC, several connections, a pacer patch alone, the bounded BBR. The delay cut (DELAYCUT) waits on a
classifier that passes; option A's queue-at-loss is the new evidence that would reopen it, if it shows real losses
behind the phone's own deep queue.

**State of the three proposals.** #37 (`543afcd2`, 38 400 B by default), #40 (`d7c6fe59`, `cubic-classify` by
default) and #41 (`3054d01b`, 100 ms by default, the repeated-Initial reply removed) each conflict with
`claude/av1-unified-mainbase` today: #40 predates the classifier's move to `lab/cc-classify` (row 264). Each is a
default and a test, so each is cheaper rebuilt on the base the phone run uses than merged.

### Questions for the owner

1. **Observe before comparing?** Option A answers whether the classifier can matter on your links before an evening
   of arms (B). Run A first, or A and B together in one evening?
2. **The field build.** The controller block needs `telemetry` and `lab-classify` on the Oracle machine. Acceptable
   for D2, or only on the local machine in D3?
3. **`bbr` in the block at 12 000 B, or as shipped at 240 000?** At 12 000 it differs in the controller alone; as
   shipped it is what `--congestion bbr` gives a user. One of them, or both (a fourth arm)?
4. **`bbr-bound`: retire it?** It failed its rule (row 107) and nothing builds on it.
5. **The q\* ceiling.** Align `cubic-classify` with RFC 9406's 16 ms clamp before the phone run (the run then
   measures a slightly different arm from CCMEASURE), or keep it as measured?
