# VIEWER-SCROLL-FRAMES-IOS-REVIEW: findings

Blind review (this session wrote none of the work) of `claude/viewer-scroll-frames-ios` at `1b8a235f6`, draft PR 957 into
`claude/viewer-scroll-hold-fix`, against its brief in `docs/queue-measure-2026-12-22.md` and §Reviews, 2026-12-26. Not merged
(the row says so).

## Checked

* **Pushed before the counted run.** Protocol at `62266fcde` (01:27:06 UTC; setup run 51877449786 started 01:27:11), amended at
  `3535fcdcf` (02:21:11; the amendment moves the paint's stamp from `placePass`'s `drawArrays` to the canvas's `clear`, said in
  the page with its reason from the setup run). The counted run 51883261759 ran at `3535fcdcf`, started 02:21:16 (API). Between
  `3535fcdcf` and `1b8a235f6` the page gained §Results, §Verdict and the plain-prose part only; no protocol line changed.
* **The rows are the run's.** The run's artifact `viewer-scroll-frames-ios` is byte-identical to
  `lab/viewer-shell/runs/51883261759/` (rows, toolchain, runtimes). `frames_read.py` on the rows gives `read.txt` byte for byte,
  and the setup run's too.
* **Interleaved and seeded as written.** All 27 rows: the arms in `random.Random(20261226 + int(f"{round}{k}"))`'s order and the
  phases in `random.Random(20261225 + …)`'s, per round and runtime; probe `window` only; every visit painted.
* **The numbers recompute** from the raw `frames`, `frameGaps`, `paints`, `longGaps`, `span` by an independent reader
  (`recompute.py` here, not `frames_read.py`): every cell of the Results table (idle and scroll frames and p95 gaps, held
  shares, paints 4–56 and 4–64, superseded 94 of 389 and 102 of 486, 56–59 slices shown), the per-runtime medians (viewer
  111–181, still 116–187, empty 226–300), the viewer's median paint p95 404–2279 ms against the loop's 60–137, `viewer`−`still`
  −95 to +158 with ten below zero and eight above, `empty`−`still` 0 to +194, never below zero; but see m2.
* **WebKit's source, verbatim** at `6cd733493799` (fetched 2026-12-26): `WebGLRenderingContextBase.cpp:719`,
  `OffscreenCanvas.cpp:503` (`postTask` … `commitToPlaceholderCanvas()`), `PlaceholderRenderingContext.cpp:48–53` (`copyFrame`,
  `tryCopyToLayer`), `GraphicsLayerCARemote.mm:161,179` (`AsyncSetLayerContents`), `RemoteLayerTreeHost.mm:405–411`,
  `RemoteLayerTreeDrawingArea.mm:395–397` and `displayDidRefresh` at 542–555. Each quote is there as given (with its `…`). See m3.
* **The arms.** `still` differs from `viewer` only by `paints.js`'s `STILL` (set and checked by `hold.sh`'s `grep`); its stamps
  come from the same `clear` branch that skips the draw, so the skip ran wherever a stamp exists. No arm is below its best for
  the question: `viewer` is the product's page as built on the base branch.
* **Code.** Only `lab/`, the new workflow, the page and `docs/lines/app.md` change; nothing in `client/` or `server/` (the view
  worker is patched in the run's copy). The workflow: push to its own branch only, `permissions: contents: read`, no secret,
  actions pinned by commit, no existing workflow changed. `frames_read_test.py` 6 pass (`lab/viewer-shell` 22); six mutants of
  `frames_read.py` (bisect side, the superseded test, a null for zero paints, the unpainted guard, p95 to p50, an off-by-one
  pairing) each killed. `node --check` on `load.js` and `paints.js`, `bash -n` on `hold.sh`; comment budget ok; the links on the
  merged tree resolve as on the target (the same three unresolved, none new). Simpler form: none seen.
* **Merged tree.** `1b8a235f6` merges into `claude/viewer-scroll-hold-fix` (`origin` tip) with no conflict; `docs/lines/app.md`
  7 681 bytes, under 12 288.
* **Gate.** `scripts/gate.sh --quick --no-browser` stops at its prerequisites in this container
  (`missing client/transport/wasm/pkg/transport_wasm_bg.wasm`; no wasm target or `wasm-pack`, nothing installed); CI ran no gate
  on `1b8a235f6` (no check runs on it). The change touches no file the gate builds or tests beyond the lab's Python, run above.

## Blockers

None.

## Minors (wording and figures; no fix row, by §Rules of this file, *A line doc over its size*)

* **m1 — the cause is said to be "the scroll itself"; the empty page contradicts it.** `lab/viewer-shell/empty.html` has `#view`
  and `#slice`, so the empty arm gets the same scripted wheel and `input` events every 16 ms, and its loop does not slow
  (`empty`−`still` ≥ 0 in all 18 pairs). So the slowdown comes with **our viewer's work under the scroll other than the place
  pass**, not with scrolling a page. Verdict bullet 1 ("from something `still` keeps (the input, …)") should drop "the scroll
  itself" and "the input", and add the window pass into the framebuffer object, which `still` keeps (§Arms says so; §Limits names
  only the place pass's GPU work). The plain prose's "the slowdown comes with scrolling the page itself" should read: it comes
  with the rest of our viewer's work while scrolling (fetching, decoding, preparing the picture off screen, the status line),
  not with drawing the picture, and what part is not known. The decision's row is unchanged: the pre-registered row 2 is "the
  loop slows without our paints reaching the canvas".
* **m2 — the paired middle values.** "the middle two −8 and +10" are the 10th and 11th of the 18 sorted differences; the middle
  two are −21 and −8 (median −14.5): the viewer runs about 14 frames fewer than `still`, inside the spread. Same reading, the
  figure corrected.
* **m3 — the worker-direct path has a condition.** `PlaceholderRenderingContextSource::setPlaceholderBuffer` sends the frame from
  the worker only while `!m_layerContents->needsFrameBuffers()`; otherwise it clones the buffer and copies it from the main thread
  (`callOnMainThread` … `copyFrame`). And on Cocoa a WebGL frame may take `setPlaceholderSurface` → `tryDisplaySurface`, which
  also sends `AsyncSetLayerContents` directly. T1 should name the condition and that which path our page takes is not read.

## Ready

Ready to merge: `claude/viewer-scroll-frames-ios`, `1b8a235f6` (into `claude/viewer-scroll-hold-fix`; not merged by this row).
