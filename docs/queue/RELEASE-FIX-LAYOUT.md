state: done
started: 2026-12-01 16:46 UTC
heartbeat: 2026-12-01 17:12 UTC
by: XvvSbqY6
outputs: `claude/release-fix-layout` `1bf49c180`, draft PR 454 into `claude/eval-release`
## Resume
Done. Test, fix and three mutants `820e9b3e2`; docs `1bf49c180`; timed (`RELEASE-FIX-LAYOUT/route-bench.*`); gate full,
exit 0, 11 named skips (`RELEASE-FIX-LAYOUT/gate.txt`); draft PR 454. Next: RELEASE-FIXES-REVIEW.
## Result
* A frame inside an AV1 group has no sequence header; `layouts()` read it as `g8` whatever its keyframe (`c8`), so on
  Firefox (refuses `g8`, passes `c8`) every inter frame of an 8-bit colour group left its keyframe's decoder and failed
  by name. Fix: `av1.js` keeps the last keyframe's layouts and routes the group's frames by them.
* Test first (fails on `1fdb51eb7`, both directions), three mutants each fail; one old test given its own keyframe.
* Timed interleaved (measured): routing cost fix ÷ parent 0.980 [0.820-1.045], 12 ABBA rounds, a tie. No timed cell's
  route changes on Chromium (derived).
* Fixtures and limits: `g8x20` only (synthetic 8-bit 4:4:4, G = 8); node with stub decoders, one 4-vCPU container;
  not run in Firefox.
* For the owner: only keyframes say what format a group is; the frames after a colour keyframe were taken for grey,
  and Firefox, refusing grey, sent them to a decoder that never saw their keyframe. Now they follow their keyframe.
  No cost, the grey DBT view unchanged. No owner decision.
* CI on PR 454: `deploy` green; `gate` red only on the workflow's skip list (`SKIPPED the pair's invariants: no writer
  to hold them against`), the same line that fails the base `1fdb51eb7` (job 140386786991): RELEASE-FIX-CI's, not this PR's.
