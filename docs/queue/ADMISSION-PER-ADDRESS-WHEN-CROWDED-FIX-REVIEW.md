state: done
started: 2026-12-26 02:31 UTC
heartbeat: 2026-12-26 02:38 UTC
by: D51xvsY7
outputs: claude/admission-when-crowded, 30180ecd3, PR 918 (findings: docs/queue/ADMISSION-PER-ADDRESS-WHEN-CROWDED-FIX-REVIEW/findings.md)

## Resume

2026-12-26 02:32 UTC: 02:40 claimed; CI on 30180ecd3 read (run 51852569651, pull_request, all green; step 12 printed opened=0 refused=1 for the 17th). Next: diff review, server tests rerun, findings.md in docs/queue/ADMISSION-PER-ADDRESS-WHEN-CROWDED-FIX-REVIEW/.
2026-12-26 02:31 UTC: claimed. Next: the brief.

## Result

Done, no blocker. PR 918 at 30180ecd3: the fix changes only the deploy step (a compose override in RUNNER_TEMP gives the server --max-sessions 32), deploy/README.md:226 (m2) and one line-doc line; compose.yml untouched.
Measured (behaviour, CI ubuntu runner, run 51852569651, pull_request, deploy job 160308614058): every job green; the step printed `one reader: opened=16 refused=0; another reader: opened=1 refused=0; the first reader's 17th: opened=0 refused=1`; the telemetry step after it passed.
The step still refuses a reader's address past its bound through nginx and still tells the named reader's address from nginx's (derived: bounding nginx's address would refuse the second reader too); its unfixed form is d19eb0d86's red run. It no longer covers nothing it covered; an uncrowded 17th through nginx is left to the server tests.
Rerun on a scratch merge onto claude/release-v0 2c2fc1849 (moved after CI's run, clean): 196 server tests pass; mutants crowded=true (3 fail) and false (7 fail); line docs in size; comment budget ok. Whole gate not run here (no wasm-pack): CI is the check.
Minors m1 (the override repeats compose.yml's two flags), m2 (line doc says "fix review next"), m3 (CI predates the release's move): docs/queue/ADMISSION-PER-ADDRESS-WHEN-CROWDED-FIX-REVIEW/findings.md.
ready to merge: claude/admission-when-crowded, 30180ecd3
For the owner, in plain words: the deployment check now fills the server past half before it tests that one reader is held to 16 pages, and it passes; the change is safe to merge. Nothing to decide.
