# Does the TCP fallback keep its window through a silence?

The question: should the deploy set `net.ipv4.tcp_slow_start_after_idle` to 0 for our TCP senders, so an ask after a
silence rides the window the last transfer left, as WebTransport's does? Opened 2026-12-11 by the coordinator from
TCP-IDLE-CHECK; this file 2026-12-12, before any row of its run.

## 1 · Theory (sources read 2026-12-12, quoted verbatim)

**What the restart protects against.** RFC 5681 §4.1 (Standards Track):

> A known problem with the TCP congestion control algorithms described above is that they allow a potentially
> inappropriate burst of traffic to be transmitted after TCP has been idle for a relatively long period of time. […]
> In addition, changing network conditions may have rendered TCP's notion of the available end-to-end network capacity
> between two endpoints, as estimated by cwnd, inaccurate during the course of a long idle period.

> Therefore, a TCP SHOULD set cwnd to no more than RW before beginning transmission if the TCP has not sent data in an
> interval exceeding the retransmission timeout.

RFC 2861 (Experimental, made Historic by RFC 7661) is the halving form Linux implements: "the congestion window is halved
for every RTO that elapsed since the previous packet was sent".

**What Linux does** (v6.8, `Documentation/networking/ip-sysctl.rst`): "If set, provide RFC2861 behavior and time out the
congestion window after an idle period. An idle period is defined at the current RTO. If unset, the congestion window will
not be timed out after an idle period. Default: 1". `include/net/tcp.h`, `tcp_slow_start_after_idle_check()`:

```c
	if (!READ_ONCE(sock_net(sk)->ipv4.sysctl_tcp_slow_start_after_idle) ||
	    tp->packets_out || ca_ops->cong_control)
		return;
	delta = tcp_jiffies32 - tp->lsndtime;
	if (delta > inet_csk(sk)->icsk_rto)
		tcp_cwnd_restart(sk, delta);
```

So the restart never applies under a controller with its own `cong_control` (BBR); the lab host's TCP is `cubic`
(TCP-IDLE-CHECK's h3 job printed it). The value is per network namespace and a new namespace starts at 1, whatever the
host's (`net/ipv4/tcp_ipv4.c`, `tcp_sk_init()`; [`stacks.md`](stacks.md) §6.2 for the halving per RTO).

**Our TCP senders.** In the published deploy: nginx in `web` (the page, and the WebSocket on 443) and the server in
`server` (the WebSocket's upstream hop, inside the host). In host mode the server sends the WebSocket itself on the host's
network, where Docker refuses the setting: "Sysctls beginning with `net.*` […] If you use the `--network=host` option using
these sysctls are not allowed" (docker/cli v27.3.1, `container_run.md`). There the host's own value holds.

**What turning it off risks** (*theory*). After a silence the sender may send its whole old window at once (no ACK clock;
nothing in a container's forwarded path paces it, *not read*). It bites where the path changed or a queue shrank while idle:
a phone that moved cell or fell to a slower radio, a queue another flow filled, a policer's small bucket. Then the burst
overflows the bottleneck and recovery costs more than slow start would have. On a path that did not change, nothing is lost.
Under steady random loss the window is already small (Mathis: about 1.22 ÷ √p segments, ~12 at 1 %, *derived*), near the
restart window, so the setting should change little there.

**Measured already** (TCP-IDLE-CHECK, 2026-12-11, one run, the setting switched by hand in every namespace, raw rows
[`claude/work-ledger:docs/queue/TCP-IDLE-CHECK/`](https://github.com/dary-dc/wt-pacs/tree/claude/work-ledger/docs/queue/TCP-IDLE-CHECK)):
after 5 s of silence both TCP ways went from ×2.3–2.5 WebTransport's time to level with it (E −61 % WS, −58 % HTTP/2); after
1 s, −38 % and −32 % but inside the run's noise; the fill unchanged.

## 2 · The confirming run: rule, committed before any row

**Arms.** The deploy as this branch ships it (`0`: `compose.yml`'s sysctl in `web` and `server`) and the same deploy with
both containers recreated at `1` (the value a namespace gets without the line). Published mode, as TCP-IDLE-CHECK.

**Switching.** One host job (`claude/tcp-idle-adopt-tools:lab/host/idle-deploys.sh`, `94be4a33c`) recreates `server` and `web` at
every block's start, in the order 0, 1, 1, 0, …, on the host's clock, reads the value back from each container's namespace
at the block's start and end, and logs both; a block with a mismatch or a missing container is dropped whole. The same job
serves arm S's nginx (`h3.py`), which carries the H2 arm; that nginx is on the host's network, where the setting stays 1 in
both arms: **H2 is an unswitched TCP control** (its E expected no change), and WW ÷ W the QUIC placebo.

**Cells.** TCP-IDLE-CHECK's T2 unchanged (C2r, C2a, C2a5 on `dbts_b1`), `{"check": "h3", "cells": ["T2"]}`:
* **clean**: no profile, blocks of 300 s, 32 rounds;
* **loss**: `loss1-40` on the host's egress for the job, blocks of 600 s (a TCP fill is slow there), as many rounds as two
  jobs of 3 500 s hold.

**Reading.** TCP-IDLE-CHECK's reader with only the read-back narrowed to the switched containers
(`claude/work-ledger:docs/queue/TCP-IDLE-ADOPT/adopt_read.py`): E = median(X ÷ W at 0) ÷ median(X ÷ W at 1) − 1, bootstrap
95 % (10 000, seed 1), floor m = max(2 %, WW's E interval's farther end); lower, higher, no change, not decided; at least
8 kept rounds a setting; rounds kept inside one block with 5 s to spare.

**Firm differences, checked first** (*theory makes them certain*): each container reads back the block's value; H2's E on
C2a5 is no change within m (its sender is never switched). A run where either fails counts for nothing.

**Prediction.** clean, WS: C2a5 E −45 to −70 %, C2a −25 to −55 %, C2r no change (as TCP-IDLE-CHECK). loss, WS: no change
or not decided on every reading (the window is near the restart window, §1).

**Adoption rule.** The setting stays in the deploy when clean WS C2a5 is lower (the cost goes away or shrinks) and no WS
reading in either cell is higher. A WS reading higher anywhere, or clean C2a5 not lower, takes the line out and brings the
trade-off to the owner. What no cell here can show (a path that changes during the silence) is named in the verdict.

**Fixtures and limits.** `dbts_b1` frames 0–15 (34 277 351 B, the fill) and 40 (2 123 432 B, the asks); one GitHub-hosted
runner a cell (4 vCPU, software GL, a region GitHub picks); the host 2 vCPU, its path about 53 Mbit/s each way
([`host-ceiling.md`](host-ceiling.md)), which binds the fill; `loss1-40` is netem's `rate 40mbit limit 667 loss 1%`. Never a
phone, a radio, a path that changes while idle, Firefox or Safari.

## 3 · Results, 2026-12-12 (**measured**; rows and readings in [`claude/work-ledger:docs/queue/TCP-IDLE-ADOPT/`](https://github.com/dary-dc/wt-pacs/tree/claude/work-ledger/docs/queue/TCP-IDLE-ADOPT))

Deploy `524907d9a` published; every block's read-back held in every job (server and web at the block's value, the host at 1).

| cell, run (runner) | rounds kept 0 / 1 | WS C2a5 E (floor m) | WS C2a E (m) | WS ÷ W on C2a5 at 0 / at 1 | H2 C2a5 E (the control) |
| --- | --- | --- | --- | --- | --- |
| clean, 1 (Azure centralus) | 11 / 14 | −62.8 % [−76.7, −58.8] (46.2 %): lower | −52.4 % [−70.6, −7.1] (63.6 %) | +138 % / +539 % | −2.9 % [−52.1, +14.2]: not decided |
| clean, 2 (Azure westus3) | 10 / 14 | −75.2 % [−79.0, −60.0] (77.5 %): not decided | −58.0 % [−75.4, −42.8] (73.7 %) | +58 % / +540 % | −36.0 % [−50.0, +1.8]: no change |
| `loss1-40`, 1 (Azure eastus2) | 0 / 2 | not readable | not readable | — | — |

* **Firm checks.** Clean run 1 fails its control (H2's interval passes −m), so by §2 it counts for nothing. Clean run 2 passes.
* **Clean run 2 is not decided by the rule**: WS's 5 s idle cost falls by about three quarters, but the placebo (W ÷ W′, which
  the setting cannot reach) moved by up to 77 % between blocks on the idle asks, and the rule's floor is that movement. The
  fill (C2r) did not move past its 5 % floor in either run.
* **The loss cell cannot be read with T2 on this path**: 36 checks in 40 min, 23 void, most H2 and WS fills of 34 MB not done
  within the harness's 180 s (theory §1 predicted ~1 Mbit/s for cubic at 1 % loss); several W pages failed to load over the
  lossy path. A second loss job was not run: it would void the same way. Reading the burst's cost needs a cell without the
  34 MB fill.
* Not reproduced from TCP-IDLE-CHECK: the idle cost here was larger (WS ÷ W ×6.4 at 1 on C2a5, against ×2.3), on Azure runners
  where W's own idle asks varied widely.

**Verdict, with its scope.** By §2's adoption rule the line comes out (`87cc3a58e` reverts `637c4dc2c`) and the choice goes
to the owner: on this host's clean path, two runs, both point estimates say the setting removes most of the TCP fallback's
cost after 5 s of silence, and neither run met its pre-registered bar; no cell here measured the burst's cost. Hosts in
host mode would need the host's own `sysctl`, since Docker refuses it there (§1).
