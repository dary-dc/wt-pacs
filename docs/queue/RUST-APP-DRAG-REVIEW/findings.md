# RUST-APP-DRAG-REVIEW: findings

Blind review of `claude/rust-app-drag` at `19b3904e8` (draft PR 929 into `claude/rust-app-trial`), by a session that
wrote none of it.

## The review's own drag (protocol pushed 2026-12-25, before its run)

**Decides** whether PR 929's claims hold off the author's grid of start points and durations: (1) kept from the back
gesture, a slow drag follows to its end from anywhere on the slider; (2) left open under gesture navigation, a drag
that starts near the left edge is cut; (3) the residual is a fast swipe only.

**Arms.** `lab/rust-app/android/run.sh` as on the branch, the four visits and their navigation unchanged; with
`REVIEW_SEED=4729` each visit's 15 arms are drawn by `random.Random('4729-<visit seed>')`: a start uniform in physical
px over [x0 + 4, x0 + (x1 − x0)/2] (the left half of the track; the end stays three quarters), and either `input
swipe` over a duration uniform in [150, 3500] ms (two in three) or `input motionevent` with eight moves a pace uniform
in [0, 0.5] s apart. With x0 = 42, x1 = 1038 (the counted run's layout) the draws are, by visit:

* `open` (1226): 454 m0.06, 522 m0.06, 52 m0.41, 231 s3173, 329 m0.44, 289 s1220, 66 s1988, 433 s1215, 146 m0.36,
  319 m0.18, 203 s708, 209 s1340, 453 s867, 530 s2108, 520 s2658
* `plain-three` (1227): 378 m0.3, 230 s2784, 327 m0.19, 414 m0.1, 320 s716, 179 s2607, 225 s2403, 180 s2713, 277 s1849,
  115 s217, 315 s3358, 116 m0.48, 435 s432, 452 m0.31, 92 m0.33
* `plain` (1225): 349 s2709, 100 m0.38, 306 s337, 160 m0.34, 174 s1661, 533 s2491, 266 m0.41, 286 m0.48, 308 s2884,
  281 s1004, 321 s1129, 156 s899, 502 m0.41, 154 m0.22, 62 s2825
* `open-three` (1228): 116 m0.03, 191 m0.21, 417 s606, 380 s2904, 72 m0.13, 486 s1969, 273 s1324, 483 s2067, 326 s2530,
  307 m0.13, 136 m0.01, 377 m0.32, 316 m0.09, 480 m0.45, 254 s1496

**Pass** as the page's: the last `moved` 42 ± 3. **Predictions (theory, from the page's §The drag's results).**
Kept (`plain`, `plain-three`) and `open-three`: every `motionevent` arm and every swipe of 1 000 ms or more passes; a
swipe under 1 000 ms may land short (the residual). `open`: starts at 52 and 66 px are cut (the touch ends early);
starts from 146 px pass on the same terms as the kept visits. **Refuted by:** in a kept or three-button visit, a
motion arm or a swipe of 1 500 ms or more that fails (claim 1 or 3 wrong); in `open`, the 52 or 66 px arm passing
(claim 2 wrong), or a start ≥ 200 px with a slow input failing.

Fixtures and limits: `dbts_a1` (56 frames), one API 36 x86_64 emulator, SwiftShader, on a GitHub Linux runner, input
injected by `input`; behaviour only, no time is a phone's.

## The review's own drag: results (run 51859517656 at `408638cd7`, 2026-12-25, measured, behaviour only)

Raw rows and the table in `docs/native/evidence/rust-app/review-run-51859517656/android/` on
`claude/rust-app-drag-review` (`3cb52bbfb`); the draws ran as registered above (each visit's `order.txt`). Fixtures as
registered. Passes (the last `moved` 42 ± 3):

| visit | arms read | pass | failures |
|---|---|---|---|
| `plain-three` (three-button, kept) | 15 | 15 | none; swipes of 217, 432 and 716 ms pass |
| `plain` (gesture, kept) | 15 | 14 | the 337 ms swipe from 306 px, to 31 (the residual) |
| `open` (gesture, open) | 0 of 15 | — | not read: B1 |
| `open-three` (three-button, open) | 0 of 15 | — | not read: B1 |

Claims 1 and 3 hold off the author's grid: kept, every `motionevent` arm (pace 0.1–0.48 s) and every swipe of 899 ms
or more passes, from 62 px (inside the edge's reach) to 533 px; the one failure is a swipe under 1 000 ms. The trial's
checks: `plain` passes every one again; `alter` and `deaf` are caught. Claim 2 (open, cut at the edge) is not
retested: B1.

## Findings

**B1 (blocker): the runner's upright wait passes on a half-updated layout, so the arms are drawn from the rotated
slider.** `drags` waits for `layout['width'] < layout['height']` and then reads the slider; after the rotation the
app writes one layout with the window upright and the slider still landscape (`open-drags-rows.json` row 88:
`"width": 1080, "slider": {"x0": 42, "x1": 2358}`), the test passes on it, and every arm's start and end come from
x1 = 2358 (ends at 1 779 px, starts up to 1 188 px: off the slider or past its end). Two of four visits in this run;
the `open` visit of the author's rerun (51851709187), which the page says "the runner now waits for an upright layout"
to prevent. The open visits are the fix undone, so the protocol cannot show its cause again as written, and
RUST-APP-FLICK reruns these visits. Fix: the wait tests the slider inside the window (`layout['slider']['x1'] <
layout['width']`), the slider taken from that same read; the page's sentence corrected in place.

**m1.** §The drag's results, 2: "Five failures outside `open`" — the rows give eight (`plain` 2, `plain-three` 3,
`open-three` 3); the rest of the sentence (200 ms to 6–15, thumb 800 ms to 33–38) recomputes.
**m2.** "474 paints in the four visits, 109–292 ms, median 138": range and median recompute over the 470 paint rows
from each visit's first arm to its last (498 in the whole drag rows, to 308 ms); 474 is not found.
**m3 (theory).** `EDGES` in `src/android.rs` keeps the first activity for the process; a recreated activity in the
same process would keep the dead window's slider. Every visit here is a new process (`am force-stop`), so not shown.
**m4.** The system limits the region (`dumpsys window`: "system_gesture_exclusion_limit_dp=200"); the page's rule
"any horizontal drag near an edge" should name it (the slider's region here is 48 dp tall). Android's text on the
limit not read here.

**Recomputed:** both tables of the page (runs 51847393685 and 51851709187) from their rows, arm by arm, exactly
(moved count, last index, pointers, end x, pass). **Protocol:** pushed at `b059f7514` (20:01), revised at `16047c2ff`
and `f248efd57`; the counted run started on `f248efd57`'s push (21:01:12) with its arms as the page says; nothing in
the predictions changed after. **Code:** `Edges.java` (one call on the UI thread) is the simplest form a JNI caller
can use (it needs a `Runnable`); nothing outside `lab/rust-app/`, the workflow's trigger and the native docs changed.
**Gate** on `19b3904e8`: stops at prerequisites (no wasm-pack here, as the author's); line docs within 12 288, links 3
unresolved (as the target), comment budget ok, no personal path, run by hand.
