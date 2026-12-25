state: started
started: 2026-12-25 19:50 UTC
heartbeat: 2026-12-25 19:52 UTC
by: wwQemScs
outputs: (none yet)

## Plan

Decided: whether PR 911's fix commits (`claude/decoder-threads-out` 987df2b07..15119753f) close B1, m1, m2 and change nothing else; not merged (the row's table line).
1. Diff 987df2b07..15119753f: every hunk belongs to B1, m1, m2 or the line doc; anything else is a finding.
2. B1: both pages build their lab glue through `threadedGlue`; rerun the fix's `reaches.mjs` (base fails, fix passes) and redo both mutants myself.
3. No other threaded lab user: grep `lab/`, `client/` at 15119753f for `-pthread`, `simd-mt`, `threads`, `mainScriptUrlOrBlob`, OpenJPH `cb`/`late` variants, `OpenJPHModule`; each found is on the loader or unthreaded.
4. m1: `instantiate` has no `options` and no caller passes one; m2: the two README clauses say what the fix row gives, labelled theory.
5. Gate pieces the container runs (node tests, type-checks, comment budget, line-doc size on the tree merged onto `claude/release-v0`); the rest named. CI not run unless the PR shows it.
Ends "ready to merge: branch, commit" (not merged) or the fix rows.

## Resume

2026-12-25 19:52 UTC: 2026-12-25 19:52 UTC: reaches.mjs rerun (base fails, fix passes, 3 mutants caught) and copy.mjs (htj2k-copy.js's mainScriptUrlOrBlob now dropped by m1) pushed in docs/queue/DECODER-THREADS-OUT-FIX-REVIEW/; next: steps.sh on the fix merged onto claude/release-v0, findings, fix row
2026-12-25 19:50 UTC: claimed. Next: the brief.

## Result
