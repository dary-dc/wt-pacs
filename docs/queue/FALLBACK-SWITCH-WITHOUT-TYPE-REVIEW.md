state: started
started: 2026-12-25 21:23 UTC
heartbeat: 2026-12-25 21:29 UTC
by: 695ZZofo
outputs: (none yet)

## Resume

2026-12-25 21:29 UTC: Claimed; read brief, diff 6ed4935fe vs release f238db911. New test fails 2 on release (as claimed). Finding: on this 4-core host the branch's downloader suite fails 3 (a world left a decoder owing a frame): release's suite leaks 19 decoder deadlines (aLateAckKeepsTheGroupsReference, aGroupBrokenMidwayIsDecodedAgainOnce, ...) masked by exiting before 10 s; the new test lengthens it past the first. Next: mutants, Chromium scope of check/online, evidence doc, findings.
2026-12-25 21:23 UTC: claimed. Next: the brief.

## Result
