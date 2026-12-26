# CONTROLLER-TESTS-REVIEW: findings

*2026-12-26, a worker session that wrote none of the work. Blind, §Reviews of `docs/queue-measure-2026-12-22.md`. Reviewed:
`claude/controller-tests` `c28cac7a0` (draft PR 964 into `claude/release-v0`), its page
`docs/transport/evidence/controller-tests.md`, `lab/controller-tests/`. Labels: **(M)** read or rerun here; **(D)** arithmetic on
the branch's rows, shown; **theory** not measured. Recompute script: `recompute.py` beside this file
(`python3 -I recompute.py <rows>`). Nothing timed was rerun here: no visit was repeated.*

## What holds

* **Pushed before the first counted run (M).** The protocol `9de6bb596` (04:52:28) and its amendment `b18bb562d` (04:58:17)
  come before the first row's `t` 04:58:26.532Z. Between `b18bb562d` and `c28cac7a0` the page's §Protocol and §Predictions
  are unchanged (one link path rewritten); only §Results was added. The amendment followed a six-visit pilot and changed
  the bytes denominator only. The rule allows that, but see B1.
* **The rows are what the page says (M).** 108 rows, 6 for each of 9 links × 2 arms, none `error`, none `VOID`; seeds
  20261226 + 100k + the link's index; the order is `lab/order.mjs`'s as `run.mjs` calls it.
* **The medians recompute (M).** `summary.py` rerun on the rows matches `summary-2026-12-26.txt` byte for byte. An
  independent script gives the same medians, round-paired ranges and verdicts: K1 R1 ×1.13, R2 ×1.00 hold; DEEP18 fill
  ×1.76 (pairs 1.74–1.77) and jump ×2.94 hold; R1D/R2D jumps ×2.24/×1.69, fills ×1.02; K2 1 % 12 174 ms in 10 732 ±25 %;
  K2 0.1 % 1 556 ms against 3 412 ±25 %, refuted on the fast side. The registered thresholds in `summary.py` are the
  page's (1.25; 1.2–2.0; ±25 % at 17.3 and 5.5 Mbit/s).
* **Tests (M).** `summary_test.py` OK (4); `tally.test.mjs` 3 pass. `scripts/check_links.py`: 3 unresolved on the branch,
  the same 3 on `claude/release-v0` (none added). Comment budget ok. CI on `c28cac7a0` at 06:00: gate (lab), parts,
  deploy success; gate (product) still running.
* **The losing-arm check** names the controller lines and sessions; nothing outside the brief changed (the T1 line of
  `docs/transport/design.md`, the line doc, `lab/controller-tests/`).

## Blockers

**B1. Bytes sent ÷ needed has a different denominator for each arm, so it does not compare them; behind deep buffers it
counts `C`'s waste as need.** The denominator is the frame bytes the viewer *received* (`arrivals.bytes`). In a jump cell
the window is 10 frames (`total` 10 in every J row), but the viewer receives the frames already in flight as well. Per frame
the size is uniform (455–461 kB in every row, D), so the frame counts tell it (M, `arrivals.frames − total`):

| link | extra frames received C · B | sent MB C · B (medians) | the page's ratio C · B | sent ÷ the window's 10 frames C · B (D) |
| --- | --- | --- | --- | --- |
| R1 | 2–3 · 3–4 | 6.36 · 11.00 | 1.07 · 1.77 | 1.39 · 2.42 |
| R2 | 6 · 5–6 | 8.23 · 8.84 | 1.13 · 1.22 | 1.81 · 1.94 |
| R1D | 4–5 · 3–5 | 8.72 · 7.32 | 1.37 · 1.18 | 1.92 · 1.61 |
| R2D | 7–8 · 5–7 | 10.04 · 8.55 | 1.28 · 1.21 | 2.20 · 1.88 |
| DEEP18 | 16 · 6–7 | 15.07 · 8.33 | 1.26 · 1.09 | 3.28 · 1.83 |

On DEEP18 `C` sent 1.81× `B`'s bytes for the same view, and the page's ratio shows 1.26 against 1.09. The page's line "Cubic
was then the one that wasted bytes (1.3–1.4 against 1.2)", the Result's "behind 725 ms queues C 1.28–1.37 and B 1.18–1.21"
and "The view received 5.9–7.8 MB a visit" (DEEP18 `C` received 11.93 MB, R2D `C` 8.21) understate this. The owner's rule
(bytes as sent for each byte needed; a frame sent once) needs one denominator for both arms. *Simplest fix, from the rows and
with no rerun:* the denominator is the frames the view needed, the same for both arms of a cell: the window's `total`
frames at the row's own mean frame size, plus frame 0 in J. Report the frames received beyond it per arm. Restate the
verdicts' bytes part, the table, the Result's line, the plain prose and the T1 line of `design.md` from that. If the brief's
"bytes needed" is meant as what was received, the page must say why frames that arrive after the jump made them stale count as
need.

**B2. K2's 0.1 % cell and `B` at 1 % sit at a ceiling of this host, and the page draws claims from past it.** Three different
arm × loss pairs fill at the same mean rate (D, received bytes × 8 ÷ fill): K01 `C` 35.6–39.5 Mbit/s, K01 `B` 35.3–40.9, K1 `B`
32.1–40.6. The link is set to 103 Mbit/s. The page itself names the relay as not exact above 50 Mbit/s, and a 27–42 ms
standing sojourn at a nominal 103 Mbit/s fits a relay that cannot carry the rate (theory). So "K2 at 0.1 % … a tie with `B`",
"`B` fills in 1.6 s, ×7.6 faster", and in the plain prose "Cubic was as fast as BBR on this download" and "it took 7.6 times as
long" are read at the host's ceiling. CLAUDE.md §Measurement: "Say where the host saturates and claim nothing past it." The
fast-side refutation of K2 at 0.1 % stands: `C` above ~36 Mbit/s is above 17.3 × 1.25 whatever the ceiling. *Fix:* name the
ceiling and restate those claims as bounds: both arms at the host's ~38 Mbit/s at 0.1 %; `B` at 1 % at it, so ×7.6 is a lower
bound. Measure it once: a lossless 103 Mbit/s F cell, both arms interleaved in six rounds (about two minutes on the same
container). If it fills at the same ~38 Mbit/s, the ceiling is the host's.

## Minor (none blocks; for the gathering row)

* **m1.** The P cells' sent bytes include the exact frame fetched after the pause. Their received bytes do not
  (`arrivals.frames` 16, as in F). So R1I/R2I's 1.36–2.35 are inflated for both arms (D: R2I `C` sent ~10.3 MB against K01's
  7.5 MB). Name it in the table, or take the exact frame's bytes out.
* **m2.** Five mutants survive, each on a registered bound or rate: K2's lower band `0.75` → `0.7` (the bound that refuted
  K01), DEEP18's `1.2` → `1.1` and `2.0` → `2.5`, K01's `17.3` → `20`, and the tally's `+ codel` dropped (codel is 0 in the
  fixture). The Result's "every mutant was caught" holds only for the mutants the row made. One test a bound.
* **m3.** The brief asks for "the wait at a jump … after a pause". The P cell times the exact frame of the slice on view
  (`l`), not a jump. The page should name the difference in one clause.
* **m4.** `run.mjs` repeats about 80 lines of `lab/ranked-deep-cause/run.mjs` (`watch`, the relay and server start, the
  jump loop). The plan said the harness would be extended. A shared module is the simpler form when a third harness comes.
* **m5.** `readTally` takes the packet count of every server-to-client UDP flow and the bytes of the largest flow. A
  visit with a second QUIC connection would skew the mean size. That did not happen here (one flow, theory), and it is not
  tested.

## Verdict

Not ready to merge: B1 and B2 change what the owner is told. Each is fixed from the rows already pushed, plus one control
cell for B2. Fix rows appended: CONTROLLER-TESTS-FIX and CONTROLLER-TESTS-FIX-REVIEW.

**For the owner, in plain words.** The run was set up honestly: the plan was published before any counted visit, the
numbers recompute exactly from the raw rows, and the main verdict stands. Behind an ordinary buffer, Cubic's jump waits no
longer than BBR's. Behind a deep buffer, it waits 1.7–3× as long. Two things the page tells you are off. First, it says
behind a deep buffer Cubic wasted only a little more than BBR (1.3 against 1.2). Counted against the same need for both,
Cubic sent up to 1.8 times BBR's bytes there: the frames stuck in its full buffer arrive after the jump, and the page counted
them as needed. Second, the statements "at one loss in a thousand Cubic ties BBR" and "BBR is 7.6× faster at one in a hundred"
were measured at this test machine's own speed limit, about 38 Mbit/s. They are bounds, not ties or exact ratios. The fix
corrects both from the data already collected and adds one two-minute check of that limit.
