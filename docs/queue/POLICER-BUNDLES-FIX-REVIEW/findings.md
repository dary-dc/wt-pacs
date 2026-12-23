# POLICER-BUNDLES-FIX-REVIEW: findings (2026-12-23)

Blind review (the measure queue's §Reviews) of POLICER-BUNDLES-FIX: `claude/policer-bundles` `dbc9e6b8f..8c9d4c16a` (PR 718)
and `claude/policer-bundles-doc` `627471efd..f4bdfa07b` (PR 719). Not merged. No blocker.

## Checked and right

* **Protocol before rows**: `rule.md` §2026-12-23 is `e7660f9b1` (committed 07:09:53), pushed with the cell `16324da74`; the
  first run carrying the fix, 51273073724, was created 07:09:58 on `16324da74`. `rule.md` is unchanged from `e7660f9b1` to the
  tip. The second run, 51273201607, is on `4160629a3`, which adds only `mutants.txt` (the harness unchanged, as said).
* **Rows are what the page says**: each run 56 visits, 7 arms × 8 rounds, 7 a round, 0 misses; the probe's ethtool lines show
  the server's veth with `tx-udp-segmentation`, `tso`, `gso` off on WIRE only.
* **The police's hits against the datagrams** (measured, an independent script over both runs' rows): probe `rule hit 1841`
  for `1841 pkt`, and 20 × 92 = 1 840 datagrams sent; G32 520 of 640 (26 a trial, 32 768 / 1 242 B = 26.4). In the rounds
  hits = police packets (19 444, 19 694) on every WIRE visit, and on each W visit hits = the server's own `datagrams_tx` plus
  1 to 10, a counter the police does not share: one decision per datagram, which the first WIRE (562 for 1 202) was not.
  H's visits: 374-404 decisions each, TCP segments judged one by one.
* **Numbers recompute**: every median, min and max of both `read.txt` and of the section's table, every ratio (×0.84, ×1.01,
  ×0.81, ×1.00, ×0.38-0.53, anchor ×12.46, ×13.14, both with min above max), the lost shares (15, 55, 11, 11; anchor 15, 11 %)
  and datagrams a `sendmsg` (6.5, 1.0, 5.8, 1.0; anchor 2.0, 1.0).
* **Not cherry-picked**: the cell ran twice more on later pushes, after the rows were committed (51275075681 on `9ab03624e`,
  51275275374 on `8c9d4c16a`); their artifacts give the same verdicts (WIRE Wb/Wbo ×0.79, ×0.86; Wr/Wro ×1.02, ×0.99; W/H
  ×0.36-0.54; anchor ×12.54, ×12.37) and the same setup check (G32 520, hits 1 841 and 1 842 = packets). Not committed.
* **m1's mutant redone**, in a scratch copy: `held((("BUNDLE"` → `either((("BUNDLE"` killed by the new case; also killed:
  `ran` always true, `police()` over every link, the A/A's not-run check dropped, V2 by `held`, `police()` summing `hits` twice.
  `read_test.py` 7 tests pass.
* **m2**: the plain words now say a reader behind BUNDLE with `bbr` got no picture (8 of 8 fetches stopped at 15 s).
* **Inside the brief, inside the fixtures**: changed files are `lab/policer-bundles/`, its workflow's `UNITS` and probe lines,
  the line doc, and on the doc branch `h3-fetch.md` alone; the first WIRE kept and named a bundle policer, corrected in place;
  BUNDLE's G32 miss reported with its theory labelled; H not compared across the two WIREs, as pre-registered. Option (1),
  the simplest, was enough: no simpler form.
* **Checks run here**: comment budget ok, `bash -n link.sh`, `node --check run.mjs`, link check 3 unresolved on tip and base
  alike. This branch's gate (base `claude/policer-cause`) has no line-doc size step; the whole gate was not run here.

## Minors (wording only: for the gathering row, no fix row)

* m1: "The police's drops equal the server's lost datagrams visit for visit" holds on every WIRE visit but Wbo's, where the
  police drops 1 to 3 more than the server counts lost (8 of 16 Wbo visits over both runs); the medians quoted are right.
* n1: `link.sh`'s WIRE comment grew to two lines; its second could be the `rule.md` pointer alone.

ready to merge: claude/policer-bundles, 8c9d4c16a; claude/policer-bundles-doc, f4bdfa07b
