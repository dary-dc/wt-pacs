state: done
started: 2026-12-09 11:36 UTC
heartbeat: 2026-12-09 12:16 UTC
by: Yj9haoz9
outputs: claude/api-v0-d3 584924c02 (from claude/api-v0-d1 88d9dcf9d: 0e2fd547d configOf and tests, 5908997f4 api-v0.md §5 and docs/lines/client.md, c3c2375c5 client/README.md, 714c00b87 configOf returns opts as given, 584924c02 dispatch-rig's clone test); API-V0-D3-CONFIG/mutants.txt, gate-584924c02.txt; no PR (none named), not merged
## Resume
2026-12-09 11:36 UTC: claimed. Next: claude/api-v0-d3 from claude/api-v0-d1 (88d9dcf9d); read view.js/downloader start, refuseUnstartable, api-v0.md §5 option C2.
2026-12-09 11:39 UTC: built and pushed 0e2fd547d (configOf, PRODUCT_KEYS, LAB_KEYS; tests; 5 mutants killed). Next: the gate whole on the tip (PYTHON=.venv/bin/python scripts/gate.sh), docs/design/api-v0.md §5 marked taken, docs/lines/client.md.
2026-12-09 11:40 UTC: docs pushed (5908997f4, c3c2375c5); mutants A-E killed (API-V0-D3-CONFIG/mutants.txt). Prerequisites building (/tmp/claude-0/prep.sh: wasm32 target, wasm-pack 0.15.0, cargo-audit 0.23.0, playwright 1.56.1, fetch_openjph.sh, fetch_xxh3.sh, .venv from ingest/requirements.txt, dockerd, meson 1.9.1, ingest/tools.sh). Next: PYTHON=.venv/bin/python scripts/gate.sh on c3c2375c5, log to API-V0-D3-CONFIG/gate-c3c2375c5.txt; then the Result. If stalled: rebuild these and re-run the gate; the code, docs and mutants stand.
2026-12-09 11:57 UTC: the gate on c3c2375c5 failed at client/view/window.test.mjs (it starts the downloader directly with decoders unset; the copy no longer skipped undefined). Fixed in 714c00b87: the downloader's copy as at the parent, configOf returns opts as given, its unset-key test withdrawn. Gate re-running on 714c00b87.
2026-12-09 12:02 UTC: mutants A, B, D, E re-run on 714c00b87, all killed. The gate on 714c00b87 failed at client/contract/run_browser.sh: dispatch-rig's clone test sent an unlisted key, now refused by name before the clone. Fixed in 584924c02 (the function rides inside decoder); the contract step alone green (dispatch 755/755 ts, 85/85 wasm; contract 52/52 each). Whole gate re-running on 584924c02.
2026-12-09 12:16 UTC: the whole gate OK on 584924c02 (816 s). Done. Next: API-V0-D3-CONFIG-REVIEW.
## Result
Decision (4), option C2, on `claude/api-v0-d3` at `584924c02` from `claude/api-v0-d1` `88d9dcf9d`. **No owner decision asked.**
* **Built** (*read*): `consumer.js` lists the 15 product keys (`PRODUCT_KEYS`) and the 7 lab keys (`LAB_KEYS`: `decode`, `survival`,
  `readMin`, `startOnNeed`, `recycleAtBytes`, `decoderWorker`, `pixels`), each with its unit, as code; `configOf` replaces
  `refuseUnstartable` and refuses an unlisted key by name (`unknown option "askdepth"`). `View.dial` and `connect` call it before
  anything starts. The viewer's decoder levers (`refuseWebCodecs`, `copyBuffer`, `pack`) go to the decoder only. `?opts`, `?fill=0`,
  `?window=v0` unchanged. The downloader's copy is as at the parent.
* **Departures from the brief, stated**: (1) the list is code, not a JSDoc type: nothing type-checks the client's JS, `consumer.js`
  sat at 30 of 32 comment lines, and a test holds the lists equal to the downloader's `cfg.<key>` reads both ways. (2) "The
  downloader no longer copies every key": met on the product path (every key it copies has passed `configOf`); the copy is
  unchanged because direct starts (`window.test.mjs`, `downloader.test.mjs`, the dispatch rig) send unset keys and failed without
  its skip. (3) Lab keys are refused by name, not by origin: the deployed host already refuses `?opts`, lab pages are not deployed.
* **Tests** (*measured*, node): unknown keys refused by name; every listed key taken; the lists equal the reads; no Worker for an
  unstartable config (the D1 review's M1). Mutants A, B, D, E killed (`mutants.txt`). The dispatch rig's clone test moved inside
  `decoder` (an unlisted key is now refused before the clone).
* **Gate** (*measured*): `PYTHON=.venv/bin/python scripts/gate.sh` on `584924c02`, GATE OK in 816 s, decoders rebuilt to the committed
  bytes, contract 244/244, dispatch 755/755 ts and 85/85 wasm, contract 52/52 each, viewer check 7 arms, levers ok, perf counts 9 as
  the baseline, three absence checks OK. Skipped by name: namespace link test, native painter and window, stacks end to end, the
  viewer's cross-codec arm and Firefox, the web host's check (no nginx).
* **Not timed** (*read*): no await, message or Worker moved; `View.dial` runs one key lookup in place of three checks. No boot-stamp run.
* **Seen, not fixed**: `lab/av1/delivery/{top-first,total-time}/page.js` pass `onPreview` (a function) to `connect`; it failed the
  clone before, it is refused by name now.
* Fixtures and limits: the gate's own (3-frame viewer series, SwiftShader, fake sessions, 24-frame perf series); one cloud container,
  headless Chromium only.

**For the owner, in plain words.** The downloader used to copy whatever settings it was handed, so a misspelt one was ignored without
a word. Now one list in `consumer.js` names every setting it reads, with its unit, and the lab's seven apart. Anything else stops the
viewer with the setting's name, before a worker starts. A test fails if the list and the downloader's reads ever disagree. Nothing on
the opening path moved, and every check in the gate passes.
