# DISK-READERS-RUNNERS-THREADS-FIX-REVIEW: findings

Blind review (this session wrote none of the work) of `claude/disk-readers-runners` `34d409d0e` (PR 942, into
`claude/disk-readers`), the fix of DISK-READERS-FORCED-ON-RUNNERS-REVIEW's B1 and m2. Every thread figure re-read
per row from `lab/disk-readers/rows/2026-12-25-runners/sessions-1-16/<runner>/rows.tsv` (84 rows a host, column
`threads_peak`) with [`threads.py`](threads.py), run from a checkout of the branch.

## Checked, holds

* **Diff scope** (`git diff 9b56c6ddd 34d409d0e`): two files, `asked-frame-readers.md` §Results 2026-12-25 and
  `docs/lines/codecs.md`. No code, no rows, no `summary.py` change.
* **Ring:** 3–4 in every row, both counts, both hosts, 36 rows a host. Holds.
* **`s1`:** one-slot pool arms (A1, A1aa, A2) 3–4 in every row on both hosts; arm64 pool·4 3–6, 3 of 6 above 4;
  x64 pool·4 4 of 6 above 4. Hold.
* **`s16`, x64:** one-slot pool arms 3–19, 14 of 18 above 4, A1 max 18, A1aa 19, A2 18; pool·4 4–55, 5 of 6 above 4,
  55, 53, 50 in rounds 2, 4, 5. Hold.
* **`s16`, arm64:** one-slot pool arms 3–18, 5 of 18 above 4, 4 at 17–18 (A1 r6 18, A1aa r1 and r3 17, A2 r3 18);
  pool·4 3–17, 4 of 6 above 4. Hold.
* **Pool A/A (A1aa ÷ A1 per round, threads):** −25 to +33 % at `s1` on both hosts; −50 to +133 % x64 and −83 to
  +467 % arm64 at `s16`. Hold.
* **The *was* note:** the old medians recompute (x64 A1 3.5 → 8.5, A3 6 → 29; arm64 A3 4.5 → 7; arm64 one-slot
  medians 3), and no row has 29. Holds.
* **Verdict clause** "fewer at 16 sessions on both hosts (at most 4 against pool rows up to 18–55)": true on the maxima
  of both hosts. The plain-words paragraph's "17–55 at 16 readers, on both machines" and the line doc's "ring ≤ 4
  threads" agree with the rows.
* **m2:** `timing.txt` reads `cells 32 s` (x64) and `cells 36 s` (arm64): "the 84 cells took 32–36 s a host in all" holds.
* Line-doc size step on the branch (it already contains `claude/disk-readers` `ac7319f44`): every line doc within
  12 288 B, `codecs.md` 12 282 B. `scripts/comment_budget.sh` ok. No test or code to mutate (docs only).

## Minors (for the file's gathering row; none blocks)

* **m1.** "pool·4 3–7 on x64" at 1 session: the rows give 4–7 (A3 `s1` x64: 7 4 6 6 6 4). One bound off by one; no
  claim or verdict rests on it (the "4 of 6 above 4" beside it is right). Should read "4–7".
* **m2.** The plain-words paragraph and the line doc's one line also changed, past the brief's "the two bullets and
  m2". Both are the result's own lines following it (`CLAUDE.md` §Docs) and both are right; said only for scope.

Ready to merge: `claude/disk-readers-runners`, `34d409d0e`.
