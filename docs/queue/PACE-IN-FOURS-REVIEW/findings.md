# PACE-IN-FOURS-REVIEW: findings (2026-12-25)

Blind review of `claude/pace-in-fours` at `f626ee558` (draft PR 850 into `claude/messages-by-metrics`), the section
`docs/transport/evidence/want-on-the-wire.md` §Why today's messages land in fours on r150, against its brief and §Reviews.
This session wrote none of it. **No blocker.** Ready to merge: `claude/pace-in-fours`, `f626ee558` (not merged here, by the brief).

## Checked

* **Protocol before the first counted row.** `6fb61c4c1` committed 00:30:34 and pushed 00:30:37 (GitHub's activity log for
  the branch); the first counted visit starts 00:30:42.9 (`t` of row 0 in `fours.jsonl`), the last 00:47:37. Between the
  protocol and the rows' commit `2e77798b4`, nothing changed in `lab/` or `server/` but `fours.py`, the README and the rows:
  the visits ran on the pre-registered `run.mjs`.
* **The rows are what the page says.** 16 visits, 4 rounds, A and A+ alternating in order within each round (A,A+ / A+,A /
  A,A+ / A+,A), r150 then r40; none `void`, none with `error`. A+ carries its trial send window (1 750 000 on r150, 162 500 on r40).
* **The numbers recompute.** `python3 lab/want-message/fours.py lab/want-message/rows/fours.jsonl` gives the table: A r150
  8 slow steps, 5 fours in 4 of 4 visits, 651 ms; drops a visit median 67 710, `lost` 67 251 (67 250.5); A+ 31 822 drops,
  0.47 of A. An independent script over the same rows gives the bullets: asks for 15–18 written within 309–313 ms; frame 15
  lands 3 180–3 376 ms after its ask in A r150 (page: 3.2–3.4 s), 1 187–1 582 ms in A+ (1.2–1.6 s); the ask 964–969 ms before
  the step; one reversed pair, in A r150 round 3; drops a second during the steps 2 232–2 583 in A (page 2 585: my span ends at
  the last step's start) and 845–978 in A+. Four frames of about 2.15 MB at 20 Mbit/s are 3.44 s (derived) ✓.
* **Each candidate's refutation against the rows.** R: 8 of 8 slow steps' frames have their own `ask written`: refuted as
  pre-registered ✓. L: 8 of 8 slow flights have drops, not refuted; A+ at 0.47 of A's drops would name it *ours*, but no cause
  is named because the reproduction bound (600 ms) was missed at 651 ms, which the page applies as written ✓. F: see m1.
* **The claim stays in its fixtures.** The verdict's scope names the rig, the container, the fixture, RETURN only, the link and
  the browser; the mechanism paragraph is labelled theory; the owner's paragraph says it is not yet a finding ✓.
* Links: `scripts/check_links.py` reports the same 3 unresolved links on the branch as on its parent (in `docs/cloud-queue.md`,
  not this change). The line doc is 12 282 bytes, within 12 288. `scripts/comment_budget.sh` ok. The full gate was not run:
  no product file changed (`server/`, the client untouched); CI did not run on this review.

## Minors (no fix row; for the row that gathers minors)

* **m1. F's pre-registered refutation, read as written, refutes F; the page calls F "not tested" without saying it departs.**
  The test: "no slow step in a drop-free flight, or at least 80 % of drop-free flights with overlap ≥ 1 under 1.5 s". On r150
  there is no drop-free flight, so the first clause holds vacuously; on r40, 64 of 64 drop-free flights with overlap land under
  1.5 s, which meets the second. The page's reading is the sound one (the first clause is vacuous; r40 is not F's 150 ms), but it
  should say that the test as written is met only vacuously or outside F's scope and so is read as untested. Nothing downstream
  rests on it: PACE-IN-FOURS-CONTROLLER's brief already gives F a non-vacuous test (fours under `bbr-bound` with drops low), and
  its protocol should keep F's refutation conditional on drop-free flights existing on r150.
* **m2. The status file's Resume says the counted run started 00:40; the rows start 00:30:42.** Ledger only; the page's
  "pushed before them" is right.
* **m3. 2 585 against a recomputed 2 583** drops a second, a boundary choice the page does not state; immaterial.
