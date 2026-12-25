state: done
started: 2026-12-25 21:32 UTC
heartbeat: 2026-12-25 22:07 UTC
by: Psqy6yCY
outputs: claude/admission-when-crowded, 30180ecd3, PR 918

## Resume

2026-12-25 21:45 UTC: 30180ecd3 pushed (line doc trimmed: 145d7b494's product gate failed only on its size; deploy green there). Next: CI on 30180ecd3; PR body m1; done.
2026-12-25 21:34 UTC: 145d7b494 pushed (line doc). Next: read CI deploy + gate jobs on 145d7b494; PR 918 body m1; done.
2026-12-25 21:33 UTC: 759e1474a pushed (option 1: compose override file in RUNNER_TEMP gives the server --max-sessions 32 for the step; m2 README). Next: read CI deploy job on PR 918 head; gate --quick log; fix PR body m1; line doc; done.
2026-12-25 21:32 UTC: claimed. Next: the brief.

## Result

Done. B1 closed by option (1): the step "Through nginx, one reader's 17th WebSocket refused and another reader's first admitted" first re-ups the deployment with a compose override file it writes in RUNNER_TEMP (`services.server.command` = the compose file's two flags plus `--max-sessions 32`), so 16 from one reader is half of the bound in all; no new compose knob, deploy/compose.yml unchanged; name and expectations kept. The telemetry step's own `up` (compose.yml alone) recreates the server at the defaults.
Measured (behaviour, CI's ubuntu runner, one deploy job, loopback through nginx, two reader addresses on the docker network): on 30180ecd3 the step printed `one reader: opened=16 refused=0; another reader: opened=1 refused=0; the first reader's 17th: opened=0 refused=1`; the telemetry step after it passed; deploy, gate (product, lab, native), parts and gate-passed all green (run 51851..., jobs 160308614058 and siblings).
m2: deploy/README.md now says the 16 is shared behind one public address once 128 are open. m1: PR 918's body says CI ran (gate green, deploy red at d19eb0d86; deploy green from 145d7b494); the "CI did not run" was in the PR body and the earlier row's Result, not in the branch's files.
In between, 145d7b494's product gate failed only on the line-doc size (my line-doc edit); trimmed in 30180ecd3, checked on a scratch merge onto claude/release-v0.
Local gate (--quick): stops at its prerequisite (no wasm-pack in this container), log in this row's folder; CI is the check here.
For the owner, in plain words: the deployment check that one reader cannot open a 17th page through the proxy was written for the old rule; it now fills the server past half first, as the new rule requires, and passes. Nothing to decide.
