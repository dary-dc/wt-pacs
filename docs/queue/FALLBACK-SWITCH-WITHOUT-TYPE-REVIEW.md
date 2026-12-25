state: done
started: 2026-12-25 21:23 UTC
heartbeat: 2026-12-25 21:36 UTC
by: 695ZZofo
outputs: docs/queue/FALLBACK-SWITCH-WITHOUT-TYPE-REVIEW/findings.md on claude/work-ledger 37c2a8fbb; fix row appended

## Resume

2026-12-25 21:29 UTC: Claimed; read brief, diff 6ed4935fe vs release f238db911. New test fails 2 on release (as claimed). Finding: on this 4-core host the branch's downloader suite fails 3 (a world left a decoder owing a frame): release's suite leaks 19 decoder deadlines (aLateAckKeepsTheGroupsReference, aGroupBrokenMidwayIsDecodedAgainOnce, ...) masked by exiting before 10 s; the new test lengthens it past the first. Next: mutants, Chromium scope of check/online, evidence doc, findings.
2026-12-25 21:23 UTC: claimed. Next: the brief.

## Result

Done 2026-12-25, blind review of `claude/fallback-switch-without-type` `6ed4935fe` (PR 924). Not ready to merge: one blocker.
The change is right by its brief: the new test fails 2 checks (`online`, `check`: quic,tcp) on release `f238db911`'s downloader; 5 mutants redone, each fails; the 18 WebKit rows recomputed match the Result (`return` 2 sessions 6/6, `quiet` and `return-release` 1 in 6/6); protocol `6ab0d7884` before both runs; the workflow per §CI machines; nothing outside the brief changed; no simpler form found.
B1 (*measured*, a 4-core container): the branch's downloader suite failed 5 of 6 runs here (merged onto the release 1 of 4, release 0 of 5), 3 checks "a world left a decoder owing a frame". The release already leaves 19 decode deadlines (10 s) armed and passes only by exiting first; the new test pushes the exit past the first. CI's gate on `6ed4935fe` was green (a faster runner). Fix row FALLBACK-SWITCH-WITHOUT-TYPE-FIX and its review appended.
Minors m1 to m4 (unreported WebGL2 context loss in 18/18 rows, a §C pointer, the stale "CI did not run", the Chromium side untested): `docs/queue/FALLBACK-SWITCH-WITHOUT-TYPE-REVIEW/findings.md`.
Line doc left to the fix row (the branch is not this row's).
In plain words: the Safari change does what it says, tested and seen in real Safari. But the test file has old tests that leave timers running, and adding a test made the whole file slow enough on some machines for those timers to go off and fail the check. Those old tests need cleaning before this merges.
Owner: nothing to decide.
