# Links from open recordings: which ones the controller tests replay

*2026-12-26, a worker session. Sources read and fetched from this container; the relay check ran in this container
(4 cores, no lab host, no phone). No controller is judged here. Corrected in place 2026-12-26 after its review: the
5G ↔ LTE reading (§Results), the relay check's pass rule (§Protocol, §Results), the runs' time, the LTE trace's name.*

**The decision.** The controller tests replay links through `lab/scripts/link_impair.py --trace`. Until now they replayed
three 2012 LTE recordings and step traces (`../../rig-limits.md` §3, *Phone profiles*). This page picks the least set
of open recordings, at most six, that holds the behaviours [`links-and-needs.md`](https://github.com/dary-dc/wt-pacs/blob/7aa2cd56f6a0fef8b5121d01f431419f5ea09538/docs/transport/links-and-needs.md) (on `claude/links-and-needs`, PR 950) §3 says threaten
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

*Corrected 2026-12-26.* The rule as registered checks the **total**, not each bin, so a delivery late by half a bin
passes it (the mutants in §Results). `relay_check.py`'s `pass` is now the rule this page states: **every 100 ms bin
within one packet** of the trace's, not `VOID`, the sender at 95 %. The counted rows carry both fields; §Results gives
the registered result beside the per-bin one, with no rerun.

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

## Results

Run 2026-12-26 between 04:00:47 and 04:16:11 UTC (the protocol's commit and the rows'; *corrected 2026-12-26*: this said
04:30–04:50) in this container (4 cores, Python 3, nothing else running), three rounds in the
protocol's order, protocol at `74157dd66`; rows in
[`lab/link-recordings/rows-2026-12-26.jsonl`](../../../lab/link-recordings/rows-2026-12-26.jsonl). (M) throughout.

**The behaviours each recording holds** (`segments.py`, the whole trace):

| trace (SHA-256 of what `fetch.sh` writes) | length, mean | steady 30 s (CoV) | falls, rises ≥ 2× | gaps ≥ 99 ms, ≥ 156 ms; longest |
| --- | --- | --- | --- | --- |
| 5G mid-band stationary (`77235d20…`) | 1 174 s, 243 Mbit/s | 0.003 at 245 Mbit/s | 0, 0 | 0, 0 |
| 5G mid-band driving (`ab1ff332…`) | 1 959 s, 254 Mbit/s | 0.004 at 248 | 2, 2 | 12, 7; 576, 345, 282 ms |
| LTE driving, 2012 (`d48ff134…`) | 474 s, 12.8 Mbit/s | 0.18 at 6.4 | 23, 20 | 384, 190; 1 058, 1 041, 1 017 ms |
| 5G and LTE driving, cells logged (`83de1c19…`) | 2 089 s, 10.0 Mbit/s | 0.29 at 19.8 | 173, 159 | 228, 173: whole seconds the app moved nothing, not the link's |

**A change between 5G and LTE, either way, makes a 2× fall about 2.5 times as likely as an ordinary second.** Over its 16
driving download logs (each unzipped from the pinned archive), the 2 s mean after a second over the 2 s before, both
above zero (`for f in …/Download/Driving/*.csv; do rate_log_steps.py "$f" --events; done`, and every second by
[`falls_by_change.py`](../../../lab/link-recordings/falls_by_change.py) over the same logs):

| at the second | seconds | a fall of 2× or more | a rise of 2× or more | ratio, p10 / p50 / p90 |
| --- | --- | --- | --- | --- |
| neither mode nor cell changes | 26 943 | 3 811 (14.1 %) | 4 005 (14.9 %) | — |
| 5G → LTE | 125 | 45 (36 %) | 22 (18 %) | 0.15 / 0.84 / 3.16 |
| LTE → 5G | 122 | 43 (35 %) | 35 (29 %) | p50 0.88 |
| the cell alone | 380 | 87 (23 %) | 79 (21 %) | p50 1.03 |

The median change leaves the rate near where it was, but the spread is wide: a fall is likelier at a change of mode, in
either direction, than at any other second, and likelier than at a change of cell alone; it is not certain. A test of a
mode change is a test of a fall that may come. *Corrected 2026-12-26*: this paragraph said a change of mode "is not a
fall", from the p50 alone, without the base rate or the LTE → 5G falls. *Scope:* one operator's NSA network in one city,
2019–2020, an app's rate a second, not the link's capacity; 125 and 122 changes, so each share is ± about 4 points (D,
binomial standard error); `links-and-needs.md`'s ~8.8× is mmWave against LTE at one place, a different case (D: the two
do not contradict, they measure different things).

**The relay check** (three runs each; the rate is the window's trace rate; the sender reached its rate in every run):

| window | trace rate, busiest 100 ms | delivered ÷ trace | worst bin, packets | bins within 1 packet | relay's p99 lateness | runs passed |
| --- | --- | --- | --- | --- | --- | --- |
| W3 LTE driving | 7.6 Mbit/s, 54 | 1.000, 1.000, 1.000 | 0, 0, 0 | 298 of 298, each | 0.29–0.34 ms | **3 of 3** |
| W4 5G and LTE, cells logged | 7.4, 20 | 1.000 each | 1, 1, 0 | 599 of 599, each | 0.27–0.31 ms | **3 of 3** |
| C50 flat | 50 | 1.000 each | 0, 0, 0 | 99 of 99, each | 0.33–0.39 ms | **3 of 3** |
| C100 flat | 100 | 1.000 each | 42, 8, 0 | 97–99 of 99 | 0.45–3.85 ms | **1 of 3** (2 of 3 as registered) |
| C150 flat | 150 | 1.000 each | 50, 37, 112 | 89–97 of 99 | 1.12–7.79 ms | 0 of 3 |
| C250 flat | 250 | 1.000 each | 610, 1 271, 83 | 69–87 of 99 | 4.05–137 ms | 0 of 3 |
| W1 5G mid-band stationary | 245, 255 | 0.998, 1.000, 0.992 | 3 471, 3 114, 4 351 | 138–204 of 299 | 141–315 ms | 0 of 3 |
| W2 5G mid-band driving | 228, 347 | 1.000, 1.000, 0.992 | 2 328, 3 755, 1 953 | 85–154 of 199 | 99–113 ms | 0 of 3 |

**Where the host saturates: between 50 and 100 Mbit/s of trace rate**, the relay forwarding both the sender's 1.2× and
the trace's rate, on this container; nothing is claimed above 50. Under it the relay delivers a recording's own rate
exactly, bin by bin; over it the totals still arrive but late, by up to a third of a second at the p99, so a recording's
shape (its falls and gaps) is not replayed. The flat controls fail where the 5G windows do, so it is the rate, not the
traces' shape (the protocol's refutation not met).

**The pass rule, per bin** (*corrected 2026-12-26*; D, from each row's `bins_within_1` and `bins`): every window's
result is as registered but C100's, whose round 1 passed the total rule with a worst bin of 8 packets and 97 of 99 bins
within one, so **1 of 3**; the ceiling stands. Mutants of `relay_check.py` on W3 (M,
[`rows-mutants-2026-12-26.jsonl`](../../../lab/link-recordings/rows-mutants-2026-12-26.jsonl)): every arrival binned
50 ms late gives a total within 18 packets, a worst bin of 208, 32 of 298 bins within one, and fails; the relay given
every second opportunity delivers 9 482 of 18 964 and fails; the script as committed passes (worst bin 1). The registered
rule passes the first mutant (the review's finding). Theory, not measured: a controller's flow sends near the link's rate,
not 1.2× above it, so its ceiling may sit somewhat higher; that would not reach 245 Mbit/s.

## Verdict

*Scope: this container's relay, 2026-12-26; the recordings' own limits in §Read.*

The least set, five, holding the five behaviours:

| name | behaviours | delivered by the relay |
| --- | --- | --- |
| `lte-driving-2012` (named `lte-driving-2013` until 2026-12-26; recorded 2012) | sudden falls to 3.6× and rises to 5.3× (2 s means), gaps up to ~1 s (cause not logged) | yes |
| `5g-lte-driving-2020` | 5G ↔ LTE and cell changes with their cause logged; a 2× fall at about 35 % of mode changes either way against 14 % of other seconds, a second's resolution | yes |
| `5g-mid-stationary-2024` | steady (CoV 0.003) | **no**: 245 Mbit/s, over the host's 50–100 |
| `5g-mid-driving-2024` | a fall of 5× with a 345 ms gap, a rise of 3.7×, gaps to 576 ms (cause not logged) | **no**: 228–347 Mbit/s |
| `synthetic-idle-promote-lte` | idle to active: `link_impair.py --idle-promote 11.5:260`, from Huang 2013's `Ttail` ≈ 11.5 s and ~260 ms promotion (`links-and-needs.md` §1); no open recording replays it (CellReplay's light-workload traces record a train's start, in a format the relay cannot read) | the lever's own check (`rig-limits.md`, `--idle-promote`) |

**The controller tests can replay LTE recordings now, and 5G ones not on this relay.** A handover's gap is in the 2012 LTE
and 2024 5G driving traces, but which gap is a handover is not recorded in any open trace at under a second; the one
attributed figure stays Hassan et al.'s ~99 ms (`links-and-needs.md` §1), replayed as the relay's `blackout 99`.
Busy Wi-Fi: none (§Read).

## Open

* **5G at its own rate.** Options: the relay on a host where the check passes at ~350 Mbit/s (theory: one Python process
  is the bound here); a relay that forwards in batches; or the 5G windows replayed scaled down, named as such, which
  keeps their shape and not their rate. What decides: `relay_check.py` passing W1 and W2 on that host or relay.
* **Busy Wi-Fi.** No open recording found; NemFi's traces (lab Wi-Fi, no other station) not reachable from here.

## For the owner, in plain words

Our tests have imitated a phone's network with made-up step patterns and three old LTE recordings. I looked for public
recordings of real links that we are allowed to use. Three sources qualify, all under the GPL: the old LTE drive (2012),
a 2024 set of 5G recordings from a university group (a phone near an office window, and one in a car), and a 2019–2020
Irish dataset that logs, every second, a downloading phone's speed and whether it is on 5G or LTE and which cell tower it
is using. Two more are public but carry no licence, or record at a second's grain at speeds far beyond our tools; one
Wi-Fi set exists but is a quiet lab, and its server would not answer us. **No public recording of a busy Wi-Fi network
was found**, and I did not invent one, because nobody has published how fast such a network's share changes.

Between them the recordings show what matters to the sender: a steady link, sudden drops and recoveries, short
silences of a tenth of a second to a second while driving, and the switches between 5G and LTE. In the Irish data a
switch between 5G and LTE, either way, halves the speed or worse about a third of the time, against one second in seven
when nothing changes: a switch makes a sharp drop about two and a half times as likely, though it often leaves the speed
where it was. (An earlier version of this page said a switch was not a drop; it looked only at the typical switch and
left out how often drops happen anyway.) The wake-up of an idle phone radio is not in any recording we can play back, so it stays a setting of our relay
built from the published timings.

The catch: our link imitator plays a recording faithfully only up to about 50 Mbit/s on this machine. (The check that
says so first counted only the total delivered; it now checks every tenth of a second, which changed one result at
100 Mbit/s and none of the conclusions.) The LTE recordings
(around 8–13 Mbit/s) replay exactly. The 5G ones run at about 250 Mbit/s; the imitator still delivers the right amount of
data, but up to a third of a second late, which erases the very drops and silences we want to test. So the controller
tests can use the LTE recordings now; for 5G we need either a stronger machine for the imitator, a faster imitator, or a
slowed-down copy of the 5G recordings that is labelled as such. That choice is yours.
