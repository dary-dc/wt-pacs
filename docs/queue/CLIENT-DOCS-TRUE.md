state: done
started: 2026-12-06 01:33 UTC
heartbeat: 2026-12-06 01:38 UTC
by: 691DxzLK
outputs: claude/client-docs-true at ebf428b7a (from claude/release-2026-12-04 abc59e2c7; commits 6d5c79b98, c3ca4ed35, 60010e567, ebf428b7a); docs only; no PR (the row names none; it joins RELEASE-1207 after CLIENT-DOCS-TRUE-REVIEW, appended)
## Resume
Done 2026-12-06 01:38 UTC. Nothing left to resume; CLIENT-DOCS-TRUE-REVIEW is due (blind, its brief).

## Result

**The client's documents now say what the code at `abc59e2c7` does** (read from the code; nothing run but the gate's doc steps).

* `docs/design/client.md` §1: `View` has no `optimal()` (Amendment 13: no way back from exact); its calls (`show`, `exact`, `setDisplay`, `resize`, `repaint`, `valueAt`, `play`, `pause`, `metrics`, `strip`; `boot`, `connect`, `connectExact`, `close`; lab `ledger`, `check`, `cine`, `tick`) and events (`renderer`, `progress`, `shown`, `withheld`, `waiting`, `failed{scope}`); intents go to the view worker only. §2 gains **the life of one frame** in ten steps, a file and a function each.
* `docs/client/design.md`: one view (not "both views built"); the cine on the view worker's own timer (source `timeout`; the other sources lab-only); the exact frame takes its slice's place in the store (not "held beside"); the credits rule marked *decided 2026-10-29, not built* (a decoder takes two at a time, `perDecoder`, freed at `done`; the ack only ends the record); transferred pixels the default since 12-03 (it still read "awaiting the owner"); the store-only-talks rule qualified (the controller asks the exact downloader itself). Its page `design.html`: the same, the cache box moved to the downloader's lane, OPFS built, screenshot checked, no console error.
* `docs/ARCHITECTURE.md`: the browser's flowchart and the seven browser flows redrawn with the page view gone (opening, fill, jump, cine on the worker's timer, window and level, the exact frame held in the store with the *waiting* path, refused frame, cache); §Messages rewritten from `command`/`toConsumer`: 12 to the downloader (link, start, dial, want, ask, ack, check, metrics, undelivered, fill, cancel, close) and 12 back (started, pixel-port, frame, failed, kept, cached, uncached, metrics, resumed, recycled, cancelled, closed), the decoder's frame on the pixel port, each with its product sender (`fill`, `cancel` have none); the view worker's intents, calls and events; the docs-against-code table's rows 1 and 4 closed, row 8 corrected; §The viewer and the consumer's paragraph no longer say the page view is the default.
* Found on the way: `docs/lines/client.md` said the tag `view/page-last` was not pushed; it is on origin at `23367a270` (corrected).
* Gate: its doc steps ran green (comment budget, `check_links.py` 0 unresolved of 4 380 links, its test, personal paths). The code steps were not run: no code changed. The Mermaid blocks were not rendered (a browser render was refused in this session); the review is asked to.
* Fixtures and limits: none measured; every claim read from the code at `abc59e2c7`; numbers kept are the documents' own, with their labels, some marked *before the one view*.

**For the owner, in plain words.** The pages you will read this week described a client that no longer exists in places: a second "page" view removed on 12-02, a button back from Lossless that was never built, a cine clock said to be lab-only when it is the product's, a limit on frames in flight ("credits") that was decided but never coded, and a message list with 11 entries where the code has 24. Each of those is now corrected in place against the code, with the date. The new "life of one frame" in `docs/design/client.md` §2 is the reading path: ten steps from your scroll to the paint, each naming the file and function to open, so you can follow one frame through `view.js`, the controller, the store, the downloader, a decoder and the painter in one sitting.
