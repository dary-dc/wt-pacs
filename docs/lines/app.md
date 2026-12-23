# App

Last verified 2026-12-23 (after the review fix). **Work state: documents only.** The design and its evidence:
[`../app/README.md`](../app/README.md).

## Goal

The reader's viewer in a phone app on Android and Apple devices, going on across a network change, frames exact, no
slower than the browser's viewer, the least new code to keep, the browser a way back.

## In flight

* **The ways, from zero** (2026-12-23): [`../app/evidence/ways-into-an-app.md`](../app/evidence/ways-into-an-app.md),
  `claude/app-options` from `claude/app-frameworks`, draft PR 707; reviewed blind, four blockers, corrected in place
  2026-12-23 (its §7); the fix's own blind review next.

## Owed

* Behaviour trials on the Android emulator and the iOS simulator, as the evidence's §6 fixes them: the page kept
  (the shipped client on its own WebTransport, the app's scheme, Android's messages and shared memory, Android's HTTP/3
  `fetch`); React Native with our downloader on Hermes over our Rust; the browser's viewer with frames held ahead;
  Flutter and Compose; .NET MAUI and full Rust named, not planned.
* The owner's choices: [`../app/README.md`](../app/README.md) §Open.
