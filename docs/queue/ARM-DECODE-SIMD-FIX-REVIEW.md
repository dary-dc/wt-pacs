state: done
started: 2026-12-25 14:43 UTC
heartbeat: 2026-12-25 14:46 UTC
by: eqUYxVnQ
outputs: claude/arm-decode-simd-review, eee0a5cd4, PR 884; findings docs/queue/ARM-DECODE-SIMD-FIX-REVIEW/findings.md

## Resume

2026-12-25 14:44 UTC: 15:00 UTC: read 70ee05b9e against findings B1 M1 M2 m1-m3; per-set outcomes recomputed from the three runs' rows by an own script, all match; gate --quick --no-browser stops at prerequisites (transport wasm not built). Next: findings file, ledger done.
2026-12-25 14:44 UTC: 15:00 UTC: read 70ee05b9e against findings B1 M1 M2 m1-m3; per-set outcomes recomputed from the three runs' rows by an own script: all match. Next: gate --quick --no-browser on the merged tree, findings file, ledger done.
2026-12-25 14:43 UTC: claimed. Next: the brief.

## Result

Done, no blocker: B1, M1, M2 and m1 to m3 closed by `70ee05b9e`, each against its text in the review's findings; not merged (the brief).
The per-set outcomes were recomputed from the three runs' committed rows by a script of this review's (not `summary.py`): every a ÷ b median, every "distinguished" count and every outcome in the fix's table matches (measured; GitHub's Arm runners, Neoverse-N2 and Apple M1, one thread, decode only, three public sets; not a phone). The fix's 1 of 3 for M1's ultrasound is right and the review's 2 of 3 was not.
M2's quote was checked against OpenJPH 0.31.0's `ojph_arch.h` line 343, and `build.sh`'s new comment holds (the only other read, `ojph_arch.cpp` line 273, is never reached on Arm).
Nothing else changed beyond the brief's files. Comment budget ok, links as before (3 pre-existing), line docs within size on the merged tree. `gate.sh --quick --no-browser` stops at its prerequisites (the transport WebAssembly is not built here). CI did not run.
Three minor wording points (m1 to m3, none blocks, for the gathering row): `docs/queue/ARM-DECODE-SIMD-FIX-REVIEW/findings.md`.
ready to merge: claude/arm-decode-simd-review, eee0a5cd4 (70ee05b9e plus this review's one-line line-doc update), PR 884 into claude/arm-decode-simd.
For the owner, in plain words: the corrected page now says what the rule written before the runs says. On Apple's chips the Arm fast paths count as part of the price of the app routes. The page's own reading, that they are an optional extra, is marked as its own. The numbers check out from the raw rows.
Owner: on Apple's cores, take the Arm fast paths as part of the app routes' price (the pre-registered rule), or accept the page's labelled departure and carry them as an optional gain?
