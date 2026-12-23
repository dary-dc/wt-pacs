# Do bundled sends lose to HTTP/2 behind a strict policer? The CI cell's protocol (2026-12-23)

Pre-registered by the session that builds and runs it, pushed before the first counted row; the commit that pushed it
is cited in the result. Brief: the owner, 2026-12-23, asked whether we really lose to HTTP/2 on a link with a strict
rate limit. Start: `docs/transport/evidence/h3-fetch.md` at `92df41c07` (on `claude/policer-cause-doc`) §The policer's
cause on the lab relay, whose leading cause C7 is **theory for the host**: tbf's
`limit 3kb` drops whole every bundled (GSO) send of three datagrams or more.

## The decision

| outcome | leads to |
| --- | --- |
| W collapses against H on WIRE, a policer as a wire has one (V2) | a loss a reader behind a strict policer would meet: the fix named from the arms that escape it, and its row appended |
| W collapses only where the test link's queues meet whole bundles (V1, V3), not on WIRE | a flaw of our test link: the lab profile's fix appended; the reader behind a wire policer loses nothing to bundles |
| W does not collapse on HOST or BUNDLE (neither V1 nor V3) | bundles are not the cause; C7 is refuted for the cell and the host's collapse stays unexplained |

## What the host's chain does with a bundle (**theory**, read before any row)

The host's profile is not the bare tbf the review probed ("the tbf is root, not netem's child as on the host",
`claude/work-ledger:docs/queue/POLICER-CAUSE-REVIEW/tbf-gso-1212.txt`). `lab/host/egress-profile` at `12c6a0093` (the commit
the cause section cites) builds, verbatim:

```
  tc qdisc add dev "$dev" parent "${ROOT}4" handle 7a71: tbf rate 10gbit burst $(($(<"/sys/class/net/$dev/mtu") + 64)) limit 1mb
  tc qdisc add dev "$dev" parent 7a71:1 handle 7a72: netem $args
    tc qdisc add dev "$dev" parent 7a72:1 handle 7a73: tbf $police
```

with `policer-10) echo "limit 1000" ;;` for netem and `policer-10) echo "rate 10mbit burst 32kb limit 3kb" ;;` for the policer.
Read against Linux v6.18 (`net/sched/sch_tbf.c`, `net/sched/sch_netem.c` at tag `v6.18`, read 2026-12-23 by this row):

1. The splitter `7a71:` segments a send longer than its `max_size` (its burst, MTU + 64 B): `tbf_enqueue`, "if
   (qdisc_pkt_len(skb) > q->max_size) { if (skb_is_gso(skb) && skb_gso_validate_mac_len(skb, q->max_size)) return
   tbf_segment(skb, sch, to_free);", and `tbf_segment` puts every segment into netem in one loop ("ret =
   qdisc_enqueue(segs, q->qdisc, to_free);"). So the policer never sees a bundle as one packet: the cause section's
   wording ("drops whole every GSO send") does not describe the host's chain.
2. But netem, asked for a packet, first moves **every** packet whose time has come into its child, and only then dequeues
   one: `netem_dequeue`, "if (time_to_send <= now && q->slot.slot_next <= now) { netem_erase_head(q, skb); … if (q->qdisc)
   { … err = qdisc_enqueue(skb, q->qdisc, &to_free); … goto tfifo_dequeue; }". `policer-10` gives netem no delay, so a
   bundle's datagrams are all due at once and land together in the policer's 3 kB fifo, whatever its bucket holds: two
   1 242 B datagrams fit, the rest of the bundle is dropped.

So **C7 holds on the host's chain in a changed form (theory)**: a send of n ≥ 3 datagrams loses n − 2 of them, not all n.
Single sends pass (each is dequeued as it is sent). A policer on a wire has no such queue: it passes or drops each packet
on arrival by its bucket, so a bundle within the bucket passes whole.

## Links (`link.sh`)

Two network namespaces on a veth pair, `srv` (10.77.0.1, device `vs`) and `cli` (10.77.0.2, `vc`), MTU 1500. The round trip
is 120 ms of netem delay on `vc`'s egress, so the server's egress is the profile alone. The three links:

* **HOST**: `egress-profile apply policer-10` from `12c6a0093`, run unchanged on `vs`.
* **BUNDLE**: the policer alone at `vs`'s root, `tbf rate 10mbit burst 32kb limit 3kb` (the review's probe): whole sends.
* **WIRE**: the same rate and bucket as a policer on arrival, no queue: `vc`'s ingress, `matchall action police rate 10mbit
  burst 32kb mtu 64kb conform-exceed drop`.

The server side's TCP: `cubic`, `tcp_no_metrics_save 1`, `tcp_wmem` max 4 194 304 B; the client's `tcp_rmem` max
33 554 432 B (the host's and the runner's, h3-fetch.md §What ran).

## Arms (`run.mjs`)

`Wb` our server `--congestion bbr`; `Wbo` the same with `--segmentation-offload false`; `Wr` `--congestion cubic-restart`;
`Wro` the same without offload; `H` nginx (the runner's package) over HTTP/2 on TCP 4434; `HH` H again on HOST, the A/A arm.
Each of W's arms is a fresh server on UDP 4433 for its visit (the profile shapes 443, 4433 and 4434 only). The 16 arms
(three links by five, and HH) run once a round in `lab/order.mjs`'s Williams order, **8 rounds**; the link is set before each
visit and cleared after it.

## Cell

One fresh Chromium (Playwright 1.56.1) a visit, in `cli`; the page (`page.html`) from a static server on the client's own
loopback, so only the transfer crosses the link. W: the product's `TransportSession` (`client/transport/ts/dist/session.js`)
dials and asks frame 0; H: one `fetch` of the same bytes on a fresh connection, `nextHopProtocol` read. **Timed**: from
before the dial to the last byte (`totalMs`, the reading); `askMs` beside it. Per visit: the qdiscs' (and on WIRE the
police action's) sent and dropped packets, and for W the server's `session path` line (datagrams sent, `sendmsg` calls,
lost, congestion events).

**Fixture**: 8 frames of 467 835 seeded random bytes (frame 0 of `dbts_b1-q8-g8`'s size, the one H2-ARM-EXT and POLICER-CAUSE
timed), packed by `pack-series`; only frame 0 asked. **Lacks**: the viewer (no decode, no paint), a real path, the host's
other flows sharing its bucket, Chromium 141 (the runner's Playwright build instead), any provider's policer.

## Setup check (`probe.py`, before the rounds)

20 trials of one `sendmsg` of 2, 3, 7 and 24 datagrams of 1 200 B (UDP GSO) and 24 single sends, from UDP 4433, 0.2 s apart
(the bucket full before each), through each link. **Predicted** (theory above), datagrams received of those sent:

| link | G2 (40) | G3 (60) | G7 (140) | G24 (480) | S24 (480) |
| --- | --- | --- | --- | --- | --- |
| BUNDLE | 40 | 0 | 0 | 0 | 480 |
| HOST | 40 | 40 | 40 | 40 | 480 |
| WIRE | 40 | 60 | 140 | 480 | 480 |

HOST's row is the decisive reading of the chain: all of G3-G24 received refutes item 2 above; none received refutes item 1.
A link whose probe misses is reported as measured, and its rows are read as that link, not as named.

## Predictions (**theory**) and the rule

A visit counts when its bytes are 467 835 and it has no error; one capped at 150 s counts at 150 s and is reported. Over the 8
rounds, for arms A and B: A **collapses** against B when median(A) ≥ 4 × median(B) and min(A) > max(B); **tie** when the
medians' ratio is within 0.67-1.5; else not decided.

* **V1** (C7 on whole sends): on BUNDLE, Wb collapses against Wbo and Wr against Wro. *Predicted: holds*; POLICER-CAUSE measured
  4.9 datagrams a `sendmsg`, so most sends are three or more.
* **V3** (C7 on the host's chain): on HOST, Wb collapses against Wbo or Wr against Wro. *Predicted: holds* (n − 2 of each
  bundle lost).
* **V2** (the reader's loss): on WIRE, Wb or Wr collapses against H. *Predicted: does not hold*; on WIRE each offload arm ties
  its offload-off arm and W is within ×2 of H (POLICER-CAUSE's packet-by-packet model of the same bucket: 1.58 s for `bbr`).
* **H** ties across the three links. *Theory, not sourced here*: Linux sizes a TCP send by its pacing rate, so at 10 Mbit/s
  its sends are about two segments, which fit the 3 kB fifo. Refuted if H on BUNDLE or HOST is ≥ ×2 of H on WIRE.
* **A/A**: HH ties H on HOST. If not, no verdict under ×2 is drawn from the cell.

## Limits

A model of a policer on one runner's kernel, not any provider's; times are a runner's, quoted only between arms
interleaved on it; nothing on the lab host or a phone.

## 2026-12-23, the fix: a policer that judges each datagram

Pre-registered by POLICER-BUNDLES-FIX's session before its rows; the protocol above is kept as it ran. **Why**: the review
of the first two runs measured WIRE judging each bundle whole, not each datagram (the probe's police `rule hit 562` for
`Sent … 1202 pkt`: a veth hands a UDP GSO send, and a TCP TSO send, to its peer as one skb, and `police` passes or drops
an skb as one unit). The earlier WIRE is kept in its rows and is named from here on a **bundle policer**.

**Link**: WIRE as above, and on `set WIRE` the server's veth segments before it sends (`ethtool -K vs tx-udp-segmentation off
tso off gso off`, restored on `clear`), so the police sees each datagram and each TCP segment. HOST and BUNDLE unchanged.

**Setup check**, the probe as above with one kind added, **G32**: one `sendmsg` of 32 datagrams, 32 × 1 242 B ≈ 39.7 kB on
the wire, more than the 32 kB bucket. **Predicted** (theory), datagrams received of those sent, 20 trials:

| link | G2 (40) | G3 (60) | G7 (140) | G24 (480) | S24 (480) | G32 (640) |
| --- | --- | --- | --- | --- | --- | --- |
| BUNDLE | 40 | 0 | 0 | 0 | 480 | 0 |
| HOST | 40 | 40 | 40 | 40 | 480 | 40 |
| WIRE | 40 | 60 | 140 | 480 | 480 | 480-560 |

WIRE's G32 is the decisive cell: a per-datagram policer passes the head of the send, 32 768 / 1 242 ≈ 26 a trial; a
bundle policer passes none. And the police's decisions: `rule hit` in `probe-WIRE-qdisc.json` equals its `Sent … pkt` and
lies in 1 840-1 850 (20 × 92 datagrams, and up to 10 of the link's own packets; the first runs saw 2). In the rounds, the
same equality summed over WIRE's visits (`read.py`'s `WIRE police decisions / packets`). **If either misses**, the run's
WIRE is not a per-datagram policer: its rows are reported as measured, V2 is not read from them, and option (2) of the
brief (the police moved after a point that sees datagrams) is taken.

**Arms**: WIRE's five (Wb, Wbo, Wr, Wro, H) and HOST's Wr and Wro as an anchor, 7 a round in `lab/order.mjs`'s order,
**8 rounds**; the same visit, timing, fixture and rule as above.

**Predictions (theory)**:

* **V2** (the reader's loss behind a per-datagram policer): on WIRE, Wb or Wr collapses against H. *Predicted: does not
  hold*: a datagram policer drops no more of a send than the bundle policer did for the same bucket (it passes the head a
  bundle policer would drop whole), and on the bundle policer each offload arm tied its offload-off arm (×0.88, ×0.99 in the
  second run). Refuted if either collapses.
* On WIRE each offload arm ties its offload-off arm (Wb / Wbo, Wr / Wro). Not decided or a collapse is reported as such.
* **Anchor**: on HOST, Wr collapses against Wro, as in both earlier runs (×13.8 in the first). If it does not, the cell has
  changed and no verdict is drawn from the run.
* H on WIRE is not compared with the earlier runs' H: its TCP segments are now judged one by one, which the earlier WIRE did
  not do.

**Limits**: as above; a runner's veth and kernel, a model of a policer, no provider's.
