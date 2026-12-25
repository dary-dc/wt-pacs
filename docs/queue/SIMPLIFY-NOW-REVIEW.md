state: done
started: 2026-12-25 16:29 UTC
heartbeat: 2026-12-25 16:51 UTC
by: hEVJsToq
outputs: docs/queue/SIMPLIFY-NOW-REVIEW/findings.md; PR 895 reviewed at 41a9c39d9, not merged

## Plan

Decided: a blind review of PR 895 (`claude/simplify-now` 41a9c39d9 over `claude/release-v0` 851d5130c), steps 1-4; step 5 is DECODER-THREADS-OUT's.
(1) Nothing a client still sends removed: for each removed reader (`fill:A-B` parse, `frame:N`, `--opening-ask`, the byte trigger) grep every sender in client/, lab/, server/ at the tip; diff the address grammar before and after.
(2) The claims rerun: server tests under the gate's feature sets, the node tests, the type-check, common crates, comment budget, absence check.
(3) The mutants redone (reaskOwed dropped, opening ask None, round trip reversed, prefix read as fill:) plus mine; the survivor (arrived's wanted.delete) re-checked.
(4) Nothing outside the brief changed: each hunk mapped to a brief item.
(5) Simpler form looked for. Ends "ready to merge: branch, commit" or fix rows appended.

## Resume

2026-12-25 16:44 UTC: 17:25 UTC: tests rerun green (series-server default and lab-levers, fod, window-harness, relay build, transport-wasm check, node, ts, tsc); mutants redone; found: recycle()'s issueFill survives (the removed rig clause claimed it); next: scope check, findings file
2026-12-25 16:33 UTC: 16:50 UTC: diff read (47 files); node tests, ts tests (session.js rebuilt to its pin), type-check pass on 41a9c39d9; next: cargo tests under the gate's feature sets, the mutants, the sender grep across branches
2026-12-25 16:29 UTC: claimed. Next: the brief.

## Result

Not ready to merge: PR 895 (`claude/simplify-now` `41a9c39d9`) has two blockers, both now in SIMPLIFY-NOW-REST's brief on the same branch. Findings: `docs/queue/SIMPLIFY-NOW-REVIEW/findings.md`.
B1: `--hold-sessions` was removed, but the owner's 12-25 word keeps it while the browser's phone arm is owed. SIMPLIFY-NOW-REST step (1) already restores it.
B2: dropping `issueFill()` from `recycle()` leaves the whole suite passing. The removed rig clause claimed the remainder with no ask owed. The new test owes asks, so its fill comes after they land. The no-ask variant fails on the mutant (run here, not committed). Added as REST step (5).
Minors: m1, a stale `server.rs:390` pointer in `docs/defaults.md`; m2, no test that the first `ask=` is read (both are REST step (6)); m3, PR 858's `settings-owners.txt` names the removed settings.
Mutants: the author's four were redone and each failed. Mine: three failed, two survived (B2, m2).
Rerun in a cloud container, all green: the server tests (default, lab-levers, telemetry, the image's lab features), fod, window-harness, the relay build, transport-wasm checked on the native target, the node and TS tests (session.js rebuilt to its pin), tsc, the comment budget, the patches, the absence check. Not run: the browser rigs, the wasm32 build, the decoders. CI did not run on 41a9c39d9.
No sender of any other removed piece was found at the tip or on any branch pushed since 12-15. No line doc changed: the line's doc lives on the reviewed branch, which is not this row's.
In plain words: the clean-up is sound. It removed one test-only server switch you asked to keep, and one reconnect behaviour lost its only test. Both fixes are queued for the next row on the same branch.
