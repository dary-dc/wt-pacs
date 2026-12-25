# PACE-IN-FOURS-CONTROLLER-REVIEW: findings (2026-12-25, blind)

Read: `claude/pace-in-fours-controller` at `1e267fd75` (PR 859, draft, into `claude/pace-in-fours`), against its brief and plan.

## Checked

* **Protocol before the rows** (GitHub's push activity on the branch): `867effb23` pushed 01:20:26 UTC; the first counted
  row's `t` is 01:24:05; the rows landed in pushes at 01:34, 01:44, 01:53, 01:57. Neither the protocol section nor any
  lab code changed after `867effb23` (`git diff 867effb23 1e267fd75`: only `bound.jsonl` under `lab/`, only added lines on the page).
* **The arm**: `A-bound` is a third `series-server`, the same binary, `--congestion bbr-bound` and no send-window lever,
  so it differs from A by the controller only; `bbr-bound` exists on the branch (`server/src/transport/tuning.rs`). Lab code only.
* **The rows are what the page says**: 24 visits, none failed; the order per round is `lab/order.mjs`'s Williams rows
  for three units (A,A-bound,A+ / A+,A-bound,A / A-bound,A+,A / A,A+,A-bound); VOIDs are A+ RETURN round 0 and A SCROLL round 2, as named.
* **Recomputed** by an independent script over `bound.jsonl` (*derived*, the page's terms): A RETURN 10 slow, 6 fours,
  4 of 4 visits, longest after median 973 ms; `A-bound` RETURN 0 slow, 0 fours; drops medians 91 455 / 2 854.5,
  ratio 0.0312 (SCROLL 0.0291); step to frame 15 under 1.5 s: A 0 of 4, `A-bound` 4 of 4, A+ 4 of 4, SCROLL A 1 of 4
  (the VOID visit); steps 15–30 summed, medians 13.9 / 12.0 / 14.6 s (RETURN), 13.7 / 12.2 / 14.2 s (SCROLL). All match
  the table. SCROLL A's fours are 6 by `fours.py` (a four's three next steps must lie in frames 15–30) and 8 if they may run past 30; visits 4 of 4 either way; SCROLL decides nothing.
* **Each prediction against the rows**: drops under a tenth of A's (0.031), so the test is live; `A-bound` a four in 0 of 4
  RETURN visits refutes F by its pre-registered rule and meets each of L's three predictions. The gate (A a four in ≥3 of 4) holds.
* **Scratch merge** onto `claude/pace-in-fours` (`a2a25120e`, not pushed): line docs within 12 288 bytes, comment budget ok,
  `node --check run.mjs`, `py_compile fours.py`, `check_links.py` 3 unresolved, the same 3 as the base. The full gate was not run here; CI did not run on PR 859.

## Blockers

None.

## Minors (wording; no fix row, per §Rules of this file)

* **m1.** The verdict names the mechanism "`bbr`'s drops"; the run changes the controller, which lowers the drops and the
  queue the relay holds together. What is shown is that the controller makes the fours; that the drops rather than the
  standing queue do is not separated. The decision taken (the server's controller, not the browser; no further row) is unaffected.
* **m2.** The owner's paragraph says "the server throws away about ninety thousand packets a visit": the relay's queue drops
  them because the server sends too fast. Same for "loses about three thousand".
* **m3.** "Its fills match A's (14.2–14.3 s against 14.3–14.4 s, A+ 18.9–19.7 s)" are the two cells' medians, read as
  ranges; the visits span 14.18–14.46 s (`A-bound`) against 14.23–14.76 s (A).
* **m4.** "The reader's frame lands first" is defined as its step under 1.5 s; `fours.py`'s "landed before 16" is True in
  every visit of every arm, A included, so `design.md`'s "landing with the three asked after it" means within the four's span, not after them.
* **m5** (ledger only). The row's Resume says the counted run started "~01:45 UTC"; its rows start 01:24:05.

ready to merge: claude/pace-in-fours-controller, 1e267fd75
