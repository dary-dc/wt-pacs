state: started
started: 2026-12-22 23:30 UTC
heartbeat: 2026-12-22 23:31 UTC
by: 5kL4Upgi
outputs: (none yet)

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
