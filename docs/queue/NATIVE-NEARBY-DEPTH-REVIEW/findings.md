# NATIVE-NEARBY-DEPTH-REVIEW: findings

2026-12-23, blind (this session wrote none of the work). Reviewed: `claude/native-nearby-depth` at `2f8e2b6ad`, draft PR 778
into `claude/native-first-version-trial`. Brief: the derivation against the rows, the run against its page, the design
line against the result. **No blocker. Ready to merge: `claude/native-nearby-depth`, `2f8e2b6ad`** (the brief says not
merged here).

## What was checked, and how

* **Page before the run** (measured, from GitHub's activity API and the run's record): the page commit `d9765dcf7` was
  pushed at 20:11:11 UTC; the workflow commit `218c4c6f9` at 20:11:22; run 51427584719 created at 20:11:25, the only run
  of the workflow. `d9765dcf7..218c4c6f9` adds only the workflow file. After the run, §1–4 have no removed line; only §5 is added.
* **The run against the page.** The workflow runs `first_version.py --seed 20261223 --rounds 12 --cells W-read,W-read-edge
  --depths 1,2` on one `ubuntu-24.04` runner, as §3 says. W-read-edge's 12 `φ` in its `order.tsv` match §3's
  pre-registered list to the ms. W-read's `φ` match §6's run. The six runs of each round are interleaved across depths,
  read from the runs' start times. `k2` asks a frame 1.872 s before it is due and `k1` 0.936 s before.
* **The rows are what was run.** Artifact 17702874695 was downloaded from the run. It is byte-identical to the committed
  `rows/2026-12-23-nearby-depth/`, except `cert.pem`, which was left out as `SOURCE` says.
* **Recomputed with a reader written here** (`reader.py` beside this file, not the row's `nearby_depth_rows.py`), over all
  144 runs: 0 misses (each run has `end` and every due frame has a last byte); late runs are exactly the 10 reconnect-arm
  runs at k = 1 in W-read-edge rounds 0, 2, 4, 6, 8, late by 8.3–17.5 ms, frame 4 only; none at k = 2; none for the
  move; none outside 0.304–0.342 s. The row's own `depth.tsv` agrees on every line I compared. N1–N4 hold.
* **The derivation.** §2's inputs were recomputed from §6's fixed-build W-read rows with the same reader: `W` 0.6263–0.6273 s
  (10 runs), `T_w` 0.3364–0.3370 s (the 21 non-move runs whose loss came after frame 4 was whole), ask again 0.286–0.287 s
  after the loss, due 0.935–0.937 s after the ask, slack 3.5–6.2 ms at `φ` 0.3025–0.3049 s. All match. The algebra holds:
  the frame is due `k·P − φ` after the loss and whole `W` after it, so it is late iff `φ > k·P − W` while it is still
  owed (`φ < T_w`). Floor `⌈0.964/0.937⌉ = 2`. `2P − T_w` = 1.537 s. N1's slack range is 0.907–1.244 s. The band's lower
  edge read from this run is 0.3095–0.3099 s (on time by 10.3–10.6 ms at 0.2994, late by 8.4–9.1 ms at 0.3182), against
  0.3085 s from theory.
* **The design line against the result.** `design.md` §First version's *nearby* line, its Decided row and Open 2, and
  `first-version.md` §2's correction in place all follow §5, with the exceptions in m1 and m2.
* **Code.** `--depths` (`variants`, `at_depth`) behaves as documented (checked by calling it, and in the rows). The new
  test passes, and 8 of 12 mutants of `nearby_depth_rows.py` fail it (see m3). Comment budget is OK.
  `scripts/gate.sh --quick --no-browser --parts lab` is green on the branch merged `--no-ff` onto
  `claude/native-first-version-trial` (a6b46cd6f, a clean merge, scratch only, not pushed): `gate.log` beside this file.
  Two steps were skipped for lack of tools, named in the log. `docs/lines/native.md` is 11 484 bytes after the merge,
  under 12 288.
  Nothing outside the brief changed: `scripts/gate.sh` gained one line, the new test.
* **Not run.** The product part of the gate was not run, here or in CI: `gate.yml` does not trigger on PRs into this
  base, and the PR's head has no check runs. The diff touches no product file.

## Minors (none blocks; the file's rule line 31: one row gathers them)

* **m1. A derived bound is labelled measured.** In `design.md` the line reads "late by up to 27 ms ... (*measured*,
  emulated ...)", and §5's verdict and the owner's paragraph ("up to 0.03 s") say the same. 27 ms is the band's width,
  `T_w` − (`P` − `W`): the derived worst case. The largest lateness measured was 17.5 ms. Label 27 ms as derived and
  give 8–18 ms as measured.
* **m2. The bounds in first-version.md §2 still read as before.** The bold "`k = 1` ... while `D_os` < 0.19 s, `k = 2`
  while `D_os` < 1.1 s" stands. The correction says the condition is wait + `T_w` ≤ `k·P`, but not what the bounds
  become. With `T_w` 0.34 s, `k = 2` holds while `D_os` < about 0.80 s (derived), and `k = 1` never does. Say so, or say
  the bound depends on a phone's `T_w`, which no row gives.
* **m3. The reader's test misses four mutants.** Each survives `nearby_depth_rows_test.py`: (a) N1's count of late k = 2
  runs (depth 2 → 3), (b) N4's count of late move runs, (c) the move left out of N2/N3, (d) the miss rules
  (`frame-never-whole`, a non-zero exit). None changes this result: the independent reader above gives the same counts and
  0 misses. They matter if the reader is run again. The fix is three or four hand-made cases in the existing test, each
  mutated.
* **m4. Wording in §5.** N3's lateness is 0.5–2.0 ms under `φ` − 0.3085 s, not "each 1–2 ms". The last round's `φ` is
  0.3379 s in the rows, not 0.3378. §2's "band 29 ms wide" (theory) and §5's "27 ms" (read from the run) would each
  read better with its label.

## For the owner, in plain words

The work holds up. The test plan was published before the test ran. The data in the repository is exactly what the test
machine produced. Counting it again with my own script gives the same answer: with one image held ahead, an image was
late only when Wi-Fi dropped in a narrow window near the end of a download, and by at most 0.018 s. With two held
ahead, no image was late. The app already holds far more than two once it has loaded, so nothing needs building. Four
small fixes are left for the end-of-file cleanup. Two are wording. One is a 0.027 s figure that is a calculated worst
case but is labelled as measured. One is a few missing test cases for the counting script. All of this is from an
emulated network, not a phone.
