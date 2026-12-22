# OPENJPH-C-ABI-FIX-REVIEW: findings

Blind review, 2026-12-22 22:39–23:05 UTC, of `claude/openjph-c-abi` from the reviewed `4ea11248f` to `22618409e`
(draft PR 669 into `claude/release-v0`), against the fix's brief and `docs/queue/OPENJPH-C-ABI-REVIEW/findings.md`.
This session wrote none of the work.

**Verdict: no blocker. Ready to merge: `claude/openjph-c-abi`, `22618409e`. Not merged (the row says not merged).**

Fixtures: this cloud container (no timing taken), the committed rows of CI run 51166697996 (`raw/frame.json`), emscripten
3.1.74 from emsdk and OpenJPH `345a8bc` built here, Node 22.24; CI run 51184152086 at `53cad01ae`.

## What was checked

1. **Nothing outside the brief changed.** Measured from git: 7 files. B1: the page, `lab/decode-bench/c-abi/chance.py`,
   `raw/chance.txt`. m1: `client/decode/openjph.test.mjs` and one line of `scripts/gate.sh`. n1: one `static_assert` and
   a comment's clause in `htj2k_decoder.cpp`. n2: two clauses of the page. The line doc. n3 not done, as the Result says.
2. **B1's correction recomputes from the rows.** Measured.
   * `chance.py raw/frame.json` here prints `raw/chance.txt` byte for byte; its `call` is `summary.mjs --aa`'s rule
     (median of ten `cabi ÷ par` against the ten `parA ÷ par` ratios less their extremes, strict), and it observes what
     the page's table says: 2 slow, 1 fast.
   * Recomputed independently (`recheck.py`, exact fractions over all 2^10 swaps, every row `exact == frames` asserted):
     expected slow cells 0.281, either side 0.469; **P(two or more slow) 0.028 exact** (Poisson-binomial), 0.033 by the
     page's Poisson. "About 3 times in 100" holds either way (`recheck.txt`).
   * The correction has `docs/adr/disk-access.md` §2's form: the old sentence quoted, why it fails, the corrected claim;
     the compiled-body difference labelled theory; the owner paragraph restates 13.9 KB gz against a probable 1–2.5 %.
3. **m1's check is mutated.** Measured. Mutants A (a refusal returned as 0) and D (the range's min and max swapped), the
   review's `mutants.diff` applied to the fix's source, rebuilt with `build.sh` (inside.sh's OpenJPH step, no prefix map):
   A fails 2 checks, D fails 1, **both exit 1**; the unmutated build passes, exit 0, and its glue is `747cde54…`, the
   committed bytes (`mutants.txt`). The test runs in `gate.sh` under `run`, which stops the gate on a non-zero exit.
4. **CI read.** Run 51184152086 at `53cad01ae`: gate and bench green; the gate log prints `openjph build: ok` and the
   decoders rebuilt from their pins are the committed bytes, so `static_assert` moved no byte. `22618409e` is `[skip ci]`
   and changes only `docs/lines/codecs.md`. `comment_budget.sh` ok; `htj2k.test.mjs`, `level.test.mjs` pass here.
5. **A simpler form** was looked for: none. The test reuses `htj2k.js`'s own `init`/`decodeFrame`/`finish`.

## Minor, and nits (no blocker)

* **m1.** The page says the rule resolves "0.27 on the slow side" with the arms exchanged; its own `raw/chance.txt` says
  0.28 (exact 0.281). One figure, at the second decimal; no conclusion moves. Correct to 0.28 when the page is next touched.
* **n1.** `docs/queue/OPENJPH-C-ABI-FIX/mutants.txt` records `exit 0` under both mutants' "N failed" lines; measured here
  both exit 1. Most likely a pipe's status was recorded; the work is right, the record is not.
* **n2** (carried, outside this brief): `level.test.mjs`, which kills mutants B and C, is still not in `gate.sh`; the fix
  left it to the coordinator.
* **n3.** The line doc's PR 669 entry says "under blind review"; this review has ended. Not pushed here: the branch is
  not this row's to push. At merge it should read "reviewed, no blocker; the owner's choice".

## For the owner, in plain words

The fix does what the review asked. The page now says plainly that the two slower results are probably real: recomputed
here from the raw rows by a second method, chance would give two or more slow cases about 3 times in 100. The new test
catches both deliberately broken builds it was written for and fails the gate when it does. Nothing else changed. The
branch is ready to merge; what is left is your choice: 13.9 KB gz less on every first HTJ2K open against a decode that
is probably 1–2.5 % slower on two of six image sets.
