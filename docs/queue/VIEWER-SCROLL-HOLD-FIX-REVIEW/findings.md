# VIEWER-SCROLL-HOLD-FIX-REVIEW: findings

Blind review (this session wrote none of the work) of `claude/viewer-scroll-hold-fix` at `bd8ae0277`, draft PR 928 into
`claude/release-v0`, against its brief in `docs/queue-measure-2026-12-22.md` and §Reviews, 2026-12-26.

## Checked

* **Pre-registered.** The page's protocol at `f1331fda4` (21:35 UTC), amended at `351fe722f` (22:14) after the first setup
  run; the counted run 51860602448 ran at `4f6626fe5` (22:55), whose only tool change is `load.js` making its
  `MessageChannel` only under the `channel` probe, said in the page. Between `4f6626fe5` and `bd8ae0277` the page gained
  §Results, §Verdict and the plain-prose part only; no protocol line changed.
* **The rows are the run's.** The run's artifact (`viewer-scroll-hold`) is byte-identical to
  `lab/viewer-shell/runs/51860602448/` (rows, read, runtimes, toolchain, no-ios-27). `hold_read.py` on the rows gives
  `read.txt` byte for byte.
* **The numbers recompute.** An independent reader (not `hold_read.py`) over the raw gaps gives every number of §Results:
  the medians and ranges of the held share under both probes, the `window` probe's longest gap (13, 12, 21, 21, 105,
  135 ms) and gaps over 50 ms (0–2, 0–3), the mean waits (0.0–0.1 and 0.4–3.9 ms under `window`, 178.8 ms the
  `channel` maximum on the empty page), the page's JS share 0.000–0.024, and the callbacks' totals (wheel 796 ms,
  `oninput` 732 ms; the view worker's messages 429 ms over the scroll phases, the page's 437 ms being all phases).
* **Interleaved.** In every round and runtime the four arms ran in `random.Random(20261226 + round·10 + k)`'s order and
  the phases in `random.Random(20261225 + round·10 + k)`'s, as the page names; rounds and runtimes in time order
  1·(26.2, 26.4, 26.5), 2·(…), 3·(…). 36 of 36 visits painted. There was no before-and-after pair: nothing was removed
  (the brief's second outcome), so no `before` arm was owed.
* **The empty-page control rerun**, unchanged tools, two rounds: see §Rerun.
* **Code.** Only lab files, the new workflow, the page and `docs/lines/app.md` changed (25 files from the merge
  `03001d65c`); no product file. `callbacks.js` wraps listeners, `on…` setters, timers, frames and observers of
  origin scripts; `load.js`'s default stays the finding's `channel` loop. `comment_budget.sh` ok. `hold_read_test.py`
  passes; five of six mutants redone fail it (m1 is the sixth). CI's gate on PR 928 fails only at
  `client/transport/ts/product_test.sh` (`build.sh --product wrote: app-session.js …`), inherited from PR 923 through
  `03001d65c`; LINK-IPHONE-LEAN-FIX owns it. `scripts/gate.sh` not run in this container.
* **The simpler form.** Nothing removed, and the measurement says nothing should be: the viewer's own JS is ≤ 2.4 % of a
  scroll and the main thread is free 0.88–0.96. No simpler tool would have told the probe's wait from the thread's.

## Blockers

None.

## Minors (none blocks; gathered at the end, §Rules of this file)

* **M1, a recorded signal not reported.** While the viewer scrolls, the main thread's `requestAnimationFrame` cadence
  falls although the `window` probe sees it free: under `window`, 134–258 frames per 5 s phase and a p95 frame gap of
  40–113 ms (medians by runtime 49–86 ms), against 155–300 frames and 18–116 ms (most 18–37) on the empty page and 18–30
  ms for the viewer at rest (`read.txt`'s `rAF p95` column; *measured*, simulators, behaviour only). The page's
  "the rest is the engine's work … unattributed" is right, but a reader's picture reaches the screen through that
  rendering loop (the painter's `OffscreenCanvas` placeholder lives on the page; *theory*, WebKit not read here). Why no
  fix row: nothing here names a cause in our code, the empty page also reaches 116 ms once, and no simulator time is a
  phone's. Action: the page's §Results should quote the rAF column beside the held share, and the phone row that owes
  the `window` probe during a finger's scroll should read the frame gaps too.
* **m1, a surviving mutant.** `hold_read.blamed`'s `start <= t` made `start < t` passes every test: a callback that
  starts exactly at a gap's start is not tested. The page's gap split is no longer what the verdict reads (the JS share
  is), so no number of the verdict moves.
* **m2, the decision table kept its first criterion.** The amendment at `351fe722f` made the page's JS share the reading
  ("the gaps' split bounds nothing"), but §The decision's first outcome and P3 still speak of callbacks *starting in*
  held time; read literally under `channel`, callbacks start in 0.60–0.97 of the viewer's scroll gaps. The verdict
  follows the amendment, which was pushed before the counted run; the table and P3 should say so in place.
* **m3, "the rest is the engine's work".** Promise reactions of tasks the page did not register (a `fetch`'s, an
  `await` resumed by the engine) are not timed by `callbacks.js`; the remainder is "not in a timed callback", an upper
  bound on the engine's share, not a measurement of it. The main thread's total hold (0.04–0.12) bounds both.
