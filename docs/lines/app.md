# App

Last verified 2026-12-23. **Work state: documents only.** The design and its evidence:
[`../app/README.md`](../app/README.md).

## Goal

The reader's viewer in a phone app on Android and Apple devices, going on across a network change, frames exact, no
slower than the browser's viewer, the least new code to keep, the browser a way back.

## In flight

* **The ways, from zero** (2026-12-23): [`../app/evidence/ways-into-an-app.md`](../app/evidence/ways-into-an-app.md),
  `claude/app-options` from `claude/app-frameworks`, draft PR; its blind review next, with an advocate each for the
  web view, React Native and full Rust.

## Owed

* Behaviour trials on the Android emulator and the iOS simulator, as the evidence's §6 fixes them: the page kept with
  no socket (the app's scheme, Android's messages and shared memory, Android's HTTP/3 `fetch` with no native part);
  React Native with our planner on Hermes over our Rust; the browser's viewer with frames held ahead.
* The owner's choices: [`../app/README.md`](../app/README.md) §Open.
