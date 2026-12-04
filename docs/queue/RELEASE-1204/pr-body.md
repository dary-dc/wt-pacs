**Release 2026-12-04** (Amendment 17): `claude/release-2026-12-04`, created from `claude/release-2026-12-03` at `1d02a7188`, so **it contains PR 487 whole**, whichever of the two is merged first. Not to merge without the owner's word by this PR's number. RELEASE-1204-REVIEW reads it whole next; by Amendment 18 the phone's screen (PHONE-SCREEN-BUILD) is merged here by its reviewer, and `claude/pair-check-place` by its reviewer if PAIR-CHECK-PLACE-FIX-REVIEW ends with no blocker before RELEASE-1204-REVIEW is claimed.

## What is in it

One line a part, in the order merged (`--no-ff`, the branches themselves, each at the commit its review read):

| part | what it does | reviewed |
| --- | --- | --- |
| `claude/report-first-picture` `40ddb68c0` | the visit report's first picture is the first one painted, whatever it is; the first lossless picture is its own field, `firstExactMs`; schema 2, the host keeps 1 and 2 | REPORT-FIRST-PICTURE-FIX-REVIEW: no blocker |
| `claude/lossless-lost` `3cb5a5b47` | a slice shown lossless whose exact frame is lost with the connection keeps the last picture and says *Not ready*, never its view; the slice under the hand is asked first | LOSSLESS-LOST-FIX-REVIEW: no blocker |
| `claude/full-screen` `ddd4c1379` | full screen by the browser's own API, a control in the bar and the `f` key; the phone's cut-out and home bar kept clear | FULL-SCREEN-REVIEW: no blocker |
| `claude/clip-rate` `0c2feb7d5` | the demo's ultrasound clips play at their own rate (25, 30 or 32.9 a second), not 10 | CLIP-RATE-REVIEW: no blocker |
| `claude/hardware-table` `09a0deed1` (PR 490) | which devices decode AV1 in hardware, a table with sources | HARDWARE-TABLE-FIX-REVIEW: no blocker |
| `claude/design-map-stale` `d7346b4b5` (PR 486) | the design pages' map made true again | DESIGN-MAP-STALE-REVIEW: no blocker |
| `claude/phone-screen` `38aff3d52` | `docs/design/phone-screen.md`: **a proposal, nothing built by this branch** (the page says so); option A is being built by PHONE-SCREEN-BUILD | PHONE-SCREEN-FIX-REVIEW: no blocker |

The small things the reviews left for this moment, each its own commit:

* `5f66c754a` LOSSLESS-LOST-FIX-REVIEW M1: a slice whose unpressed exact ask failed, pressed again, no longer holds back the slice under the hand. One line in `client/view/controller.js`, a new controller test that fails without it (71/72 → 72/72).
* `d3b0f4093` REPORT-FIRST-PICTURE-FIX-REVIEW N1: the dev host's test also sends schemas 12 and 0 and keeps neither; the review's two surviving mutants of the filter now fail it.
* `1b02d356b` CLIP-RATE-REVIEW m3: the gate's skip line names `lab/av1/requirements.txt`, which the fetch installs. `15d4c1054` m1: `is not None` for the rate's guard (the empty-string case was dead); the fetch's test 4/4.
* `7ef7e3199` PHONE-SCREEN-FIX-REVIEW m1: the design's sentence "condition 2 implies condition 3" corrected (false after a push past an end). That commit also carried two of the edits below by mistake; `82b64dbee` takes them back and each lands in its own commit.
* `ee13a15c9` FULL-SCREEN-REVIEW M1: `check.mjs` presses Escape in full screen and finds the zoomed picture unchanged; with the guard deleted from `viewer.js` it fails. The client line doc's "Owed" line updated.

Merge conflicts: only the "Last verified" lines of `docs/lines/client.md` and `docs/lines/release.md`, both entries kept.

## The parts together, and how they were tried

`controller.js` and `viewer.js` are touched by three of the parts (the report's first picture, the lost lossless slice, full screen). Tried together by `claude/work-ledger:docs/queue/RELEASE-1204/together.mjs`, an emulated Pixel-7-sized phone (412×915, touch), on `dbts_b1-q8-g1` with its exact series and on `usb_cine-q8-g8` with its own:

* **A slice asked lossless, the exact connection lost, then full screen entered and left and the phone rotated.** On the DBT series: slice 4 lossless; the exact server killed; walked to the last slice and back; slice 4 reads *Not ready · lossless asked again when connected* and its view is never painted; full screen entered from its control, the phone turned to landscape and back inside it, full screen left by the browser: the control follows, the picture's box is the same as before (412×837), the slice is kept, its view never painted. On the clip the lossless frames stay in the downloader's memory, so the slice stays *✓ Lossless* throughout and is repainted lossless after each change of size.
* **The visit report's two times with a *Lossless* press**: the saved report (schema 2) holds `firstPictureMs` 569–721 ms and `firstExactMs` 2534–2781 ms on the DBT series, 244 and 721 ms on the clip, and one press counted.
* **The phone's bar with the full-screen control**: `check.mjs --phones` at 320, 360, 390, 412 and 430 CSS px, with and without the strip, the report's controls shown: every control on the screen, `frame N of M` readable, the height the same as the *lossless* button comes and goes.

**Found, and left for its own row (LOSSLESS-BACK, appended)**: once the exact server has been away for about 30 s the page stops asking it. It dials 11 times in 28 s, the gaps growing, then never again; the server started on the same port 25 s later is never asked, and slice 4 still reads *Not ready · lossless asked again when connected* a minute later. That is with full screen or without it. Not tried on PR 487's tip. Measured on `ee13a15c9` (with and without full screen) and again on `ad9d634cb`, once each, loopback.

`claude/pair-check-place` `99623a40e` was merged afterwards by its reviewer (PAIR-CHECK-PLACE-FIX-REVIEW, no blocker, `ad9d634cb`): the first picture no longer waits for the pair's check, the *Lossless* button does, and a refused pair is refused where it is stored. The together probe ran again on `ad9d634cb` with the same results.

## Merged after this row's checks

PHONE-SCREEN-BUILD was merged into this branch by its reviewer (Amendment 18; PHONE-SCREEN-BUILD-REVIEW: B1 and M1 fixed in their own commits, tip `820a8f437`). On a touch screen the picture takes the screen and its controls come on a panel that a tap shows. RELEASE-1204 **did not try it together** with the other parts: its probe taps the old bar's controls. The one exception: `check.mjs --phones`, whose claims PHONE-SCREEN-BUILD rewrote, passed 10 of 10 runs, idle, on `820a8f437`. RELEASE-1204-REVIEW reads the whole tree.

## Measured

* **The whole gate is green once, not reliably.** Green on `ee13a15c9`: `GATE OK in 555 s`. The six skips by name: the viewer's cross-codec arm and Firefox, the stacks end to end, nested workers (no Firefox), the native painter and window checks (no lavapipe, no Xvfb), the web host's check (no nginx). But it stopped in 4 of the 5 runs that reached the browser steps, each time on one of two checks that flake:
  * `check.mjs --phones`, "the picture is N px high without the full-screen control and M with it" (3 runs). This is FULL-SCREEN's own check. It fails 3 of 10 runs on `claude/full-screen` alone too. In a failing page load the folded bar is 78 px with the control hidden and 82 px with it shown; in a passing load it is 82 px both ways. Row FULL-SCREEN-CHECK-FIX is appended; it runs after PHONE-SCREEN-BUILD-REVIEW, which redraws the phone's bar.
  * `finger-check.mjs` "FAIL 50" (1 run). This is FINGER-SCROLL's check, already in PR 487: with three busy cores beside it, it failed 1 of 10 runs on PR 487's tip and 3 of 10 here.
  * `scripts/gate.sh --no-browser` green (379 s), the decoders rebuilt from their pins matching the committed bytes.
  * The runs, and the reasons for each, are in `claude/work-ledger:docs/queue/RELEASE-1204/gate-runs.txt`.
* **The deploy image** built at `ad9d634cb` as `deploy/README.md` says. `REGISTRY=mirror.gcr.io/library` because Docker Hub answered 429; the proxy's CA is `BUILD_CA`; `MEMLOCK=8388608 NOFILE=20000`; `EVERY_SERIES=1`, and `STUDIES` the demo's series of `dbts_b1` and `usb_cine`. Its list shows two rows: dbts_b1 (single frames, groups of 8, exact, resolution preview) and usb_cine (view, exact, preview). The DBT study opened from the list and filled on a 1366×768 desktop and on an emulated phone. With `VISIT_REPORTS=1`: `GET /visit-report` 204, the question shown. Without it: 404, no question, and one 404 in the console (known since 487). Screenshots are in `RELEASE-1204/deploy/`.
* **Defaults** as each part had them alone: reports off, strip off, the full-screen control hidden where the browser has no full screen, the desktop bar as FULL-SCREEN-REVIEW measured it.

## Known and left

* **LOSSLESS-BACK** (above): a lossless slice whose exact server was away for about 30 s does not come back lossless when the server returns. The page must be reloaded. A row is appended with its review.
* **The gate's two flaky checks** (above). FULL-SCREEN-CHECK-FIX is appended; finger-check's flake is older than this release and has no row yet.
* LOSSLESS-LOST-FIX-REVIEW M2: the lost path was not reached in a browser on a series that fits the exact downloader's cache. Here it was reached on `dbts_b1`. On `usb_cine`, which fits, the slice stayed lossless from the cache.
* Not timed: nothing in this row is on a frame's path except the one line of `5f66c754a`, which changes which exact ask goes out after a failed one.

Fixtures and limits: `dbts_b1` (50 slices, 2560×3328, 10-bit) and `usb_cine` (64 frames, 512×512, 8-bit), made by `scripts/demo-series.sh` at Q 8 (216 s), plus the gate's 3-frame grey HTJ2K series. One 4-core x86-64 cloud container, loopback only, headless Chromium 141 on SwiftShader. The phone is emulated only (412×915 with touch, a rotation as a viewport resize, full screen without a real screen). No real link and no loss. Each part was timed by its own row; nothing is timed here against `main` or PR 487.

**CI on `c299b0c32`**: gate and deploy green (14:43 UTC); mergeable, no conflict.
