state: started
started: 2026-12-26 09:59 UTC
heartbeat: 2026-12-26 10:03 UTC
by: eJMwwiMo
outputs: (none yet)

## Plan

Decided: whether PR 956 (`claude/under-page-whole-restart-unheard` at `adeaf2ea9`) is ready, by §Reviews, not merged.
1. The claims rerun: `cargo test -p series-server -p native-client` at `adeaf2ea9`; the restart test alone.
2. The mutant redone: `unkeyed.patch` (keys per process) and the reset-key-only variant; the restart test must fail each.
3. The cause shown, not assumed: with keys per process, the server's own trace shows the old session's packets dropped
   (`invalid CID` or none sent), and with the fix a stateless reset sent; read the emulator rows for the same.
4. The rows: the page's protocol commit before CI 51887692332's run; each end recomputed from `rows.jsonl`/`verdict.json`.
5. Nothing outside the brief changed; the simpler form looked for (one key vs two, `ring` already a dependency).
Ends "ready to merge: branch, commit" or fix rows with their review.

## Resume

2026-12-26 10:03 UTC: 10:25 tests green at adeaf2ea9 (cargo test -p series-server -p native-client); rows recomputed (heard and fill-end match the page). Finding: the restarted servers' logs per process show no packet reached the restarted server in r1 unkeyed-restarted (owed frames, 30 s) and r2 unkeyed-killed; the fix's reset rides one early client packet. Next: mutants rerun (unkeyed.patch, M2, M3), a local delayed-restart check, then findings + fix row.
2026-12-26 09:59 UTC: claimed. Next: the brief.

## Result
