# SHAPER-DROP-COUNT-REVIEW: findings (2026-12-23)

Reviewed: `claude/shaper-drop-count` 713606600, draft PR 767 into `claude/wt-start-window-read` (257a0f240, its
merge base: the merged tree is the branch). Blind: kernel and rows re-read with my own script before reading §18 and
`shaper_drops.py`. The queue file's brief cites "§Reviews", which no listed queue file holds; read as the standing
review rules (`docs/queue-2026-11-24.md` §Standing rules, the review fix loop).

**Verdict: no blocker. Ready to merge: `claude/shaper-drop-count`, 713606600.**

## Checked

* **Kernel (Linux v6.8, fetched 2026-12-23 from the tag; read by me).** `sch_tbf.c` `tbf_enqueue`: "`if
  (qdisc_pkt_len(skb) > q->max_size) { if (skb_is_gso(skb) && skb_gso_validate_mac_len(skb, q->max_size)) return
  tbf_segment(skb, sch, to_free); return qdisc_drop(skb, sch, to_free); } ret = qdisc_enqueue(skb, q->qdisc,
  to_free); if (ret != NET_XMIT_SUCCESS) { if (net_xmit_drop_count(ret)) qdisc_qstats_drop(sch);`". `sch_fifo.c`
  `bfifo_enqueue`: "`if (likely(sch->qstats.backlog + qdisc_pkt_len(skb) <= sch->limit)) return
  qdisc_enqueue_tail(skb, sch); return qdisc_drop(skb, sch, to_free);`". `sch_netem.c` dequeue: "`err =
  qdisc_enqueue(skb, q->qdisc, &to_free); ... if (err != NET_XMIT_SUCCESS && net_xmit_drop_count(err)) {
  qdisc_qstats_drop(sch);`"; netem segments a GSO skb only under `q->corrupt` (unset on the rig). `sch_generic.h`
  `bstats_update`: "`skb_is_gso(skb) ? skb_shinfo(skb)->gso_segs : 1`". The rig (`lab/fast-link/checks.mjs`
  `shaperQdiscs`): netem root, `tbf` child, `burst` max(65 536, 1 ms at the rate). §18's quotes match the source.
* **Rows, recomputed (run 6, `300-40`, 60 visits, GitHub `ubuntu-24.04`; *measured*):** netem's `dropped` equals
  `tbf`'s in all 60. A third count the page does not use agrees: the server's UDP `OutDatagrams` (one per
  `sendmsg`, a GSO send) gives quinn's sent packets ÷ sends = 19.0 a send (median; 8.4–19.5), against ~20.7 a dropped
  send. quinn's lost packets at the connection's close ÷ counted drops: 17.8–21.6 in all 59 visits with a drop.
* `shaper_drops.py` reproduces `rows/shaper-drops-run-6.md` byte for byte. Its test passes; four mutants of my own
  (sent at close, drops doubled, `>` to `>=` at 24, lost zeroed) each fail it. The split test changed with it fails on
  257a0f240 as it stood (stale), passes here. Comment budget passes on the changed code.
* Numbers: §16's 359–389.5 (all-visit medians), 17.8–30.4 at close, 1.36/1.40/1.41 bytes sent a byte needed
  (quinn's `sent_bytes` at close ÷ `deliveredBytes`; ranges as quoted) all reproduce. fast-link §7's 364 and 69 are
  single counts (the plain visits' medians of `tbf`'s `dropped` in `lab/fast-link/rows/300-40-run-1.jsonl`), not the
  doubled sum; 364 × 17.8–22.9 = 6 479–8 336, as derived. Every page quoting a drop count from the rig was found by
  grep, not by the diff: none is missed; `sent-bytes.md` (on `claude/sent-bytes`) names the counters but quotes no drop
  count. Line docs within 12 288 bytes on the merged tree (transport.md 12 269).

## Minors (none blocks; for the gathering row)

* **m1. "No visit above 24" rests on an unrecorded read time.** §18 takes quinn's sent packets at its last 50 ms
  sample before the page's end and calls that the counters' read; the rows do not record when the counters were read.
  In 11 plain visits (WTs 5 of 10, WTf 5 of 10, WT 1 of 10) quinn sent 1 517–1 519 packets (969 in WT's) between the
  page's end and the next sample, 4–38 ms later; charged to that sample, those visits read 24.4–25.2 a drop. §18 says
  these were sent "after the counters were read", which is assumed, not shown. The verdict does not move: quinn's lost
  at close ÷ counted drops (17.8–21.6, all 59 visits) does not depend on the read time and is ≤ 24. Fix in wording:
  rest "≤ 24" on quinn's lost count, or scope the 17.8–22.9 to "read at the page's end".
* **m2. The bytes-a-byte-needed ratios include those post-end packets.** At the page's end they are WT 1.37, WTs 1.34,
  WTf 1.37 (medians) against 1.36/1.40/1.41 at close; the plain visits of WTs and WTf carry ~2.2 MB (about one
  frame) sent after the page had its frames. The ratio's definition is stated, so nothing is wrong; the reader-cost
  claim should name which. No fix row from it: the extra bytes come on the lab-only start arms (WT, the product's
  arm, in 1 plain visit of 10), after the visit's end; their cause is not read here (*theory*: the next frame in
  flight when the plain visit stops at frame 15).
* **m3. Line doc:** "§18" names no page and PR 767 is not named (`docs/lines/transport.md`).
* **m4. Queue file:** "blind, §Reviews" points at a section that does not exist; the coordinator names it or drops it.

Fixtures and limits: one cell (`300-40`), one run, quinn's 50 ms samples; the runners' kernel version is not in the
rows (v6.8 read); nothing was run by this review.
