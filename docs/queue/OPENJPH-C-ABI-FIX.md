state: done
started: 2026-12-22 22:13 UTC
heartbeat: 2026-12-22 22:36 UTC
by: 4Dg2Lf5n
outputs: claude/openjph-c-abi, 22618409e, PR 669

## Resume

2026-12-22 22:27 UTC: waiting on CI run 51184152086 gate job (poll in background); then ledger.py done
2026-12-22 22:16 UTC: codecs.md 22618409e, PR 669 body updated; waiting on CI run 51184152086 at 53cad01ae (gate job); then ledger.py done
2026-12-22 22:16 UTC: m1 done 53cad01ae (openjph.test.mjs in gate; A, D killed: docs/queue/OPENJPH-C-ABI-FIX/mutants.txt); n1 done, n2 in 9624832f3, n3 skipped (not one line); next: gate --quick log, codecs.md, PR 669 body, CI read
2026-12-22 22:14 UTC: B1 done 9624832f3 (chance.py + raw/chance.txt, page corrected in place, n2); emsdk 3.1.74 in scratchpad; next: m1 node checks in level.test.mjs, mutants A/D rebuilt via review's ojph.sh, then n1/n3, codecs.md, PR 669 body
2026-12-22 22:13 UTC: claimed 22:13; branch claude/openjph-c-abi at 4ea11248f; next: B1 chance.py beside rows + page Verdict corrected, then m1 node check mutated (A, D), n1-n3, codecs.md
2026-12-22 22:13 UTC: claimed. Next: the brief.

## Result

Done 2026-12-22 on `claude/openjph-c-abi` at `22618409e` (draft PR 669 into `claude/release-v0`, body updated, Generated-by footer removed).
* B1: the page's Verdict corrected in place (claim, why it fails, corrected claim): `lab/decode-bench/c-abi/chance.py` on the committed `frame.json` gives 0.47 / 0.44 resolved cells of 12 and 0.27 / 0.27 slow under the two nulls; two or more slow cells by chance P ≈ 0.03 (Poisson, *derived*); `raw/chance.txt` equals the review's per-cell lines. The inlined `decode` named as *theory*. Owner paragraph restated (`9624832f3`).
* m1: `client/decode/openjph.test.mjs`, run by `gate.sh`: an empty and a cut codestream refused on the reused decoder, `grey-16.j2c`'s range equal to `finish()`'s. Measured: the review's mutants A and D, rebuilt with emscripten 3.1.74 and OpenJPH 345a8bc in a scratch tree, fail 2 and 1 checks (`docs/queue/OPENJPH-C-ABI-FIX/mutants.txt`) (`53cad01ae`).
* n1: `static_assert(sizeof(FrameInfo) == 24)`; the scratch rebuild's bytes are unchanged by it. n2: the open's total names the document; `htj2k.js`'s 51 B noted. n3 not done: not one line (it touches `decodeWith` and the npm path).
* Checks: comment budget ok; `gate.sh --quick` here stops at the WASM client's prerequisite (`gate.log`); CI run 51184152086 at `53cad01ae`, gate and bench green; the gate prints "openjph build: ok" and the decoders are rebuilt to the committed bytes. That push also re-ran the bench job; its rows are not read or committed (no new timing run was in the brief).
* Not done, and why: `client/decode/level.test.mjs` (which kills mutants B and C) is not in `gate.sh`. It is a one-line add, left to the coordinator because the fix review checks that nothing outside the brief changed.
* For the owner: the code is unchanged in what it does. The page now says that the two slower results are probably real, not chance. The choice is 13.9 KB gz less on every first HTJ2K open against a decode that is probably 1–2.5 % slower on two of six image sets. Take it as is, or ask for a second pre-registered run on those two cells first.
