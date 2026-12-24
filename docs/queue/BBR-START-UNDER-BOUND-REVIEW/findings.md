# BBR-START-UNDER-BOUND-REVIEW: findings (2026-12-24)

Blind (this session wrote none of the work). Read: `docs/transport/evidence/bbr-clock-at-start.md` §7–§8 at `17838a839`,
the design line and line doc to `d7a27719e` (PR 785) on `claude/bbr-start-for-release`; rows, traces, `read.py` at
`bd9e305a3` on `claude/bbr-start-for-release-run`; `server/src/transport/loss_bound.rs` there. Scripts here are run from
the run branch's root (`python3 -I docs/…/recompute.py` after copying, or with `R` set to the rows).

## The five questions of §Reviews

1. **Page before the counted run: yes.** §7 committed 02:22:26, amended 02:35:05 (`4530b8889`); run 51492946401 created
   02:36:24 at `d6f6c1237`; every row carries `page: 4530b8889`. `git diff 4530b8889 17838a839` adds §8 only (61 lines).
2. **The rows are what §7 says: yes.** The run's two artifacts byte-identical to the committed rows (both `.jsonl`) and to
   all 320 run-2 traces. 80 visits a cell, 10 a kind and arm, none void, no failures; every banner its arm's controller
   (`congestion=bbr` ×40, `congestion=bbr-bound` ×40 a cell); the arm order varies by round and the kind first alternates
   p/j every round in both cells; busiest core 0.60 and 0.21.
3. **Recomputed: yes.** `read.py` rerun gives `read-run-2.md` exactly; `recompute.py` (independent, own bootstrap) gives
   every median, late count, ProbeRtt count, F0 difference and the bytes differences of §8's tables (A's intervals
   −255 to +61 and −311 to +30 against §8's +60 and +28: bootstrap noise, same verdicts).
4. **Inside the fixtures: not wholly** (M1, M2).
5. **An arm below its best: the bound's arms, in one visit for certain** (M1).

## Major

**M1. The bound's cost at `300-40-l1` is read with the wrong mechanism and a unit error, and one case is a defect of
`loss_bound.rs`.** §8 says "1 % random loss does cross the 2 % threshold: in a small early round a few losses are over 2 %
of it", and "§7's theory that 1 % random loss alone stays under the bound's threshold is refuted"; the design line carries
"a 17 % slower fill at 1 % loss".
* *Measured (`bursts.py`, losses within 2 ms grouped into one event):* the cell's losses do not arrive as independent
  packets. Under the bound a visit has 26–27 loss events of median **11 packets**, 4–5 % of them one packet (REL and FIX:
  29–30 events of median 27–40). Independent 1 % loss on ~26 000 packets sent would be ~260 one-packet losses a visit.
  *Theory, not checked here:* netem drops a whole GSO send, as §6 already notes tbf counts one. *Derived:* a burst of ~11 packets is
  over 2 % of any round under ~550 packets, so the bound caps on every random-loss event of the first ~0.5 MB of
  flight, not on "a few losses" in a small round. §7's theory assumed independent loss; this rig does not give it. The
  17 % is the bound's cost **under ~11-packet burst loss at 1 % of packets**, not under 1 % random loss, and is T1's
  evidence only so scoped.
* *Derived from the trace* (`300-40-l1-2-r8-FIX-B-jump.cc`): the "46 packets lost against 1 301 delivered" are **46 bytes**
  (`lost` and `delivered` are bytes, `cc_trace.rs`: `self.lost += lost_bytes`; the path sample at 50 ms reads
  `lost_packets: 1, lost_bytes: 46`). One 46-byte packet lost in the first, 1 301-byte round capped the window at the
  4-packet floor (4 800 B at 81.98 ms). In `loss_bound.rs`, `end_round` runs from `on_ack` before this ack batch's
  `on_end_acks`, so `in_flight` is the previous batch's (46 B in the trace, against 196 956 B at the cut), and the floor
  `0.7 × bdp` is from a 1.3 kB round: cap = max(0.85 × ~910, 4 800) = 4 800, as traced. A single small loss before any
  real round is not the overshoot the bound exists to stop. One FIX-B visit of 40 (REL-B's cannot be told from its ProbeRtt); the bound's arms are below their best there.
* *Does it move the verdict?* No: §7's table decides on A's bytes at `1000-40-q10`, a cell without random loss, where no FIX-B
  visit's window went under 241 kB. It moves §8's mechanism, the "theory refuted" sentence, the design line's 1 % loss claim,
  and the bound's code.

**M2. The bytes test cannot resolve its own margin, and §8's prose claims more than its rule.** *Measured
(`recompute.py`, 20 000 resamples of 20 visits):* A's bytes difference is +0.026 (−0.17 to +0.29) at `1000-40-q10` and
−0.059 (−0.18 to +0.14) at `300-40-l1`. The pre-registered rule (median within +0.02) was applied as written, so "A fails
on bytes" stands as §7's outcome. But "the bound does not remove the clock's extra bytes, it shrinks them" and the design
line's "the extra shrinks to −0.06–+0.03× but is not gone" are not shown: in one cell the patch under the bound sends less,
and both intervals hold 0 and ±0.2. Say the test's outcome with its interval: under the bound the clock's bytes are
undecided by ten visits a kind, and the rule sends the patch to T1.

## Minor

* **m1.** `read_test.py`'s third test claims "B (FIX-B against REL)" but survives B's baseline mutated to REL-B
  (`assertIn("B: FIX-B against REL", …)` is a substring of `… REL-B`); test (3)'s margin mutated from 0.02 to 0.2 survives
  too. The run's numbers are right (question 3); the tests do not hold them.
* **m2.** §8 compares "under 200 kB after 300 ms" between REL-B and REL, where REL's low windows are its ProbeRtt: only
  FIX-B (8 of 20) against FIX (1 of 20) isolates the bound.

## Ends

Not ready to merge: M1 and M2 are claims in the page and `design.md`, and M1 names a code defect. Appended:
**BBR-START-UNDER-BOUND-FIX** and **BBR-START-UNDER-BOUND-FIX-REVIEW**.
