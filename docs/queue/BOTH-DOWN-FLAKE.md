state: started
started: 2026-12-25 15:46 UTC
heartbeat: 2026-12-25 15:52 UTC
by: dMY7iKh5
outputs: (none yet)

## Resume

2026-12-25 15:52 UTC: pushed d2fb27ab1 (the test fix; mutation red locally). CI before-fix run 51809837699 at df5a8fa23, after-fix run to follow at d2fb27ab1. next: collect both runs' artifacts into docs/queue/BOTH-DOWN-FLAKE/, write results, gate, PR
2026-12-25 15:50 UTC: pushed e03481e15 (pre-registered page docs/client/evidence/a-decoder-timeout-in-a-later-test.md) and df5a8fa23 (workflow both-down-flake.yml); before-fix CI run 51809837699 in progress. next: fix the test (end crash and need worlds, guard on a 10000 ms deadline), push, second CI run
2026-12-25 15:49 UTC: cause found locally: the crash world (aCrashIsRecovered) and startOnNeed leave decoders owing frames; their real 10 s decodeMs timer fires ~10.7 s into the run and posts a 'failed' into whichever later test is reading posted. next: CI loop workflow on claude/both-down-flake, before and after the fix
2026-12-25 15:46 UTC: claimed. Next: the brief.

## Result
