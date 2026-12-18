state: done
started: 2026-12-18 18:19 UTC
heartbeat: 2026-12-18 18:24 UTC
by: EPUTkmmi
outputs: claude/window-share, 62c3aca8d, PR 573

## Resume

2026-12-18 18:22 UTC: 62c3aca8d pushed (fix 252555ac9 + line doc). Gate here stops at the WASM prerequisite (no wasm-pack; not installed by rule); view tests and comment budget pass locally. Next: read CI on 62c3aca8d, then ledger.py done.
2026-12-18 18:21 UTC: 252555ac9 on claude/window-share: B1 fixed (turn = one frame against), test g1/g8/wrap, mutated, trace re-recorded, m1 in ask-model §15. Next: gate (scripts/gate.sh --brief --log /tmp/wt-ledger/docs/queue/WINDOW-SHARE-FIX/gate.log), line doc, done.
2026-12-18 18:19 UTC: claimed. Next: the brief.

## Result

B1 closed on claude/window-share (252555ac9, line doc 62c3aca8d; draft PR 573 into claude/release-v0, not merged).
The fix (Controller.show): a turn is a step of exactly one frame against the last; a longer step against the direction (the slider, Home, the cine loop's wrap) is no turn, so its want is around the new frame at once, as the release's is. The direction rule, the share and the timed rule are unchanged.
Checked: a new unit test (a forward run, then a jump back, the want at the jump and at the next step around the new frame) at g 1, at g 8 and over the wrap; two mutants, each caught (any step against the last a turn; a jump setting the direction), in lab/view-dk/mutants.txt. The presets trace test's model takes the same rule; lab/view-dk/trace-presets.txt re-recorded (its far jumps now ask around the new frame, where it kept 15..1 before: B1 itself).
Derived, not timed: no timed cell jumps (fixtures as the row's, node 22 replay of the controller only).
m1 closed: the blocked leg's decision (a tie) in docs/client/evidence/ask-model.md §15; design.md's line and the glossary's want order say the one-frame turn and that a jump is none.
Not run here: scripts/gate.sh stops at its prerequisite step (the WASM client's build needs wasm-pack, absent in this container; a worker installs nothing). Run instead: every client/view test (controller 77/77, presets 5/5, view, view worker, clock) and the comment budget, all pass. The gate's CI does not run on this branch or on PRs into claude/release-v0, so it is first read on the review's merge push. Gate log: docs/queue/WINDOW-SHARE-FIX/gate.log.
For the owner, in plain words: after scrolling one way, dragging the slider back (or the cine loop wrapping to the start) used to keep the old place's pictures first for two steps, so the new place waited on the network; now it asks for the new place at once, as the release does. Nothing timed changes. Next: WINDOW-SHARE-FIX-REVIEW.
