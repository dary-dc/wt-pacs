# HOST-CMD-REVIEW: findings

Reviewed `claude/host-cmd` at `1b91d9d73` (draft PR 535 into `claude/work-ledger`), blind: a session that wrote none of it.
Read against `docs/design/worker-usage.md` §N6 (on `claude/worker-usage`), `docs/queue-2026-12-09.md` §The host is one at a
time, and `docs/design/lab-host.md` §2 (on `claude/lab-host`). Not changed, not merged.

## Measured

* `host_test.py` passes (about 15 s), `ledger_test.py` passes, both on `1b91d9d73`.
* The worker's 14 mutants (`docs/queue/HOST-CMD/mutants.sh`) re-run: 14 killed (`worker-mutants.txt`).
* The review's 12 mutants (`mutants.sh` here, `Q=<folder holding host.py>`): 7 killed, 5 survive (`mutants.txt`).
* Every `HOST-LOCK.md` of `claude/work-ledger`'s history (190 versions since 12-08, fetched with
  `--shallow-since=2026-12-08`) read by `lock_fields` and written back by `lock_text`: the holder survives the round trip in
  all 190; 164 are held; 1 held version's heartbeat does not parse (M1).
* Nothing `host.py`, `host_test.py` or `docs/queue/HOST-CMD/` writes or prints names the host (grep for addresses, domains,
  providers; read by eye).

## Blocker

None.

## Findings

**M1 (major). A hold with an empty heartbeat line is taken at once.** `held()` treats an unreadable heartbeat as stale,
whatever its `since`. §The host is one at a time says "a hold with no heartbeat for 60 minutes is stale". The case is real:
`9cc1f3c81` (12-11 23:00 UTC) wrote `held by: H2-ARM-EXT (session XynRZNcy)`, `since: 2026-12-11 22:10 UTC`, `heartbeat: `
while that row was running ("C1 done, C2 running"). `empty_heartbeat.py` on that file at 22:20 prints
`taken: OTHER-ROW | from H2-ARM-EXT (session XynRZNcy)'s stale hold (heartbeat )` (`empty_heartbeat.txt`). `host.py` always
writes a heartbeat, so only a hold written by hand meets this. Fix: fall back to `since`, and to refusing when neither parses.

**M2. Two survivors on real checks.** `job-unique` (a second `run` with the same word in the same minute overwrites the
first job's file, and the runner then runs only the second) and `wait-needs-job` (`wait` on a mistyped job waits 9 minutes and
prints "still running" instead of refusing) survive `host_test.py`. The code is right; a test for each is missing.

**m1. The summary's `crashed` and `scrubbed` lines are untested** (mutants `crashed-summary`, `scrubbed-summary` survive).
A wrong line there misreports a result a row then acts on.

**m2. A hold written by hand with a session suffix** (`HOST-IW-REAL (vLLDV2og)`, `H2-ARM-EXT (session XynRZNcy)`: 91 of
the 164 held versions carry a note in brackets after the row) is not the same row to `host.py`: `free ROW` and `run ROW` refuse it. Safe, but a row that
took the host by hand must free it by hand. Worth one line in `docs/queue/HOST-CMD/README.md`.

**n1.** `answered-needs-status` (any file under `results/<id>/` taken as the answer) survives; near-equivalent, since the
runner writes each answer in one commit (`lab-host.md` §2).

**n2.** `job_spec` checks `git branch -r --contains` against the session's remote-tracking refs without `fetch --prune`; a
deleted branch's stale ref passes here and the runner refuses (its `{"refused": ...}` comes back, printed). Harmless.

## Fixtures and limits

The worker's throwaway local origin (bare repo, clones, fake `lab-host/jobs` and `lab-host/results` branches), not GitHub,
not the real runner; waits shortened by `HOST_WAIT_SECONDS`/`HOST_POLL_SECONDS`. The lock history is `claude/work-ledger`'s
from 12-08 on. No job was sent to the host.
