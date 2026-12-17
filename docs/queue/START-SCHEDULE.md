state: done
started: 2026-12-17 17:25 UTC
heartbeat: 2026-12-17 17:50 UTC
by: rzuBewrF
outputs: claude/start-schedule 7bf99cace, PR 566

## Resume

2026-12-17 17:40 UTC: PR 566 open; waiting on its CI gate (check-runs on 7bf99cace); then result + done
2026-12-17 17:29 UTC: draft PR 566 into main; local gate stops at WASM prerequisite (log on ledger); next: read CI on PR 566, then done
2026-12-17 17:28 UTC: docs pushed 7bf99cace; next: gate, draft PR into main, done
2026-12-17 17:28 UTC: guard test + mutations (7/7) pushed d2b558c13; next: docs/worker-start.md, gate --brief, draft PR into main
2026-12-17 17:26 UTC: workflow schedule + summary pushed on claude/start-schedule ce3b0ffd5; next: guard test for schedule, actionlint, mutations, docs/worker-start.md
2026-12-17 17:25 UTC: claimed. Next: the brief.

## Result

Done. `start-worker.yml` on `claude/start-schedule` also runs on `schedule` at :07 and :37; draft PR 566 into `main`, for the owner to merge.
Guard 1 holds for every `workflow_run` event (the three clauses unchanged, now under `schedule || (...)`); token handling, guard 2, the row pattern and the readiness rules unchanged.
Sources (GitHub docs, quoted verbatim in `docs/worker-start.md` §Schedule): default branch only, latest commit; delays at high load, the start of every hour included, and queued jobs may be dropped; disabled after 60 days without activity in a public repository; free on standard runners in public repositories. No reason against option (a).
Left to the timer (derived, ledger `a818d37bc`): none. The two open queue files have no `(Fable)` row and no needs cell naming no row. Per `docs/lines/coordination.md`, D's 04:15 timer (E at 16:35 as a second fallback) takes such rows today. The job summary now lists every row left out, with its reason.
Checked (measured, cloud container, no token): actionlint 1.7.7 + shellcheck 0.10.0 clean; ready tests 15/15 unchanged; guard test 22 claims; 6/6 hand mutations of the conditions caught. Fixture limits: the conditions are checked by the test's own reading of GitHub's expression rules, not by GitHub. No real `schedule` run was seen.
Local `scripts/gate.sh --quick` stops at its prerequisites (WASM client not built in this container; `docs/queue/START-SCHEDULE/gate.log`); CI gate on PR 566 red only at `check_links.py`: the six unresolved paths of `docs/worker-start.md` that `main` already has (same six with `main`'s copy of the file, checked here; SHELVE-REVIEW found them 12-16), not this change; the deploy check green.
Owner: merge PR 566, then read the first scheduled run (`docs/worker-start.md` §Owner step 5); once a scheduled run has started a row, D's timer can go.
In plain words: today a row that becomes due with no ledger push waits for the daily timer. After this merge, GitHub checks every half hour, at no Claude cost, and starts a session only when a row is ready.
