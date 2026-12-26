# REORDERING-ON-QUINN-REVIEW: findings

Reviewed 2026-12-26 by a session that wrote none of the work (A5FgSuYi; the work's session XDbRG1ir).
Under review: `claude/reordering-on-quinn` 140a087d9, PR 960 (draft into `claude/release-v0`),
`docs/transport/evidence/reordering-on-quinn.md` and `reordering-on-quinn/2026-12-26/{rows.tsv,summary.txt}`.

## What was checked, and holds

* **Pre-registered.** GitHub's push events for the branch: 61407b5fc (the page's §6 protocol) pushed 03:56:46 UTC; the run is
  stated as 03:57–04:24; the rows land at b839efbe7 (pushed 04:29:16). `git diff 61407b5fc 140a087d9` on the page removes only
  "Pending."; §1–§6 unchanged; `lab/` unchanged after 61407b5fc.
- **Rows are what the page says.** 168 rows, 24 arms × 7 rounds, every round holds each arm once; the arms are the script's
  `thresholds` cell ({cubic, bbr} × {stock, p12, p12t5/4} × {j0, r2, r10, loss1}); Cubic arms pass `--congestion cubic`
  (Cubic j0 1 431 ms against BBR's 1 263: the two controllers did differ); the thresholds reached quinn (r2 losses 22 → 1, r10
  Cubic 144 → 35).
* **Recomputed.** Every median of §7's table, the losses line and the "×" ratios recomputed from rows.tsv by an independent
  script: all match (21.80× against the page's 21.79× is rounding of the base).
* **Code.** `lab_lever_loss_thresholds_reach_quinn` and the tuning tests pass with `--features lab-levers` (11 tests); three
  mutants each fail it: dropping `tc.packet_threshold`, dropping `tc.time_threshold`, and not wiring `--time-threshold` in
  `lab_levers.rs`. Nothing in the product's default build changes; the flags are owned (`settings-owners.txt`). CI green on
  140a087d9 (gate product, native, lab; deploy).
* **Sources spot-checked.** quinn-proto 0.11.19's defaults (`packet_threshold: 3`, `time_threshold: 9.0 / 8.0`) and the
  `lost_ack_eliciting = old_bytes_in_flight != self.path.in_flight.bytes` line read in the crate the build used.

## Blockers

**B1. The verdict says reordering costs BBR nothing at ±2 ms; the rows say it sends 16 % more.** §8: "Reordering costs BBR
nothing at ±2 ms"; §9: "With light reordering (±2 ms) BBR did not notice"; the Result's line 1.01x. Measured, rows.tsv:
`bbr stock r2` sends 2 198–2 270 datagrams in 7 of 7 rounds against `bbr stock j0`'s 1 925–1 930 (1.16 sent for each needed,
median 253 false losses a session), and `bbr p12 r2` sends 1 915–1 952 (1.01). The fill time is unchanged (1.01×), the bytes
are not; the owner's rule quotes bytes sent for each byte needed. The page's own table carries the 1.16; the verdict, the plain
prose and design.md's line drop it.

**B2. The pre-registered smoothed RTT is not reported, and it shows the raised threshold's cost on the links it is meant for.**
§6 counts "the smoothed RTT the session ended on"; §7 reports it nowhere. Measured, rows.tsv, BBR, 7 of 7 rounds each, no
overlap: r2 stock 92–104 ms, p12 125–149, p12t5/4 128–178; r10 stock 69–88, p12 83–172, p12t5/4 81–148; j0 and loss1 unchanged
(91–110). With fewer false losses BBR keeps more queue: the session ends ~40–60 ms higher. So §8's and design.md's "at no cost
measured" holds on clean and 1 % lossy links only, and the answer the brief asks for ("raise a threshold (its value and its
cost)") omits a measured cost. Cubic's end RTT does not move (76–83 on every reordering arm). Whether the end RTT is a queue
held or a sample of reordered acks is not attributed by these rows; say so.

Neither changes the verdict "leave it, provisionally": both sharpen the cost a later fix would pay.

## Minors

* m1. §7 P4: "every raised arm within 3 % of its `stock`"; `cubic p12 loss1` is 9 892 against 10 238 (−3.4 %). Within the
  pre-registered 10 %, so P4 holds; the 3 % is "within 3.5 %".
* m2. design.md's line: "at ±10 ms quinn's time threshold declares most false losses" holds for Cubic (144 → 35); BBR's
  `p12t5/4 r10` still declares 993 against `p12`'s 1 105. Name Cubic.

## Fix rows appended

REORDERING-ON-QUINN-FIX (B1, B2, m1, m2: the page corrected in place, no rerun) and REORDERING-ON-QUINN-FIX-REVIEW.
