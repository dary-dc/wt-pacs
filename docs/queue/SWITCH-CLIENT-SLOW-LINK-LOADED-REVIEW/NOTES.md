# The review's rerun (written 2026-12-24 15:28 UTC, before its first counted run)

Run as written by `docs/queue/SWITCH-CLIENT-SLOW-LINK-LOADED/protocol.md` and its addendum, in this order, on one cloud
container (4 CPUs, debug builds, loopback, `net.core.rmem_max` 4 194 304, `rmem_default` 212 992):
1. `SWITCH-CLIENT-RECONNECT-SILENCE/runs.py BIN OUT 1 3` (seed 20261226, 18 rounds): before.bin = `a8119b19f`,
   after.bin = `e7f5e5df7` (the fix's code, 496d2799b, and docs only), plain debug builds -> count-runs.tsv.
2. `SWITCH-CLIENT-SLOW-LINK-LOADED/mech.py` (seed 20261227, 20 rounds), both arms patched by that row's `gap.py`, with one
   change to the copy of `cause.py`: the `message` column ends with " failed: " and every failed test's name, since the
   row's mechanism rows had 3 other-test failures without names -> mech-runs.tsv.
The predictions are the protocol's. Before both: the mutant (line 216 `self.quiet_since = self.quiet_since.max(at);`
removed from e7f5e5df7) failed the slow-link test alone 3 of 3 here (run.rs:967); the after binary passed it 2 of 2.
