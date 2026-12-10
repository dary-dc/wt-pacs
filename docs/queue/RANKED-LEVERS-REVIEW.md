state: done
started: 2026-12-10 22:45 UTC
heartbeat: 2026-12-10 22:50 UTC
by: hDn6ubZ6
outputs: this file; docs/queue/RANKED-LEVERS-REVIEW/ (rederive.py, rederived.txt, rederive_with_void.py, rederived-with-void.txt, failures-and-loss.txt) on claude/work-ledger. Reviewed: claude/ranked-deep-cause e01d4b480 (eba62b178..e01d4b480) and docs/queue/RANKED-LEVERS.md. Nothing changed on the reviewed branch.
## Resume
2026-12-10 22:50 UTC: done. Nothing to resume (the times below corrected to the commits' clock: an earlier write had them ahead of `date -u`).
2026-12-10 22:47 UTC: every pair re-derived (`rederived.txt`); the verdicts hold with void visits put back (`rederived-with-void.txt`); bytes and failures by arm read.
2026-12-10 22:46 UTC: an independent script (`RANKED-LEVERS-REVIEW/rederive.py`, written before reading `levers.py`) reproduces every arm-against-P tally; `levers.py` re-run gives `levers-1210.txt` byte for byte.
2026-12-10 22:45 UTC: claimed.

## Result

**No blocker.** The verdict by the rule written before the rows is re-derived and stands: against P, AB (ranked streams
under `bbr`) costs in none of 30 readings and helps in 18 (4 provisional); AW 0 and 14; AWB 1 and 18; A 2 and 11; PB 1
and 12 (*measured*, re-derived). Two majors and five minors change what the owner reads beside it, not the verdict.

**How it was checked (blind).**

1. My own script (`RANKED-LEVERS-REVIEW/rederive.py`, written from the rule in `RANKED-LEVERS.md` §Theory before I read
   `levers.py`): ratio of medians, percentile bootstrap 95 %, floor max(5 %, 30 ms / median P, |AA/P - 1|), kept visits
   only, provisional under 4 kept. Every tally above equal. The one reading I first got wrong was K's fill: `levers.py`
   reads `refillMs` (the fill timed from the jump) for K, committed at 20:41:59 with the theory, before the first
   counted row (20:52:23, round 0); with it, equal.
2. `python3 lab/ranked-deep-cause/levers.py lab/ranked-deep-cause/rows-levers-1210.jsonl` reproduces `levers-1210.txt`
   byte for byte.
3. Interleaving: 75 blocks (5 forms x 3 cells x 5 rounds) of all 7 arms, 5 distinct Williams orders, forms and cells
   cycled in time; no arm ran apart.
4. Void visits are arm-correlated (AB 8, AWB 8 of the 31; P 2, AA 2), so I put them back: every arm's tally against P is
   unchanged (`rederived-with-void.txt`; AB costs 0, helps 18, now none provisional).
5. Each lever moved its own counter (the owner's 12-10 rule, checks by intervention): W cuts the frames begun ahead
   (median, A against AW: DEEP18 16 to 9, LOSS 16 to 4, LTE 16 to 13); `bbr` empties the relay's queue (CLEAN overflow
   453 to 0 packets, DEEP18 lost 2.5 to 0.0 MB).
6. Sources: quinn-proto 0.11.18 (the version in `Cargo.lock`) `src/congestion/bbr/mod.rs` lines 19, 21: "Experimental!
   Use at your own risk." and "Aims for reduced buffer bloat and improved performance over high bandwidth-delay product
   networks." verbatim; `src/config/transport.rs`: `STREAM_RWND = MAX_STREAM_BANDWIDTH / 1000 * EXPECTED_RTT` with
   12 500 000 B/s and 100 ms, `send_window: (8 * STREAM_RWND)`, so 10 MB (*derived*), as the ADR says.
7. Every cell of the ADR's table and every number of Result items 1-4 and 6 against `rederived.txt`: equal but m3.

**Findings.**

* **M1, the decode failures sit under `bbr`, and the recommended arm has two of them.** The ADR counts them by arm (A 1,
  AB 2, AWB 4), but Result item 4, the plain words ("seven visits with ranked streams") and `docs/lines/release.md`
  ("Ranked arms alone failed 7 of 120") give only "ranked". 6 of the 7 are in the two `bbr` ranked arms (6 of 60 against
  1 of 60 under Cubic, Fisher two-sided p 0.11, *derived*: not firm), 6 on LTE, 1 on LOSS; AB's own are 2 of 30 on the
  lossy forms against 0 of 90 for P, AA, PB (p 0.06). The rule leaves failed visits out, so "costs in none of 30
  readings" and "never lose to the release on any of the five link shapes" do not count AB's two failures, which are
  worse than any delay. The decision is already the owner's and the failure is named, so not a blocker; but the owner
  should read "AB: 2 of 30 failed to decode on LTE, the release 0 of 90" next to "costs nowhere", and the proposed row on
  the failure's cause should precede AB on the lab host. Evidence: `failures-and-loss.txt`.
* **M2, `bbr`'s loss on LOSS is half the visits, not one cell.** Result item 4 and the ADR's Bytes bullet cite medians
  (LOSS J3 AB 11.1 MB lost; LOSS K PB 6.3) and so read as one cell each. Per visit, 14 of the 30 `bbr` visits on LOSS
  (PB 7 of 15, AB 7 of 15) lose 4.2 to 17.4 MB, in every cell, against P's 0.1 to 0.7 MB in all 15; AWB 3 of 14. The
  median hides it in AB's J1 and K (0.1, 0.2). The trade-off the owner is asked about is larger than the text shows.
  Evidence: `failures-and-loss.txt`.
* **m1, "prediction refuted" is DEEP18's alone.** Predicted: PB/P near AB/A. On LOSS PB/P fill x0.29, 0.28, 0.25 against
  AB/A x0.42, 0.34, 0.31; LTE K x0.28 against x0.37: held there. Only DEEP18 refutes it (x0.98, 0.99 against 0.59, 0.66).
  "The two levers pay together, not apart" (ADR, Result item 2, release line) needs "on DEEP18"; on LOSS each lever alone
  helps three- to sevenfold (A/P jump x0.15-0.26, PB/P x0.25-0.31).
* **m2, CLEAN and DEEP103 do not tie everywhere.** Result item 5, the ADR's saturation bullet ("every lever ties there")
  and the release line ("all ties") contradict the ADR's own table: AWB/P CLEAN K jump x1.109 costs (AWB's one cost
  against P, which Result item 1 does not place), AW/P DEEP103 K jump x0.872 helps, AB/A CLEAN J3 jump x0.91 helps
  (provisional).
* **m3**, Result item 1, "LTE x0.26-0.63" for AB/P: the rows give fill x0.255-0.631 and jump x0.220-0.732.
* **m4**, the ADR's "Two queues ... (*theory*, consistent with every reading below)": W ties on LTE where the theory
  predicted help, and W under `bbr`'s DEEP18 cost is, in the ADR's own words, unread. "Consistent with the DEEP18 and LOSS
  readings; W's two misses unexplained" would be true.
* **m5**, the rule written before the rows names `fillMs`; K is read by `refillMs`. Decided before the rows (in code),
  so not a deviation; the rule's text should name it.

**Fixtures and limits (of the reviewed run, unchanged by the review)**: `dbts_b1-q8-g8` with `dbts_b1`, one DBT volume;
the rig's userspace relay, five forms; one 4-vCPU container, headless Chromium, software decode; 5 rounds, n = 5 a cell
(a bootstrap on 5 is coarse); no phone, no real link, not the lab host. This review ran nothing; it re-read 525 rows.

**No fix row**: no blocker. M1, M2 and m1-m4 are for whoever next edits `docs/adr/stream-shape.md` §The levers after a
jump, or the owner's summary; the coordinator may queue a one-pass correction.

*For the owner:* the measurement holds. I recomputed every comparison from the raw visits with my own script and got the
same answer: ranked streams with the BBR sender never came out slower than today's release on any of the five simulated
links. Two things the write-up undersells. First, the visits that failed to decode a frame happened almost only with BBR
(6 of 7), and the recommended pair had two of them in 30 lossy visits while the release had none in 90; too few to be
sure it is BBR's fault, but a failure to show a frame is worse than any delay, so its cause should be found before this
pair goes to the lab host. Second, on the random-loss link BBR throws away 4 to 17 MB in about half its visits (the
release about 0.1 MB); medians hid that. Also, "the two changes only pay together" is true only behind the very deep
queue; on the lossy links each helps a lot alone.
