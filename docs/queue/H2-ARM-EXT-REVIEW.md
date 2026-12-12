state: started
started: 2026-12-12 02:01 UTC
heartbeat: 2026-12-12 02:05 UTC
by: 6Rr6cjZ3
outputs: (pending)
## Resume
2026-12-12 02:05 UTC: own reader (rederive.py) equals h2_read on every held verdict once the warm-up round is dropped; setup checks reproduce (setup-checks.txt); found: W's K2 under policer-10 past §8.1.1's 90 s void limit (D1 5 of 5 cubic, D2 1 of 5), unapplied by h3.mjs (120 s) and h2_read. Next: findings, fix rows.
2026-12-12 02:02 UTC: the h3 rows of c1, c2, d1, d2, e2 equal their five workflow logs (428, 423, 128, 144, 412 lines, diff empty); every job file and out.txt byte-equal to lab-host/results; all five jobs, the deploy and the deploy back exit 0. Next: my own reader from §8.1/§8.1.1 (before opening h2_read.py), then setup checks from the job files.
2026-12-12 02:01 UTC: claimed. Next: re-read H2-ARM-EXT's rows against the net-check workflow logs and lab-host/results job files, setup checks, verdicts re-derived by §8.1.1's rule with my own reader before opening h2_read.py.
## Findings
