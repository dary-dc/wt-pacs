state: done
started: 2026-12-22 22:39 UTC
heartbeat: 2026-12-22 22:43 UTC
by: yL6Rhev5
outputs: claude/openjph-c-abi, 22618409e, PR 669 (reviewed, not merged); findings on claude/work-ledger

## Plan

Decided by the brief: a blind review of OPENJPH-C-ABI-FIX on `claude/openjph-c-abi` (PR 669), not merged here.
1. The diff from the reviewed commit (OPENJPH-C-ABI-REVIEW's) to the fix's tip: nothing outside B1, m1, n1-n3 and `docs/lines/codecs.md`.
2. B1: rerun the committed `chance.py` on the committed `frame.json`; recompute the null rates independently (exact, not Poisson) and against the review's `chance.txt`; the page's corrected Verdict read against `docs/adr/disk-access.md` §2's form.
3. m1: rebuild mutants A and D from the review's `mutants.diff` (emscripten 3.1.74, OpenJPH as pinned) and run `openjph.test.mjs` against each; the unmutated build passes; the test is in `gate.sh`.
4. n1 `static_assert`, n2 wording read; comment budget; CI's run at the tip read.
Ends "ready to merge: branch, commit" or fix rows appended.

## Resume

2026-12-22 22:40 UTC: 2026-12-22 22:50 UTC: diff 4ea11248f..22618409e read (7 files, inside the brief); B1 recomputed: chance.py reproduces raw/chance.txt, exact null-1 P(>=2 slow)=0.028; page says 0.27 slow under null 1 where its chance.txt says 0.28 (minor). Next: emsdk 3.1.74 install in scratchpad, rebuild A/D from OPENJPH-C-ABI-REVIEW/mutants.diff, run openjph.test.mjs with exit codes
2026-12-22 22:39 UTC: claimed. Next: the brief.

## Result

Done 2026-12-22: blind review of `claude/openjph-c-abi` 4ea11248f..22618409e (draft PR 669); no blocker. Ready to merge: `claude/openjph-c-abi`, `22618409e`. Not merged (the row says not merged).
* Nothing outside the brief changed (7 files: B1's page, chance.py and its output; m1's test and one gate line; n1's static_assert; the line doc).
* B1 recomputed (measured, from `raw/frame.json` of run 51166697996): chance.py reproduces `raw/chance.txt` byte for byte and applies summary.mjs's --aa rule; an independent exact count gives 0.281 expected slow cells and P(two or more slow) 0.028 (Poisson-binomial; the page's Poisson 0.033). The page's correction has disk-access §2's form.
* m1 mutated (measured; emscripten 3.1.74, OpenJPH 345a8bc built here): mutants A and D fail 2 and 1 checks of openjph.test.mjs and exit 1; the unmutated build passes and its glue is the committed 747cde54…. CI run 51184152086 at 53cad01ae green, decoders rebuilt to the committed bytes.
* m1 (minor): the page says 0.27 slow cells under the swap null; its own chance.txt says 0.28. n1: the fix's mutants.txt records exit 0 for both mutants; both exit 1. n2 (carried): level.test.mjs not in the gate. n3: codecs.md's PR 669 entry still says "under blind review". Findings: `docs/queue/OPENJPH-C-ABI-FIX-REVIEW/findings.md`.
* For the owner: the fix is right and the branch is ready to merge. What is left is your choice: 13.9 KB gz less on every first HTJ2K open against a decode probably 1–2.5 % slower on two of six image sets; take it, or order a second pre-registered run on those two cells first.
