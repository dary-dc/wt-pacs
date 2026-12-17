state: done
started: 2026-12-17 17:51 UTC
heartbeat: 2026-12-17 17:54 UTC
by: VkRvnidZ
outputs: findings in docs/queue/START-SCHEDULE-REVIEW.md; reviewed PR 566 at 7bf99cace

## Plan

Blind review of START-SCHEDULE (PR 566, `claude/start-schedule`) against its brief (`docs/queue-usage-2026-12-16.md`
§START-SCHEDULE); its status file's Result is read only after the findings are written.
1. Diff `origin/main...origin/claude/start-schedule`: nothing outside `start-worker.yml`, its status/summary output,
   `docs/worker-start.md` and the line doc changed (rules out: token handling, guard 2, row pattern, ready rules, D).
2. Guard 1 re-read for `schedule`: every `workflow_run` still needs its three conditions; a mutant letting another
   branch's or repository's `workflow_run` reach `start`, shown to by reading the conditions.
3. `actionlint` on the workflow (if it cannot be installed in the container, say so); the ready script's tests rerun.
4. Each documentation quote checked verbatim against its GitHub page (fetched here).
5. The left-to-the-timer list re-derived from the open queue files; §Owner steps read.
Findings (blocker/major/minor) go in this file's Result; nothing is merged.

## Resume

2026-12-17 17:51 UTC: claimed. Next: the brief.

## Result

Done: no blocker, no major; PR 566 (`claude/start-schedule` at `7bf99cace`) is fit for the owner's merge. Read blind against the brief and plan, then against its Result; merged nothing.
Checked (measured, cloud container, no token): diff touches only `start-worker.yml`, `start-worker-ready.py` (blank lines skipped, a "for the backup timer" reason; readiness unchanged), the guard test and `docs/worker-start.md`; token handling, guard 2, row pattern and D untouched. actionlint 1.7.7 clean; guard test 22/22, ready test 15/15 unchanged, `start-worker_test.sh` passes.
Guard 1 re-read for `schedule`: `ready` is `schedule || (three clauses)`, `start` is `(schedule || (three clauses)) && rows != ''`; with `&&` before `||` every `workflow_run` still needs all three. Own mutants: `|| workflow_run.event == 'push' ||` (other branch and fork reach start), any-repo clause, parentheses moved (scheduled run with nothing listed reaches start), `ready` admitting any `workflow_run`: 4 of 5 fail the test.
m1 (survives): `event_name == 'schedule'` changed to `!= 'workflow_run'` passes every claim. Equivalent while `on:` has only these two events, but a later trigger (`pull_request_target`, `workflow_dispatch`) would reach `start` unseen. Fix: one forged context with another event name.
m2 (theory, from `start-worker.sh`): a ready row whose session never claims is now re-fired every half hour (at most two requests per run), not only at the next ledger push; `docs/worker-start.md` does not say so.
m3: "this binds only after 60 days with no row" assumes ledger pushes count as "repository activity", which the page does not define; label it derived.
Quotes: all six checked verbatim against both pages, fetched 12-17 17:58 UTC: each found. CI: `gate` red only at `check_links.py`, the same six `docs/worker-start.md` paths as on `main` (line numbers shift only); `deploy` green.
Left to the timer, re-derived on ledger `987a06994`: `due.py --all` lists one row not done (this one), none left for the timer; agrees with the Result.
Owner: merge PR 566 (m1-m3 can follow), then §Owner step 5.
In plain words: the half-hourly check is wired correctly and cannot be triggered from outside; three small notes, none blocking the merge.
