state: done
started: 2026-12-24 05:30 UTC
heartbeat: 2026-12-24 05:40 UTC
by: hmG9t4pa
outputs: claude/one-server-pair, e9e576fbf, PR 811

## Resume

2026-12-24 05:36 UTC: pushed all edits (code, tests, words) to claude/one-server-pair; mutations of compose_test, runner_test, path-stats run; next: gate --quick --brief, line doc, PR, done
2026-12-24 05:34 UTC: pushed code: product, lab host, compose_test, check_equivalence, r5_cells (n1), renderers (n2); next: words (page's list + n3), git grep, gate, line doc, PR
2026-12-24 05:33 UTC: pushed: compose, compose.host, entrypoint, template, deploy.sh, arms, path-stats, ceiling, h3, compose_test; next: check_equivalence.sh, r5_cells n1, n2 renderers, words, gate
2026-12-24 05:30 UTC: claimed. Next: the brief.

## Result

Done: draft PR 811 (`claude/one-server-pair` e9e576fbf into `claude/release-v0`), form (a) of next-simplifications §3 item 3 with n1–n3.
Removed: the `exact` service, `exact-transport` volume, `pair` profile, `EXACT_*` variables, the entrypoint's check and the template's two exact locations; `lab/host/deploy.sh` loses `pair`, its `up` gains `--remove-orphans`.
Readers the page missed, changed too: `lab/host/compose.stats.yml` (its `exact` block would break `stats` deploys), `lab/host/arms.py` + test, `lab/host/path-stats.sh` + test, `deploy/server_start_test.sh:66-71` (read `exact`; the page said unchanged).
Checked (read and run here): compose_test, runner_test, arms_test, server_start_test and the other deploy/lab-host tests pass; comment budget ok; `git grep` for EXACT_SERIES, EXACT_WT, exact-wt, profile pair empty outside history and one corrected-in-place line.
Mutated, each seen failing: `exact` back (compose_test, both cases, every profile on); `pair` accepted or `--remove-orphans` dropped (runner_test); the not-running branch (path-stats test).
Not run (container: no nginx, no Docker daemon, no WASM toolchain; nothing installed): the gate stops at prerequisites (gate.log); `check_equivalence.sh --local` and its template mutation; R5's nginx arm (n1's fix derived, not run). CI's gate does not run on this branch's PR; it runs on `claude/release-v0` after a merge.
Fixtures: the smoke series only, through the tests' stubs; no time quoted, nothing measured.
Serves the value statement: one fewer container, port, volume and check in what a deploy runs, the same pair served.
For the owner, in plain words: the deploy used to start a second server just to serve the lossless copy of an optimal-quality series. The one server already serves every series by name when EVERY_SERIES is on, so the second one is gone, along with its settings. Anyone who started a pair with `--profile pair` now sets EVERY_SERIES=1 instead. The review should run the web check on a machine with nginx before merging.
