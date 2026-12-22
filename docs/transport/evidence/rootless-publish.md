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

Harness: `lab/network-mode/` (`setup.sh`, `run.py`, `ask.json`), run by `.github/workflows/network-mode.yml` on a push of
`ask.json` to `claude/rootless-publish`. Smoke runs (`ask.json` at 1 round, 1 load) precede the counted run to
make the harness work; their rows are kept and never counted.

*Amended 2026-12-22 after the first smoke run, before the counted run, the rules and predictions unchanged:* two readings
added, the `netem` queue's drops on the veth (`tc -s qdisc`) and the host namespace's UDP `SndbufErrors`, because the
smoke run's one rootless `cubic-restart` load on `wifi` lost 2 829 packets with no tap drop, and the loss must be placed.
`SndbufErrors` also counts a server's send that met a full buffer and was retried, so it places a loss only with the
other counters. The smoke rows: [`lab/network-mode/rows/smoke-1/`](../../../lab/network-mode/rows/smoke-1/) (its `arm`
field is overwritten by the client's and reads `webtransport`; the order is round 0's: host bbr, host cubic-restart,
rootless cubic-restart, rootless bbr).

## Results

Not yet run.
