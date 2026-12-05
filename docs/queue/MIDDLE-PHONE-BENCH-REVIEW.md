state: started
started: 2026-12-04 19:27 UTC
heartbeat: 2026-12-05 16:40 UTC
by: GLiWJakp
outputs: findings in PR 489's body (pending)
## Resume
Resumed 2026-12-05 16:12 UTC by GLiWJakp (stalled since 12-04 19:28): B1 and S1 above stand as found; redoing the container-local runs (tests, mutants, fixtures, the page once), then PR 489's body.
Claimed. Next: check out claude/middle-phone-bench (9ac76b6e6), read the diff against c89370d70, re-run round_headless.sh --static, the plan's test and its mutants, build dbts_b1 and dbts_b1-q8-g8, run the page once, write findings into PR 489's body.
Progress 19:28: diff read. Finding B1 (blocker, derived from the PR's own rows): a split arm's two sets are not timed over a common window; in split-2 the view decodes alone for 1.6-1.9 s after HTJ2K ends (of a 4.5 s span), so its together rate reads 10.9 fps where the common window gives 9.2. Finding S1: splitVerdict's "better" does not ask HTJ2K's rate to hold. Next: run the tests and mutants, the fixtures, the page once.
Running (background): ingest/tools.sh into /home/user/ingest-build, lab/av1/fetch_data.sh dbts_b1, cargo build, ingest_coded.py for dbts_b1 and dbts_b1-q8-g8 (the two demo-series.sh ingest lines), then round_headless.sh --static and the page once on the two bundles. A resume redoes these from the commands above (nothing of them is pushed: container-local).

Progress 16:24 (GLiWJakp): B1 re-derived from `MIDDLE-PHONE-BENCH/dbts_b1-cloud.json`: split-2's view, three repetitions, 10.9 / 10.9 / 11.3 fps on its own span against 9.2 / 9.2 / 9.1 over the window both sets decode in (the view alone for its last 1.6-1.9 s); split-1's sets end within 0.1 s, no bias. The plan's test green. Next: ingest/tools.sh build to /home/user/ingest-build (background), then round_headless.sh --static with BUILD=/home/user/ingest-build and mutants, then PR 489's body.
Progress 16:40 (GLiWJakp): the plan's five rule mutants killed (saturation band, drift bound, drift against every repetition, the dead rule; S1's stricter *better* also fails the test, whose own *better* case has HTJ2K at half its alone rate: S1 confirmed). Draft findings: B1, S1, S2 (rows saved only at the end), m1 (`platformVersion` beyond round-2's list), m2 (the view's clock 52-58 ms ahead in split arms, HTJ2K's copy). One page without reloads: acceptable with S2. Build of ingest/tools.sh running; then round_headless.sh --static, the PR body.
