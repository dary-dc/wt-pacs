# FAST-LINK-RUN-REVIEW: findings

Blind review (this session wrote none of FAST-LINK-DESIGN or FAST-LINK-RUN), 2026-12-23, of `claude/fast-link-run` at
`5ea67b6e7` (draft PR 683) against `docs/transport/evidence/fast-link.md` §4 and the queue's §Reviews. Nothing was run on
a host or a runner; every number below is recomputed from `lab/fast-link/rows/*-run-1.jsonl` at that commit, with a
script this session wrote, unless a source is quoted.

**Verdict: not ready to merge.** Three blockers (B1–B3) and five minors; FAST-LINK-RUN-FIX and its review appended, with
WT-START-MODE (the action on what B1 found) and its review. TCP-CONTROLLERS and TRANSPORT-BY-LINK re-pointed to
FAST-LINK-RUN-FIX-REVIEW.

## What holds

* **Page before rows.** §4 as built and the seed are at `5d04828ef` (committed 22:45:29 UTC); the counted run's commit
  `169db3816` (22:54:31) cites it; the first counted row is 23:00:06; every one of the 400 rows carries
  `page: 5d04828ef` and `seed: fast-link-2026-12-22`. The only later change to §2–§6 is the P4 parenthesis, labelled
  "found after the seed was fixed".
* **Rows are what §4 says.** 4 cells × 10 rounds × 5 arms × 2 kinds = 400 rows; each round's arm order is the SHA-256
  draw of `seed|cell|round|arm` (recomputed, 40 of 40 rounds), plain first in even rounds; every frame exact, no VOID, no
  timeout, no failure, 34 277 479 B delivered in every visit.
* **Recomputable.** `python3 lab/fast-link/summary.py OUT rows/*-run-1.jsonl` regenerates `summary.md` and all 13 files of
  `summary/` byte for byte; my own medians agree with §7's F, G and J table to the millisecond.
* **Checks 1–3** read as §7 says (check 1's blasts; check 2's busiest other thread 0.577, softirq 0.131; Chrome 158's two
  constants). The gate's fast-link steps pass here (`checks.test.mjs` 7 of 7, `floors_test.py`, `ceiling_test.py`).
* **Mutants redone** on `checks.mjs`: 5 of 6 killed (the burst's 64 KiB floor, netem's half round trip, the kind order
  flip, the queue's 100 ms, the UDP on-wire factor). One survives: m5.
* **The workflow** is on the row's branch, `push` to `claude/fast-link-run` only, `contents: read`, every action pinned by
  commit, no secret. Outside `lab/fast-link/`, the branch's own commits change only `lab/host/ceiling.py` (its cap, with
  a test), `scripts/gate.sh` (+1 step), the page, `design.md` and the line doc.

## Blockers

**B1. The QUIC arms are bimodal at 40 ms, and §7's 40 ms verdicts are medians that sit between the modes** (measured,
these rows). Split by the time to frame 0 (`F0`), every QUIC arm at both 40 ms cells has a fast and a slow start; the TCP
arms have one. After frame 0 the two modes take the same time; the whole difference is a ~300 ms later start:

| cell | arm | fast: n, F median (range) | slow: n, F median (range) | F0 fast / slow | F − F0 fast / slow |
| --- | --- | --- | --- | --- | --- |
| 1000 · 40 | WT | 5, 468 (445–539) | 5, 849 (790–902) | 182 / 514 | 280 / 332 |
| 1000 · 40 | WT′ | 5, 486 (453–498) | 5, 844 (821–903) | 211 / 509 | 280 / 332 |
| 1000 · 40 | H3 | 5, 631 (623–684) | 5, 959 (819–998) | 207 / 515 | 425 / 447 |
| 300 · 40 | WT | 1, 1 101 | 9, 1 532 (1 445–1 634) | 204 / 534 | 898 / 991 |
| 300 · 40 | WT′ | 1, 1 132 | 9, 1 484 (1 440–1 564) | 234 / 487 | 898 / 993 |
| 300 · 40 | H3 | 0 | 10, 1 521 (1 441–1 553) | — / 517 | — / 1 003 |

H2 and WS: F0 442–449 ms in every visit of both cells, F 1 335–1 363 (300 · 40) and 827–908 (1000 · 40). So:
* At 1000 · 40, WT's median 664 is the mean of its 5th and 6th values, one from each mode; in its fast mode WT fills in
  ×0.55 of the WebSocket's median, in its slow mode ×1.01. §7's "WebTransport fills first (×1.27)" and the plain words'
  "filled in about four-fifths of its time" describe neither mode. `aa_rule.py` said "not conclusive" for WS and H3
  there; the page then states a lead anyway.
* At 300 · 40, the two fast-mode visits (WT round 2, WT′ round 7) fill in 1 101 and 1 132 ms, ×0.82–0.85 of the
  WebSocket, **with 284 drops each** (slow mode: 329–378). The page's reading, that the queue overflow is what costs WT
  its 12 %, is labelled theory; these two visits are the only rows that bear on it, and they show WT beating TCP while
  still overflowing. In slow mode WT is ~90 ms behind TCP at frame 0 and ~95 ms behind after it.
* The order is interleaved and the modes are not grouped by round (at 1000 · 40, round 2 is fast in all three QUIC
  arms, round 5 slow in WT and fast in H3), so the medians are not biased by time, only uninformative: a 5/5 split
  moved by one visit changes WT's 1000 · 40 median to ~520 (6 fast) or ~810 (4 fast).
Cause: not isolated (theory below, B2). Fix: §7 reports the modes per QUIC arm and cell (counts, F, F0, F − F0), every
40 ms comparison is stated per mode, the overflow attribution at 300 · 40 is corrected to what the two fast visits show,
the 1000 · 40 lead and "four-fifths" go, and design.md's item follows.

**B2. §2 models QUIC's initial window as 12 000 B; the arms run 240 000 B** (source). §2's row: "initial window |
12 000 B QUIC, 14 480 B TCP | source, `../design.md` §Decided". That is quinn's Cubic. The banner of every QUIC visit
reads `transport=congestion=bbr` and `lab_get=…,congestion=bbr`; quinn-proto 0.11.19 (`Cargo.lock`),
`congestion/bbr/mod.rs`: "`initial_window: K_MAX_INITIAL_CONGESTION_WINDOW * BASE_DATAGRAM_SIZE,`", "`const
K_MAX_INITIAL_CONGESTION_WINDOW: u64 = 200;`", with `BASE_DATAGRAM_SIZE` 1 200; and the server's own test,
`server/src/transport/tuning.rs`: "The default, BBR, starts at quinn's 240 000 bytes". So every QUIC floor of §2's table
and every QUIC prediction of P2 and P3 was made with a start-up ~20× too small: ~4.3 doublings, ~170 ms at 40 ms
(derived). WT's "×0.94–0.97 of its floor" at 1000 · 40 is against that floor; WT's fast mode (F0 ~180–210 ms, below
the TCP arms' ~445) is what a 240 000 B first flight predicts (theory), and the slow mode ~300 ms later is not
explained by it. The design's review did not catch it (`FAST-LINK-DESIGN-REVIEW`). Fix: §2's input corrected in place
(a retraction, `docs/adr/disk-access.md` §2's form), `floors.py` given the controller's window with a test that fails
on 12 000 for the bbr arms, `floors.txt` regenerated; §7 reads P2 and P3 as registered **and**, labelled post hoc,
against the corrected floors; `floors_test.py`'s ±3 % fit at 20 Mbit/s rerun (it may move).

**B3. "The qdiscs see every packet" is false, and the drop counts are not packets** (source, Linux v6.8; the runner's
kernel is not recorded). §4 as built: "TSO, GSO and GRO off on both ends, so the qdiscs see every packet." Software GSO
segments after the qdisc: `net/sched/sch_generic.c` `sch_direct_xmit`, "`/* Note that we validate skb (GSO, checksum,
...) outside of locks */`" then `validate_xmit_skb_list`. quinn's UDP GSO batches (40 datagrams a call, §4) therefore
reach `tbf` whole, and TCP's too: `net/core/sock.c` `sk_setup_caps`, "`if (sk_is_tcp(sk)) sk->sk_route_caps |=
NETIF_F_GSO;`", so `ethtool -K … gso off` does not stop TCP building GSO skbs. `tc -s` counts sent packets per segment
(`sch_generic.h` `bstats_update`: "`skb_is_gso(skb) ? skb_shinfo(skb)->gso_segs : 1`") but drops once per skb
(`qdisc_drop` → `qdisc_qstats_drop`); `tbf_enqueue` drops a whole batch that does not fit (`qdisc_enqueue` into its
bfifo), and segments only a skb above its burst (64 KiB at 300 Mbit/s, larger than a 40 × 1 242 B batch). So "WT a
median 364 a fill (of ~24 700)" (§7) and "364 packets" (design.md) compare batches with packets; the datagrams lost are
between 364 and ~14 600 a fill and not in the rows. A real bottleneck downstream of a NIC sees single packets, so a whole
batch lost at once is this rig's, not a path's (theory). Fix: the sentence corrected in §4 as built, §7 and design.md;
the drops called batches (skbs), the ratio removed; the runner's kernel version named as not recorded; if a lost
datagram count is wanted, it is owed from the sender (quinn's path stats), not the shaper.

## The ruling on P1 (asked by the run's Result)

P1 was §4's control: "P1 refuted: the rig, not the arms, is measured; nothing else from it counts." It is refuted at
300 · 40 (WT, WT′ and H3 at ×1.11–1.14 of the WebSocket in slow mode). The rule's premise, that a broken rig is what
would part the arms there, is tested directly by the pre-registered checks, and they pass: check 1 carried 300 Mbit/s
each way, check 2 found no busy thread, and both TCP arms met their link-bound floors (×1.01 and ×0.98). What parts the
arms is in the QUIC arms' own start (B1), whatever causes it. **Ruling: the run counts as a measurement of the arms on
this rig, at its fixtures and once, with P1 recorded as a refuted prediction (the theory left out the QUIC arms'
start-up), not as a void run.** The verdicts drop "provisional" only as FAST-LINK-RUN-FIX restates them per mode
(B1) and against the corrected floors (B2). This reads a pre-registered rule against its own checks; the owner may
overrule it (last line).

## Minors

* **m1.** "At 1 Gbit/s the thread was at most 0.43 of a core" and P1's "at most 0.17": over every visit the maxima are
  0.478 (WT, 1000 · 5, a jump) and 0.18; say which visits the figure is over, or give the maxima.
* **m2.** Check 4 as built reads the shaper's dequeued bytes, which leave out what it dropped, so "wire bytes ÷ envelope
  bytes 1.047–1.049" cannot show an overflow's cost; §4 named the sender's bytes (`udp_tx`, `tcpi_bytes_sent`). The
  range over plain visits is 1.0473–1.0508 (WT, 1000 · 150). Say which bytes, give the range.
* **m3.** "so 1.5–2.4 Gbit/s for QUIC on this runner" is derived (8 ÷ ms per MB, from a thread at ≤ 0.48 of a core,
  where the cost per MB at saturation is not measured); label it.
* **m4.** At 1000 · 150, §7's prose and design.md say WebTransport and the WebSocket "tie"; `aa_rule.py`, the
  registered rule, says the WebSocket is worse (2.6 % against the A/A). Say what the rule said.
* **m5.** `orderOf`'s draw without the cell (`hash(seed|round|arm)`) passes `checks.test.mjs`; the docstring says "the
  cell is part of the draw". A test that two cells' orders differ for one round. (The run's rows do follow the cell's
  draw, recomputed.)

## Not checked here

Whether H2 at 150 ms (×1.24 of its window floor) or the TCP arms at 1000 · 40 (×1.13–1.21) are below their best: their
sockets' `ss -tin` are not in the rows; the page says it is not isolated, and TCP-CONTROLLERS reads TCP's controllers.
No runner job was rerun; no Chrome netlog or quinn stats exist in the rows to tell B1's modes apart.

## For the owner, in plain words

The run was done as planned and its numbers add up. But on the 40 ms links our server's connections start in one of
two ways: in one, the first picture arrives in about 0.2 s and the whole load beats the WebSocket by nearly half; in the
other, everything starts about 0.3 s later and our server ties or trails the WebSocket. The page averaged across the two
and reported a lead at 1 Gbit/s and a 12 % loss at 300 Mbit/s, neither of which is what any single load did. The model
behind the predictions also assumed our server starts slowly (12 KB first flight) when it actually starts with 240 KB.
I ruled that the test machine itself was fine, so the run counts, but its write-up must be redone by mode, and the
cause of the slow start is worth its own small run: on a fast, 40 ms link it costs a reader about 0.3 s in most loads.

Owner: whether P1's rule is read as about the rig (this ruling: the run counts) or as written (the run is void and
stage A runs again after WT-START-MODE).
