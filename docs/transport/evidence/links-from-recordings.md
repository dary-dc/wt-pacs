# Links from open recordings: which ones the controller tests replay

*2026-12-26, a worker session. Sources read and fetched from this container; the relay check ran in this container
(4 cores, no lab host, no phone). No controller is judged here.*

**The decision.** The controller tests replay links through `lab/scripts/link_impair.py --trace`. Until now they replayed
three 2012 LTE recordings and step traces (`../../rig-limits.md` §3, *Phone profiles*). This page picks the least set
of open recordings, at most six, that holds the behaviours [`links-and-needs.md`](../links-and-needs.md) §3 says threaten
what we need — **steady, a sudden fall, a sudden rise, a handover's gap, idle to active** — and checks that the relay
delivers each one's own rate, so a test that cites one replays what was recorded.

* *A recording the relay delivers* (within one packet a 100 ms bin, §Protocol): the tests may replay it, at its own rate.
* *One it does not*: the tests claim nothing from it past the rate where the host saturates; a window of the same
  recording under that rate, or the next-best recording, takes its place.
* *A behaviour with no open recording*: a synthetic one from cited figures, `synthetic-` in its name.

Labels: (S) a source, quoted; (M) computed here from fetched bytes by the named script; (D) arithmetic on those; theory
is said so.

## Read

Each is fetched by [`lab/link-recordings/fetch.sh`](../../../lab/link-recordings/fetch.sh) at a pinned commit and SHA-256,
into `lab/.traces/links/`, never committed.

| recording | source, year, licence | what it recorded | what it cannot say |
| --- | --- | --- | --- |
| **LTE driving** (`TMobile-LTE-driving.down`) | mahimahi's traces at `f1346c38` (S: the repository's `COPYING`, "GNU GENERAL PUBLIC LICENSE Version 3"); recorded 2012 for Sprout (already cited as such in `links-and-needs.md` §1) | a **saturated downlink**: "Mahimahi records time-varying link rates using a Saturator, which saturates both the uplink and downlink with MTU-sized packets (e.g., 1500 bytes) to ensure that the base station always has packets to deliver. The endpoint then records the arrival time of each packet" (S, CellReplay §2, of this method). 1 ms resolution | loss, the queue's depth, the round trip; the cell or the handovers; a light workload's rate (next row); one US operator, 2012 |
| **5G mid-band, stationary and driving** (`tmobile/stationary-good`, `tmobile/driving`, `down-heavy-pdo`) | CellReplay, Sentosa et al., NSDI 2025, repository `williamsentosa95/cellreplay` at `2ca662cb` (S: its `LICENSE`, "GNU GENERAL PUBLIC LICENSE Version 3"); the archive's files are dated 2023-11 to 2024-02 | the same saturator (its "heavy PDOs"), 1 ms resolution; Table 2 (S): stationary-good "UEs were in an office near a window", 5G MB; driving "UEs was with the user driving in a loop around the university area", 5G MB; "both probing devices were attached to the same cell in all tests, except in the driving case" (S, §5.3) | as above; **which gap is a handover** (cells are not logged). And the heavy trace overstates a light flow: "cellular providers allocate delivery rates (i.e., bandwidth or PDOs) differently for light and heavy workloads. The Saturator forces the link into its heaviest workload mode, which generally increases the available bandwidth" (S, §3). Its light-workload traces (`*-light-pdo`) record that, in a format the relay does not replay |
| **5G and LTE driving, cells logged** (`Download/Driving/B_2020.01.16_07.26.43.csv`) | Raca, Leahy, Sreenan, Quinlan, "Beyond Throughput, The Next Generation: A 5G Dataset with Channel and Context Metrics", MMSys 2020, repository `uccmisl/5Gdataset` at `306d92eb` (S: its `LICENSE`, GPL-3.0); rows dated 2019-12 to 2020-02, one Irish operator | **an app's traffic**, not a saturator: "client-side cellular key performance indicators (KPIs) comprised of channel-related metrics, context-related metrics, cell-related metrics and throughput information. These metrics are generated from a well-known non-rooted Android network monitoring application" (S, README), during "two application patterns(video streaming and file download)" (S); the file-download rows only are used. **One row a second**: the rate (`DL_bitrate`, kbit/s), `NetworkMode` (5G or LTE) and `CellID` | anything under a second (a handover's gap among it); the link's capacity, since a download's rate is the app's; loss, queue, round trip under load. In this file 334 of 2 089 seconds have no row (M, `rate_log_steps.py`), held at the second before |
| *Read, not chosen*: Hassan et al., SIGCOMM 2022 artifact `SIGCOMM22-5GMobility/artifact` at `c612c6fe` | 2021, three US operators; **no licence file** in the repository (M: its tree) | the modem's PHY rate once a second with each handover's event (`figure12-scg_mod_bwd_impact/BNL-WLOOP-IPERF.csv`, mmWave, up to ~2.4 Gbit/s, M) | under a second, as above. Already the source of the handover figures in `links-and-needs.md`; no licence to replay it under |
| *Read, not chosen*: Lumos5G 1.0, Narayanan et al., IMC 2020 | its project page names no licence (S: `networking.umn.edu/lumos5g`, read 2026-12-26); download through a file-sharing link | mmWave, walking and driving in one city, rates once a second | under a second; multi-Gbit, past this relay's ceiling (§Results) |
| *Not fetched*: NemFi, Mishra et al., 2021 ("NemFi’s source code, and network traces: https://gitlab.inria.fr/mabhishe/nemfi", S) | the host answered every request from this container with "the site you are looking for is temporarily busy" (2026-12-26 03:50–04:00 UTC) | Wi-Fi in a lab, saturated, by the paper: "(1) Ideal with stationary client and server machines that are 2 meters apart. (2) Static and far scenario … (3) Mobile scenario, with the client machine moving indoors to replicate home/office mobility patterns" (S, §4) | **not busy Wi-Fi**: no other station is named in the scenarios |

**Busy Wi-Fi has no open recording found.** Searched 2026-12-26 for delivery-opportunity or rate traces of a contended
access point (home, campus, venue): the Wi-Fi datasets found are packet captures, signal or airtime surveys, or the lab
traces above. A synthetic one is **not written**: the figure it would need, how fast a busy access point's share changes,
is "not known from a source here" (`links-and-needs.md` §1 *Home Wi-Fi*), and a trace made from a guess would be cited as
a link. This is the one environment the brief named that the set does not hold.

## Protocol

Pre-registered here, pushed before the counted runs (the commit is cited in §Results). The thresholds were fixed
before `segments.py` was first run; its first pass over the candidates chose the windows below, and is not a counted run.

**Behaviours, by `lab/link-recordings/segments.py`** over a trace's one-second rates: *steady*, the 30 s window of least
coefficient of variation; *a sudden fall*, a 2 s mean at least 2× the next 2 s mean (a *rise* the reverse), events at least
5 s apart; *a gap*, a run of at least 99 ms with no delivery opportunity (the handover bound of `links-and-needs.md` §3),
counted again at 156 ms (QUIC's persistent-congestion floor there). *Idle to active* cannot be in a saturator's trace (its
sender never idles).

**The relay check, by `lab/link-recordings/relay_check.py`.** One window of a trace is replayed through the relay (UDP
plane, `--queue-pkts 20000`, uplink unlimited, `--self-timing`) to a local echo; the sender sends 1 500-byte datagrams
open loop at 1.2× the window's busiest 100 ms bin, so the queue never empties, and each 100 ms bin's deliveries are
compared with the window's own opportunities in that bin. **A run passes** when the delivered total is within one packet
a bin of the trace's, the relay's self-timing is not `VOID` (p99 lateness over 1 ms), and the sender reached 95 % of its
rate. **A window is delivered** when all three runs pass.

| window | trace | from, length | holds |
| --- | --- | --- | --- |
| W1 | 5G mid-band stationary | 533 s, 30 s | steady |
| W2 | 5G mid-band driving | 995 s, 20 s | a fall, a 345 ms gap, a rise |
| W3 | LTE driving | 15 s, 30 s | falls, a 1 058 ms gap, rises |
| W4 | 5G and LTE driving, cells logged | 340 s, 60 s | 5G → LTE and back, with the rate either side |
| C50, C100, C150, C250 | flat, `gen_step_trace.py` | 10 s at 50, 100, 150, 250 Mbit/s | the host's ceiling, apart from any trace's shape |

Three rounds; in each the seven windows run in an order drawn by `random.Random(20261226 + round).shuffle`.

**Predictions** (theory). W3 and W4 (≤ 60 Mbit/s peaks) pass: the relay's existing check delivers a 7.8 Mbit step trace
exactly (`rig-limits.md`, `--trace`). W1 and W2 (~245–320 Mbit/s) may not: the relay is one Python process forwarding
datagram by datagram, and the TUN plane was claimed only to 100 Mbit (`rig-limits.md`, `--tun`); the flat controls say
where. *Refuted* if W3 or W4 fails (then the relay is wrong, not the host), or if a flat control passes at a rate where
its trace window fails (then the trace's shape, not the rate, is what the relay cannot follow).
