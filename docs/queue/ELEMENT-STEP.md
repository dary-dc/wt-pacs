state: done
started: 2026-12-06 08:46 UTC
heartbeat: 2026-12-06 09:15 UTC
by: bEJho6vt
outputs: claude/us-element 9181bf918: docs/video-containers/evidence/element-step.md (protocol 441ff0f4e, results), lab/element/ (clip.py, step.html, step.mjs, step_summary.py, rows/element-step-2026-12-06/); ELEMENT-STEP-REVIEW appended; no PR (none asked)
## Resume
Done. Protocol 441ff0f4e (before any run); probe edd0171a6; first campaign 5d271fe8e (random seeks degenerate, kept for the record); fixed campaign d37fa9ab7; results 9181bf918. Gate steps the change can move run green (comment budget, links, personal paths); the full gate not run: lab/element is new and nothing imports it. Next: ELEMENT-STEP-REVIEW.
## Result
Measured, headless Chromium 158 and Firefox 155 (Playwright builds), software decode, one 4-core container; fixture one synthetic numbered clip, 552 x 420, 64 frames, 32 fps, AV1 4:2:0 in fMP4 through MSE, G 1, 8, 16; 6 rounds a browser, Williams order, 382 moves an open.
1. Frame-exact: yes. 0 wrong, 0 unread of 13 752 steps and seeks, both rules (the frame's start time, its middle); 1 ms early reads the frame before (mutant), so no snapping.
2. Cost (*corrected 2026-12-06 by ELEMENT-STEP-FIX: by §1's rule Firefox's G 16 forward and back steps differ from G 1, +0.67 and +0.70 ms; every Chromium cell, Firefox G 8 and G 16 random do not; it read "no G differs"*): by the pre-registered measure (time to the frame callback) one rendering period, about 15 ms. The decode shows in the time to `seeked`, rising with G (Chromium 4.9/7.1/11.4 ms, Firefox 7/10/13 ms) and at G 16 about 1 in 5 moves waits a second period (19.5 % and 18.6 %, against under 2.1 % at G 1 and 8).
3. Forward steps cost what back steps cost: both engines decode from the key frame on every step (derived).
4. The loop's wrap: not seamless by the rule (frames unseen), but no worse than inside a loop: the gap across the wrap matches the gaps inside it; the unseen frames are the headless page's callback cadence. Dropped by the counter: 0 to 3 an open.
Deviations declared in §2: the random-seek generator overflowed (found by a mutant; the whole campaign re-run); Firefox's mediaTime does not name the frame (pixels used, as the protocol says); a remux needed for Chromium's MSE.
Scope: nothing about a phone, hardware decode, a real clip or a real display.

For the owner: the browser's own video player, paused on an AV1 clip, shows exactly the frame a reader steps to, in Chromium and Firefox, every one of 13 752 tries on a numbered test clip, even when the time asked falls exactly on a frame's edge. A step costs mostly the wait for the next screen refresh; behind it each browser re-decodes from the last key frame on every step, forward too, so with a key frame every 16 frames about one step in five takes a second refresh, and with one every 8 almost none. The loop's jump back to the start costs nothing extra we could see. This was software decoding on a server; the phone's player is the next measurement (protocol B).
