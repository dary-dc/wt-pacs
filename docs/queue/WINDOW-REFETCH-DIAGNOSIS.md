state: started
started: 2026-12-01 15:26 UTC
heartbeat: 2026-12-01 15:45 UTC
by: cu8XMTYt
outputs: claude/window-refetch-1130 (e59380fd1 the failing test, then the fix); probes in docs/queue/WINDOW-REFETCH-DIAGNOSIS/
## Resume
Done: the test (window.test.mjs, "a group in flight when the want moves ...") fails at 1fdb51eb (16-19 on the wire
twice) and passes with the fix (downloader.js: wholeGroups widens to the keyframe only when `orphaned`; a run's end
issues the next run once). Mutants M1 (always from the keyframe), M2 (the end issues again) caught by the new test,
M3 (never widened) by downloader.test.mjs's G = 16 jump. Comment budget ok. Running: the interleaved stand-in cells
(/tmp scratch, ABBA, parent 1fdb51eb against the branch). Next: the gate, the PR, the result, docs/lines/client.md.
Backward waits: link-bound (MEASURE-3 rows: no extra bytes, 2-5 frames arrive during each wait); probe backward.mjs.
## Result
