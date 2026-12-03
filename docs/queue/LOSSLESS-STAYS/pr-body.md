LOSSLESS-STAYS (`claude/work-ledger:docs/queue-2026-11-30.md`, Amendment 13): **a slice asked lossless once is shown lossless from then on.** Draft, from `claude/eval-release` `c5b811b9b`. **Not to merge**: LOSSLESS-STAYS-REVIEW first, then the owner's word.

## What changes

* **The rule** is written first, in `client/README.md` §Optimal quality, exact on request, and in `docs/client/design.md` (§Rules corrected in place, a §Decided row).
* **One picture a slice.** Once its exact frame's digest matched, it takes the slice's place in the frame store, in the same memory window; the view frame is let go. The view series is not asked for that slice again (`FrameStore.exactSlices`), and a view frame of it that comes anyway with its group is not kept (`Controller.take`).
* **Near it again**, its exact frame is decoded ahead like any neighbour: the nearest exact slice in the want's decoded part that is not held, one at a time (the exact series has one decoder), from the exact series' downloader, which reads it from the device's cache.
* **Leaving does not cancel an ask**: the slice is exact on return. A lost ask is still asked once more.
* **A failed check or a refused ask** shows the view, the red label and the button; the view is wanted again.
* **The button** shows only on the view and on a failed check. `View.optimal`, the worker's `optimal` and `Controller.showOptimal` are gone; nothing else used them.
* `lab/phone/runner.js` no longer presses twice: it checks that no button is left on the lossless slice. `claude/device-round-3:lab/devices/release-page.js`'s `losslessTwice` waits for the button on its second press, which no longer shows: named, not changed there.

## The cost, derived (`docs/client/evidence/a-slice-asked-exact.md`)

One exact decoder clears 7–14 exact slices a second on the phone (70–144 ms each: the phone's measured view decode divided by the cloud's measured view-to-HTJ2K ratio; no band claimed). Exact slices already held cost nothing. Coming back to exact slices that are not held, it keeps up with every run at 9.4 a second on a cool phone and runs of up to 21 on a warm one; at 25 a second, runs of 2 to 8. Past that a slice is not ready, the last picture stays; the hand's slice waits at most 140–290 ms. More than one decoder is called for only by a fast scroll over long runs of exact slices: stated, not built.

**Left out:** a reopened series shown exact from the start (the cache lists every exact frame it holds, not the ones asked, so it needs a record of the slices asked: new stored state). Dropping the view's coded bytes of an exact slice in single frames would save 0.07–0.22 of its exact bytes on the device.

## Tested

* `client/view/controller.test.mjs` 63/63: past the window and back, single frames and groups of 8; a group's view frame arriving while the exact one is on its way; left in flight; failed, then asked again; a check failing on the way back; two exact slices side by side, nearest first; every held slice exact within the memory window. Eleven mutants, each killed (keeping the view frame, asking the view again, no ask ahead, the farthest first, two asks at once, the frame held beside the store (the suite never finishes), a failed slice kept exact (the suite never finishes), its view not wanted again, a leave cancelling the ask, the hold not trimmed, lossless on any `exact === true` frame).
* `client/viewer/demo-check.mjs`: after *✓ Lossless*, no button, a step away and back paints the exact frame again (HTJ2K route) and the label runs to *✓ Lossless*; with a wrong digest it runs to the failed label again. **Fixture:** a synthetic 24-frame 320×256 10-bit volume made here (`lab/av1/tools/ingest_coded.py`, Q 8, G 1 and G 8), headless Chromium, SwiftShader, one container: it passes both views at G 1 and G 8, and fails 7 checks on `c5b811b9b`. No real study, no phone.
* Conflicts: none in text with `claude/memory-churn` or `claude/window-strip`, whose merged trees pass the controller, view and screen tests; one line with `claude/visit-report` (PR 483), the button's click, which there counts presses and calls `view.optimal()`.

## Gate

`scripts/gate.sh` whole on `78dd35abe`: **GATE OK in 466 s**, the decoders rebuilt to the committed bytes under Docker and the absence checks run. Skipped by name, for what this container lacks: DICOM to .sbnd and the DICOM reader's tests (pydicom does not import here), the native painter and window checks (no Mesa lavapipe, Xvfb), the stacks end to end and the viewer's cross-codec arm and Firefox (no fetched sets, no GL display), the web host's check (no nginx).
