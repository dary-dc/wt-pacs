state: blocked
started: 2026-12-22 03:30 UTC
heartbeat: 2026-12-22 03:35 UTC
by: tz9q7w7E
outputs: docs/queue/CLIENT-DEFECTS-FIX-REVIEW/findings.md at baae1d92d; reviewed claude/client-defects-fix 29f66f1fc, PR 621; not merged

## Plan

Decides: whether `claude/client-defects-fix` (PR 621) closes C2 and C3 in the review's m1, m2 forms with nothing else changed.
* Read C2, C3 on `docs/queue/DEFECT-HUNT/page.md` and m1, m2 in `docs/queue/DEFECT-HUNT-REVIEW/findings.md`; read the diff against `claude/release-v0` `aa8e4958e`.
* Rerun: each test against the tip (fix files reverted), against the fix, and against own mutants of each fix (one part at a time).
* Compare the two tests with `claude/defect-hunt` `6719c6f9c` (only the gate removed, plus the named rename).
* Look for the simpler form; check the suspicion the fix row left (late level picture after withheld whole).
* Client suites the gate lists, comment budget; gate where the container can run it, skipped steps named.
* End "ready to merge: branch, commit" or append fix rows (rule: the review fix loop). Not merged (the row says so).

## Resume

2026-12-22 03:32 UTC: 03:45 UTC: suites green on 29f66f1fc; both tests fail on reverted fixes; mutants redone (C3 repaint-on-k survives: test repaints itself); fix row's suspicion reproduced (late level picture after a failed whole is painted) -> B1. Next: gate --quick --brief, findings.md, fix rows.
2026-12-22 03:30 UTC: claimed. Next: the brief.

## Result

Blocked on one blocker; fix rows appended. Reviewed `claude/client-defects-fix` `29f66f1fc` (PR 621, draft, into `claude/release-v0` `aa8e4958e`); not merged: `docs/queue/CLIENT-DEFECTS-FIX-REVIEW/findings.md`.
* C2 closed: the test fails on the tip (`"lost":false`) and on two mutants; m2's form used; `lost = true` is equivalent unless `resuming` rejects (theory).
* C3 closed for the hunt's order: the test fails on the tip and on four of five mutants; the two tests are `6719c6f9c`'s, ungated; nothing else changed.
* **B1**: a level picture arriving after its whole checked false is still painted, no NOT EXACT (reproduced by a probe test, measured); one-line fix in `take` tried here, suite 79/79.
* m1: the controller's own repaint is untested (the `k === current` mutant survives). m2: no full gate has run on this change.
Fixtures and limits: node 22.24.0 in a cloud container with no WASM toolchain, unit suites with stand-in decoders and transport; `gate.sh --quick` stops at the missing WASM build (not installed, procedure step 6); 3 suites fail on the tip too for the same reason; no browser, no phone.
Next: CLIENT-DEFECTS-FIX-2, then its review.
For the owner: the two viewer fixes are right, but one of them has a gap. If the quick preview of a slice arrives after its full frame has already failed its exactness check, the blurry preview is still shown without saying it is not exact. A one-line fix exists and is queued; the fixes merge after that is reviewed.
