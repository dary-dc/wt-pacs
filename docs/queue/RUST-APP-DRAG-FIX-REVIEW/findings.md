# RUST-APP-DRAG-FIX-REVIEW: findings (2026-12-26)

Blind review of `claude/rust-app-drag-fix` `0b64eec69` (draft PR 948 into `claude/rust-app-drag`) against
RUST-APP-DRAG-REVIEW B1 and RUST-APP-FLICK-REVIEW M1. Raw rows of this review's runs on
`claude/rust-app-drag-fix-review` `532f6c187` (not for merging), under `docs/native/evidence/rust-app/review-fix-*`.

## What changed (read)

* `android/run.sh`: `upright_slider` tests the window upright and the slider inside it and returns the slider from that
  same read; the second read is gone; on a 30 s timeout the fallback read is used and `timeout.txt` written.
* `src/lib.rs`: `save` writes `rows.json` when the row count or the layout differs from the last write (`dirty` replaced
  by `saved: Option<(usize, Value)>`). Outside the brief's "nothing else in the runner moves", but the brief's runner-only
  form was refuted by run 51864332096 (`open-three` kept the stale layout 30 s), which is FLICK-REVIEW M1's cause.
* `verdict.mjs`: one `arms` row per visit, red when any arm starts or ends off the slider of the layout the drags leave.
* Page: §The upright wait, fixed; m1, m2, m4 corrected in place. Line doc: one line. Nothing else changed.

Simpler form looked for: writing `rows.json` on every 30 ms tick is shorter but rewrites the whole file 33 times a
second; the runner tapping to force a row works around the app. The chosen form is the smallest that writes only on a change.

## Claims rerun (measured, behaviour only)

| run | seed | arms on the slider | timeouts | pass (last `moved` 42 ± 3) |
|---|---|---|---|---|
| fix's 51868875969, recomputed from its rows | 4729 | 60 of 60 | 0 | 51 of 60 (page: 13+11+13+14) |
| this review's 51873651447 at `fd5731c69` | **8317** | 60 of 60 | 0 | 55 of 60 |
| mutant 51873655856 at `9f3610bf3` (`lib.rs` `dirty` put back, the new runner kept) | 8317 | 30 of 60: `open`, `open-three` all off (ends 1 779 px) | `open`, `open-three` | 27 of 60 |

This review's five failures: `open` 301/104/172 px swipes of 294, 596, 809 ms (to 36–38) and a 65 px motion (no
`moved`, the back-gesture edge); `plain-three` 105 px swipe of 242 ms (to 33). All are the page's §2 residual (fast
swipe, RUST-APP-FLICK) or its edge cut; every start from 104 px in a kept visit passes but the fast swipes.

Offline (the arms check on kept rows): red on the earlier review's run 51859517656 (`open`, `open-three`, 15 off each)
and on 51864332096 (`open-three`, 15 off); green on 51868875969. Matches the page.

**FLICK-REVIEW M1 checked:** the mutant reproduces it (portrait window, landscape slider kept in the file past the 30 s
wait, arms to 1 779 px); with the fix no visit of either seed timed out. M1 is closed by `ced3ad4e8`.

## Findings

No blocker.

* **m1.** The brief's "the old wait put back on purpose fails the start check" was not shown live: the fix's mutant
  (old wait, app fixed) passes because the app's fix hides the race; the page says so and shows it offline. This
  review's live mutant (the app's fix undone) fails it. Nothing to change.
* **m2 (this review's own).** `claude/rust-app-drag-fix-review` commit `7c40a70d3` holds the raw rows under a wrong
  message (a failed revert, then an amend); `532f6c187` says so. Not for merging.

## Gate

`scripts/gate.sh --quick --no-browser --parts lab --brief` on `0b64eec69`: GATE OK in 197 s (log `gate.log` here); the
full gate stops at the missing WASM client (no wasm-pack in this container). CI's gate did not run (base not
`claude/release-v0`). The branch sits on `claude/rust-app-drag`'s tip, so the line-doc size step ran on the merged tree.

Fixtures: `dbts_a1` (56 frames); one API 36 x86_64 emulator (Android 16, SwiftShader) on GitHub Linux runners; input
injected by `input`; behaviour only, no time here is a phone's.

ready to merge: claude/rust-app-drag-fix, 0b64eec69

**For the owner, in plain words.** The fix makes the test drag where the slider really is after the screen turns back
upright. I ran it again with my own random starting points and speeds: every drag started and ended on the slider. When
I undid the app's part of the fix on purpose, the test aimed off the slider again and its new check caught it. The
only drags that still miss are the fast swipes, which is the next task's subject.
