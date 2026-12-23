# Advocate for (a) nearer — blind review, 2026-12-23

## 1. Does the patch implement §1's (a)? Yes; it applies; no bug that touches the fixture
`patch --dry-run -p1` against a copy of `client/view/controller.js` (531 lines): applies with no fuzz. 14 lines added, 2 removed, as §1 says.
- `#toPaint()` (patch, after controller.js:371) returns `c` unless on demand with `c` not paintable, then
  `near !== null && (this.#onScreen === null || off(near) < off(this.#onScreen)) ? near % this.#n : c`: §1's rule exactly.
- The paint loop (controller.js:246 `const i = this.current;` becomes `this.#toPaint()`) works this out again on every
  pass, so once the reader's own frame is held it comes first. `#onScreen` is set only after a frame has been painted (patch at :259).
- `#arrived` (:191) repaints when a late frame is the one to paint; `show` (:289) adds a repaint. On a sweep in one
  direction this repaint almost never fires (moving the reader adds the same distance to every frame behind it). It matters on a turn or a jump.
- Edge cases, none of which the run reaches. `#onScreen` is not reset by `paint(null)` for a withheld frame
  (controller.js:252), so after a refused frame a nearer held frame can lose to a blank canvas. The fixture has no
  checks, so no frame is withheld. A level series picks the whole frame or the level picture through `#shownFrame`, as §1 notes. `display(i, …)` and
  `quality(i, f)` use the frame actually painted. The `shown` event carries that frame's `i`, so `numberOf` (screen.js:60) marks ` · …`.
- `#toPaint` is O(frames held), at most 64 here, run once per arrival, per step and per pass of the loop. That is negligible beside a paint.

## 2. Is it the option's best form? Near enough; I found no change worth a patch (no a-best.patch)
- **Downloader and decoders are untouched.** The want is still `[current]` (#parts, :314). `serveKept` (downloader.js:406)
  `if (!near.has(i) && !groupNear(i, near) && !begun(i)) unqueue(i)` still drops unbegun frames and finishes begun ones.
  So (a) paints only late frames that today also decodes and then throws away, and it costs no decode and no link use.
- **Can a late paint hold back the reader's own frame?** By at most one paint. The loop coalesces (`#dirty`/`#looping`, :239–271)
  and works the choice out again after each `await this.paint`, so a frame that landed during a late paint is the next one painted.
  In the lab `settle` is unset (`opts={}`; hooks.js passes no settle), so `painter.paint` (paint-worker.js:217–247) only
  issues the GL work, and synchronously: the delay is one upload plus one window pass of a 1024² 16-bit frame, issued
  on the view worker. The rest of the cost is CPU in SwiftShader's GPU process, on a 4-core host already running 3 decoders.
- **Changes I considered and rejected.** (i) Skip a late paint when the own frame "is about to land": the controller
  cannot tell that from the store's `owed`, and a guess would be a speculative heuristic. (ii) Rate-limit late paints to the step
  interval: the controller would need to know the step rate, and the coalescing already limits it to one paint in flight. (iii) Drop the `show()` repaint
  (−1 line): correct on a jump, and inert on the sweep, so keep it. (iv) Keep the passed frames decoding so there are more
  late frames to paint: that changes the want, which is (c)'s ground and not (a).
- So on this code (a) cannot lose to its implementation. Its only cost is the paint itself, which is what the option is.

## 3. Is the protocol fair to (a)? Its primary measure cannot credit (a); its prediction rests on that
- `downShown` (summary.mjs `sweep`) is `drawn.find((d) => d.i === i && d.at >= at && d.at < until)`: a step counts only
  if its own frame is painted before the next step. (a) changes neither the want, nor the decode, nor when the own frame
  lands. Every paint it adds is of a frame other than the reader's. So (a)'s `downShown` can at best equal today's,
  and any paint contention lowers it. The bar (`downShown` +0.10 at 20 and 30/s) is **out of reach by construction**.
  "(a) fails the bar" is a tautology of the measure, not a prediction that the run can refute. "`downShown` **below** today's" is
  the one claim the run can refute: it rests on the cost of one paint (µs to a few ms of issue time) against a 33–50 ms step.
- (a)'s real benefit is counted in `downPaints`: `during.filter((d, k) => k === 0 || d.i !== during[k - 1].i)`, the
  changes of the painted frame per step. Today's value is about its `downShown`, plus the first frame. (a)'s value adds roughly one per missed step whose late frame lands.
  It is reported and not gated. The question in the evidence file's title, "makes a fast scroll show its path", is what
  `downPaints` measures, and the bar does not read it.
- The protocol has no measure of how far the canvas lags the reader. A time-weighted |painted − current| over the sweep, in frames,
  can be computed from the `shown` and `stepped` rows already recorded. It is the user-visible gain of (a). I propose it as
  a reported measure, not gated, added before any counted run.
- Fair elsewhere. (a) is run at rest 0 only, as today is (a does nothing at rest). `backShown` and `settleMs` are gated against today's,
  and (a) leaves both as they are (frames passed are held as today). 40/s is past saturation for all arms alike.

## 4. Prediction for (a) at its best (*theory*, not measured)
- g1024, rest 0, at 20 and 30/s. `downPaints` well above today's: about 0.8–1.0 per step at 30/s, against today's ≈ `downShown` ≈ 0.5.
  `downShown` within twice the A/A spread of today's, or at most ≈0.05 under it. `downWait`/`downP90` up by at most one paint.
  `backShown`, `settleMs` and `held` as today. `decodedPerStep` as today. `cpuBusy` slightly up.
- So it fails the bar, as the bar is written, whatever it shows. A verdict should say it "fails a bar it cannot clear",
  not "does not help": its help is in `downPaints` and the lag measure.
- Refuted (for this advocate) if `downPaints` is not above today's by more than twice the A/A spread at 30/s, or if `downShown`
  falls by more than 0.05: that would mean late paints displace own frames more than one paint's issue time explains.
