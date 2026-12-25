state: done
started: 2026-12-25 16:42 UTC
heartbeat: 2026-12-25 16:45 UTC
by: Y8bUEMvt
outputs: none: fix already in claude/release-v0 at 1e6d1208e (PR 862); checked at 851d5130c

## Resume

2026-12-25 16:42 UTC: 16:50 UTC: found the fix already in claude/release-v0 (PR 862, 1e6d1208e; early-key-check.mjs in run_check.sh); the kit's branches lack it. Next: run early-key-check at 851d5130c, mutate the order back, then done with no code change
2026-12-25 16:42 UTC: claimed. Next: the brief.

## Result

Nothing to change: the brief's plan (1) is already in `claude/release-v0`. PR 862 (merged 12-25 07:17 at `1e6d1208e`, from `fbfd41b60` and `d79d43cea`) registers the keys, the wheel, the drags and the touch controls before `await connectView()` and `await pairing`. Its `client/viewer/early-key-check.mjs`, run by `client/viewer/run_check.sh`, is the test the brief asks for. The kit's simulator runs 51802372683 and 51806365930 ran `claude/iphone-cell-kit` on `claude/app-shell-phone-cell`, and neither branch contains `1e6d1208e` (checked with `git merge-base --is-ancestor`): on those branches the keydown is still added after `await connectView()`.
Measured (behaviour only; this container's Chromium headless through Playwright; 8 slices of the 16-bit grey test frame; a local series-server held with SIGSTOP so the first picture comes from the cache while the dial is held; default and on-demand presets; not a phone, no time quoted):
- At `851d5130c` (the `claude/release-v0` tip): passes. The right arrow on the early picture moves to 2 / 8, and the step is kept once the dial settles.
- Mutated, with the awaits moved back above the controls: fails in both presets, because the number stays at "1 / 8". That is the kit's symptom.
Not run: the brief's third check, the kit's rows on the simulator with its 2 s wait removed. It needs `claude/release-v0` merged into `claude/app-shell-phone-cell`. That is another line's branch, so this row did not push to it.
For the owner, in plain words: the bug the iPhone kit saw, where the first key press after the picture appeared was ignored, was fixed this morning in the release branch, and a browser test guards it. The kit was testing an older copy of the viewer that does not have the fix yet. Once the kit's branch takes in the release branch, its first key press should work and its 2 s wait can go. FIRST-KEY-AFTER-PICTURE-FIX-REVIEW has no new code to read; it can check this finding and PR 862's early-key-check against the brief's question.
