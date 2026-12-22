state: done
started: 2026-12-22 23:30 UTC
heartbeat: 2026-12-22 23:32 UTC
by: 5kL4Upgi
outputs: review of PR 682 at 8eeea3e50: ready to merge; findings docs/queue/DEPLOY-EXACT-WEBSOCKET-REVIEW/findings.md; fix row appended

## Plan
Blind review by queue-measure-2026-12-22 §Reviews, of PR 682 (`claude/deploy-exact-websocket` 8eeea3e50) against its brief.
1. Diff against its base on `claude/release-v0`: nothing outside the brief changed (deploy/compose.yml, the check, deploy/README.md, gate wiring, line doc).
2. The claim reruns: the check fails at the parent of the fix and passes at the tip (docker compose config, if this container has it; else read and say so).
3. Mutants redone: the defect itself, the flag dropped from compose.host.yml, the TCP publish moved; plus one of my own.
4. The claim that `?client=ws` dials 4434 for exact frames: read the client and the transport file, label derived.
5. README check-fastpath correction: read the server image's Containerfile stage.
6. Simpler form looked for (is a Python check the simplest; is it in the gate).
7. Gate on the merged tree (release-v0 + branch, --no-ff, locally, not pushed): whatever this container can run, named.
Ends "ready to merge: branch, commit" or fix rows appended with their review.

## Resume

2026-12-22 23:31 UTC: 2026-12-22 23:31 UTC: claim rerun (fails at 4eff70d82 on exact, passes at 8eeea3e50, docker compose v5.8.1); mutants m2,m3,tcp-dropped,server-flag caught; container-port mutant (4434:4434/tcp) passes. Next: merged-tree gate --quick --brief, then findings and result.
2026-12-22 23:30 UTC: claimed. Next: the brief.

## Result

Blind review of PR 682 (`claude/deploy-exact-websocket` `8eeea3e50`): no blocker. **ready to merge: claude/deploy-exact-websocket, 8eeea3e50.**
Measured (docker compose v5.8.1 `config` only, no daemon, no pair run): the new check fails at `4eff70d82` on `exact` alone and passes at `8eeea3e50`. The row's three mutants fail when redone, and so does a fourth, `server`'s flag dropped.
My own mutant passes: the TCP publish pointed at container port 4434 (m1, the check reads the published port but not its target).
Derived, read, not run: `exact` writes no `ws_url`, so `?client=ws` dials `wss://host:4434`. The server binds its WebSocket on its own port, 4433 in the container. The fix makes that dial reach a listener, as `deploy/README.md:277` already promised.
The README's `check-fastpath` correction is right: the image copies only `series-server` and `series-probe`. Nothing outside the brief changed.
Merged tree (`release-v0` `524e57ed0` + `8eeea3e50`, `--no-ff`, local only): `gate.sh --quick` stops at its prerequisites because there is no WASM client here. The deploy steps, the new check and the comment budget each exited 0 when run one by one. No CI run exists on the branch; the full gate is owed on the merged push.
m2 (a grep check would also have worked) needs no change. m3: `docs/defaults.md`'s Deploy row says the flag comes only with `compose.host.yml`, and it quotes a README sentence that is gone. That was stale before the fix too.
DEPLOY-EXACT-WEBSOCKET-FIX and its review are appended for m1 and m3. Neither holds the merge. The release line doc is left to that row, which works on the reviewed branch.
Details: `docs/queue/DEPLOY-EXACT-WEBSOCKET-REVIEW/findings.md`, log `gate.log`.
For the owner: the fix is right and small. The second server now turns on its TCP fallback in the default deploy, and the new check would catch it if it went missing. Two small follow-ups are queued: tighten that check by one assertion, and correct one stale line in the defaults page.
