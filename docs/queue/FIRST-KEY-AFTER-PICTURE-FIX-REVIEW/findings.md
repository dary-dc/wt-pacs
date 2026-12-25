# FIRST-KEY-AFTER-PICTURE-FIX-REVIEW: findings

Reviewed 2026-12-25 at `claude/release-v0` `9c7399ff8`, blind (this session wrote none of PR 862 nor the fix row).
The fix row changed no code: the brief's plan (1) was already merged by PR 862 (`1e6d1208e`; `fbfd41b60`, `d79d43cea`).

## Claims rerun (measured; behaviour only)

Fixtures: this container's Chromium headless through Playwright, SwiftShader; an 8-slice series of the 16-bit grey test
frame (`client/contract/frames/grey-16.j2c`); a local `series-server` held with SIGSTOP; default and on-demand presets.
Not a phone, not a simulator, no time quoted.

* `client/viewer/early-key-check.mjs` at `9c7399ff8`: passes.
* Mutant 1, `await connectView()` and the pairing block moved back above the controls: fails in both presets, "1 / 8" left
  at "1 / 8" (the kit's symptom).
* Mutant 2, `showFrame(0)` in place of `showFrame(view.current)`: fails on-demand only, the early step undone at settle.
  So each of the two commits is guarded by the test.
* `client/viewer/run_check.sh` not run here (the decoder vendor is absent and fetching it is not this row's); CI's gate
  on `e5fff3c49` (PR 862's head) is green: gate (product, native, lab), deploy, both images.

## The brief's question: does a control added earlier act before the view can take it?

Read: every control registered above the awaits posts to the view worker, whose `Controller` exists from the `start`
message posted in `View`'s constructor, so a message sent before the dial queues behind it. Guards in place: the
lossless button is `hidden` until `exactOnView` succeeds (and `l` checks `hidden`); a mouse or finger window drag
starts only when `shown?.i === view.current`, so not before a picture. Pose, zoom, resize post state the worker keeps.

Measured with `before-connect.mjs` here (same fixtures; server stopped before the page loads, so no cache and no
picture; one key at "1 / 8 · …" with the slider still hidden, then the server continued): ArrowRight ends at 2 / 8,
End at 8 / 8, Space starts cine (❚❚) that plays once frames arrive, in both presets; no page error in any of the six.
A control used before the view can paint is taken and kept, not lost and not misapplied.

## Verdict

No blocker, nothing outside the brief changed (PR 862 touches `viewer.js`, the check, `run_check.sh`, one Rules line of
`docs/client/design.md`, the client line doc), and the move is the simplest form. Ready to merge: `claude/release-v0`,
`1e6d1208e` (already merged, PR 862).

* m1 (owed, not a defect of the product): the brief's third check, the iPhone kit's rows without the 2 s wait, still
  needs `claude/release-v0` in the kit's branches; it is that line's next merge, not a fix row.
* m2 (minor): touch pinch and pan before the first picture were read, not run.
