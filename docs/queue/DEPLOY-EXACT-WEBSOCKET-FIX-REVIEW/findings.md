# DEPLOY-EXACT-WEBSOCKET-FIX-REVIEW (2026-12-23)

Blind review of PR 682's fix commit `c411ad98f` (`claude/deploy-exact-websocket`, parent `8eeea3e50`) against
`docs/queue/DEPLOY-EXACT-WEBSOCKET-REVIEW/findings.md` m1, m3 and the row's brief. Fixture: this container, docker compose
v5.8.1 `config --format json` only (no daemon, no container started, no pair run).

## Checks

* **m1, the mutant redone (measured).** `deploy/compose.yml:58` edited to `"${PUBLISH_ADDR:-127.0.0.1}:4434:4434/tcp"`.
  At `c411ad98f`: `FAIL: test_exact_publishes_its_tcp` — `AssertionError: ('4434', 4433, 'tcp') not found in
  {('4434', 4433, 'udp'), ('4434', 4434, 'tcp')}`. The same mutant with `8eeea3e50`'s `compose_test.py`: `OK`. Unmutated at
  `c411ad98f`: `OK`. The work tree restored and re-run: `OK`.
* **m3, the quote (read).** `deploy/README.md:275` holds verbatim "The WebSocket fallback is on in both modes
  (`--websocket`)"; the old quote "`server-start.sh` passes no `--websocket`" appears nowhere in `deploy/README.md` at
  `c411ad98f` (`git grep`, exit 1).
* **m3, the `set at` lines re-read.** `server-start.sh:35–36` is the `--series` `exec`; `:22–28` the `EVERY_SERIES` branch
  (its `fi` is `:29`, see n1); `compose.yml:21`, `:51` are both services' `command: ["--websocket"]`; `compose.host.yml:8`,
  `:16` the `--bind … --websocket` and `--bind … --port 4434 --websocket` commands. The row's text agrees with them.
* **Nothing else changed (read).** `git diff --name-only 8eeea3e50 c411ad98f`: `deploy/compose_test.py`,
  `docs/defaults.md`, `docs/lines/release.md` (the line doc, the procedure's own step). Author and committer as CLAUDE.md names.
* **Simpler form.** One tuple member added to an existing assertion; none simpler.
* **Gate.** `scripts/gate.sh --quick --brief` stops at its prerequisites (no WASM client built here; building it would change
  what the gate runs): `gate.log`. Run one by one, each exit 0: `deploy/compose_test.py`, `deploy/server_start_test.sh`,
  `scripts/comment_budget.sh`. No CI run on `c411ad98f` (0 check runs; `gate.yml` runs on `claude/release-*`): the full
  gate is owed on the merged push.

## Findings

* **n1 (nit, nothing to do).** `docs/defaults.md`'s `:22–28` stops one line before the branch's `fi` (`:29`); every flag
  the row names is inside the range, so no reader is misled.

No blocker. **ready to merge: claude/deploy-exact-websocket, c411ad98f.**
