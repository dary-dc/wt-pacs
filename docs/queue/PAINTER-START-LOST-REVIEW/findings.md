# PAINTER-START-LOST-REVIEW: findings (2026-12-24)

Blind review of `claude/painter-start-lost` at `7145610c8` (PR 797, into `claude/release-v0` at `8d8f81d40`, its parent).

## Checked

* **The change is plan (1), nothing more.** `start` in `client/paint/paint-worker.js` gains `if (gl.isContextLost())`, after the
  `!gl` check and before `prepare()` and the limits are read, setting `lost` to "the WebGL2 context was lost", the words the
  `webglcontextlost` listener uses. Other files: the new test, its `gate.sh` line, one README sentence, the line doc. Nothing else.
* **The claim, rerun** (measured, Node 22.24.0, stub contexts, no browser, no GPU): `node client/paint/paint-worker.test.mjs`
  prints "paint-worker: 2 passed".
* **The mutants, redone:** the check removed fails it with "gl.getParameter(...) is not iterable (cannot read property null)",
  Node's form of the seen TypeError; the check inverted (`!gl.isContextLost()`) fails it too.
* **The simpler form:** (1) is the brief's simplest; nothing simpler gives the true reason. The product's caller
  (`client/view/view-worker.js` `startPainter`) already sends a thrown start's message as `renderer: {error}` and `failed`.
* Comment budget ok; `docs/lines/client.md` 12 281 bytes (limit 12 288); the branch's base is `claude/release-v0`'s tip, so its
  tip is the merged tree. CI's gate on it: see the status file's Result (pushed to `claude/release-painter-start-lost`).

## M1 (major, pre-existing, not a blocker): a context lost at start and restored later paints nothing, for a false reason

`start` registers the `webglcontextrestored` listener before `getContext`, and that listener runs `prepare()` only; `largest`
(the texture and viewport limit) is read once, in `start`, after the point where a lost context now throws. So after a loss at
start and a restore, every paint of a frame fails with "a W × H frame is over this GPU's largest texture, 0 pixels a side", and
`view-worker.js`'s `restored` asks for that repaint. Shown (behaviour, Node stubs) by `restore-probe.mjs` here, on the tip and on
`claude/release-v0`: the same message on both, so this change does not cause it; before it the start failed one line later,
after `prepare()`, with `largest` equally 0. Whether Safari restores a context lost before the first paint is not measured
(theory: the WebGL spec lets a context be restored when its lost event's default was prevented, which the listener does).
Action: PAINTER-RESTORED-LIMITS and its review, appended to the queue file: the limits read in `prepare()`, which start and restore both run.

## Minor

* m1: the line doc's shortening drops the year from dates (`2026-11-14` → `11-14`); readable in its context, no fix row.

ready to merge: claude/painter-start-lost, 7145610c8
