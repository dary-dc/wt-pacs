state: done
started: 2026-12-16T02:57Z
heartbeat: 2026-12-16T03:00Z
by: NoDqh3u4
outputs: claude/start-worker 3132c5743 (from c26ba6d9a), draft PR 532 updated, not merged
## Resume
Done. Nothing pending; START-WORKER-FIX-REVIEW reads it.
## Result
* F1 closed: `ready` now passes due.py's lines through `scripts/start-worker-ready.py` (checked out from `main`, sparse),
  which keeps a row only when `stalled`, or `none` with its not-before passed and every row named in its needs `done`
  (or its latest passed); `(Fable)` rows stay for the backup timer (moved from the bash loop). A needs cell naming no
  row but `—` is not read, so the row is left out (fail closed). The guards are unchanged.
* F2 closed: `claimed` takes a failed ledger fetch as claimed and prints it; nothing is fired on it.
* Measured (this container, no network call, no token): `start-worker-ready_test.py` 15 of 15; before the fix the old
  `ready` loop given a row due in 30 min and a row whose need was running listed both (`EARLY REVIEW-B`), the new script
  neither. `start-worker_test.sh` 14 of 14 with the new `fetch-failed` claim, which fails on the old `claimed`
  (`fired 'ROW-A ROW-B'`). Guard test 19 of 19. Mutations of the new script, each made and reverted: 9 of 9 caught.
  `actionlint` 1.7.7 on both workflows, `shellcheck` 0.10.0 on both scripts: clean. Comment budget ok.
* Not run: the whole gate stopped at its prerequisites (`client/transport/wasm/pkg/transport_wasm_bg.wasm` missing in
  this container); the steps this change touches were run one by one.
* Fixtures and limits: hand-written lines in due.py's format, not due.py run; due.py cuts the needs cell at 160
  characters, so a row named past that is not checked; GitHub's sparse checkout of `main` in `ready` not run on GitHub.
* `docs/worker-start.md` §What runs, the claimed rule and §Checks updated; the owner's steps unchanged.
In plain words: the workflow used to fire a worker for any row the due list showed, including rows not due for half
an hour and rows still waiting on another row; now it fires only rows a worker would really take, and if it cannot
read the ledger it fires nothing rather than risk a second worker on a claimed row.
