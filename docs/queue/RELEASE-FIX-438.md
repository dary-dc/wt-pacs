state: done
started: 2026-12-01 16:07 UTC
heartbeat: 2026-12-01 17:12 UTC
by: q7TBce9P
outputs: claude/failed-frame-withheld-release 48bbd2faa (merge 554011c80), draft PR 452 into claude/eval-release; comment on PR 438
## Resume
Done. Next by the queue: RELEASE-FIXES-REVIEW reviews PR 452 with the other RELEASE-* PRs.
## Result
PR 438 (a refused frame withheld, the canvas cleared in its place; a lost ask asked once more) merged up to
claude/eval-release 1fdb51eb7 on claude/failed-frame-withheld-release (554011c80): controller.js, viewer.js and
docs/lines/client.md conflicted, resolved to the release's side plus PR 438's #lostOnce and `f && asPainted`.
Tests (measured, node): client/view, transport, viewer, paint/voi all pass; 5 mutants of the merged code killed.
Timing (measured, node step bench, ABBA against the parent, docs/queue/RELEASE-FIX-438/): worker-view step a tie
(0.96-1.02, A/A 0.97); page-view step +0.04 us (median ratio 1.08 of ~0.5 us, A/A 0.95-1.02), one Map lookup;
derived: under 0.01 % of a 1 ms paint. No browser cell timed or run of a withheld frame (named untested).
Gate --quick green (733 s), skips named in PR 452; three absence checks by hand OK. Draft PR 452; PR 438 told.
CI: gate OK, the job red on the base's unlisted skip (the pair's invariants), RELEASE-FIX-CI's; said on PR 452.
Fixtures: node rigs with fake client/transport, no-op paint; 4-core cloud container.
For the owner: a frame that cannot be delivered now shows as blank instead of the previous slice under the new
number, and is not asked again on every step; a frame lost to a dropped connection is asked once more first.
This PR moves that reviewed fix onto the release; the normal path costs one lookup a step, invisible in use.
