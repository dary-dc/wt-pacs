# Surface census, client: start options, URL parameters, exports (by reading)

Tree: `claude/surface-census` = `origin/claude/release-v0` `524e57ed0`. Read only, nothing run. "Deployed set" = `deploy/web-files.sh:12-24`
(product `WEB_SET`) plus the TS bundles `client/transport/ts/build.sh --product` makes (`dist/session.js`, `dist/ws-session.js`).
Each verdict was checked with `git grep` over the whole tree (lab/, scripts/, deploy/, docs/ included) unless it says *not checked*.

## 1. URL query parameters

Read in: `client/viewer/head.js:4-39`, `viewer.js:16-387`, `view/presets.js:19-20`, `dial-link.js:60-77`, `screen.js:110`,
`telemetry.js:16,34-41`, `list.js:117-128`; lab ones in `lab/viewer/levers.js:13-36`, `lab/viewer/hooks.js:12,37,81`, `lab/viewer/check-page.js:23`.
`client/transport/*`, `client/view/*` (other than presets), `client/decode/*`, `index.html` and `list.html` read none.

| Param | Read (file:line) | Set by | Verdict |
|---|---|---|---|
| `series` | head.js:7-10, viewer.js:41,274 | list.js:12 (the list's links), README, checks, deploy README | product |
| `delivery` (`view`/`exact`/`level`) | head.js:35, viewer.js:66, pair.js:41-45 | list.js:12,38-39 | product |
| `port`,`n`,`size`,`bits`,`lossy`,`fp` (dialling link) | head.js:35, dial-link.js:60-77 | list.js:11 via `dialFields` (dial-link.js:45-55) | product |
| `client` (`ts`/`ws`/`wasm`) | head.js:39 | gate.yml:202 (`client=ws` against the product image), README, client/README.md:816 | product (the manual UDP-blocked fallback; also COMPLEXITY item 8's context) |
| `preset` | presets.js:20 | series-check.mjs:193, lab/phone; README client:649 | product |
| `fill=0` (alias of `preset=on-demand`) | presets.js:16,20; also lab levers.js:33, check-page.js:23 | README.md:186,367; check.mjs:468,542; demo-check.mjs:236; series-check.mjs:143; crafted.mjs:81; lab/page-open/order-trace.mjs:128 | lab/test alias (README teaches it) - MERGE M1 |
| `window=v0` (alias of `preset=wider`) | presets.js:16,20 | level-check.mjs:109, order-trace.mjs:128, crafted.mjs:143-147 | lab/test alias - MERGE M1 |
| `view` (refusal of anything but `worker`) | viewer.js:273 | crafted.mjs:142,145,146 only (docs mention `?view=page` historically) | test (a tombstone for a removed option) |
| `overlay=1` | viewer.js:31, screen.js:110 | list.html form (list.js:119-128), README:246,283,367 | product |
| `strip=1` | viewer.js:33,387, screen.js:110 | list.html form, README client:788 | product |
| `telemetry=1` | telemetry.js:16 (`byAddress`), viewer.js:381, screen.js:110 | list.html form, README:386, telemetry-check.mjs | product |
| `team=1`/`0` | telemetry.js:37-41 | README.md:391, telemetry-check.mjs:71 | product |
| `opts`,`wt`,`hash`,`metadata`,`post`,`origin`,`busy`,`cine`,`check`,`deadline`,`mutate`,`trace`,`settle`,`after` | listed head.js:5 (refused unless `/lab/viewer/levers.js` loads); read levers.js:14-35, hooks.js:12,37,81 | lab scripts, check.mjs, crafted.mjs | lab (head.js:5,11-13 is the product's guard: product) |
| `metrics=1` | nobody (screen.test.mjs:10, telemetry.test.mjs:13 use it as a non-param) | lab/page-open/order-trace.mjs:129 | none (a lab script sets a dead param) |

## 2. Start options

### 2a. Downloader `start` config (`consumer.js:14-42` lists them; `configOf` consumer.js:234-249 refuses others; read downloader.js)

| Key | Read (downloader.js) | Product sender | Other senders | Verdict |
|---|---|---|---|---|
| `transport` (session module URL) | :135 | viewer.js:293,362 | lab pages | product |
| `transportFile` | :123,133,146 | viewer.js:295,363 | | product |
| `wsUrl` | :927 (`dial.wsUrl`), :141 | viewer.js:346,366 | | product |
| `decoder` | :768 (init msg) | viewer.js:286-288,302,368 | `?opts` override (lab) | product |
| `decoders` | :26,103,137,191 | viewer.js:367 (`1`, exact series) | tests, rigs | product |
| `perDecoder` | :26,147-164,403 | **none** (default 2) | dispatch-rig.ts:91, downloader.test.mjs:291,337,475... | test (listed as a PRODUCT_KEY) |
| `askDepth` | :26,408,459,464 | **none** (default 4) | dispatch-rig.ts:93, downloader.test.mjs:475 | test (listed as a PRODUCT_KEY) |
| `digests` | :768 | viewer.js:291,296,364 | | product |
| `groupLength`,`frameCount` | :122,138,768 | viewer.js:297 | | product |
| `levels` | :265-278,333 | viewer.js:298 (and again inside `decoder`, viewer.js:288) | | product - MERGE M3 |
| `cache` | :102 | viewer.js:299,365 | `cache:false` lab/page-open/*.mjs:138-145 | product |
| `keepMs` | :346,356,749 | viewer.js:300 | | product |
| `want` | :113 | view.js:72 (renamed from `firstWant`), view-worker.js:84 | | product - MERGE M4 |
| `decodeFirst` | :113 | view-worker.js:85 | | product |
| LAB_KEYS `decode`,`survival`,`readMin`,`startOnNeed`,`recycleAtBytes`,`networkChange`,`transportFileOnFailure`,`decoderWorker`,`pixels` | :106,138-139,189-191,264,645-652,133/146,762, decoder.js:19 | none | `?opts` (levers.js:15), lab/session-survival/page.js:86-88, lab/av1/delivery/*, lab/phone | lab (see Already covered / not candidates) |
| `?opts.refuseWebCodecs` (stripped before configOf, viewer.js:285-287) | av1.js:36 | none | demo-check.mjs:19 `--refuse-webcodecs`, README:249,267, lab/proposals/r5 | lab lever that exercises a product route (dav1d fallback) |

### 2b. TS session (`frame-session.ts`, `session.ts`, `ws-session.ts`) and the WASM session

| Item | Defined | Product caller | Verdict |
|---|---|---|---|
| `connect(url, cert, options)` | session.ts:29, ws-session.ts:21, session-adapter.js:11 | downloader.js:143 | product |
| `options.fill` | frame-session.ts:13 | downloader.js:140 | product |
| `options.wireBuffers` | :15 | downloader.js:137 | product |
| `options.dialMs` | :18 | downloader.js:138 (survival on, the default) | product |
| `options.readMin` | :21 | downloader.js:139 only when `cfg.readMin` (lab key) | lab (WASM ignores it: wasm/src/session.rs:27-34 has no getter) |
| `options.wsUrl` | :23 | downloader.js:141 | product (ws-session only) |
| `requestFrame(i, onHead)` | frame-session.ts:231, wasm lib.rs:32 | downloader.js:521 | product |
| `fillFrames` | :250, lib.rs:38 | downloader.js:586 | product |
| `releaseWireBuffer` | :292, lib.rs:51 | downloader.js:287,775 | product |
| `stats()` | :282, lib.rs:61 | downloader.js:301,352,463,582,599,609,899 | product |
| `close()` | session.ts:101, ws:67, lib.rs:66 | downloader.js (3 sites) | product |
| `link()` | session.ts:92 (TS only) | downloader.js `telemetry` handler (`session?.link?.()`) | product |
| **`endStream()`** | frame-session.ts:277-280; wasm lib.rs:56-60 → session.rs:661-670; `end_stream` op wire.ts:6 | **none** (downloader never calls it; native client: no hit) | test (client/contract/clauses.ts:25,126-158,372-377) |
| `export type {...}` re-export | ws-session.ts:10 | none imports it | none |
| `export type {...}` re-export | session.ts:18 | client/telemetry/session-telemetry.ts:25 | test tooling |

### 2c. View (page half `view.js`, worker `view-worker.js`)

| Item | Defined | Sent by | Read | Verdict |
|---|---|---|---|---|
| start: `canvas`,`meta`,`decode`,`keepMs`,`size` | view.js:54 | viewer.js:102 | view-worker.js:51-56 | product |
| start: `lab.settle` | view.js:35,54 | viewer.js:102 (`levers.settle`) | view-worker.js:54 | excluded (moving the lab's code out) |
| start: `lab.check`, ctor `lab.watch` | view.js:35,42,95 | viewer.js:102 (`hooks?.check/watch`) | view-worker.js:55,139 | lab |
| `View.dial({worker,...})` / `connectExact({worker,...})` `worker` option | view.js:64,66,83-84 | **nobody passes `worker`** (grep `worker:` in client/, lab/) | | none |
| `connect` call's `url`,`certHash` | view.js:97 | view.js:77/#join | view-worker.js:76,82 → `DownloaderClient.connect` with `dialled: true` (view-worker.js:88), where consumer.js:88 skips them | none (dead fields) |
| `View.connect(url, cert, opts, issuedAt, dialled)` | view.js:77 | viewer.js:344 (passes `dialled`: url/cert/opts unused), :350 | | product, 3 args dead on one path - MERGE M5 |
| `show`,`exact`,`setDisplay`,`resize`,`telemetry`,`play`,`pause`,`playing` | view.js:120-176 | viewer.js | view-worker.js INTENTS/CALLS | product |
| `strip()` | view.js:154 | strip.js:91 | view-worker.js:138 | product |
| **`valueAt(x,y)`** | view.js:142-144 → view-worker.js:131 → controller.js:500-515 (+ `import("../paint/reference.js")` :505) | **nobody** (no viewer/lab caller) | view.test.mjs:50, controller.test.mjs:95-103,992 | test |
| **`tick(t, vsync)`**, `play(..., source)`, Cine `posted` | view.js:162-169, view-worker.js:104-107,118, clock.js:14-19 | `tick`: nobody but view.test.mjs:93; `source`: only `"timeout"` (default; levers.js:83 passes it explicitly); all three removed 2026-12-25 at the owner's yes | | test |
| `repaint`,`ledger`,`cine`,`check`,`close` | view.js:138,146,181,186,190 | lab/viewer/hooks.js:69-81, levers.js:88 | view-worker.js:130-140 | lab (the product page never calls them, not even `close`) |

### 2d. Decoder factory (`decoder.js` init message, downloader.js:768) and paint worker

| Field | Read | Sender | Verdict |
|---|---|---|---|
| `toConsumer`,`decoder`,`groupLength`,`digests` | decoder.js:18-24,49 | downloader.js:768 | product |
| `pixels` (`"shared"`) | decoder.js:19 → frame-buffer.js:2-6 | `?opts` lab (lab/phone viewer_cells.py:56) | lab; decision owed (docs/client/design.md:306-310) |
| `decoder.glue/wasm/dir/sha256` | wasm-glue.js:12-16 | wasm-glue.js:36-40 `built()` via viewer.js:45 | product |
| `decoder.levels` | htj2k.js:40 | viewer.js:288 | product - MERGE M3 |
| `decoder.codec` | decoder.js:21, consumer.js:238 | viewer.js:287 | product |
| `av1.init(d, load)` 2nd arg | av1.js:14-15 | av1.test.mjs:203,336,397,438 only | test seam |
| paint-worker `start(offscreen,onLost)`; `paint({frame,same,display,width,height,dpr})` | paint-worker.js:193,217 | view-worker.js:47,61 | product |
| `paint({read})` (readback) | paint-worker.js:228,243 | lab/viewer/check-view.js:82, client/paint/check.html:43 | lab/test |
| `paint({settle})` | paint-worker.js:244-245 | | excluded (moving the lab's code out) |
| paint-worker's own `self.onmessage` (start/painted) | paint-worker.js:250-265 | client/paint/painter.js:15 (Worker) ← client/paint/check.html only | test (once painter.js leaves the product, this handler is the paint check's alone) |

## 3. Exports of the deployed set

Scripted census of 147 `export` lines (all files of §Deployed set; raw: `scratchpad/exports.tsv`), each `git grep -w` over client/, lab/,
scripts/, deploy/. Every export not listed below is imported by another product file. Of the rest, those used inside their own file and
imported only by tests (touch.js:4-20, strip.js:4-33, telemetry.js:3-9,78, list.js:48-96, cache.js:5, consumer.js:14,32, voi.js:35,
controller.js:35,60, dial-link.js:106) are product code exported for a test: not candidates.

| Export | Imported by | In-file use | Verdict |
|---|---|---|---|
| `DELIVERIES` pair.js:41 | nobody | pair.js:45 | `export` unneeded (none) |
| `SOURCES` clock.js:43 | nobody | clock.js:19 | `export` unneeded (none) |
| `export type {…}` ws-session.ts:10 | nobody | — | none |
| `decodeFodMsg` wire.ts:21 | client/contract/fake-transport.ts:8,202 | — | test (4 lines in a product file) |
| `samplesOf` controller.js:20 | lab/viewer/check-view.js:4 | controller.js:512 (`valueAt` only) | lab once `valueAt` goes |
| `paintReference` reference.js:30 | paint check.html, native.mjs, window.mjs, lab check-view.js | — | test/lab; the product loads reference.js only for `toSource` in `valueAt` (controller.js:505) |
| `finish` htj2k.js:11 | lab, tests | htj2k.js:79 | excluded: COMPLEXITY item 3 (the JS range pass) |
| `Painter` painter.js:2 | client/paint/check.html | — | excluded (moving the lab's code out) |

## 4. Config the page fetches

**Transport file** `/wt/dev-transport.json`, `/wt/<id>/dev-transport.json` (writers: server/scripts/gen_dev_cert.sh:39-43, deploy/server-start.sh:31-32,
scripts/series-root.sh:24-25, scripts/demo-pair.sh:29, deploy/check_equivalence.sh:61-62; served by dev-server.py:68-72, nginx template:84-103).

| Key | Read (product) | Verdict |
|---|---|---|
| `wt_url` | viewer.js:274,346,350,371; downloader.js:824-826; dial-link.js:90 (`checkDial`); list.js:90-92 (`dialPort`) | product |
| `cert_sha256` | viewer.js:350,371; downloader.js:824-826; dial-link.js:91; list.js:92 | product |
| `ws_url` | viewer.js:346,366; downloader.js:824-826 | product |
| `client` | head.js:39 (page's own file only); dial-link.js:92; list.js:92 | product. The per-delivery and exact-series files' `client` is fetched but ignored (viewer.js:76 and :362 take the head's): by design, one client a page |

Other fetched config: `/series/index.json` (list.js:106, an array of ids: product); `/visit-report` GET status only (telemetry.js:73: product);
`client/decode/wasm/build/manifest.sha256` (wasm-glue.js:28-36, `<sha256>  <path>` lines: product). Metadata keys: not this census (*not checked*).

## MERGE list

* **M1. `?fill=0` / `?window=v0` and `?preset=`**: two names for one choice; presets.js:15-16 says so ("The links of the lab's scripts, kept as aliases").
  Every setter is a check, a lab script or README prose (table §1). Lab levers.js:33 and check-page.js:23 also read `fill=0` for their own use.
* **M2. The transport file's URL is spelt in four places** (head.js:9-10, pair.js:17, pair.js:50, viewer.js:363), and **`transport` names three
  things**: the file's URL (`viewerSeries.transport`, `pairOf().transport`), the file's JSON (`delivery.transport`, `pair.transport` after
  pairFetched viewer.js:339 overwrites the URL with the JSON, which is why :363 rebuilds the URL), and the session module's URL (config
  `transport`, consumer.js:15). Same for `transportFile` vs `transport` as the URL.
* **M3. `levels` travels twice in one start**: `cfg.levels` (viewer.js:298, read by downloader.js) and `cfg.decoder.levels` (viewer.js:288, read
  htj2k.js:40), while its sibling `groupLength` reaches the decoder as its own init field (downloader.js:768 → decoder.js:22). Net lines ~0; one source.
* **M4. `firstWant` is `want`**: viewer.js:303 names it `firstWant`, view.js:64,72-73 renames it `want` and also keeps it as `sent`.
* **M5. `View.connect(url, certHash, opts, issuedAt, dialled)`**: with `dialled` given (viewer.js:344) the first three are unused; the worker's
  `connect` message then carries `url`/`certHash` that `DownloaderClient.connect` skips under `dialled: true` (consumer.js:88).
* `keepMs` reaches both the downloader (viewer.js:300) and the controller (viewer.js:102 → view-worker.js:53): not mergeable, the early dial starts
  the downloader before the view worker exists (view.js:60-63). Listed for completeness, no candidate.

## CANDIDATES

| # | What | Verdict | Lines that go (est.) | Kinds gone | Reader loses | Fix-row sketch |
|---|---|---|---|---|---|---|
| C1 | `valueAt` across view.js:142-144, view-worker.js:131, controller.js:500-515; reference.js and its import leave the product's web-files (deploy/web-files.sh:11,16; list.test.mjs:91) | test | ~20 product, ~12 test; reference.js (70) out of the image | `valueAt` call | nothing: no UI reads a sample (docs/client/design.md:11 and design.html:378 list it as API, view-worker-design.md:33 "pixel tools" is a future) | *value at out*: drop the call and its tests, `samplesOf` stays for lab check-view.js; design.md/.html/ARCHITECTURE.md:514 lose the word |
| C2 | `View.tick`, the `tick` intent, Cine's `posted` source and `play`'s `source` argument (view.js:162-169, view-worker.js:104-107,118, clock.js:14-19) | test | ~8 product, ~6 test (view.test.mjs:88-96) | `tick` intent; `source` field of `play` | nothing: only `"timeout"` is ever passed. Follow-on to moving the lab's code out of the product, which removes raf/channel/wait but keeps `tick` and `source` (its view-worker.js:120) | *clock one source*: `play(fps, t0)`, Cine always on its timer; levers.js:83 drops its third argument (done 2026-12-25) |
| C3 | `?view=` refusal (viewer.js:272-273) | test | 2 product, 3 crafted.mjs rows | — | nothing: a `?view=page` link opens the one view instead of a refusal; the option died at the one-view commit | *view param out* |
| C4 | M1: `?fill=0`/`?window=v0` aliases (presets.js:15-16, :20 half) | lab/test | ~3 product, 2 test lines (presets.test.mjs:15-16,22-23,33) | 2 URL params | nothing if README.md:186,367,396 and client/README.md:650 say `?preset=on-demand` and an old alias is refused by name, not ignored (*Corrected 2026-12-23 (review)*: an ignored `?fill=0` fills the series a metered reader chose not to) | *preset one name*: rewrite every setter (check.mjs, demo-check, series-check, level-check, crafted, order-trace, lab levers/check-page read `preset`) |
| C5 | `endStream()` in both sessions (frame-session.ts:277-280; wasm lib.rs:56-60, session.rs:661-670) and the `end_stream` op type (wire.ts:6) | test | ~16 product (TS+Rust), ~45 contract (clauses.ts:126-158,372-377,693) | client's `end_stream` FoD message | nothing: no product, lab or native caller | *end stream out* client side; the server's `Command::EndStream` (planner.rs:14,103,118) then has no sender: hand to the server census |
| C6 | `worker` option of `View.dial`/`connectExact` (view.js:64,66,83-84) | none | 2 (two `worker ??`) | — | nothing: no caller passes it | fold into C7's row |
| C7 | M5: `connect` message's `url`/`certHash`, `View.connect` dead args on the early-dial path (view.js:73,77,97; view-worker.js:76,82; viewer.js:344) | none | ~3 net | 2 fields of `connect` | nothing | *view connect one shape*: on the dialled path `connect` carries what it uses. *Corrected 2026-12-23 (review)*: this said `View.connect(dialled, issuedAt)` with the caller always dialling first; the one-call `View.connect(url, certHash, opts, issuedAt)` is the app's documented start (`docs/design/client.md:21`) and the viewer's own (`viewer.js:350`), and stays |
| C8 | M2: one `seriesAt(id)` → `{ metadata, transportFile }` for head.js:9-10, pair.js:17,50, viewer.js:363; config key `transport` renamed for the module (e.g. `sessionModule`) | merge | ~3 net, 4 spellings → 1 | — | nothing | proposal first (CLAUDE.md: a structural rename is reviewed) |
| C9 | `perDecoder`, `askDepth` listed in PRODUCT_KEYS (consumer.js:20-21) but set only by tests | test | 0 (move 2 lines to LAB_KEYS or make them constants) | — | nothing | *keys true*: move to LAB_KEYS, so the list says what the product passes |
| C10 | paint-worker's own `self.onmessage` (paint-worker.js:250-265), loaded with the view worker on every visit, serves only painter.js ← paint check.html | test | ~16 product | `start`/`painted` of the standalone paint worker | nothing. Follow-on to moving the lab's code out of the product (painter.js leaves web-files, the handler stays) | *paint handler to check*: a 16-line worker wrapper beside check.html imports `start`/`paint` |
| C11 | Trivia: `export` on pair.js:41 and clock.js:43; ws-session.ts:10 re-export; `decodeFodMsg` (wire.ts:21-25) into fake-transport.ts; `metrics=1` in order-trace.mjs:129 | none/test | ~7 | — | nothing | one tidy row |
| C12 | M3: `levels` once, as an init field like `groupLength` (viewer.js:288, downloader.js:768, decoder.js:22) | merge | ~0 net | `decoder.levels` | nothing | fold into C8's proposal |

Not candidates (with why): `?client=` (the gate's WebSocket check runs it on the product image, gate.yml:202, and it is the manual fallback);
`refuseWebCodecs` (the only browser check of the dav1d fallback on ≤10-bit frames, demo-check.mjs:19); `pixels:"shared"` (a phone run is
pre-registered to decide it, design.md:306-310); `networkChange`, `transportFileOnFailure` (added 9e803b847, 2026-12-21, a live transport-line
experiment, docs/lines/transport.md:119); View's lab methods `repaint/ledger/cine/check/close` (the lab harness has no other way in);
`?opts` and the other lab params (head.js:5 is the product's guard; the levers live in lab/).

## Already covered (not candidates here)

* Moving the lab's code out of the product: paint `settle` (view.js:35,54, view-worker.js:21,54, paint-worker.js:244-245, settle.js), painter.js out of web-files,
  clock raf/channel/wait; `?settle` in levers.
* the complexity summary item 3: the JS range pass (`finish`, htj2k.js:11,79); item 8: race-session.ts and its re-export; "smaller open questions":
  `startOnNeed`, `readMin`, `recycleAtBytes` (LAB_KEYS).
* Moving lossless AV1 to the lab: adds a lossless-AV1 refusal at pair.js:5 (no overlap with C8, which touches pair.js:17,50).
* Removing unused code: nothing in this area.

Counts: 12 candidates (C1-C12), of which 4 are merges (C4, C7, C8, C12); 2 are follow-ons to moving the lab's code out of the product (C2, C10).
