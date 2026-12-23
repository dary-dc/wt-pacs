state: done
started: 2026-12-23 00:18 UTC
heartbeat: 2026-12-23 00:19 UTC
by: 1xC7PeHZ
outputs: review of PR 682 at c411ad98f: ready to merge; findings docs/queue/DEPLOY-EXACT-WEBSOCKET-FIX-REVIEW/findings.md

## Resume

2026-12-23 00:18 UTC: claimed. Next: the brief.

## Result

Blind review of PR 682's fix (`claude/deploy-exact-websocket` `c411ad98f`, parent `8eeea3e50`): no blocker. **ready to merge: claude/deploy-exact-websocket, c411ad98f.**
Measured (docker compose v5.8.1 `config` only, no daemon, no pair run): the mutant `4434:4434/tcp` fails `test_exact_publishes_its_tcp` at `c411ad98f` and passes with `8eeea3e50`'s test; unmutated, the check passes.
Read: the row's new quote "The WebSocket fallback is on in both modes (`--websocket`)" is verbatim at `deploy/README.md:275`, and the old quote is gone from it; the row's `set at` lines match `server-start.sh`, `compose.yml` and `compose.host.yml`.
Nothing outside the brief changed: `compose_test.py`, `docs/defaults.md` and the release line doc only. One tuple member added to one assertion; no simpler form exists.
`gate.sh --quick` stops at its prerequisites here (no WASM client). `compose_test.py`, `server_start_test.sh` and `comment_budget.sh` each exited 0. No CI run exists on the commit, so the full gate is owed on the merged push.
n1 (a nit, nothing to do): the `:22–28` range stops one line before the branch's `fi`.
Details: `docs/queue/DEPLOY-EXACT-WEBSOCKET-FIX-REVIEW/findings.md`, log `gate.log`.
For the owner: both follow-ups from the first review are done correctly. The deploy check now also catches the second server's TCP port being pointed at the wrong place inside its container, and the defaults page describes the flags the deploy actually passes. PR 682 is ready to merge at `c411ad98f`.
