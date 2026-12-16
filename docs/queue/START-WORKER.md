state: done
started: 2026-12-16T01:40Z
heartbeat: 2026-12-16T01:45Z
by: kocn1sWs
outputs: claude/start-worker c26ba6d9a, draft PR 532 into main (not merged)
## Resume
Done. Nothing pending for a worker; the live checks wait on the owner (docs/worker-start.md §Owner on claude/start-worker).
## Result
* Built (on claude/start-worker, PR 532): ledger-push.yml, start-worker.yml, scripts/start-worker.sh, the fired task's
  prompt in docs/worker-start.md §The fired task's prompt, the owner's steps, two tests wired into scripts/gate.sh.
* Measured 12-16, cloud container, no network call: actionlint 1.7.7 and shellcheck 0.12.0 clean; start-worker_test.sh
  13 claims and start-worker_guard_test.py 19 claims pass; 13 of 13 hand mutations caught (each guard-1 clause, the row
  pattern, each re-fire path, the 2-running limit, the claim check, the token on argv).
* Guard 2 read against the script: one POST per row; a re-fire only after a failed request and 10 minutes without a
  claim; at most two requests per row per run.
* Fixtures and limits: stand-ins for git, curl and sleep; the conditions evaluated by the test's reading of GitHub's
  rules (case-insensitive ==), not by GitHub; due.py's output not exercised. scripts/gate.sh stops here at its
  prerequisites (no WASM build): its repo steps run alone pass; the PR's gate CI runs the rest.
* Not checked (needs the owner): start_check.sh with the token, the environment refusing non-main jobs, one real push.
* Owner: make the fired task (prompt in the doc, repository attached), its API token; environment worker-start (main
  only) with secret ROUTINE_TOKEN and variable ROUTINE_ID; merge PR 532; put ledger-push.yml on claude/work-ledger.
In plain words: when a row becomes ready, GitHub now (once merged and set up) asks the worker task to start exactly that
row, never more than two at a time, and never starts the same row twice even if the request seems to fail; nobody
outside this repository can trigger it. The live test waits for the token only you can make.
