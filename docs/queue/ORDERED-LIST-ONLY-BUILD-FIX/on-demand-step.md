# ORDERED-LIST-ONLY-BUILD-FIX: the on-demand step that never lands (found, not fixed)

2026-12-31. Found when CI's `gate (product)` first ran past its WASM prerequisite on `claude/ordered-list-only`
(run 53037755051, job `gate (product)`): `client/viewer/run_check.sh`, `check.mjs --client ts --preset on-demand`,
"FAIL: series (htj2k): no result in 120 s". Labels: **checked** (run here), **read** (code).

* **Rate (checked, this container, headless Chromium, the gate's 3-frame grey series):** 2 of 6, 2 of 8 and 2 of 10
  runs with this fix's page; 3 of 14 with the page at `443468ed25` (the build, before this fix). The fix did not bring it.
* **What happens (checked, the downloader's lists logged on one failing run):** the dial carries `[0,0]`; the check's
  `stepsOnDemand` steps to 1, 1 and 2 in one turn; the page sends `want [[1,1]]` then `want [[2,2]]` in the same
  millisecond; 2 lands, 1 never does, and `controller.show(1)` waits for ever, so the page gives no result.
* **Why (read):** on demand, a step is a want of the one frame; a newer list replaces the last whole on arrival
  (`newest_list.rs` `arrive`), so a frame the loop had not yet marked written when the next list came is not served,
  and the page's `sendList` drops it from `wanted`. When the loop marks 1 before `[2,2]` arrives, it lands: the race.
* **What it breaks (read):** `check.mjs` judges "a replaced want keeps the frame it asked" (`r.raced === "both kept"`,
  `docs/client/evidence/frame-store-owner.md` §3, *Built*), a decided property the lists-only page no longer has.
* **Options (theory, not built):** the page keeps a stepped-to frame named until it lands (as `named` does for an ask);
  or the controller's `show` settles a frame let go; or the property is retired for lists only. Which is the design's
  call, not this row's.

Fixtures and limits: one container, loopback, headless Chromium with SwiftShader, the gate's 3-frame series; nothing
timed; the server at this fix's commit (its B1 change touches the opening ask only, `[0,0]` here, in range).

## The second red step: the strip check over *wider*

The rerun of the same jobs (run 53037755051, attempt 2) passed every `check.mjs` arm over `ts` and `wasm` (cine and on
demand) and then failed `check.mjs --strip --preset wider`: `stripOnAPhone` times out (30 s) waiting for the strip's
title. **Checked** here too (the same TimeoutError). **Read:** the page refuses any preset with a keep part at its
start on this branch (`downloader.js`, "refused: a keep part is not offered with lists only"), and *wider* has one, so
this arm cannot pass on the build as it stands; `run_check.sh` still runs it. Dropping the arm is not this row's to do
(it would take a test out of the gate); keeping *wider* refused is the build's brief. For the owner or the review.
