state: done
started: 2026-12-27 05:20 UTC
heartbeat: 2026-12-27 05:23 UTC
by: BuB7Ub2h
outputs: findings 546a92cb9 on claude/work-ledger; ready to merge claude/android-paint-level 250603db1 (PR 1059)

## Plan

Decided: whether `claude/android-paint-level` at `250603db1` (draft PR 1059 into `claude/page-whole-iphone`) is ready to merge.
(1) The page "Why the paint is one level off" in `page-whole-android.md`: pushed before its counted runs? (commits against run start times).
(2) The differing pixels recounted from the committed rows of runs 52053596982 and 52056130390 (172 254 of 1 931 370 place LINEAR; NEAREST 0; write 0; fill worst 1).
(3) The claim kept inside its fixtures (one emulator image, behaviour only, no phone); the theory labelled as such; (a)/(b)/(c) ruled out by the rows.
(4) No fix ships here, so no mutant to redo; the probe's code read; nothing outside the brief changed (diff vs the base).
(5) Comment budget and line-doc size on a scratch merge; the gate as far as this container runs it, said so.
Ends "ready to merge: branch, commit", or fix rows appended with their reviews.

## Resume

2026-12-27 05:22 UTC: 05:40: rows recounted (both runs) all match the page; local headless Chromium probe rerun at DPR 1 and 2.625 matches the page's claim. Next: run.sh/Lab.kt/workflow diff read, the miss's cause, comment budget, line-doc size on scratch merge, findings file.
2026-12-27 05:20 UTC: claimed. Next: the brief.

## Result

Ready to merge: claude/android-paint-level, 250603db1 (draft PR 1059 into claude/page-whole-iphone). No blocker. Not merged.
Recounted from the rows of runs 52053596982 and 52056130390 (measured): every number in the cause section's table matches. Place LINEAR at the fill's geometry 172 254 of 1 931 370 off, NEAREST 0. Write pass 0 of 256. Paint module worst 6, 2 292 756 of 9 837 544, every listed pixel at a texel centre. Fill read-backs 4 of 4 worst 1. The earlier counted rows: 36 of 36 worst 1.
Local headless Chromium (SwiftShader Vulkan) rerun of the probe at DPR 1 and 2.625 matches the page: all 0, except the four pan cells at 2.625.
The brief (f1030d6be, 00:48) was pushed before the first counted run (03:56). Nothing outside the brief changed. No fix ships, so there is no mutant to redo.
Minors for the gathering row: m1, the miss's own row names its cause (the relay did not start, cert hash), but the page does not quote it. m2, the varying and the sampler are not separated in the theory line. m3, "every listed" means the first 8 in scan order.
No fix row: m1 is harness only; m2 and m3 are wording.
Not run: scripts/gate.sh stops at its prerequisites (WASM unbuilt). Run instead: comment budget, line-doc size on a scratch merge, paint check green. CI's gate did not run.
Findings: docs/queue/ANDROID-PAINT-ONE-LEVEL-CAUSE-REVIEW/findings.md. Fixtures: dbts_a1, the suite's frames, seeded noise; one emulator image on one runner; behaviour only; no phone.
In plain words: the author's counts are all in the raw rows and add up. The cause (the emulator's graphics blending a neighbour pixel in on a large picture) is shown on this emulator only. The fix is the next row. Nothing here says what a real phone does.
