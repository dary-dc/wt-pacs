state: done
started: 2026-12-26 03:11 UTC
heartbeat: 2026-12-26 04:40 UTC
by: pMoX1Vn9
outputs: claude/iphone-memory-doors, 07dbe8d9d, PR 954

## Resume

2026-12-26 04:40 UTC: 07dbe8d9d: all six items written; line doc and comment budget green on a scratch merge onto claude/app-docs-gather. Next: ledger done.
2026-12-26 04:24 UTC: cdb274e54; xcode-27 job of 51888871640 past its step limit (65 min) at 04:24, waiting its 80 min job limit.
2026-12-26 03:54 UTC: cdb274e54; still waiting xcode-27 job of 51888871640 (started 03:14, step limit 65 min).
2026-12-26 03:44 UTC: cdb274e54; gate --parts lab OK (product/client not run: wasm-pack absent in this container). Waiting xcode-27 job of 51888871640 (bs7 loop); then its artifact, iOS 27 account, line doc, done.
2026-12-26 03:40 UTC: cdb274e54: iOS 26 results, verdict (m1, P3, P6), M1 written. Next: xcode-27 job of 51888871640 (gh api runs/51888871640/artifacts memory-doors-27) -> runs/51888871640-6445cf61d-ios27, the iOS 27 account in place (B2, m2), Not done, plain words, line doc, gate, ledger done.
2026-12-26 03:39 UTC: a78f49c12: run 51888871640 macos-26 rows committed (P6 10/10 during hold; 26.5 file panel timeout). xcode-27 job still running; next: page rewrite, then its artifact.
2026-12-26 03:15 UTC: 51856917321's memory-doors-27 committed; M1 read (app side at the tag: public addBuffer ios(27.0), _addDataSpan internal only). Waiting run 51888871640; then its rows, page rewrite (P3, P6, iOS 27 account, M1, m1, m2).
2026-12-26 03:14 UTC: 6445cf61d pushed: run 51888871640 (both jobs). Next: wait it (gh api runs/51888871640), download memory-doors-26/27 artifacts into docs/app/evidence/iphone-memory-doors/runs/, commit 51856917321's memory-doors-27 (scratch a27/), restate P3, P6, M1, m1, m2 on the page.
2026-12-26 03:13 UTC: c3d3f6823: amendment (B1, M2, B2 launch rows) pushed before the run. Next: runArm yardstick as one interval, launch/scene rows in Doors.swift, push (fires iphone-memory-doors.yml), wait the run, commit both artifacts.
2026-12-26 03:11 UTC: claimed. Next: the brief.

## Result

Done on `claude/iphone-memory-doors` at `07dbe8d9d` (PR 954, draft, into `claude/app-docs-gather`); one CI run, 51888871640 at `6445cf61d`.
B1: P6 and the channel's protocol line and `page` mutant written as a dated amendment, `c3d3f6823`, pushed before the run. P6 holds (*measured*): 1 MiB over the data channel in our worker arrived exact during the held main thread 10 of 10 (26.2: 343–418 ms before the hold's end; 26.5: 207–389 ms); the `page` mutant made it "neither at 1000"; the `native` mutant failed every app-filled read as before.
M2: the yardstick's 16 copies timed as one interval. P3 restated: by medians the exact arms cost 3.4–9.7× the copy (2.0× at the rounds' extremes), so none within 2×; the copy still takes 1 to 11 ms on a 1 ms clock (limits).
B2, m2: 51856917321's `memory-doors-27` committed (Xcode 27.3, a timeout row); the iOS 27 account corrected in place, job by job. The launch rows' job (xcode-27 of 51888871640) ran past its step limit and was stopped at 80 min with no artifact, so where the app stops on iOS 27 is unknown and owed, with P1.
M1: 26.5's page has `webkit.buffers` in all three runs; the app side at the tag read is public only as `addBuffer:name:contentWorld:` (ios 27.0, not answered on 26.x) and otherwise `_addDataSpan:` in an internal header: private, verdict unchanged. m1: P2 labelled derived.
A miss reported: 26.5's file panel had no `change` in 15 s in this run (passed in the two before); it is the lab's harness, nothing a reader pays, so no fix row.
Checks: line-doc sizes and comment budget green on a scratch merge onto `claude/app-docs-gather`; `scripts/gate.sh --quick --no-browser --parts lab` OK. Not run: the product and client parts (this container lacks wasm-pack); CI's gate does not run on a PR into this base.
In plain words: the one door that skips the page's busy thread was predicted beforehand this time and passed every time; the iPhone 27 simulators still give us nothing and we do not know why. No owner decision.
