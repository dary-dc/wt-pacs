# bbr-start: the release's server against it with BBR's min-RTT clock at the start

[`docs/transport/evidence/bbr-clock-at-start.md`](../../docs/transport/evidence/bbr-clock-at-start.md) §4 and §7: `lab/fast-link/`'s
rig on two cells, arms REL and FIX, and REL-B and FIX-B (the same builds under `--congestion bbr-bound`), each visit traced. Runs on GitHub's `ubuntu-24.04` runners
(`.github/workflows/bbr-start-for-release.yml`, on a push to `claude/bbr-start-for-release-run`). Nothing here is a result.

| file | what |
| --- | --- |
| `plan.json` | the mode (`off`, `smoke`, `counted`), the cells, the seed and the page's commit; `lab/fast-link/plan.py` reads it |
| `lab/fast-link/run.mjs --trace DIR --server-rel PATH --server-fix PATH` | arms REL and FIX, and REL-B and FIX-B under `--congestion bbr-bound` (a banner without the arm's controller stops the cell): WT on each build; per visit the server's controller trace (`WTPACS_CC_TRACE`) and path samples (50 ms), kept gzipped under `DIR` |
| `read.py ROWS…` | §4's and §7's readings and tests per cell: FIX against REL, FIX-B against REL-B (A) and REL (B), REL-B against REL; `read_test.py` |
| `rows/` | the rows and traces as each run lands |
