state: started
started: 2026-12-22 22:39 UTC
heartbeat: 2026-12-22 22:39 UTC
by: yL6Rhev5
outputs: (none yet)

## Plan

Decided by the brief: a blind review of OPENJPH-C-ABI-FIX on `claude/openjph-c-abi` (PR 669), not merged here.
1. The diff from the reviewed commit (OPENJPH-C-ABI-REVIEW's) to the fix's tip: nothing outside B1, m1, n1-n3 and `docs/lines/codecs.md`.
2. B1: rerun the committed `chance.py` on the committed `frame.json`; recompute the null rates independently (exact, not Poisson) and against the review's `chance.txt`; the page's corrected Verdict read against `docs/adr/disk-access.md` §2's form.
3. m1: rebuild mutants A and D from the review's `mutants.diff` (emscripten 3.1.74, OpenJPH as pinned) and run `openjph.test.mjs` against each; the unmutated build passes; the test is in `gate.sh`.
4. n1 `static_assert`, n2 wording read; comment budget; CI's run at the tip read.
Ends "ready to merge: branch, commit" or fix rows appended.

## Resume

2026-12-22 22:39 UTC: claimed. Next: the brief.

## Result
