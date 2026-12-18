# WINDOW-SHARE-FIX-REVIEW: findings (2026-12-18)

Blind review of PR 573 after its fix (`claude/window-share` 252555ac9 + 62c3aca8d over 1f31db5b9), by a session that wrote
neither WINDOW-SHARE nor WINDOW-SHARE-FIX. Merged `--no-ff` into `claude/release-v0` at 25a8a4f1b.

## B1 (WINDOW-SHARE-REVIEW): closed

*Derived, node 22.23.5, replayed on each tree's own `Controller.show()`/`want()` (`replay.mjs`, not a copy of `show()` as
`sim.mjs` was), 60 frames, no network: `replay.txt`.* Before the fix (1f31db5b9) / after (62c3aca8d):

* slider back, g 1, W 15, forward 20..26 then 5: the want at 5 is `5 22..35` / `1..15` (15 new frames at once); at 7, 13 new / 2.
* slider back, g 8, W 32, forward 40..43 then 3: `0..7 32..55` / `0..31`.
* the cine loop's wrap, g 1, 50..59 then 0: `0 45..58` / `0..14`.
* `ArrowLeft` at frame 0 (to 59), g 1: `1..14 59` / `45..59`: the same defect through the one-frame wrap, closed too.
* a one-frame rock (g 1) and a rock over a group boundary (g 8): unchanged, nothing fetched twice.

## Nothing else changed but m1

The diff is `Controller.show()` (a turn is a step of exactly one frame against the last), the test, the presets test's
model of the same rule, `trace-presets.txt` re-recorded (its changed wants are the trace's jumps), `mutants.txt`, and the
docs in step (`design.md`'s line, the glossary's *want order*, `ask-model.md` §15). m1 is closed: the Decision on the
blocked leg is in `ask-model.md` §15. The share, the direction rule and the timed rule are not touched.

## Tests

`controller.test.mjs` 77/77, `presets.test.mjs` 5/5, `window.test.mjs` no failure, on the branch and on the merged tree.
The builder's two mutants are recorded; the reviewer's own two (`mutants.txt`), each caught.

## Minor, no blocker

* o1 (observation, not a change asked): the step is not taken modulo n as the fix row's brief worded it, so the one-frame
  wrap of `ArrowLeft` at frame 0 reads as a jump with the opposite sign. Its want is right (around the new frame, above);
  the next step back is then read as a one-frame turn, whose held groups are that same new window. No frame is fetched
  twice in the replay.
* o2 (observation): a jump keeps the old direction and counts as one of the two agreeing steps, so one step after it in
  the jump's direction turns the window (the trace's 2 -> 54 -> 55). That is the direction rule as built before the fix,
  which the brief keeps.

## Merge

`docs/lines/release.md`: the known conflict, both sides kept (the release's bullet, with the branch's line on PR 573
folded into its last sentence), 12 278 bytes (limit 12 288). The local gate stops at its prerequisite (no WASM client
build here; nothing installed): `gate.log`. Run here instead on the merged tree: the view tests above, the comment
budget (ok), `scripts/check_links.py` (3 unresolved, the same 3 as on the release's tip). CI on 25a8a4f1b: see the Result.

Fixtures and limits: a 60-frame synthetic series, g 1 and g 8, windows 15 and 32, the controller alone in node; nothing timed
(no timed cell jumps), no browser, no network.
