state: done
started: 2026-12-03 20:26 UTC
heartbeat: 2026-12-03 21:12 UTC
by: xMAwhUzc
outputs: claude/lossless-stays 78dd35abe (from claude/eval-release c5b811b9b), draft PR 484 into claude/eval-release, not to merge; body pr-body.md here; mut.sh (the mutants) and mkset.py (the synthetic set) here
## Result
1. The rule first: client/README.md §Optimal quality, exact on request; docs/client/design.md §Rules corrected in place, a §Decided row.
2. Built: a slice's checked exact frame takes its place in the frame store (same memory window), its view frame let go; the view is never asked for it again and a group's view frame of it is not kept; near it again its exact frame is decoded ahead, one at a time, nearest first. Leaving does not cancel an ask. A failed check shows the view, red label and button. No button back: optimal()/showOptimal removed.
3. Tests: controller 63/63, the brief's six cases plus a check failing on the way back; 11 mutants killed (2 by the suite never finishing).
4. Browser: demo-check.mjs steps away and back after Lossless; passes at G 1 and G 8, fails 7 checks on c5b811b9b. Fixture: a synthetic 24-frame 320x256 10-bit volume (mkset.py), Q 8, headless Chromium on SwiftShader, one container; no real study, no phone.
5. Cost, derived (docs/client/evidence/a-slice-asked-exact.md): one exact decoder, 7-14 slices/s on the phone (70-144 ms, a cloud ratio carried to a phone). Held exact slices cost nothing. Not held: at 9.4/s every run (cool) or up to 21 (warm); at 25/s runs of 2-8; past that the last picture stays, the hand's slice waits at most 140-290 ms. A second decoder only for fast scrolls over long runs: said, not built.
6. Left out: a reopened series shown exact from the start (needs a record of the slices asked: new stored state). Dropping the view's bytes of an exact slice at G 1 would save 0.07-0.22 of its exact bytes.
7. Conflicts: none in text with claude/memory-churn or claude/window-strip (their merged trees pass the client tests); one line with claude/visit-report (PR 483), the button's click. claude/device-round-3:lab/devices/release-page.js losslessTwice is named, not changed; lab/phone/runner.js updated. lab/phone/runner.test.mjs's levers test fails on the parent too (not this row's).
8. Gate whole on 78dd35abe: GATE OK in 466 s; 7 steps skipped for what the container lacks, named in the PR body.

For the owner: before this, pressing lossless swapped in the exact picture only while you stayed on that slice; step off and back and you saw the AV1 view again, and the button offered to go back to it. Now a slice you asked lossless is lossless for good: its exact picture replaces the AV1 one in the same memory, so asking costs no extra memory, and the AV1 picture of that slice is never fetched or shown again. If you scroll far away and the exact picture is dropped to make room, coming back decodes it again from the copy already on the device, not from the network. The one limit is speed: there is one decoder for exact pictures, and on the phone each takes about 70-140 ms (estimated, not measured on a phone). At a normal reading pace that keeps up; in a very fast scroll back over many lossless slices in a row, the screen can hold the previous slice for a moment until the exact one is ready, never showing the AV1 version instead. Nothing is merged: the review comes next, then your word.
## Resume
Done. LOSSLESS-STAYS-REVIEW is next (a session that did not write it; this session's token is xMAwhUzc).
