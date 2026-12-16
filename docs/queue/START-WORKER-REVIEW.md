state: done
started: 2026-12-16T01:49Z
heartbeat: 2026-12-16T01:51Z
by: review-sw
outputs: findings below (no blocker, so no fix); reviewed claude/start-worker c26ba6d9a, draft PR 532 (not merged)
## Resume
Done. Nothing pending; F1 is for the owner or a fix row before the live checks.
## Result
* Guard 1, fork PR named `ledger-push` (read, and test-checked): its run has `event` `pull_request` and a fork's
  `head_repository`, so two of `start`'s three clauses each refuse it alone. Measured here: guard test 19/19 and
  start test 13/13 pass; my 5 mutations (each clause dropped from `start`, a stale heartbeat taken as a claim, a re-fire
  without the wait) each fail a test. No scratch repository: none attached, none asked for, so not run on GitHub.
* Guard 2 holds as read: one POST, a re-fire only after a failed request and 10 minutes without a claim, at most two.
* Fired prompt vs the second-turn finding (N3): consistent; with no payload, turn 1 replies `waiting`.
* F1 (should fix before live): `ready` fires whatever `due.py` lists, and due.py lists rows whose not-before is up
  to 30 min ahead and rows with needs it cannot read; the fired prompt's only due test is the same due.py. Measured:
  due.py at 223bbdcce, time 12-16 00:45, lists 6 rows with not-before 12-16 01:00. Derived: a session may take a row
  up to 30 min early, and a row a session declines unclaimed is fired again on every ledger push. Fix: the prompt adds
  step 4's checks (not-before passed, needs met), or `ready` drops rows whose not-before has not passed.
* F2 (low): `claimed` takes a failed fetch as unclaimed, so it may fire a claimed row; that session ends "already taken".
* F3 (low, theory): `ready` runs the work branch's due.py in a `workflow_run` job, in `main`'s cache scope;
  gate.yml and perf-nightly.yml use caches, the poisoning GitHub warns of. No secret is reachable; CI integrity only.
* Fixtures and limits: the tests' stand-ins for git, curl, sleep and its reading of GitHub's expressions; no GitHub
  run, token or fire endpoint touched (the URL and headers match start_check.sh). Owner: F1, and whether F3 matters.
In plain words: the guards do what they say; a stranger's pull request cannot start a worker. One gap: the list the
workflow fires from is a loose one (it includes rows due within half an hour), so a fired worker can start early or
be fired again and again for a row it will not take. A one-line check in the fired prompt closes it.
