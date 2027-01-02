# ORDERED-LIST-ONLY-TRIAL-REVIEW: findings

Blind review (`queue-measure-2026-12-22.md` §Reviews) of `docs/queue/ORDERED-LIST-ONLY-TRIAL/page.md` (the ledger copy
of `docs/transport/evidence/lists-only-against-today.md` on `claude/ordered-list-only-trial` `25abf4bb7f`, PR 1114), by
a session that wrote none of it, 2027-01-02.

## What holds (checked)

* **Order.** The protocol with its predictions was pushed at `0c1eee5fb8` (01-01 04:30:22 UTC), before the first pilot
  row (`b37f631850`, 04:50). The pilot's read and the visits were pushed at `09ef00f489` (08:48:22); the first counted row
  is stamped 08:48:25 and lands in `fea8542bb9`. From `09ef00f489` to `25abf4bb7f` the protocol's §1–§3 change only in
  links and names (no cell, arm, rule or prediction moved): read by `git diff`.
* **Rows.** 1 800 visits, rounds 0–9, 180 each, 600 per arm, 180 per cell; `void` agrees with the relay's p99 > 1 ms on
  every row; VOID by link and arm as §4 says (r40 1, r150 4, c725 3, c55 9, f230 27, f140 34 of 300).
* **Recomputed** by this review's own script ([`recompute.py`](recompute.py), output [`recompute.txt`](recompute.txt)),
  not `against_today.py`: every median, interval and verdict in §4's table, the SMALL figures, the losses against today
  and 25 of 28 first-trial gains kept agree with the page to the millisecond.
* **Arms at their best.** T is the deployed tree and flags; L6 and L2 one build, `lab-levers` for the window only. No arm
  is below its best that I could find.
* The exact press is stated **not measured**, with why; scope names the relay, the fixtures, one container, `bbr-bound`,
  no phone.

## Blockers

**B1. The cost of W 6 MiB at c55 is explained by a theory the rows refute; the rows hold the cause.** §4 prediction 2,
§5 and the plain-prose paragraph say the 0.17 s is "probably" BBR's start-up burst waiting in the 725 ms buffer
(theory, "no congestion window was logged"). The rows' `landed` list says otherwise (**measured**,
[`landed.py`](landed.py), [`landed.txt`](landed.txt)): at c55 FLICK every L2 visit lands 3 frames between the input and
the stop's frame shown (10 of 10, 441–459 ms); L6 lands 3 in 4 visits (451–462 ms), 4 in 5 (617–627 ms) and 5 in 1
(787 ms). JUMPS's 2nd and 3rd steps show the same, 3, 4 or 5 frames at 417, 589–590 and 761–763 ms. Each frame more is
+170 ms, one frame's time at the link's rate (2.15 MB ÷ 103 Mbit/s = 0.167 s, **derived**): under W 6 MiB one or two
frames already written for gestures passed are delivered before the wanted one; under 2 MiB they are not. The same count
stands beside f140's "not explained" JUMPS 2nd step (L6 5 frames in every visit, L2 3). And `path.cwnd` is logged, at
each visit's end. The finding moves the owner's choice of W: what 6 MiB costs is frames written and no longer wanted,
which scales with W and the link's rate, not a start-up effect.

**B2. A claim where the host saturates.** f140 SMALL: L6 is VOID in 7 of its 10 visits (L2 3), so L6 − L2's "gain of
−609 ms" at f140 rests on 2 paired rounds, and is carried into §4, §5 ("0.04 to 0.61 s faster at f140 on five steps")
and the Result. Past one in four in that cell and arm, nothing is claimed there (CLAUDE.md §Measurement). f230 SMALL's L2
(4 of 10 VOID) likewise. VOID is also uneven by arm at f140 (L6 17, T 8, L2 9 of 100): say so beside the link's figures.

## Minors

* **m1.** r40 JUMPS's 1st step, L6 − L2, is a **loss** by the rule (median +4 ms, interval [+5, +110]; L6 +135 to +150 ms
  in rounds 5–8, same frames landed), in `against_today.py`'s own output, but §4 and §5 say L6 and L2 are the same on
  r40. The rule names every loss.
* **m2.** c55 JUMPS's 2nd step, L6 − L2: the pilot asked 27 rounds (`lists-only-against-today-pilot.txt`), 9 counted; the
  loss is reported as it stands and should say so (c55 FLICK's asked 6 and has 10: it stands on its own).
* **m3.** §5 names c55's cost as "two gestures"; §4 prediction 2 also finds RETURN's 1st step (+8 ms) and SMALL's jump
  (+40 ms) losses. One list of losses, in §5.

## Verdict

**Fix rows**: ORDERED-LIST-ONLY-TRIAL-FIX (B1, B2, m1–m3, in the page in place) and its review. Not merged. The decision
LIST-ONLY-W-DEFAULT reads is unchanged by any finding: 6 MiB loses to 2 MiB beyond the spread at c55 FLICK (10 pairs,
its pilot's n met), so by its brief that row changes nothing in its (1) and leaves W to the owner.
