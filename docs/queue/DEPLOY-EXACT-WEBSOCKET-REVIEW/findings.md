# DEPLOY-EXACT-WEBSOCKET-REVIEW: findings (2026-12-22, blind)

Reviewed: PR 682, `claude/deploy-exact-websocket` `8eeea3e50` (3 commits over `claude/release-v0` `524e57ed0`, which is its
ancestor). Fixtures: docker compose v5.8.1 `config` only (no daemon, no image built, no pair run); the merged tree
`release-v0 + 8eeea3e50 --no-ff` built locally, not pushed.

## Checked

* **Scope.** Five files: `deploy/compose.yml` (one line), `deploy/compose_test.py` (new), `deploy/README.md` (one bullet
  corrected in place, marked *Corrected 2026-12-22*), `scripts/gate.sh` (one step, skipped without docker compose),
  `docs/lines/release.md`. Nothing outside the brief.
* **The claim reruns (measured, config only).** `python3 deploy/compose_test.py` at `4eff70d82`: `FAIL: test_published
  (service='exact') ... '--websocket' not found in []`; at `8eeea3e50`: 3 tests OK.
* **Mutants redone (measured).** `--websocket` dropped from `compose.host.yml`'s exact: fails. Exact's TCP publish moved
  to 4435: fails. Exact's TCP publish deleted: fails. `server`'s `command: ["--websocket"]` deleted from `compose.yml`:
  fails. My own: exact's TCP publish kept on 4434 but pointed at container port 4434 (`4434:4434/tcp`), where the server,
  started with no `--port`, does not listen: **passes** (m1).
* **The dial (derived, read, not run).** Exact's environment sets no `WS_URL`, so `server-start.sh:31` writes no `ws_url`;
  `client/transport/ts/ws-session.ts:27` then dials `wt_url` with `https:` made `wss:`, i.e. host:4434 over TCP. The
  server binds its WebSocket on its own `wt_port` (`server/src/transport/server.rs:94`), 4433 in the container. So the fix
  makes the published TCP 4434 → 4433 reach a listener. Agrees with the row's result.
* **README correction (read).** `deploy/Containerfile` server stage copies `series-server` and `series-probe` only
  (`:52–53`); `tools/check-fastpath` exists. The correction is right.
* **The promise the fix follows.** `deploy/README.md:277`: "so `exact` needs the flag as well, and keeps its own TCP
  4434". The brief's choice (the flag, not dropping the publish) matches it.
* **Gate on the merged tree.** `scripts/gate.sh --quick --brief` stops at its prerequisites here (no WASM client built;
  building it would change what the gate runs, so not done). The steps this change touches ran one by one on the merged
  tree, each exit 0: `compose_test.py`, `server_start_test.sh`, `entrypoint_test.sh`, `visit_kept_test.py`,
  `comment_budget.sh`, `bash -n scripts/gate.sh` (log: `gate.log` here). No CI run exists on `8eeea3e50` (`gate.yml` runs
  on `claude/release-*` pushes, not on this branch); the full gate is owed on the merged push.

## Findings (none blocks)

* **m1 — the TCP check does not check the target port.** `test_exact_publishes_its_tcp` asserts the published 4434/tcp
  but not `target: 4433`; the mutant `4434:4434/tcp` passes while the dial would find no listener. One assertion.
* **m2 — a simpler form existed (theory).** `deploy/server_start_test.sh:67` already has an awk `service` helper over the
  compose files; a `grep -c '"--websocket"'` check per service there would run in every gate with no docker compose. The
  resolved-config check is stronger (anchors, overlays and `!reset` are resolved by compose itself) and CI's
  `ubuntu-24.04` runner has compose, so kept as is: nothing to do.
* **m3 — `docs/defaults.md` §Deploy's first row is stale, before and more so after this fix.** It says the start
  flags gain `--websocket` only "under `compose.host.yml`", and quotes `deploy/README.md`: "`server-start.sh` passes no
  `--websocket`", a sentence the README no longer has. Under `compose.yml` both services now pass it. Pre-existing, outside
  the brief; one row to correct.

m1 and m3 get a fix row and its review (DEPLOY-EXACT-WEBSOCKET-FIX, appended), by the file's rule that a problem found
gets its action the same day; neither holds the merge.

ready to merge: claude/deploy-exact-websocket, 8eeea3e50
