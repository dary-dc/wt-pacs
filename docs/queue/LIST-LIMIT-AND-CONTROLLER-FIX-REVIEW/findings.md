# LIST-LIMIT-AND-CONTROLLER-FIX-REVIEW: findings

Blind review, 2026-12-31, by a session that wrote none of LIST-LIMIT-AND-CONTROLLER (`by:` GzrAP3ba) or its fix
(`by:` umH5MVjR), of `docs/queue/LIST-LIMIT-AND-CONTROLLER/page.md` at ledger `0760bab9b2` against the reviewed
revision `d3e525f598`, the fix's brief (`docs/queue-list-2026-12-30.md` §Briefs) and the review's
`LIST-LIMIT-AND-CONTROLLER-REVIEW/findings.md`.

**Verdict: blocked for the owner.** The trace is sound and reproduces; m1–m5 are closed; held Startup is now shown
where it is and nowhere else. But B1 is closed with a new over-reach: the corrected page says W is the only working
limit on quinn's BBR "on all eight links", and its own rows show three links where W never binds and losses do.
The fix is wording only, given below line by line; the proposal (W fixed at 4 MiB) does not move.

## What was checked, and holds

* **Trace rows recomputed** (model): `run.sh` with `WSIM_MODES=1`, fresh quinn-proto 0.11.19 from crates.io, rustc
  1.100.1, this container. `modes.tsv` (208 rows) identical byte for byte; `modes.py` on it gives `modes.txt`
  identical. The 416 other rows are identical with the trace and without it (`run.sh` plain), and all 406 committed
  rows (`regions.tsv` 280, `late_acks.tsv` 48, `two_sessions.tsv` 48, `near_short.tsv` 30) are in them.
* **Held Startup** (B1's first half): 80 BBR session-runs (32 + 24 + 24); `first held` is ProbeBw or Drain on every
  one but slow-deep-two, 2 MiB, s1: Startup from 0.27 s, held at 4.49 s, Startup at 10 s, window 5.4 MB. At 4 MiB the
  same session leaves Startup at 5.44 s. Startup is entered only on far, the late-acknowledgement variants and
  slow-deep-two, as §1.2 says. `BBR-HELD-STARTUP-FIX/compare.txt` moves that run alone (414 same, 2 differ), as the
  queue file's replaced premise says.
* **The sample** (read, quinn-proto 0.11.19): `bw_estimation.rs` `on_ack` takes `bytes` ÷ `now − prev_acked_time`
  per call, `bw_from_delta` gives `None` on a zero delta, taken as 0; `connection/mod.rs` calls `on_packet_acked(now,
  info)` per packet of a frame, which calls `congestion.on_ack(now, …)`. So §0's "the mechanism is quinn's" holds as
  read. Estimates in `modes.txt`: R ÷ 2 on all eight links; 10.3 of 103 at c725-thin10; 0.5 Mbit/s under radio
  batching. Derived (R − R ÷ 2) × 10 s: 64.4, 3.1, 193 MB; model 62.7, 3.0, 182.7–185.6 MB. All as the page says.
* **Figures**: c725 ProbeBw 0.3 / 62.7 / 63.0 MB at 2 MiB, 4 MiB, 10 MB; c725-two 2 MiB s0 ack height 0.0, window
  0.3 MB, s1 37.3 MB; near-short 2 MiB window at the phase ends 1.4 to 80.5 MB; BBR without W 11.1 to 64.5 % lost in
  0–10 s. Every BBR figure on the page names its mode.
* **m1** (`claude/release-v0` has four quinn-proto patches, none in `congestion/` or `pacing.rs`; `held-ack-no-rtt`
  drops RTT samples from held ACKs), **m2** (eight links in `links()`), **m3** (`optimal_capacity` clamps to 10 to
  256 MTU), **m4**, **m5**: closed as written.
* **Nothing else moved**: every hunk of the diff is B1, m1–m5, or a mode label on a figure that was there.

## F1 (blocks "holds"): "W is the only working limit on quinn's BBR" is false on three of the eight links

*The claims* (each new in the fix): §1.2 "So W is the only working limit on quinn's BBR in the model, but not because
W holds it: its own window is far above W, with W or without"; §2 "quinn's BBR has no working C in the model …:
region 2 on any link where W ≥ N"; §6's better way "W is left as the only limit"; the proposed §4 line "then has a
window far above W, and W is the only working limit on it"; the Verdict "W is then the only limit on it … (read,
derived, model on all eight links)"; the owner's prose "With W, W is then the only thing limiting that session".

*Found* (model, the page's own `regions.tsv`, BBR, 0–10 s): on **slow-shallow and mid-short at every W**, and on
**slow-deep at 4 MiB and 10 MB** and **mid-deep at 10 MB**, `app_limited=0.00` and the rows are the same with W and
without: W never holds the sender. The window there is 0.19, 0.70, 3.0 and 3.9 MB, below W, with 50, 48, 11 and
39 % of packets lost: the ack height still inflates the target, the shallow queue overflows, and the recovery window
on those losses is what binds. At the proposed 4 MiB, W binds BBR on c725, far, fast and near-short (`app_limited`
0.67 to 0.92), partly on mid-deep (0.35), not on the two slow links or mid-short. The reviewed page had the
qualification ("never where a loss came first (5 Mbit/s; 20 Mbit/s with B 250 kB)"); the fix dropped it.

*Lines proposed for the owner* (the page corrected in place, as `docs/adr/disk-access.md` §2):
* §1.2: "So quinn's BBR has no bound of its own but its losses: where the network queue is deep enough to hold its
  window's excess (c725, far, fast, near-short), W binds it; where it is not (slow-shallow, mid-short; slow-deep at
  4 MiB and over, mid-deep at 10 MB), losses do, at 11 to 50 % of packets, and the rows are the same with W and without."
* §2: "region 2 where W ≥ N and the network queue holds W − R m; elsewhere the loss-bound window binds (region 3)."
* Proposed §4 line, Verdict and owner's prose: "W is the only working limit on it where the network queue is deep;
  on shallow ones its losses are", and the Verdict's scope "model: W binds on four of the eight links at 4 MiB".

## Minors

* **m1.** §0 cites `connection/mod.rs:1529`, `:1620`; in 0.11.19 the calls are at `:1527` (`on_packet_acked`) and
  `:1618` (`congestion.on_ack`). The same lines are in BBR-BANDWIDTH-SAMPLE-FIX's brief.
* **m2.** The fix's Result says "R/10 thinned"; the trace reads R/10 at c725-thin10, R/8 at mid-short-thin10 (2.5 of
  20) and R/9.2 at far-thin10 (11.2 of 103). The page quotes only c725's, which is right.

Fixtures and limits: the page's §0 model (a pretend link and receiver, MTU 1 200, quinn-proto 0.11.19 as published,
no Chromium timing, no phone); no time here is a reader's.

## For the owner, in plain words

The fix got the main correction right. The simulation's own trace shows that W traps our default controller in its
start-up phase in one case only, and that the real fault is quinn's BBR misreading the link's speed and so growing
its limit far too large. Both are checked here and reproduce exactly. One sentence went too far: the page now says
that W is the only thing that limits BBR on every link tested. On the three links with a small network queue that is
not so. BBR overflows that queue on its own, loses up to half its packets, and W never comes into play there. With W
or without it, those runs are the same. The proposal to keep W fixed at 4 MiB does not change. What changes is the
claim: W is the limit on links with a deep queue, and losses are the limit on shallow ones. The corrected lines are
above. Accepting them is a wording edit to the page; this review's brief has it stop here for your word rather than
append another fix row.
