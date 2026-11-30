state: done
started: 2026-11-30 23:06 UTC
heartbeat: 2026-11-30 23:46 UTC
by: B2wCLav5
outputs: claude/phone-run-2 at 40709d3ad (round_read.py c4d27ab8e, a71f79e4a; round-2.md a1e4464d3 to 40709d3ad,
  §Fix 3; docs/lines/client.md §Devices); logs in docs/queue/PHONE-ROUND-2-READY-FIX/
## Resume
Done. Next row: PHONE-ROUND-2-READY-FIX-REVIEW (latest 12-01 10:00 UTC): `git diff ff423b77 40709d3ad -- docs lab`.
## Result
B1 closed in round-2.md §The owner's commands: step 2 holds the laptop awake to step 6 with logind's lock inside a GNOME
session lock (GNOME asks its session, not logind, before its idle suspend; logind up to v256 lets the user's own
suspend call past the user's own lock: source); step 1 clears a stale one, §If it stops retakes it, step 6 stops it.
m1: step 5 prints cell D's first renderer, "software" says stop and read chrome://gpu. m2: nothing but rows pushed
until step 6; step 5 runs cell D at the phone's code if code came. The tie rule (owner's): a tie picks the view worker
unless round 2 shows a worker cost (idle frame change page better; cell M memory +256 MiB in every pair, assumption);
written in the rule and round_read.py, 12 mutants killed. Runs: bash -n every block; holder against stand-ins (logind
absent here); m1, m2 in scratch; dry run --round2 every claim holds; gate all but the decoders' rebuild (no Docker).
Not run: anything on the laptop, a GNOME or logind session, a GPU. Fixtures: synthetic 64x48 pair, round 1's rows.
For the owner: the round is ready. Run step 2's first lines as written: they keep the laptop awake until step 6
(lid open), and print a line saying so; if they print nothing, turn Automatic Suspend off in Settings for the round.
A tie between the views now picks the view worker, because round 1 showed it never dropping cine frames on a busy page,
unless round 2 shows it costing more; yes to the 256 MiB memory threshold, or name another, before you run.
