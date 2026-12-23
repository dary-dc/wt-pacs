# WT-START-PROBE-RTT-FIX-REVIEW: findings (2026-12-23)

Blind review of PR 739, `claude/wt-start-probe-rtt` at `d755e26f3`, into `claude/wt-start-mode` (its tip `7b13f68b2` is the
merge base: a fast-forward). The reviewer wrote none of it.

## Checked

* **Page before rows.** §10 fixed at `45f48aaa1`, an ancestor of the counted run's head `a8468b2c4`; between the two only
  `plan-clock-at-start.json` changes (mode `counted`, page `45f48aaa1`). §10 is unchanged at the tip; §8 gains one annotation
  pointing at §11. Run 51339877305: head `a8468b2c4`, branch `claude/wt-start-probe-rtt`, event push, success.
* **Rows are what §10 says.** 40 rows, cell `1000-40`, run 3, seed and page as fixed, ten rounds, both kinds, both arms
  traced (40 `start.server` blocks). WTs's banner carries `probe_rtt_clock_at_start` in 20 of 20, WT's in 0 of 20. The
  order reproduced from `visitsOf(seed, cell, round, ["WT","WTs"])` matches the rows round by round. No failures, every
  frame exact, 0 drops at the shaper in any visit.
* **Numbers recomputed from the rows (all match §11):** slow (F0 ≥ 350 ms) 13 of 20 against 0 of 20; WT F0 median 473
  (fast 217, slow 494); WTs 278, range 272–294; Fisher's exact two-sided 1.3 × 10⁻⁵; WT plain F 482, 484 fast, 690–970
  slow; WT jumps ≤ 109 ms; WTs plain F six at 580–586 and four at 3 493–4 464; WTs jumps 321 and 398 ms; 7 WTs visits end
  in ProbeBw with a 0.25–0.36 MB window, the other 13 in Startup at 35–39 MB; quinn-counted loss in 8 WTs visits and 5 WT;
  WTs `modesToFrame0` is `[Startup]` in all 20; `split-run-3.md`'s mode-at-F0 table as quoted.
* **Inside the fixtures.** A GitHub runner, headless Chrome 158, kernel shaper, clean link; times compared only within
  the run; the 300-40 cell not run because its condition failed; verdict "not shown", not proposed. No phone time quoted.
* **Code.** The patch is the one assignment the brief names, in `BbrConfig::build`; applied only with
  `PATCH_LAB=1`, which `build.rs` sets only under `lab-probe-rtt-clock-at-start`; without it `build` is as on crates.io
  (read in the patched source). `patch_crate.sh quinn-proto --check` applies all three. The test passes with and
  without the feature; the four mutants redone (clock `None`; clock an hour ahead; `build.rs` ignoring the feature;
  the default build patched) each fail it on its assertion.
* **Nothing outside the brief.** The diff touches the patch, its plumbing, the server feature and banner, the test,
  one gate line, the arm in `run.mjs`, the reading in `split.py`/`reduce.py` with a test, the workflow, rows, §10–§12,
  design.md's open item and the line doc. The workflow: `contents: read`, actions pinned by commit, push to its branch.
* **A problem's action.** WT-START-WINDOW-READ and its review are appended (queue rows 388–389).
* **Gate.** `scripts/gate.sh --quick --no-browser` stops here, as for the author, at its prerequisites (the WASM
  client not built; not built or installed by this row): `gate.log`. Run one by one, green: `patch_crate.sh --check`,
  the test with and without the feature, `comment_budget.sh`, `reduce_test.py`, `checks.test.mjs` (7 pass), the
  line-doc size step on the merged tree (`docs/lines/transport.md` 12 217 of 12 288 bytes). CI's gate does not run on
  this branch (§Merges).

## Blockers

None.

## Minors (for the end-of-file gathering row; no fix row)

* **m1.** §10 predicted WTs's plain F "~450–500 ms, within 10 % of WT's fast visits' medians". WTs's six ordinary
  fills took 580–586 ms against WT's fast 482–484 (+20 %): a second refutation §11's table shows but its prose does not
  name (it names F0's).
* **m2.** The seed put WT before WTs in 9 of 10 rounds (round 5 the only swap; reproduced, the tool as written). Each
  visit has a fresh server, so a carry-over is unlikely, but §11 does not say it.
* **m3 (simpler form looked for).** The lab-only gate is three pieces (`build.rs` reads the feature, passes
  `PATCH_LAB`, `patch_crate.sh` adds `LAB_WHAT`). One `#[cfg(feature = "lab-probe-rtt-clock-at-start")]` on the patched
  line, the patch always applied, would gate the same compiled code with no plumbing, at the cost of the default
  build's source no longer being byte-identical. Not a defect; worth weighing only if the patch is ever kept.

ready to merge: claude/wt-start-probe-rtt, d755e26f3
