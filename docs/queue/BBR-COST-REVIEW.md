state: done
started: 2026-12-11 14:08 UTC
heartbeat: 2026-12-11 14:13 UTC
by: E3bA3J4G
outputs: this file; docs/queue/BBR-COST-REVIEW/ (recheck.py and recheck-out.txt: §1 re-derived from the raw rows; ratios.py and ratios-out.txt: option 1's ratios; sources.txt: the quinn lines read); BBR-COST-FIX and BBR-COST-FIX-REVIEW appended to docs/queue-2026-12-09.md; nothing on claude/bbr-cost changed
## Resume
2026-12-11 14:13 UTC: done. One blocker (B1), two majors, four minors, two nits; fix rows appended.
2026-12-11 14:08 UTC: claimed. Read BBR-COST's status file and claude/bbr-cost 41b3639fb.

## What was checked, and how

Read blind of BBR-COST's scripts: `claude/bbr-cost` `41b3639fb` (`docs/transport/bbr-cost.md`, the line doc's correction).

* **quinn-proto 0.11.19** (the crate from static.crates.io; `Cargo.lock` on `claude/release-v0` pins it): every quoted line
  is verbatim: "Experimental! Use at your own risk." (`bbr/mod.rs` 19); `let bandwidth = send_rate.min(ack_rate);` and
  `if !app_limited && self.max_filter.get() < bandwidth {` … `update_max` (`bw_estimation.rs` 64-66); `K_DERIVED_HIGH_CWNDGAIN`
  = 2.0 set on entering ProbeBw; `.max(in_flight + bytes_acked)` (`mod.rs` 365-368); `on_congestion_event` only adds to
  `loss_state.lost_bytes`; `metrics()` returns `pacing_rate * 8`; the pacer's `window as f64 * 1.25 * elapsed_rtts`,
  `BURST_INTERVAL_NANOS` 2 ms, 10 and 256 packets. The filter's claim holds: `update_max` is only reached with a sample at or
  above the maximum, which `fill`s, so the 10-round expiry never runs (`min_max.rs` 51-63). Two readings differ (m1, m2).
* **s2n-quic-core 0.92.0**: `LOSS_THRESH` 1/50, `BETA` 7/10, `HEADROOM` 85/100, verbatim (`recovery/bbr.rs` 45, 50, 56).
* **draft-ietf-ccwg-bbr-04**: the three quotes verbatim, at §2.7, §3.1, §3.2 as cited; the same text in -06 (n1).
* **Scholz et al. 2018**: all six sentences found verbatim in the PDF's text.
* **§1, re-derived** from `rows-levers-1210.jsonl` (`claude/ranked-deep-cause`) and `lab/ranked-adopt/rows.jsonl`
  (`claude/ranked-adopt`) by `recheck.py`: every number of the table and the three bullets matches (AB 7 of 15, 4.20-16.18 MB,
  overflow 3 038-10 898, random 135-327; PB 7 of 15, 4.23-17.44, 2 822-12 079, 116-310; ADOPT's A 7 of 20, up to 19.84;
  P and A 0 of 30, ≤ 0.73 MB, ≤ 392; calm windows 327-493 kB, blown 848 kB-3.68 MB on AB/PB; the fills calm against blown).
* **Option 1**, by `ratios.py`: LOSS fill ×1.87-2.92, jump ×1.70-2.24; DEEP18 fill ×1.09-1.69; DEEP18 loss 2.79-2.99 MB (A).
  Option 6's +375 ms, ×8.3, 927 against 17 401 match `transport-conclusions.md` §1. LINK-CEILING's LOSS floors (window
  3 044 ms warm, jump group 438 ms) match `grid-1211.tsv` at `e7c416717`. §4's profiles match `lab/host/egress-profile`
  on `claude/h2-arm-build`.
* `check_links.py` 0 unresolved, `check_personal_paths.sh` clean, on `41b3639fb`.

## Findings

**B1 (blocker): the recommended option is a design already built, measured and retired, and the page does not say so; and
its "by construction" claim is false by the page's own rows.**
* `transport-conclusions.md` §1 *A bounded BBR, retired* (rows BB2, BBF, `3a221e5`), verbatim: "A cap held quinn's BBR
  window to g × (the best delivery rate of the last ten round trips × the minimum round trip), over the public `Controller`
  trait." That is option 2 with g = 1.25 instead of 2. Measured there: on 1 % and 3 % loss it kept BBR's fill (3.86 / 3.92 s
  against 3.88 / 3.87) with 0 % overflow against 43.4 / 44.5 %; on ±20 ms jitter it collapsed, 79.9 s [12.6-281.4], 4 of
  7 on the floor. The cause given: "It multiplies by quinn's all-time minimum round trip, so held at its cap its next cap
  is 1.25 × window × min ÷ srtt: it shrinks whenever srtt exceeds 1.25 × min, and the 4-packet floor is absorbing." A 10 s
  windowed minimum "did not rescue it".
* The page cites that section's neighbours and says it builds on §1, but names neither this result nor why g = 2 escapes
  it. *Theory, this review*: g = 2 moves the shrink to srtt above 2 × min when the delay is not a queue of the
  connection's own (jitter, a radio's scheduling: a phone's case). On LOSS the srtt of 99-158 ms is the queue, the
  delivered rate stays the link's, and the cap is stable there.
* "changes nothing in a calm visit by construction (a calm window, 327-493 kB, is under 2 × the link's rate × the round
  trip plus the queue's share)": the option as defined has no queue share. On LOSS its cap is 2 × 2.5 MB/s × ~0.040 s ≈
  200 kB plus a few packets (*derived*), under every calm window (327-493 kB AB and PB, 327-567 kB ADOPT's A). So it binds
  in every calm visit, cutting the window BBR keeps for ack aggregation (`calculate_cwnd` adds `max_ack_height`). Whether
  that costs time is unmeasured.
* The recommendation, option 2's row, Result item 4 and the plain words rest on both. **Fix**: name the retired bound and
  its numbers; restate option 2's prediction (binding in calm visits; its jitter risk at g = 2, *theory*); re-rank, or keep
  it and say what removes the collapse (e.g. a cap with BBR's aggregation term, or option 3, whose window keeps BBR's own
  terms); the recommendation marked **provisional**; the plan gains the retired bound's jitter cell (±20 ms) and calm-cell
  time under any cap.

**M1: the final window does not tell a blown visit from a calm one, but §1 and check 1 use it.** §1: "Calm `bbr` visits end
with a window of 327-493 kB … blown ones end at 848 kB-3.7 MB … Nothing in between." Check 1: "every visit that ends with a
window over 0.8 MB". The rows the page cites contradict it: ADOPT's A round 2 K lost 8.51 MB (5 700 overflowed) and ended at
414 kB; RANKED-LEVERS' AWB round 4 J3 lost 7.78 MB and ended at 23 kB; AWB round 4 J1 (void) ended at 1 286 kB losing 0.81 MB
(`recheck-out.txt`). The end window is read after quinn's recovery and ProbeRTT (*theory*). **Fix**: classify by bytes lost
or overflow, or by the window's maximum over the visit, which check 1's log gives; say AB and PB only for the window ranges.

**M2: options missing or misread.**
* (a) `transport-conclusions.md` §1 *The ways out* option 1, "Cubic that skips the cut on a loss classed random", is folded
  into the page's option 8 ("options 1-2"), whose verdict, "after a switch to BBR, today's blow-up stays", applies only to
  option 2 there. Option 1 runs no BBR, so it has no estimate to blow up; it is the one candidate §1 names with loss
  tolerance and a short queue ("Cubic with a loss classifier, plus a delay cut"). It needs its own row in the table.
* (b) AWB, ranked streams with W (`--send-window-follows-cwnd`) under `bbr`, is measured on LOSS in the same rows: 3 of 15
  visits lost 5.35-15.93 MB. A send window held near the congestion window does not bound the blow-up. Measured, and not
  named. Its round 4 K shows 9 012 overflowed at the relay against 0.01 MB lost at the server, a disagreement between
  counters that should get a sentence.
* (c) Option 5 rules out only the *pacing* gain. The *window* gain (`K_DERIVED_HIGH_CWNDGAIN`, 2.0) is the one that acts
  under quinn's window pacer. *Theory*: lowering it scales a blown window down but does not bound it, since the estimate
  sits 5-18× the link. Name it with that theory.

**m1**: "loss never shrinks it" (Result 2), "loss does not shrink it" (§2 item 3), "Loss does not slow it down" (plain
words). quinn's BBR has a recovery window: on the first loss it enters Conservation, and `calculate_recovery_window`
subtracts lost bytes, floored at `in_flight + bytes_acked`. `window()` returns `self.cwnd.min(self.recovery_window)` in
recovery outside Startup. So loss does hold the effective window to what is in flight. What never shrinks is `cwnd`, which
comes back once a round passes without loss (`update_recovery_state`). The mechanism stands; the sentences need to say this.

**m2**: §2 item 2, "a client acknowledges in batches, so both instants can be far above the link". quinn calls `on_ack` once
per acknowledged packet with one `now` for the whole ACK frame (`connection/mod.rs` 1618). After the first packet the
interval is 0, so `bw_from_delta` returns `None`, `ack_rate` is 0, and no sample is taken. A batch inside one frame cannot
make a high sample. A high `ack_rate` needs two ACK frames handled close together. `send_rate` is the gap between the last
two sends at ack time, not the acknowledged packet's. *Theory* either way: check 1 should log both halves, not only
`pacing_rate`.

**m3**: "A calm window sits just under that [~0.39 MB]": the calm windows, 327-493 kB (AB, PB) and up to 567 kB (ADOPT),
straddle it. Also "an estimate up to ~100 Mbit/s … (the aggregation term ignored, so at most)": in recovery the reported
window is `min(cwnd, recovery_window)`, so it is not an upper bound. Write "about".

**m4**: option 1 on DEEP18 gives the fill (×1.09-1.69) but not the jump: A's jumps there are ×2.55-3.69 of AB's (medians
2 212 / 763, 3 665 / 1 436, 2 615 / 709 ms; `ratios-out.txt`).

**n1**: draft-04 is quoted, but -06 is the one `transport-conclusions.md` read (10-14). The three quotes are verbatim in -06
too. Cite -06, or say why -04.

**n2**: the line doc's "about half its visits … 4-17 MB": ADOPT's is 7 of 20 visits, up to 19.8 MB.

Not found missing: the phone plan's cost is said to be unknown, as the brief allows. The neighbour sources match. The host
plan holds HOST-LOCK and names the ceiling.

## Result

1. **Sources**: every quote checked against its source and found verbatim: quinn-proto 0.11.19, s2n-quic-core 0.92.0,
   draft-04 (and -06), Scholz et al. 2018.
2. **Numbers**: §1's table and bullets, option 1's ratios, option 6's figures and LINK-CEILING's floors all re-derived by
   this review's own scripts. All match.
3. **B1 (blocker)**: option 2, the recommended rate cap, is `transport-conclusions.md` §1 *A bounded BBR, retired*
   (g × the best delivery rate of the last ten rounds × min RTT). It was measured there: it worked on loss and collapsed on
   ±20 ms jitter (79.9 s, 4 of 7 on the floor). The page does not mention it. Its "changes nothing in a calm visit by
   construction" is false: a cap of ~200 kB sits under every calm window (327-567 kB).
4. **M1**: the end-of-visit window does not separate blown visits from calm ones (a blown visit ended at 414 kB, another
   at 23 kB). Check 1's classifier needs another reading. **M2**: the loss-classifying Cubic is misread as needing BBR, the
   measured AWB arm (3 of 15 blown) is not named, and the window gain is not named.
5. m1-m4 and n1-n2 are wording and precision fixes. The mechanism (an estimate that only rises) stands, and so do the
   cost figures.
6. **Fixtures and limits**: as the page's own: `dbts_b1-q8-g8` / `dbts_b1`, relay forms on one 4-vCPU container, software
   decode, 5 rounds (RANKED-LEVERS) and 20 visits an arm (ADOPT). Nothing was run on the host or a phone. This review ran
   no visit, only read rows and source.
7. **Next**: BBR-COST-FIX and its review are appended. Owner: nothing yet.

*For the owner, in plain words*: the page explains well why quinn's BBR sometimes floods the link. Its estimate of the
link's speed can only go up, so one misleading measurement inflates it for the rest of the session. Every source it quotes
says what it claims, and every number re-computes. The fix it recommends, though, is one the project already tried in
October. That fix capped BBR's window by the speed actually delivered over the last few round trips. It worked on lossy
links and failed badly when the delay jittered, which phones' links do: one fill took 80 seconds. The page does not
mention that, and its claim that the cap would not touch healthy sessions is wrong: by its own numbers the cap sits below
every healthy session's window. So the recommendation goes back for one correction round. It has to say what the earlier
attempt found, why this version would or would not collapse the same way, and test it under jitter. The diagnosis and the
cost figures stand.
