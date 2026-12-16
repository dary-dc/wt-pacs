state: done
started: 2026-12-16T03:01Z
heartbeat: 2026-12-16T03:02Z
by: 2Gv9bU5w
outputs: findings below (no blocker, no fix, no merge); reviewed claude/start-worker 3132c5743 against c26ba6d9a, draft PR 532
## Resume
Done. Nothing pending; PR 532 goes into `main` by the coordinator. m1 to m3 are for a later fix row or the owner.
## Result
* F1 closed (read and measured): `ready` now pipes due.py's lines through `scripts/start-worker-ready.py` (from `main`),
  which keeps `stalled`, or `none` with not-before passed and every named need `done` (or latest passed); `(Fable)` left out.
  On today's real due.py output (ledger `dbd522203`, 03:0x UTC) it lists `LINE-DOCS-RELEASE LINE-DOCS-COORD`, what step 4 picks.
* F2 closed: `claimed` returns 0 (claimed) on a failed fetch and prints it; reverting that line fails `fetch-failed`.
* Re-run here: ready test 15/15, start test 14/14, guard test 19/19 (pass); actionlint 1.7.12 clean on both workflows;
  comment budget ok. Nothing else changed: the diff is the two scripts, their tests, the workflow's `ready` job, one gate
  line and `docs/worker-start.md`; the guards and `start` are untouched.
* My 9 mutants of the new script: 6 killed; 3 survive, giving the minor findings below (none a blocker).
* m1 (test gap): no test of an unreadable not-before cell; dropping `start is None or` survives, and then one such cell
  raises a TypeError, so `rows=` is empty and no row at all is fired on that push (fails closed, but silently loses all).
* m2 (test gap): dropping the `^` anchor or `re.M` in `done()` survives; unanchored, a status file whose text holds
  "state: done" anywhere (a Result line) would count its row done. Today's files start with `state:`, so theory only.
* m3 (theory): a needs cell like "X done and the owner's word" fires once X is done; only named rows are read.
  None of today's needs cells has that shape.
* Fixtures and limits: hand-written lines plus one real due.py listing; the tests' stand-ins for git and curl; no GitHub
  run, token, sparse checkout or fire endpoint exercised.
In plain words: the fix does what the review asked. The workflow now starts a worker only for a row a worker would
really take, and if it cannot read the ledger it starts nobody. Three small gaps remain in the tests, all on the safe
side; they can be closed later and do not stop the owner merging PR 532.
