# DISK-READERS-PLAN-FIX-2: synthetic rows for `lab/disk-readers/summary.py`

Not measurements. `synthetic.py <case>` writes a `rows.tsv`; `<case>.txt` is the summary at `claude/disk-readers`
`2c79149f2`, read as `past-ram`. `b1`, `m1`, `m2`, `m5` are the fix's cases, rows byte-identical to
`../DISK-READERS-PLAN-FIX/`. New here (m4 of `../DISK-READERS-PLAN-FIX-REVIEW/findings.md`):

* `b1warm`: `b1` with `s1 A1 r1` half warm. Summary: `LEFT OUT s1 A1 r1: miss share 0.50` and
  `LEFT OUT s1 A2 r1: its cell's A1 row was not cold`. With the `A2` gate reverted (`b1warm.nogate.txt`): only the
  first line; the A2 row is kept. **Killed.**
* `aawide`: the ring's A/A 30 % wide (`A5aa` ×1.3 and ×0.7 by round), `A4` 20 % under `A1`, the pool's A/A ~2 %.
  Summary: `ring against pool, 1 at once` p50 `tie -19.3% (resolution 30.8%)` at s1. With the smaller of the two
  resolutions taken (`aawide.min.txt`): `RESOLVED -19.3% (resolution 1.8%)` at s1 and s16. **Killed.** (`b1` and `m2`
  also flip 4 verdicts each under that mutant, by their random noise alone; `aawide` is the case built for it.)

M6, option (a): `b1.old-fill.txt` is the summary at `f77f6cc58` on `b1`: `fill1 miss share 6.25% REFUTED`; now
`fill1 miss share 6.25%`, no verdict, under a line naming why (page §The fill).
