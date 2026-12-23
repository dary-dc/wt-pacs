# Advocate for (b) "let go": blind review, 2026-12-23

## 1. Does the patch implement §1? Yes. It has no measurement bug, but it breaks three unit tests
* `patch --dry-run -p1` applies cleanly (in scratchpad/advb). It changes `controller.js:152` only:
  `const held = decode === 1 ? 1 : budget;`. `decode: 1` belongs to `on-demand` alone (`presets.js:8`). Groups keep `Math.max(held, 2 * this.#group)`.
* How it lets go: `store.js:64` `while (this.#frames.size > this.#budget) this.#frames.delete(this.#farthest());` runs in
  `hold()`, *before* `#arrived` (`store.js:55-56`). `#farthest` (`store.js:123-128`) evicts a frame outside `#wanted` first.
  So when a late frame lands while the reader's frame is held, the late frame is the one dropped. When the reader's frame lands,
  the frame on screen is dropped. The reader's frame is never evicted while it is wanted. This is §1's "let go as the next lands".
* There is no blank and no extra wait. Eviction drops the store's reference only. The canvas keeps its last drawing:
  `controller.js:249` `if (!f && withheld === undefined) continue;` clears only for a withheld frame. `#arrived`
  (`controller.js:191`) paints the frame that landed. During a wait, `setDisplay`, `resize` and `valueAt` find nothing,
  which is what today does whenever the current frame is not held (`#shownFrame(current)`).
* The memory is not quite one frame. `view-worker.js:44-45` keeps `lastPainted = frame`, so the frame on screen stays alive
  after eviction. The real hold is 1–2 decoded frames, while `held` (the ledger's store keys) reports 1. This is a reporting nuance only.
* **The bug a build would own:** under the patch, `client/view/controller.test.mjs` goes from 79/79 to 76/79 (I ran it in a scratch copy).
  - "a held frame is painted with no downloader message" hangs: `held: [0,1,2,3]` keeps one frame, so `show(2)` waits forever.
  - "a frame of a replaced want is kept" expects keys `[0,1,2]`.
  - "a scroll through a group after a jump into it asks nothing", case G = 8.
  All three assert today's hold-everything behaviour, so this is not a fault in the lab arm. But "3 / 1 lines" understates what a build costs: three tests to rewrite, and a new one to mutate.

## 2. Is it (b)'s best form on this code? On this scroll, yes; a 2-frame hold is better in real use
* **Freeing on pass** (in `show()`) instead of on landing gains nothing. `lastPainted` keeps the frame alive until the next paint anyway, and the canvas looks the same. Landing is right.
* **Cancelling undecoded late work** is already done, and it is not (b)'s change. `downloader.js:406` unqueues every frame not near
  and not `begun`. A begun decode cannot be aborted without changing the decoders, and that would be a different option.
  Under (b), a late frame is decoded and then dropped at once (`store.js:64`): the same decoder work as today, minus the hold.
* **A tiny window**: `scratchpad/adv/b-best.patch` (13 lines, +3/−1, `controller.js` only; it applies). It holds 2 frames
  under on demand: the reader's frame and the nearest other, by `#farthest`. A one-step rock and the first step back after a stop or a turn then cost no decode.
  Its effect on this protocol is at most 1/63 on `backShown`, because only the turn's first step can hit. Rocking is not run.
  Run it as (b) only if the reviewers want the form a reader would use. On the pre-registered measures it should tie the patch.
* Why nothing else helps: (b) changes nothing upstream of the store. Going down, `store.want` sends `[current]`
  (`controller.js:287`; `#parts()` with `decode: 1`), a frame that was never decoded and so is a miss in both arms. What is asked, read, decoded and painted going down is identical to today.

## 3. Is §2 fair to (b)?
* `held` is counted (`summary.mjs:37`, `run.mjs:142`, taken from the ledger at the end), but it is "reported, not gated". `decodedPerStep` and
  `cpuBusy` are reported too. `held` is the end state, not the peak. On this scroll the two are close for today, so the benefit does show up.
* (b) cannot clear the bar by design. `downShown` is identical code-path to today's (see above), so a +0.10 gain is impossible
  except by noise. The `backShown` guard is exactly (b)'s stated cost: each step back re-decodes. So (b) fails twice, by construction.
  The protocol's own prediction says so (§2, "(b) … fails the bar").
* **So (b) does not belong in a frames-shown decision.** Its question is memory against the cost of a step back. It is also the preset
  keeping its word: `presets.js:8` says "On demand: only the frame you look at", yet today holds up to the 256 MiB window.
  The fixtures cannot show that gain. On 64 frames of 2 MiB (128 MiB, inside the window, the same on every host here), memory never binds.
  A series longer than the window, or a phone, is "not run" (§Fixtures).
* Ask: the verdict for (b) should read "not a fix for the fast-scroll limit (by design). Its memory case is untested here and stays open",
  not "(b) rejected". It should report `held`, and `backWait` as the price per step back.

## 4. Prediction (theory, written blind)
* `downShown`, `downWait`, `downPaints` within the A/A spread of today's at every speed. `decodedPerStep` and `cpuBusy` the same going
  down. The back sweep adds about one decode per step.
* `backShown` near `downShown` at the same speed: near 1 at 10/s, falling at 20/s, about half at 30/s. Today stays near 1.
  `backWait` rises from about one paint to read + decode + paint. `settleMs` up by about one decode (~20 ms on g1024), since the last step (frame 0) is re-decoded.
* `held` = 1 (2 with b-best), against today's frames decoded during the scroll (up to 64).
* On ct512 (6 ms decodes), `backShown` near 1 up to 30/s: the cost hides where the decoder keeps up.
* Verdict I expect: it fails the bar, as pre-registered. It is the right shape for a memory-bound case this run does not contain.
