
## Re-review (SYSTEM-FLOW-FIX-REVIEW, 2026-12-02)

A blind review of SYSTEM-FLOW-FIX by a session that wrote neither the page, its review nor the fix. Reference: the code at `claude/eval-release` **`13ddf0ffe`** (the tip; PR 464 since the fix's `9be698166`, merged into the branch at `3f1a002be`). The fix's diff against the review's merge (`b75adac9f..3619027e2`) and the PR against the tip touch three files only: `docs/ARCHITECTURE.md` lines 3–402 (the section, nothing outside it), the one doc-comment line `server/src/transport/planner.rs:70`, and `docs/lines/client.md` (its line doc). Nothing else changed.

**Verdict: no blocker open. Merged `--no-ff` into `claude/eval-release` by this row (merge commit below).**

### The blockers and the minors, against the code at `13ddf0ffe`

* **B1 closed.** Path (a): `controller.js` `link` returns early when `!fillMode` or the fill covers the series, so `show` asks `client.requestFrame` (cancelling first only when not in fill mode); `downloader.js` `ask` → `askFor` over `wholeGroups([i])`; the fill's remainder re-issued by `release` on the ask's envelope head (`refill: "head"`). Path (b): `serveWant` moves the running run's frames into `ended`, asks up to `askDepth − owed`, and issues a new run only with `owed === 0 && ended.size === 0`. `planner.rs` serves exactly the frame asked; `wholeGroups` starts at the keyframe or at the first frame a decoder takes on (`takenOn`, PR 453). As drawn.
* **B2 closed.** `refused`: a `lost` frame the first time → `#lostOnce`, `failed` emitted, `#askAgain` (the want again with `store.lost(i)` when the store is linked, else `show(i)` if still current); otherwise `store.withhold` (out of `asked` and owed), `failed`, and `repaint` → `paint(null)` + the `withheld` event, which clears the mark and the label (`viewer.js`). `take`'s depth-cut refusal; `paint-worker.js` clears and throws the texture refusal by name; `again` fails by name after `ATTEMPTS` losses; `#paintable` = held or withheld. As drawn.
* **B3 closed.** No PR 438 credit left in the section; `take` stores every frame, `markOf` shows *NOT EXACT — reason* for `exact: false`; table row 2 says blocking is unbuilt.
* **m1 closed** (PR 466 still open at `13ddf0ffe`, as the page says). **m2 closed** (`screen.js` `LABELS`, `showExact`'s one re-ask after `exactRetryMs`, only while `#exact` is unchanged). **m3 closed** (`viewer.js` `cacheOf` for both series; `start` awaits `openCache` before the first want and the dial; `addToFill`, `serveWant`, `askFor`, `again` read the cache first; `keep` writes exact or unchecked frames; `cache.js` writes after `quiet()`, nothing evicted).
* **n1–n9** read where checked (n9: `WIRE.md:171`'s heading is the one `planner.rs:70` now names).

### Minor (not blockers; for the doc's owner, no row appended)

* **r1.** Path (b) and §The fill draw the running run's frames as always *ended*; `serveWant` keeps the run when the head is its next frame (`wanted.has(head)`, `waitAhead` 1), so a one-frame step in the fill's direction ends nothing.
* **r2.** §A refused frame labels the want-again branch *(worker view)*; it is the linked store's branch (`store.downloader`), so also the page view past the memory window.
* **r3.** PR 464 (`?client=ws`) is in the tree now merged; the page is dated to `9be698166` and draws the client's WebTransport only. Worth one arrow when the page is next touched.

### Checks

* **Gate:** `scripts/gate.sh` (full) on the merged tree: GATE_RESULT. The WASM client, the OpenJPH vendor and the XXH3 reference were built or fetched by their own scripts first, as `README.md` §Prerequisites names them.
* **Renders: not run by this row.** A headless render with mermaid 11.4.1 was refused by this session's tool permissions; nothing was worked around. The changed blocks use only constructs the review already rendered (`alt`/`else`, `Note over`, `loop`, quoted flowchart labels); the fix reports 11 of 11 rendering with mermaid 11.4.1. Not a blocker: the page is docs only and GitHub renders it on the branch for anyone to see.

**Fixtures and limits:** a read of code and docs against `13ddf0ffe`; nothing timed. The page's measured labels inherit their sources' fixtures (three DBT volumes `dbts_a1`, `dbts_b1`, `dbts_c1`, the lab's sets, one 3- or 4-core cloud host, SwiftShader, loopback; round 2's one phone and one laptop on home Wi-Fi; no real link, no breast cine).

**In plain words, for the owner:** the system drawing that goes into the release's material now matches the release code on every point the first review found wrong: a jump's two code paths are drawn apart, a refused frame is withheld and the screen cleared (with one more try if the connection was lost), and the page no longer claims that a frame failing its lossless check is blocked; it says plainly that such a frame is still painted, marked NOT EXACT. Three small imprecisions remain, none changing what a reader would conclude. The release's tests pass with the page merged, and it is now part of `claude/eval-release`. I could not re-draw the diagrams myself here; the session that fixed them did, and nothing in the changed lines is new to Mermaid.
