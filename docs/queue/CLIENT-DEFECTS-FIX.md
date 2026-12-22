state: done
started: 2026-12-22 03:23 UTC
heartbeat: 2026-12-22 03:28 UTC
by: 43jBKtFZ
outputs: claude/client-defects-fix, 29f66f1fc, PR 621

## Resume

2026-12-22 03:27 UTC: C2 b03d38065, C3 5fe5a50cc, line doc 29f66f1fc, draft PR 621; next: read CI on 29f66f1fc, then ledger.py done
2026-12-22 03:25 UTC: C2 b03d38065, C3 5fe5a50cc pushed, each test red on tip and on its mutants; next: scripts/gate.sh --brief, line doc, draft PR into claude/release-v0
2026-12-22 03:24 UTC: C2 done b03d38065 (test fails on tip, passes with fix); next C3 in client/view/controller.js #failedCheck, test from 6719c6f9c, then gate, line doc, PR
2026-12-22 03:23 UTC: claimed. Next: the brief.

## Result

C2 and C3 of `docs/queue/DEFECT-HUNT/page.md` closed on `claude/client-defects-fix` `29f66f1fc` (from `claude/release-v0` `aa8e4958e`), draft PR 621 into `claude/release-v0`.
* C2 (`b03d38065`): `toWire` fails a frame whose re-dial failed with `lost = err instanceof DialError` (review m2's form). Test `aLostDecodeWhoseRedialFailsIsLost`, from `6719c6f9c`, ungated; its module key renamed (the original name collided with an existing test's import, which made it throw, not fail).
* C3 (`5fe5a50cc`): `#failedCheck` on a whole k != k % n drops slice i's level picture, withholds it and adds it to `#failedChecks` (review m1's form). Test "a level series' whole checked false clears its slice", from `6719c6f9c`.
Checked (measured, this container, node 22): each test fails on the tip and on its reverted fix; C3's three parts mutated one at a time, each fails the test; the 27 client suites the gate lists pass; comment budget ok.
Not run here: the full gate (no WASM toolchain, and the procedure forbids installing one), so the type-check did not run and the downloader's cache tests skip (no built xxh3); gate.yml does not run on this branch, so the review's merged-tree gate is the first full run. Log: `docs/queue/CLIENT-DEFECTS-FIX/gate.log`.
Suspicion, untested: a level picture of slice i arriving after its whole was withheld is still put and painted (`take` checks `store.has(whole)`, not `withheld`).
`docs/client/design.md` unchanged: the code now does what §Rules says. `docs/lines/client.md` notes the two fixes.
For the owner: two bugs in the viewer are fixed. When the network dropped while a frame was being decoded, that slice stayed black for the rest of the session; it is now asked again once the network returns. And in the quick-preview mode, a full frame that failed its exactness check left the blurry preview on screen without saying so; now the slice goes blank and says the frame was not exact. The full build check runs when the review merges it.
