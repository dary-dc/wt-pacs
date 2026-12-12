# What the path to the lab host carries (2026-12-09)

The question: before any transport claim made on the lab host, how much does the path between a GitHub-hosted runner and
the host carry each way, over TCP and over UDP, at what RTT and loss at rest, and what bounds it: the link, the host or the
runner.

## Protocol

Written 2026-12-09 02:51 UTC by the session that ran it, before any row, in
`claude/work-ledger:docs/queue/HOST-CEILING.md` §Protocol; the rule as code is `HOST-CEILING/read.py` beside it.

* **Tool**: `lab/host/ceiling.py` (standard-library Python both ends; `lab/host/ceiling_test.py`, five mutants killed).
  The host serves TCP and UDP 4434 (`ceiling.sh 2400`, one `lab-host/jobs` job); the runner's net check with
  `"check": "ceiling"` runs the client. A round: 100 UDP echo probes at 10 a second; TCP down and up 8 s each; UDP down and
  up at 12.5, 25, 50, 100 and 150 Mbit/s offered, 8 s each, 1 200-byte datagrams; the order rotated a round; two rounds a run.
* **Readings**: down is host to runner (what a viewer loads), up the other way. UDP received rate and loss
  (1 - unique received / sent); TCP the median of 0.5 s bins after the first 2 s; each side's CPU busy share and
  `/proc/net/snmp` UDP error deltas over the test.
* **Rule**: a run's UDP ceiling is its highest received rate; the stated ceiling the median of four runs, the spread their
  min and max; the bound is the receiver if its `RcvbufErrors` rose or its CPU passed 80 %, the sender likewise with
  `SndbufErrors`, else the link. Step 3 read literally gave the first bound down; the rows contradict it (§Correction).

## Fixtures and limits

The lab host (2 vCPU, about 1 GB; the deploy on H, idle; the host's egress interface's offloads as `kernel.sh` reported on
12-08). Four GitHub-hosted `ubuntu-24.04` runners (4 vCPU; their kernel `rmem_max` 1 048 576, but 4 194 304 on run 3's
us-east-1 runner, an AWS kernel), one a run, in the regions GitHub picked: westus3 twice, southcentralus, us-east-1. 64 tests. Nothing above 150 Mbit/s offered; no phone, no radio, no
region outside those four; one hour of one evening (02:53 to 03:16 UTC). The rates are a Python loop's, not the product's.

## Results (**measured**)

| | median | spread (min-max) | n |
| --- | --- | --- | --- |
| UDP down, ceiling | 52.95 Mbit/s | 52.47-53.16 | 4 runs |
| UDP up, ceiling | 52.91 Mbit/s | 52.15-53.47 | 4 runs |
| TCP down, steady | 46.85 Mbit/s | 39.39-51.07 | 8 tests |
| TCP up, steady | 44.65 Mbit/s | 32.41-49.07 | 8 tests |
| RTT at rest (echo median) | 113.65-114.91 us-east-1, 142.57-144.44 southcentralus, 158.37-160.9 westus3 ms | p95 up to 203 ms | 8 echoes |

* **Loss at rest**: 800 of 800 echo probes answered. Loss under offered load: down at 50 Mbit/s 0 to 0.8 % (carried at
  1 % in all four runs); up at 50 Mbit/s 0.7 to 1.8 % (carried at 1 % only up to 25 in all four). Above 53 Mbit/s the
  excess is lost each way (about 48 % at 100, 65 % at 150).
* **Bound, down**: outside both kernels, as up (corrected 2026-12-09, §Correction). The host's `SndbufErrors` account for
  all the lost datagrams at 50 Mbit/s offered (0.99-1.00 of them, the 5 tests with loss) but only 3-13 % at 100 and 9-28 % at
  150: at saturation 72-97 % of the excess left the host's IP layer and never reached the runner's socket, with no counter
  rising on either side (**derived**, `down-loss-vs-sndbuf.txt`). The host's queue adds burst drops below the cap: up to
  0.85 % at 50 offered, and 43 datagrams in one of the four 25 Mbit/s tests with loss.
* **Bound, up**: the link (no error counter rose on either side, the host's CPU at 16-22 %).
* **Where the cap sits**: beyond the host's kernel and the runner's, each way, at about 53 Mbit/s: the provider's shaping of
  either machine or the path, not told apart.
* **Host CPU** (the tool's, both CPUs together): about 9 % idle with the deploy up; 16-18 % sending 12.5, 22-27 % sending
  50, 36-46 % offered 100, 54-78 % offered 150 (a Python loop's cost; the product's at a rate is not measured here).

## Verdict

The lab host's path carries **about 53 Mbit/s each way over UDP** (spread under 1.5 Mbit/s across four runs and three
regions) and **about 45-47 Mbit/s over one TCP flow** (cubic, 113-161 ms RTT). The cap lies outside both kernels each way (provider
shaping of either machine or the path, not told apart); the host's queue only adds burst drops below it, so tuning the host's
queue or qdisc would not raise it. A transport result on this host claims nothing above 50 Mbit/s of delivered rate, and one under it is the transport's
only if the same test shows no host send error.

## Correction (2026-12-09, the review's blocker B1)

The first text read: "**Bound, down**: the host's own sender. From 50 Mbit/s on, the host's `SndbufErrors` rose (110 to 348
at 50; thousands at 100 and 150) while the runner's `RcvbufErrors` stayed 0 and no send call failed: the datagrams were
dropped below the socket on the host's way out (**derived**; that a full device queue counts there silently is **theory**, not
read in the kernel's source here). So the host's egress is capped at about 53 Mbit/s at or before its own interface." and the
verdict "Down, the cap is the host's own egress; up, the link." Withdrawn: the counter covers only part of the loss. What it
counts is now read in the kernel's source (Linux v6.12, `net/ipv4/udp.c`, `udp_send_skb`), verbatim:

```c
	err = ip_send_skb(sock_net(sk), skb);
	if (err) {
		if (err == -ENOBUFS &&
		    !inet_test_bit(RECVERR, sk)) {
			UDP_INC_STATS(sock_net(sk),
				      UDP_MIB_SNDBUFERRORS, is_udplite);
			err = 0;
		}
	}
```

A datagram the host's device or queue refuses is counted there and the send still succeeds (**sourced**; the host's kernel
version not checked against v6.12). Per test, lost datagrams against that counter:
`claude/work-ledger:docs/queue/HOST-CEILING-REVIEW/down-loss-vs-sndbuf.txt`.

Raw rows: `claude/work-ledger:docs/queue/HOST-CEILING/run1-48216498361.txt` to `run4-48218860791.txt`, the host's
answer under `lab-host/results:results/20261209-0252-ceiling/`.
