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
