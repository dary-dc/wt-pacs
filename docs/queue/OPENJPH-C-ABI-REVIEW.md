state: done
started: 2026-12-22 21:16 UTC
heartbeat: 2026-12-22 21:31 UTC
by: NZc21L8r
outputs: docs/queue/OPENJPH-C-ABI-REVIEW/findings.md at 77e60f2f8; reviewed claude/openjph-c-abi 4ea11248f, PR 669; fix rows OPENJPH-C-ABI-FIX, -REVIEW

## Resume

2026-12-22 21:26 UTC: 21:55 UTC: local build at the pins reproduces openjph.{js,wasm} bit for bit; 4 export mutants killed (A by dispatch rig, B/C by level.test, D by dispatch rig); par vs cabi differential over 50 frames x4 levels: 800/800 outcomes equal; CI run 51166697996 gate+bench green, summary recomputes identical. Next: permutation check of the 'chance' claim, open-counts recompute, findings file, done.
2026-12-22 21:18 UTC: 21:30 UTC: page order checked (ba4ed5242 before run 2 at dc3f8878c; only pins/names changed between), sizes recomputed from committed bytes (match), node decode tests pass on the branch. Next: build emscripten 3.1.74 locally (/tmp/rvbuild), rebuild openjph.{js,wasm}, mutate htj2k_decoder.cpp exports, run level/dispatch tests; read CI run 51166697996.
2026-12-22 21:17 UTC: 21:20 UTC: claimed; reviewing claude/openjph-c-abi 4ea11248f (PR 669) in /tmp/rv. Next: page vs rows order, diff read, bit-exact rerun, mutant, sizes, findings to docs/queue/OPENJPH-C-ABI-REVIEW/findings.md.
2026-12-22 21:16 UTC: claimed. Next: the brief.

## Result

Blind review of claude/openjph-c-abi at 4ea11248f (draft PR 669). There is one blocker, in the page's text; the code has none. Not merged.
Page: ba4ed5242 was pushed before counted run 2 (51166697996 at dc3f8878c). Between the two, only pins and arm names changed.
Build: a local run at the pins reproduces openjph.{js,wasm} bit for bit. CI's full gate is green at dc3f8878c.
Exact: the committed rows show 12 060/12 060 and the mutant run 0/201. A new differential run of parent against branch through htj2k.js covered 50 codestreams at levels 0-3, with broken frames between: 800/800 outcomes equal (Node, not a browser).
Mutants: four export mutants were rebuilt at the pins and all were killed. level.test kills two; the browser dispatch rig kills the other two.
Sizes and the open recompute: 174.6 -> 160.7 KB gz, which includes the document. summary.mjs reprints frame-summary.txt identically.
B1: the page says two slow cells are "expected by chance". The rows say otherwise: about 0.27 slow cells of 12 are expected under the null, and two or more has a chance of about 0.03. A candidate cause, in theory: the wrapper's decode is compiled as one inlined body.
Also m1 (two mutants are caught only in the browser), m2, and n1-n4. Fix rows OPENJPH-C-ABI-FIX and -REVIEW are appended.
Findings: docs/queue/OPENJPH-C-ABI-REVIEW/findings.md.
Owner: the verdict "not adopted as is" stands. The choice is 13.9 KB gz on every first HTJ2K open against a probable 1-2.5 % slower decode on two of six sets.
