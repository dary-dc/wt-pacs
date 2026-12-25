state: done
started: 2026-12-25 22:44 UTC
heartbeat: 2026-12-25 23:23 UTC
by: ikdkW2v4
outputs: claude/rust-app-drag-review, 3cb52bbfb; findings: docs/queue/RUST-APP-DRAG-REVIEW/findings.md

## Resume

2026-12-25 23:17 UTC: run 51859517656 android at The visits; next as before
2026-12-25 22:58 UTC: gate log pushed (15a405eae, prerequisites stop as author's); run 51859517656 android in progress; next: download rust-app-android, python3 scratchpad tab.py over out/<visit>/drags, findings + result
2026-12-25 22:48 UTC: static review: tables recomputed exactly from rows (both runs); protocol before counted run ok; gate on 19b3904e8 running (--quick --no-browser); waiting on run 51859517656 (gh api repos/dary-dc/wt-pacs/actions/runs/51859517656)
2026-12-25 22:46 UTC: 408638cd7 on claude/rust-app-drag-review: REVIEW_SEED=4729 drags; protocol in docs/queue/RUST-APP-DRAG-REVIEW/findings.md (4a7cf4239); run 51859517656 in progress; next: static review, then gh api runs/51859517656, download rust-app-android, tabulate
2026-12-25 22:45 UTC: claimed; reading PR 929 (claude/rust-app-drag 19b3904e8); next: own-seed drag rerun on claude/rust-app-drag-review via rust-app.yml, then recompute tables
2026-12-25 22:44 UTC: claimed. Next: the brief.

## Result

Done 2026-12-25. Blind review of claude/rust-app-drag 19b3904e8 (draft PR 929): one blocker, not ready to merge.
Holds: both drag tables recompute arm by arm from the rows (runs 51847393685, 51851709187); the protocol was pushed before the counted run (b059f7514, last revised f248efd57, the counted run's own push).
The review's own seed (REVIEW_SEED=4729, starts uniform over the slider's left half, swipes 150-3500 ms, motion 0-0.5 s; registered at 4a7cf4239 before run 51859517656 at 408638cd7): kept from the back gesture, 15 of 15 (three-button) and 14 of 15 (gesture) pass, the one failure a 337 ms swipe (the residual); the trial's checks pass again.
B1: the runner's upright wait passes on a half-updated layout (window upright, slider x1 2358), so the arms of 2 of 4 visits here (open, open-three), and the author's rerun's open visit, start off the slider; the open visits (the fix undone) cannot show the cause again as written, and RUST-APP-FLICK reruns them. RUST-APP-DRAG-FIX and its review appended.
Minors m1-m4 (a failure count of five that is eight; a paint count not found; the activity kept in a OnceLock, theory; the exclusion's 200 dp limit unnamed): docs/queue/RUST-APP-DRAG-REVIEW/findings.md.
Fixtures: dbts_a1 (56 frames), one API 36 x86_64 emulator, SwiftShader, GitHub runner, injected input; behaviour only, no time is a phone's.
Gate on 19b3904e8 stops at prerequisites (no wasm-pack here); line-doc size, links (3 unresolved, as target), comment budget, personal paths run by hand. docs/lines/native.md has 17 bytes of room: no pointer added, the fix row carries it.
Outputs: claude/rust-app-drag-review 3cb52bbfb (raw rows; the seed change is the review's only, not for merging).
For the owner, in plain words: the fix for the slider works; I dragged it from places and at speeds the author did not choose, and with the fix it followed the finger every time but one very fast flick, as the author said. But the test script sometimes measures the slider just after the screen turns, before it has settled, and then drags in the wrong place; half my checks of the unfixed app were spoiled that way. That is a small fix to the script, queued with its own review.
