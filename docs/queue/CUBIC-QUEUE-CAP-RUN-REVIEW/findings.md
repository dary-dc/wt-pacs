# CUBIC-QUEUE-CAP-RUN-REVIEW: findings

*Blind review, 2026-12-27, by a session that wrote none of the page, the protocol, the build or the run. Read: the protocol at
`6e77c52df` (§Predictions, §Order and seeds, the outcome table), §The build and §The run of
`docs/transport/evidence/cubic-queue-cap.md` at `f9521e4d3` on `claude/cubic-queue-cap`, the raw rows
`lab/cubic-queue-cap/rows-{long,viewer}-2026-12-27.jsonl` at that commit, `server/src/transport/bdp_cap.rs` (only to read what a
drain line's `read_least_ms` is). Every number below is recomputed by [`recompute.py`](recompute.py), written here, which imports
nothing from the run's summaries: `python3 -I recompute.py rows-viewer-2026-12-27.jsonl rows-long-2026-12-27.jsonl`.*

## Order and rows

* The protocol commit `6e77c52df` is dated 01:39 UTC; the first raw rows (round 0 of the long cells) land in `1fe1cebdc` at 02:34,
  the run's first visit at 02:28. Pushed before the first counted run: yes.
* 144 long rows (8 cells × 3 arms × 6 rounds, none `VOID`) and 320 viewer rows (10 links × 4 arms × 8 rounds, one `VOID`: round 4,
  K01, `Q3`), as §The run says.

## (1) Each verdict recomputed (M, the run's rows)

Every figure of §The run's table reproduces to its last printed digit: P1's jumps (R1D `C` 2 963, `B` 1 721, `Q2` 1 328, `Q3`
1 366 ms; R2D 1 198 · 772 · 682 · 697), sent ÷ needed, the fill and rate ratios; P2's per-round share differences on NB20 and
NB500 (computed here from both flows' 250 ms windows after 2 s); P3's let-gos at 10.39–10.40 s (`Q2`) and 10.45–10.46 s (`Q3`);
P4's 0.944 (0.941–0.950) and 0.964 (0.963–0.974); P5's WIFI, R1I, K01, K1, P50, P30 and WIFI-LONG cells; the sojourns read but
not registered; W1's let-go times. **The verdict stands: P2 is refuted for both arms on NB500 in every round (−10.9 to −20.5
points), so the outcome table retires the candidate.**

## (2) The alarm's departure, (g + 1) × the least

At *g* = 2 it is the page's 3 ×, so every `Q2` verdict tests the page's rule as written; `Q2` alone refutes P1 (let-go in 8/8
R1D visits) and P2 (NB500, every round). For `Q3` (derived from the drain lines, not run): on NB500 `Q2`'s alarm at 3 × sounds at
2.30–2.36 s and still lets go at 3.97 s, because the reset reads one more ~1.6 s round; `Q3`'s 4 × sounds at 2.39–3.14 s and
lets go at 3.98–4.61 s. A literal 3 × at *g* = 3 could at best sound as `Q2`'s does, and `Q2` with that timing lost 10.9–18.4
points. On R1D a lower alarm only adds drain rounds, each a chance to miss; `Q3` already lets go in 8/8. **The departure changes
neither P1's nor P2's verdict.**

## (3) The range rule

As written ("median ≤ 1.10 for a time, ≥ 0.95 for a rate, with the range spanning 1.00") it reads "outside the noise" for an arm
faster in every round. The outcome table maps a P4 or P5 refutation to "a cost", and the rule cites K1's `C` ÷ `B` spread, so its
purpose is to stop a slowdown passing as noise. Read so: **one-sided in the direction of a gain** (WIFI's jump and fill, R2D's
fill: measured gains, not refutations); **where `C` sits at the link's rate** (CELL-HELD, `C` 30.01 Mbit/s against a 30 Mbit/s
link) the range cannot span 1.00 by construction and the rate floor alone applies (0.993 · 0.989: within). **Slower in every
round is outside the noise as written**: R2I `Q2` wait after the pause 1.008 (1.005–1.024) and fill 1.013 (1.010–1.020), and
also R2I `Q3` fill 1.011 (1.003–1.014), which the page prints as "1.01 (1.00–1.01)" and does not name. A ~1 % measured cost on
R2I; it does not move the outcome.

## (4) The "why" bullets against the drain lines

* **NB500 and NB20 (P2):** holds as read. NB500's first drain rounds are by the alarm, rate 0.09–0.32 Mbit/s, read 611–817 ms
  against a 57 ms least, `reset` then `let-go` (M). NB20's are by the clock at 2.16–2.24 s, read 70–97 ms.
* **R1D (P1):** the read least at 1.28–2.14 × the least in round 0, let-go at 1.09–1.87 s (`Q2`) and 1.65–2.31 s (`Q3`) (M), as
  written. **But the cause is
  not the only one the drain lines show (B1 below).**
* **K01 (P5):** "Two rounds of the eight, `Q` took 2.9 × `C`'s fill" is one round (round 1: `Q2` 5 106, `Q3` 4 971 against
  `C`'s 1 727 ms), both arms; in round 5 `C` was slow too (4 216). The slow `Q` visits are the ones with drain lines (the cap held
  2 s, every read `hold`); the loss mechanism is theory and labelled as such.

## (5) Fixtures, saturation, scope

Named, and inside the protocol's: `C` at 30.00 Mbit/s on CELL-LONG in every round, so the long cells are not host-bound; K0 run;
no Wi-Fi drain line reads a least over 10.9 ms (the 12 ms rule holds); nothing claimed past 30 Mbit/s or for a phone. Every
arm is at its best as built (the run's losing-to-its-build check reproduces: controller names, drain lines, one controller a visit).

## Blocker

**B1. Let-gos the page does not report, and a cause its verdict states as the only one.** The rows hold let-gos outside P1's
four cells that §The run's table and bullets leave out (M):

| link | let-go visits `Q2` · `Q3` | let-go at (s) | bottleneck queue p50, `Q` | read ÷ least of the misses |
| --- | --- | --- | --- | --- |
| K1 (constant 103 Mbit/s, 1 % random loss) | 6/8 · 8/8 | 2.10–10.39 | 0 ms, every visit | 1.27–1.30 |
| R2I (W4, idle promotion `11.5:260`) | 8/8 · 8/8 | 16.50–16.57, every visit | 24–28 ms | 1.26–1.56 |
| R1I (W3, idle promotion) | 8/8 · 8/8 | 0.71–5.00 | 50–60 ms | 1.26–2.95 |
| R2D (W4, no promotion), for comparison | 0/8 · 0/8 | — | 23–51 ms | one miss each arm, 1.25 · 1.27 |

On K1 the drain round's second-round least sample (`now − sent` of each acknowledged packet, so the client's acknowledgement delay
and the host's scheduling are in it; `bdp_cap.rs` `note_ack`) misses 1.25 × a 26.4 ms least by 7–8 ms while the bottleneck holds
no queue, in 13 of `Q2`'s 29 reads and 17 of `Q3`'s 26. On R2I every let-go falls at 16.5 s, after the pause, where the
relay's idle promotion holds the first packets 260 ms (derived: the fill ends near 4.3 s and the quiet is at least 11.5 s); the
same trace without promotion (R2D) never lets go. So a let-go needs neither the link's rate to fall nor a queue: the pass margin
of 1.25 × (6.6 ms here) sits inside a delay the link's queue does not explain, and a radio's promotion after a quiet, which a
phone has, reads as someone else's queue. §The run's Verdict says, as a finding, "the drain
round misreads the reader's own queue when the link's rate falls", and CUBIC-QUEUE-CAP-REWORK's brief builds on that cause alone
(a drain sized from the last round's rate). The retirement does not move (it rests on P2); the page's reading of P1 does, and
the rework would be designed against half the cause.

*Fix:* CUBIC-QUEUE-CAP-RUN-FIX, doc only, the page's §The run corrected in place: the let-gos of every viewer cell reported;
the R1D bullet and the Verdict's P1 sentence say both readings (the rate fall, theory; a miss with no bottleneck queue on K1, M,
its source not isolated: acknowledgement delay, the host, a single read round; the promotion after a quiet on R2I, M); plus the minors below. Its review:
CUBIC-QUEUE-CAP-RUN-FIX-REVIEW. A note is added to CUBIC-QUEUE-CAP-REWORK's brief so its model also answers K1.

## Minors (for the minors' row; no fix row of their own, but B1's fix takes them)

* **m1** R2I `Q3`'s fill is outside the range rule too (above, (3)); the table's "1.01 (1.00–1.01)" hides it.
* **m2** K01's "two rounds of the eight" is one round, both arms ((4)).
* **m3** NB20 `Q2`: two rounds past 10 points (−14.5, −14.0), median −7.8. The protocol's "a share more than 10 points below
  `C`'s" does not say per round or median; the table gives no verdict for the cell. Say which reading and its verdict (per
  round: refuted for `Q2` on NB20 too; median: holds). It does not move the outcome.
* **m4** P3's "first window ≥ 27 Mbit/s starts 0–0.5 s": the 250 ms windows alias with the 250 ms poll (a 0.0 next to a ~60), so a
  "0 s" is a doubled window just after the step. The let-go at 0.39–0.46 s and every window from 10.5 s at ~30 Mbit/s carry P3;
  quote ≤ 0.5 s.

## For the owner, in plain words

The run was done as the plan said, and every number in it comes out the same when recomputed from the raw records by a separate
script. Its conclusion is right: the fix starved itself beside another download on a deep line, in every round, so it is dropped
and today's controller stays. One thing in the explanation is incomplete. The page says the fix's self-check switched itself off
on the mobile recording because the line's speed dropped. But the records show it also switched itself off on a steady line with
1 % random loss and no queue at all, and after a quiet spell on the other mobile recording: its "is this delay ours?" test allows
only a quarter more than the shortest round trip, about 7 ms here, and ordinary delays at the phone's end of the line (how long
it waits before acknowledging, how busy the machine is) reach that without any queue. After a quiet spell, the moment a phone's
radio takes to wake up was read the same way, in every run. That matters for the one redesign still
on the list, which planned to fix only the speed-drop half. A short documentation row corrects the page, and the redesign is
told to answer all three.
