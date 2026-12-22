state: done
started: 2026-12-22 19:42 UTC
heartbeat: 2026-12-22 19:44 UTC
by: Swr6rreV
outputs: review of claude/mended-frame-test 2f5319713, PR 660; docs/queue/MENDED-FRAME-TEST-REVIEW/findings.md

## Resume

2026-12-22 19:42 UTC: 19:52 UTC: 8 mutants rerun at 2f5319713 (7 fail the test, 1 outside the claim survives); next: client tests, comment budget, gate --brief, findings
2026-12-22 19:42 UTC: claimed. Next: the brief.

## Result

Done 12-22, no blocker. Ready to merge: `claude/mended-frame-test`, `2f5319713` (PR 660, draft into `claude/release-v0`, not merged).
Measured (this container, Node 22.24, the test alone): the unchanged code passes; the brief's mutant (the first route's samples
returned as exact) and six others of `checked` (exact flipped, `mismatchOn` dropped, avoided route not passed, a second miss as
exact, the second route out of the reason, the first picture with `mismatchOn` kept) each fail the new test.
The doc comment's claim is checked clause by clause; only the test file and the line doc changed; the loader-hook stub follows
the file's earlier block, and nothing simpler was found. All 28 client tests pass; comment budget ok.
Not run: `scripts/gate.sh --brief` stops at prerequisites (WASM client unbuilt here; log in `docs/queue/MENDED-FRAME-TEST-REVIEW/gate.log`);
no CI ran on the branch. The merge into `claude/release-v0` is conflict-free and runs the gate on its push.
n1, no action: which picture a double miss carries is untested, but such a frame is never shown as exact
(`docs/queue/MENDED-FRAME-TEST-REVIEW/findings.md`).
For the owner: the new test really does catch the bug it was written for, and six other ways of breaking the same code.
It changes no product code. It can be merged.
