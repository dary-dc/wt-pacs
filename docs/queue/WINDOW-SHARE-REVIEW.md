state: started
started: 2026-12-18 18:00 UTC
heartbeat: 2026-12-18 18:02 UTC
by: UmfBux3a
outputs: (none yet)

## Plan
Decided: a blind merging review of PR 573 (`claude/window-share` 1f31db5b9) into `claude/release-v0` (ff3cecef8); the G 8 STOP leg is decided a tie (WINDOW-SHARE.md §Decision).
1. Read the diff against the brief: `wantOrder` share 3:1 in whole groups, direction kept through a stop and a one-step rock, a side that ends gives its share, held groups first after a turn (beyond the brief), one named constant.
2. Re-read the timed rows from `lab/window-share/rows/share.jsonl` with my own script (not summary.mjs): medians per arm, cell, leg; the rule; compare with summary.txt and §15.
3. Check the tests: run them, mutate the share and the direction rule once each myself.
4. Merge `--no-ff` into a local `claude/release-v0`, resolving `docs/lines/release.md` (both sides, <= 12 288 bytes), add the decision to ask-model.md §15; gate --brief on the merged tree.
5. No blocker: push, read CI green, done. A blocker: no merge, append -FIX rows, done blocked-free with findings.

## Resume

2026-12-18 18:02 UTC: 18:20 reading the diff: a backward jump (slider, Home, cine wrap) is taken as a one-step turn, held groups first keep the old window two steps (sim in session). Next: raw rows re-read, tests, mutants, then blocker decision.
2026-12-18 18:00 UTC: claimed. Next: the brief.

## Result
