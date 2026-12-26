state: done
started: 2026-12-26 14:32 UTC
heartbeat: 2026-12-26 14:58 UTC
by: a7h3FBkL
outputs: claude/quiet-wifi-page-keeps-asks, 10d57a15f, PR 979

## Resume

2026-12-26 14:51 UTC: waiting on CI's gate on 10d57a15f (PR 979); then ledger.py done
2026-12-26 14:41 UTC: 10d57a15f pushed (rig, docs, line doc); local gate stops at missing wasm-pack (named), ts dispatch rig 287/287 by hand; next: read CI on 10d57a15f by its check-run ids, then ledger.py done
2026-12-26 14:39 UTC: 992a8e483: docs corrected; next: scripts/gate.sh --quick (wasm-pack absent here, CI runs the wasm rigs), line doc, CI read on PR 979's tip
2026-12-26 14:38 UTC: 6b3074c65: rig clauses rewritten, ts green 287/287, three mutants each fail (failure path, cross-resume count, no spacing); next: docs in client/README.md, docs/adr/stream-shape.md, docs/transport/evidence/h3-fetch.md, then gate, push, CI read
2026-12-26 14:32 UTC: claimed. Next: the brief.

## Result

Done. PR 979 (`claude/quiet-wifi-page-keeps-asks`, tip 10d57a15f): CI's gate is green on the tip (*measured*): `gate (product)` job 160659322356 shows dispatch over ts 287/287 and over wasm 82/82, and `gate-passed` 160665521166 succeeded. On c63ecd139 there were 6 failures over each client.
Clauses in `client/contract/dispatch-rig.ts`, stating the new contract:
- `whenTheRedialsRunOutWhatWasOwedIsNamed` became `whatAFillOwesOutlastsFailingDials`: tries+2 dials fail, they start at least 0.9·redialMs apart, nothing is failed, and every owed frame arrives once on the dial that opens.
- `aSessionThatNeverDeliversSpendsTheRedials` became `aSessionThatNeverDeliversIsRedialledUntilOneDoes`.
- `whenTheRedialsRunOutAnOwedAskIsNamed` became `anOwedAskOutlastsFailingDials`.
- `theRedialsAreGivenBackOnceSpent` was removed: with nothing owed, no re-dial is ever spent, so the clause has no meaning. Its row in client/README.md's table is struck through and dated.
Mutants (*measured*, ts dispatch rig, headless Chromium in this container; fake transport only):
- the failure after `tries` within one resume restored: 4 checks fail;
- the old cross-resume count restored: all 6 failure checks fail;
- the wait between dials taken out: the spacing check fails.
Corrected in place, dated 2026-12-26: client/README.md (4 places), docs/adr/stream-shape.md, docs/transport/evidence/h3-fetch.md. h3-fetch's cut runs were not rerun on the change.
Limits: the local `scripts/gate.sh` stops at its WASM-client prerequisite, because wasm-pack is not in this container. It was not installed. Its log is `docs/queue/QUIET-WIFI-PAGE-KEEPS-ASKS-FIX/gate.log`. I ran the ts dispatch rig, tsc and the comment budget by hand, and CI ran the rest.
For the owner: the PR's change was right, but four browser tests still expected the old behaviour, where a page gave up on its frames after six failed re-dials. They now check the new behaviour: the page keeps dialling, a second apart, and gets every frame once a network carries again. Each test was broken on purpose and seen to fail. The review row is next.
