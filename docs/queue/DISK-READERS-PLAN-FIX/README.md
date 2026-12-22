# DISK-READERS-PLAN-FIX: synthetic rows for `lab/disk-readers/summary.py`

Not measurements. `synthetic.py b1|m1|m2|m5` writes a `rows.tsv` built to fail one finding under the summary at
`b178be614` (`*.old.txt`) and its fix at `claude/disk-readers` (`*.new.txt`), both read as `past-ram`:

* `b1`: A2 rows with 10 hits in 16 and fill rows at ~1 % misses. Old: every A2 and fill row left out. New: none left
  out, A2's contrasts judged, the fill's miss share on the prediction-4 line.
* `m1`: a host with no ring (every ring row 0 rings). Old: every contrast "too few rounds". New: ring rows left out,
  the pool contrasts judged on `A1aa` ÷ `A1`.
* `m2`: the server's one core at 0.95 at 16 sessions. Old: wait contrasts judged there. New: `SATURATED s16`, no wait
  contrast judged, CPU a frame still judged.
* `m5`: A1's peak `named` 4 (the lever dropped). Old: A1 kept. New: every A1 row left out, "named 4 past 1 slots".
