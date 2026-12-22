state: done
started: 2026-12-22 16:31 UTC
heartbeat: 2026-12-22 17:01 UTC
by: qJdYoTPF
outputs: claude/want-order-once ace786db8, PR 640; docs/queue/WANT-ORDER-ONCE/page.md

## Resume

2026-12-22 16:51 UTC: fixture /tmp/wo/ct/ct.sbnd (158.2 MB) built; counted run started (P F F P P F F P, /tmp/wo/run.sh, rows /tmp/wo/rows-{parent,change}.jsonl, uncommitted until it ends; a resume reruns it whole); next: table.py per arm, page results, gate, line doc, PR
2026-12-22 16:40 UTC: page pushed be7122044 before the counted run; building series-server/pack-series (CARGO_TARGET_DIR=/tmp/wt-target) and the fixture; next: run P F F P P F F P with count.mjs --rounds 1 from /tmp/wt-parent and /tmp/wt-fix
2026-12-22 16:39 UTC: 38b09a1ba on claude/want-order-once: (a) done, tests pass, sort test fails on parent, 5 mutants killed; next: interleaved count run (lab/waste-client/count.mjs from claude/waste-client) parent vs fix, then gate, line doc, draft PR
2026-12-22 16:32 UTC: claimed; brief has its plan; branch claude/want-order-once from claude/release-v0 55da266aa; next: (a) want() keeps order+decoded count, #have/#fillSize read them; tests failing on parent
2026-12-22 16:31 UTC: claimed. Next: the brief.

## Result

Done. `client/view/controller.js`: `want()` keeps its decoded part; `#have` and `#fillSize` read it, so the want order is computed on a want, not two or three times per frame landed. Branch `claude/want-order-once` 38b09a1ba (code, tests), line doc after; draft PR 640 into `claude/release-v0`, not merged.
Tests: a scripted session (walk, one-step turn, jump, lost-frame rewant, exact slice failed; g 1 and 4) gives the parent's wants and progress events; frames landing sort nothing (fails on the parent); keep-ahead fill counts the decoded part. Five mutants killed.
Interleaved run (measured; page pushed be7122044 before it; P F F P P F F P, 4 rounds each; WASTE-CLIENT's harness at 8a5abc31b; 600-frame 512² lossless HTJ2K synthetic CT, one scripted session, loopback, 4-vCPU container, counts and sample shares only): wantOrder calls 1 838 → 32 a cold visit (floor 33); view worker busy samples 4 004.5 → 1 483.5 cold, 4 197 → 1 536.5 reopen (−63 %), every change round below every parent round; frames, decodes, wants, memory unchanged. Groups and level series: unit tests only. Rows and page: docs/queue/WANT-ORDER-ONCE/.
Gate: stops at its prerequisites here (WASM client unbuilt, no tool installed); the 27 client node test files and the comment budget pass; type-check, server tests, browser steps not run; CI does not trigger on this PR's base.
Nothing else to act on: the one oddity seen (a level series under a keep part counted the whole order) is unreachable, the viewer refuses that pairing, and the change counts the decoded part.
In plain words: the viewer used to re-work out its whole fetch order every time a frame arrived, though that order only changes when the reader moves; it now does it once a move, and its background thread does about a third of the work for the same frames shown.
