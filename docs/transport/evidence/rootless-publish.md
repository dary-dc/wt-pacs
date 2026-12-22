# Does rootless publish through pasta drop the server's datagrams at the tap?

The question (T7 in [`../design.md`](../design.md) §Open): must the deploy use host networking, or does the published form
of `deploy/compose.yml` serve under rootless podman? [`../network-mode.md`](../network-mode.md) §1–§2 argue from source
that pasta's tap drops datagrams when its 500-frame ring is full and that quinn reads those drops as congestion
(**theory**); §6 names the check that decides it; §7 measured rootful publish only. This page runs §6's check as written
where rootless podman exists without installing a daemon: a GitHub-hosted runner.

## Protocol (pre-registered 2026-12-22, by the session that runs it, pushed before the first counted run)

**What it decides, and what each outcome leads to**

| outcome | reading | leads to |
| --- | --- | --- |
| A | a tap drop (`tx_dropped` of the container's interface > 0) in any counted rootless load | host-side loss shown; §5 settled for host networking on its own (§6), on the link it was seen on; T7 moves to *Decided*: a rootless deploy uses `deploy/compose.host.yml` |
| B | no tap drop; on `wifi`, rootless slower than host in ≥ 15 of 18 matched loads for a controller, and its median fill > 1.05 × host's | pasta's hop costs at a home Wi-Fi rate; host networking stays required for a rootless deploy |
| C | no tap drop, B's test not met | no cost shown at that rate: the published form is admissible under rootless podman; host networking stays the deploy by the owner's 2026-12-01 choice, not by necessity |

Matched loads: the same round, the same load index `k`; 18 = 6 rounds × 3 loads. 15 of 18 is a one-sided sign test at
p ≈ 0.004 (**derived**). The `open` link decides nothing on its own (B and C read `wifi`); a drop on it is reported under A with
its link named.

**Arms**, one rootless podman, the same image (`deploy/Containerfile`, target `server`, built in the run), the same
entrypoint and server flags but those named here:

* **host**: `--network host`, the server `--bind 10.9.0.1` (`deploy/compose.host.yml`'s form).
* **rootless**: `--network pasta -p 10.9.0.1:4433:4433/udp` (podman 5's default network, named explicitly since the runner's
  podman may predate it).
* each with `--congestion bbr` (the deploy's default) and `--congestion cubic-restart` (the phone run's), four units.

**The client off the server's host**: `cold_fill --arm webtransport` (`lab/window-harness`, a native WebTransport client,
every frame byte-checked, timed from the dial to the last frame) in its own network namespace behind a veth pair,
dialling 10.9.0.1. Its datagrams reach pasta's socket from a non-loopback address, so pasta's splice bypass (local traffic
only, §1) is not taken (**derived**; checked per load by the tap's `tx_packets`, which must count the fill's datagrams).

**§Links**, set on the host side of the veth (the server's sending direction) between loads: `open` (no qdisc: the runner's
CPU binds) and `wifi` (`netem delay 10ms rate 218mbit limit 2000`: the world median home Wi-Fi goodput and idle RTT of
[`../link-profiles.md`](../link-profiles.md) §1, *Home Wi-Fi*).

**Order**: 6 rounds; in each, the four units in a Williams order (`lab/scripts/order.py`), each a fresh container, one
uncounted warm load on `open`, then both links in a Williams order, 3 counted loads a link. 144 counted loads.

**Readings per load**: fill time (`last_ms`); the server's `session path` line (`lost`, `congestion_events`,
`datagrams_tx`, `sendmsg`); every container interface's `tx_packets` and `tx_dropped` before and after, from its own
`/proc/net/dev`; pasta's CPU ticks (`/proc/<pid>/stat`); the runner's idle fraction (`/proc/stat`); the client's UDP
`RcvbufErrors`.

**Where the host saturates**: a load whose pasta CPU is ≥ 90 % of one core over its wall time, or whose runner idle is
< 10 %, is saturated; no fill-time claim is made from it, though its drops still count under A.

**Predictions (theory, §1–§2, by the running session)**

* P1 `open`, rootless: pasta at ≥ 90 % of a core; fill slower than host's by > 20 %.
* P2 `open`, rootless, `cubic-restart`: tap drops > 0 (a window far beyond the 500-frame ring); fewer or none under `bbr`.
* P3 `wifi` (≈ 19 000 datagrams a second, **derived**): pasta under 50 % of a core; no tap drop under either controller
  (quinn paces); rootless fill within 5 % of host's, so outcome C.
* Refuted by: P2 by no drop on `open` under `cubic-restart`; P3 by any drop on `wifi`, or by outcome B.

**Fixtures and limits, named before the run**: one GitHub-hosted `ubuntu-24.04` runner (4 vCPU, a shared VM); a synthetic
series of 92 frames × 250 000 B (23.0 MB a fill, near `dbts_b1-q8-g8`'s 23.2 MB; incompressible seeded bytes,
`lab/scripts/gen_live_cell_fixture.sh`); client and server on one machine, so they share its CPU; a veth and netem, not
a NIC, a radio or a phone; the native client's receive windows (6 MiB a stream, 15 MiB the connection), not a browser's;
quinn's stack on both ends. Times are compared only between arms interleaved on that runner, never quoted as a phone's.

Harness: `lab/network-mode/` (`setup.sh`, `run.py`, `ask.json`), run by `.github/workflows/network-mode.yml` (at `110ba2809`, not carried into the release) on a push of
`ask.json` to `claude/rootless-publish`. Smoke runs (`ask.json` at 1 round, 1 load) precede the counted run to
make the harness work; their rows are kept and never counted.

*Amended 2026-12-22 after the first smoke run, before the counted run, the rules and predictions unchanged:* two readings
added, the `netem` queue's drops on the veth (`tc -s qdisc`) and the host namespace's UDP `SndbufErrors`, because the
smoke run's one rootless `cubic-restart` load on `wifi` lost 2 829 packets with no tap drop, and the loss must be placed.
`SndbufErrors` also counts a server's send that met a full buffer and was retried, so it places a loss only with the
other counters. The smoke rows: [`lab/network-mode/rows/smoke-1/`](../../../lab/network-mode/rows/smoke-1/) (its `arm`
field is overwritten by the client's and reads `webtransport`; the order is round 0's: host bbr, host cubic-restart,
rootless cubic-restart, rootless bbr).

## Results (run 2026-12-22, workflow run `50935241662` on `1fc1dd538`)

**Fixtures and limits**: one GitHub-hosted `ubuntu-24.04` runner, 4 vCPU Intel Xeon 6975P-C, kernel `7.0.0-1018-aws`;
podman 4.9.3, rootless; pasta from Ubuntu's `passt 0.0~git20240220.1e6f92b-1`, preinstalled (nothing installed); the image
built from `1fc1dd538`; run flags: the production seccomp profile only (`--cpus 2` and the `memlock`/`nofile` limits were
refused by rootless podman on the runner, so neither arm had them); the series and the client as pre-registered. 168 loads,
144 counted, every one 92 of 92 frames byte-identical. Raw rows and the last server's log:
[`lab/network-mode/rows/counted/`](../../../lab/network-mode/rows/counted/); the run's environment, each cell's `env.txt`, at
`110ba2809` only (it names the runner's checkout path, which the gate refuses on a release branch); the table is `lab/network-mode/summary.py` on
`rows.jsonl`. No load was saturated by the pre-registered rule (pasta at most 0.67 of a core, runner idle at least 0.57).

| link | controller | arm | fill ms, median [range] | loads with a tap drop | tap drops | server's lost packets | netem queue drops | pasta, share of a core |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| open | bbr | host | 200 [190–204] | 0 of 18 | 0 | 0 | 0 | — |
| open | bbr | rootless | 231 [206–235] | **8 of 18** | 1 980 | 6 801 | 0 | 0.40 |
| open | cubic-restart | host | 29 [27–32] | 0 of 18 | 0 | 13 048 | 0 | — |
| open | cubic-restart | rootless | 64 [60–108] | **6 of 18** | 3 062 | 13 638 | 0 | 0.57 |
| wifi | bbr | host | 988 [914–1 038] | 0 of 18 | 0 | 0 | 0 | — |
| wifi | bbr | rootless | 962 [913–998] | 0 of 18 | 0 | 0 | 0 | 0.20 |
| wifi | cubic-restart | host | 956 [953–958] | 0 of 18 | 0 | 0 | 0 | — |
| wifi | cubic-restart | rootless | 955 [952–959] | 0 of 18 | 0 | 50 923 | 50 923 | 0.20 |

Matched loads (**measured**): on `wifi`, rootless slower in 7 of 18 under `bbr` (median ratio 0.974) and 7 of 18 under
`cubic-restart` (0.999); on `open`, 18 of 18 under both (1.157, 2.206). Every rootless load's tap counted 19 073–19 081
datagrams on `wifi` and about 16 200 on `open`, so the splice bypass was not taken. The pasta share is over the load's wall
time, which includes the client's start; over the fill alone it is about a fifth higher (**derived**).

**Where the losses were (measured, placed by the counters)**: on `open`, each rootless load's server-counted loss is its tap
drops plus the client's receive-buffer drops (`RcvbufErrors`), exactly, load by load (e.g. 1 770 = 222 + 1 548). The host
arm lost only under `cubic-restart`, 13 048 packets against 545 receive-buffer drops: 23.9 a drop, near the 24-segment GSO
cap, so each drop is most likely one coalesced batch (**derived**: the host arm's batches reach the client whole, pasta's
arrive one datagram each). Both are the client's socket on the same machine overrun, a rig limit, not the server's host. On `wifi`, rootless `cubic-restart`
lost 2 828–2 831 packets in every load, each one a drop at the `netem` queue on the runner's own veth and a `SndbufErrors`
on the host (pasta's send refused), and the server counted about 1 490 congestion events a fill against host's 0; host's
loads lost nothing but sat in the queue (RTT 340 ms against rootless's 102 ms). Why (**derived**): the host arm hands the
veth GSO packets of about 20 datagrams (about 800 a fill on the veth's counter), so the queue's 2 000-packet limit holds
about 40 000 datagrams and the socket's send buffer holds the server back first; pasta hands it single datagrams from a
socket that does not hold the server back, so the same limit overflows. That is host-side loss read as congestion, as §2
argues, but at a queue the rig put on the sending host; a deploy whose bottleneck is in the network, not on the host, has
no such queue, and this run does not show it there.

**Against the predictions**: P1 refuted in part: pasta peaked at 0.67 of a core, never 0.9; the fill cost held under
`cubic-restart` (+121 %), not under `bbr` (+16 %). P2 held for `cubic-restart` (drops in 6 of 18); its "fewer or none under
`bbr`" refuted (8 of 18 loads, 1 980 drops). P3 held: no tap drop on `wifi`, pasta at 0.20 of a core, fills within 3 %; the
`netem`-queue loss under `cubic-restart` was not predicted.

**Verdict, with its scope.** Outcome **A** on `open`: rootless publish dropped the server's datagrams at the tap in 14 of 36
counted loads, under both controllers, at 0.8–2.9 Gbit/s of fill on one veth with the runner unsaturated, and the server
read them as loss. Outcome **C** on `wifi` (218 Mbit/s, 10 ms): no tap drop, fill times tie. So host networking is required
for a rootless deploy whose clients can take a fill faster than a home Wi-Fi median, and costs nothing measurable at that
median; the deploy keeps host networking (the owner's 2026-12-01 choice), now with a measured reason. Scope: one runner,
one veth, a native client on the same machine, quinn on both ends, one 23 MB series; not a NIC, a radio, a browser or a
phone; the rate at which drops begin between 218 Mbit/s and 0.8 Gbit/s is not measured.

**For the owner, in plain words.** The containers can reach the network two ways: share the machine's network directly
(host networking, what the deploy uses) or go through a small helper program that forwards each packet (rootless podman's
default). We ran both side by side on a rented test machine with a client in a separate network compartment. At a typical
home Wi-Fi speed the helper made no difference: same time, nothing lost. At full speed on the machine (about 1 to 3
gigabits a second) the helper threw packets away in about four loads of ten, and the server took that as a congested
network and slowed down. So keeping host networking in the deploy is right, and now measured rather than argued. No
decision is needed from you.
