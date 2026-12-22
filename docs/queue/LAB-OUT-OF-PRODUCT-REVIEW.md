state: done
started: 2026-12-22 17:22 UTC
heartbeat: 2026-12-22 17:35 UTC
by: AkuZCHR6
outputs: docs/queue/LAB-OUT-OF-PRODUCT-REVIEW/findings.md; ready to merge claude/lab-out-of-product b1c7a996f (PR 637); LAB-OUT-OF-PRODUCT-FIX appended

## Plan

Decided: blind review (§Reviews) of PR 637, `claude/lab-out-of-product` b1c7a996f, against §The removals brief and its plan; not merged.
1. Rerun the claims in `docs/queue/LAB-OUT-OF-PRODUCT/checks.md`: `cargo test` default and `lab-levers` (counts 159/177), the node steps, `check_lab_absent.sh` here and at 822bfd511, comment budget.
2. Redo the mutants (`lab/frame-clock/sources.test.mjs`, `lab/paint-settle` mutants) and one of my own on each moved seam.
3. Read the diff: no behaviour of the default build changes (each `cfg` arm's default branch equals the old default path); nothing outside the brief; what JUMP-WAIT and SENT-BYTES run on still builds; the simpler form looked for.
4. CI's run on the PR read. Ends "ready to merge: branch, commit" or the fix rows appended (with reviews).

## Resume

2026-12-22 17:32 UTC: 18:05 UTC: mutants redone: sources.test 3 of 4 caught (raf stop check not); paint-settle 5/5 then 4/5 twice (one-turn mutant flaky). check_lab_absent OK on the branch; running it at 822bfd511. Next: verdict, findings.md, done.
2026-12-22 17:27 UTC: 17:45 UTC: reran cargo test 159 default / 177 lab-levers (match), node clock/sources/view/levers, web-files_test, comment budget: all pass; server diff read, default paths equivalent. Next: mutants (sources.test, paint-settle, own on the server seam), check_lab_absent here and at 822bfd511, then verdict.
2026-12-22 17:22 UTC: claimed. Next: the brief.

## Result

Done, no blocker: ready to merge: `claude/lab-out-of-product`, b1c7a996f (PR 637; merges cleanly with `claude/release-v0` 524e57ed0). Findings: `docs/queue/LAB-OUT-OF-PRODUCT-REVIEW/findings.md`.
Rerun here (measured; 4-core cloud container, SwiftShader, Node 22; no wasm-pack or docker, so the TS/WASM steps and the full gate not run; no CI run exists on b1c7a996f): `cargo test --lib` 159 default, 177 `lab-levers`, as claimed; the node clock, sources, view, levers tests, `web-files_test.sh`, comment budget, `lab/paint-settle/check.mjs` pass; `check_lab_absent.sh` passes here and, with this branch's script, fails at 822bfd511 on the stall literal and `painter.js`.
Read: every default-build path equals the old one with its lever off; nothing outside the brief changed; the three items left carry their reasons.
Mutants: sources 2 of 4 caught (`raf`'s stop and `channel`'s due check survive); paint-settle 5/5 once, 4/5 twice ("one turn, no poll" flaky, not "survives").
Minors, appended as LAB-OUT-OF-PRODUCT-FIX and its review: m1 `lab/frame-clock/sources.js` has no caller but its test (the plan's own rule: delete), which also removes the `wait` reason ISOLATION-NEED looks at; m2 `raf` stop untested; m3 the README's mutant wording; m4 `docs/paths-inventory.md` C8 stale; m5 a plainer `Fill::new`.
No line doc changed: a review pushes no branch of its own.
For the owner: the change does what was asked: lab-only switches are out of the server you deploy and the pages readers load, and nothing a reader sees changes. One small follow-up deletes about 150 lines of lab clock code nothing runs.
