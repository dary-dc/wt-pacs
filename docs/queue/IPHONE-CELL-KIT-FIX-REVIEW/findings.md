# IPHONE-CELL-KIT-FIX-REVIEW: findings (2026-12-25, blind)

Reviewed: PR 896, `claude/iphone-cell-kit` at `1a3e83584` (the fix: `500455b8e`, `dc1377368`, `1a3e83584`) against
the reviewed `388078c0f`; the brief, `docs/queue/IPHONE-CELL-KIT-REVIEW/findings.md` B1–B3 and m1–m3, the fix row's
plan, `docs/app/decision.md` §4 at `44fec3bc3`. This session wrote none of the work. Not merged (the row's line).

## B1–B3: closed

* **B3.** `judged` now reads the shell's `terminated` note before the hello (`cell.py:67-70`); a kill before the hello
  is row 1 (`test_kill_before_the_hello_counts`). `cell_test.py`: 32 pass (19 before). Mutants redone by this review's
  own list (`mutants.py`, `mutants.txt`), not the fix's: 31 on `cell.py`, 24 killed. Each of the review's 13 survivors
  that mattered is now killed: kill (c) (`row is None`), the second hello, the three voids, void visits counted, the
  return's frame owed, the 20 s paint (×10 and `>=`), the page's process as the largest new one, the ratio on
  `dbts_a1` only, and m2's four bounds (`>`/`>=` each way at 2 s, 10 s, 1.05 ×, 1.50 ×).
* **B1.** On rows whose `device` is not `phone`, `verdict` returns after rows 1–4 and `report` prints "rows 5–8: not a
  phone's: not read" (both mutated: the early return removed, `phone` forced true, `phone` not passed: killed). Every
  committed run folder re-read at the tip: no row 5–8 is printed; rows 1, 2, 4 still reached by their faults (51823209339
  and setup 51806365930's stall missed, as the page says). §The way and §By hand: step 1 is GitHub's simulators,
  nothing at hand; step 2 a free cloud trial only on the owner's word, at most rows 1, 2, 4, 5. **No step needs a phone
  or a Mac at hand**; no paid step is named; the nine phone-and-Mac steps are removed, kept in git at `388078c0f`.
* **B2.** The three made-up results of the review, re-applied with `cell_test.Sitting` (`made-up.py`, `made-up.txt`):

| made-up result | verdict at the tip | §4: "then iOS goes to no page, or waits for WebKit" | where §4 says? |
| --- | --- | --- | --- |
| A, a kill (the steps row never sent) | row 1: K refuted; iOS goes to no page, or waits for WebKit | refuted: N, or wait | yes |
| B, the web peak 1.7 × Safari's | row 6: K refuted; iOS goes to no page, or waits for WebKit | refuted: N, or wait | yes |
| C, median decode 650 ms | row 5: K refuted; iOS goes to no page, or waits for WebKit (an isolated page) | refuted: N, or wait | yes |

  The page's table says the same, word for word with §4; U stands beside it as a marked *theory* line for the owner.
  Only the last column and row 1's "read first, hello or not" changed in the table; no bound moved; the correction is
  dated in place. On a simulator, C reads "none of rows 1–4 reached" and A still row 1.
* **m1, m3.** The failed jobs are said in §Dry run. CI at the fix's code (`500455b8e`, run 51843741653, `ios (ios-26)`)
  is green, its faults step "Each fault made on purpose reaches its verdict" success; its committed verdicts equal
  `cell.py`'s at the tip on all four folders. The tip's two later commits touch `docs/` only, so no run is owed for them.
* **Nothing else changed:** outside `docs/`, only `cell.py` and `cell_test.py`. `scripts/gate.sh --quick --no-browser --parts lab` OK on the scratch merge (`gate.log`; two lab tests skipped for tools this container lacks); CI's gate did not run (a PR into a non-release branch). Scratch merge onto
  `claude/app-shell-phone-cell` clean; line docs within 12 288 bytes; comment budget ok on both files.

## Minors (gathered at the end, no fix row for them alone)

* m1. Untested, mutants survive: the decode bound (500 ms; `>=`, 600 and 640 survive: only 650 ms is tested); a steps
  visit with no return row as a freeze (`back is None` removed); a sitting with phone and simulator rows mixed (`all` as
  `any`); and the B2 wording itself (rows 1, 5, 6's text put back to "U next" survives: tests read only "verdict: row N,").
* m2. Dead clause: with kills read first, no visit holds both a void and row 1, so `or 1 in v["found"]` in `report`'s
  filter can go (its mutant survives for that reason).
* m3. On a simulator's rows the verdict prints "K refuted on iOS for this phone; iOS goes to no page" for a kill or a
  freeze. Under the run's banner ("behaviour only") that is a sign to look, not §4's refutation: a simulator's freeze is
  a runner's GPU, as the page's own Predictions say. Say "on this simulator: behaviour, a phone's sitting owed".
* m4. Stale wording: `docs/lines/app.md` still says "for a borrowed iPhone and a Mac only" in the same paragraph as the
  fix's line; the page's §Fixtures still says "The Mac's Wi-Fi is the network" (the runner's loopback now).

## Verdict

No blocker. Ready for its merge as the row's line allows (not merged here): `claude/iphone-cell-kit`, `1a3e83584`.
