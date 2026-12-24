gaps-rerun.tsv: the row's runs.py, gaps mode, seed 20261225 (the row's was 20261224), one cloud container (4 CPUs, debug build,
loopback), 2026-12-24 10:14-10:45 UTC. before = 49d5e43e4 with 514a913b5's diff applied (the assertion messages), after =
b0aea33ac (the row's tip); both patched by the row's gap.py. Two suites of one arm at once, the arms per round in the seeded
order. The first invocation stopped after round 13 with exit 0 (cause not found); rounds 14-18 ran by the same script
resumed at round 14 (`runs.py BIN gaps gaps-rerun.tsv 14`, the seeded order advanced through rounds 1-13), appended.
The messages column is cut at the panic's "left:" line by runs.py; the run's rows it carries are whole.
