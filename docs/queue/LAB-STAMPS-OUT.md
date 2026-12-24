state: done
started: 2026-12-24 04:58 UTC
heartbeat: 2026-12-24 05:16 UTC
by: pZrKGhDY
outputs: claude/lab-stamps-out, 609b3ab68, PR 805

## Resume

2026-12-24 05:01 UTC: 5b3e9576d on claude/lab-stamps-out: code, tests, mutations done. Next: line doc, gate (scripts/gate.sh --brief --log /tmp/wt-ledger/docs/queue/LAB-STAMPS-OUT/gate.log), draft PR into claude/release-v0, done.
2026-12-24 04:58 UTC: claimed. Next: the brief.

## Result

Done: draft PR 805 (`claude/lab-stamps-out` 609b3ab68 into `claude/release-v0`). The downloader stops reading `session.stats()` on every frame and stops carrying the start's stamps on the first frame. Both now ride its existing `telemetry` reply (`mediaReads`, read when asked; `boot`). Its readers read that reply instead: `controller.js` `ledger`, `view-worker.js` (unchanged), `lab/viewer/levers.js`, `lab/downloader-cost/page.js`. The evidence page `view-worker-start.md` was corrected in place.
Checked: `downloader.test.mjs` shows no dispatched frame carries `boot` or `mediaReads`, the fake session's `mediaReads` is read 0 times during the fill and once per ask, and the stamps arrive in order. Mutated: line 319 put back fails 3 checks; the first-frame carriage put back fails 1. Controller, levers, consumer, view and view-worker tests pass.
Not run: the whole gate. This container has no WASM client and none is installed by rule (`gate.log`); `gate.yml` does not run on this branch. `--quick --parts lab` is green (`gate-lab.log`). Comment budget ok; links at the base's count (3 unresolved).
Fixtures: Node fakes only. No browser and no timing; nothing measured.
Derived, not measured: `mediaReads` is now the count when the ledger asks, after the fill, not the highest count on any frame. The two are equal unless a media stream is read between the last frame and the ask.
For the owner, in plain words: the product used to do a little lab bookkeeping on every frame it downloaded. Now it does none, and the lab asks for the same numbers once, when it wants them. Readers see no change. No setting was added.
