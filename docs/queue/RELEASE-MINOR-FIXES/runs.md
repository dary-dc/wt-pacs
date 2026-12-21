# RELEASE-MINOR-FIXES: the runs its result reports

Answers RELEASE-MINOR-FIXES-REVIEW m1, 2026-12-21 (RELEASE-MINOR-FIXES-FIX). The output of the runs the result reports was
not kept: `lab/visit-report/check.mjs` against nginx 1.24 ("ok"; "dropping the pose fails 10 checks"; the widest line,
32 804 bytes) and the `telemetry-check.mjs` `--who` and `--kept 1` browser checks with their mutants ran in a container
that is gone, and their terminal output was not written to a file. Only `gate.log` here is raw.

What stands in their place: CI's `gate` on PR 580's fixed commit runs gate.yml's telemetry step, which runs the `--who`
and `--kept 1` checks; its run is named in `docs/queue/RELEASE-MINOR-FIXES-FIX.md`. `check.mjs` against nginx and the
mutants were not re-run.
