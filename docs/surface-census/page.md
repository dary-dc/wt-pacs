# Census by reading: the messages inside the page

At `claude/surface-census` = `origin/claude/release-v0` `524e57ed0`, read-only, 2026-12-22. Scope: every `postMessage` /
`MessageChannel` / `BroadcastChannel` kind and field among page, view worker, downloader, decoders and the paint module.
The transport sessions (WebTransport/WebSocket frames) and the beacon body (`client/viewer/telemetry.js:141`, read by
the server) are other areas: not checked here.

## What the deployed page loads

`deploy/web-files.sh:12-24` (WEB_SET=product, VIEWS=view): `client/viewer/{index.html,head.js,viewer.js,fullscreen.js,
pair.js,dial-link.js,screen.js,slider.js,touch.js,strip.js,telemetry.js,list.html,list.js}`,
`client/transport/{cache,consumer,downloader}.js`, `transport/wasm/session-adapter.js`, `client/decode/*.js`,
`client/paint/{painter,paint-worker,settle,voi,reference}.js`, `client/view/{clock,controller,presets,store,view,
view-worker}.js`. Dev adds the seven `lab/viewer/*`, `lab/frame-clock/*` modules (`:27`). Not shipped:
`client/telemetry/` (lab harness only, `lab/harness/shell.js:35`), `client/contract/`, the `client/paint/*check*` pages.
`head.js:5,12-13` refuses every lab parameter (`?opts`, `?check`, `?settle`, ...) unless `/lab/viewer/levers.js` loads,
which only the dev image serves: so `LAB_KEYS` (`consumer.js:32-42`) and View's `lab` argument never reach a deployed page.

## 1. Page -> view worker (`view.js` posts, `view-worker.js:144` dispatches)

Intents (no reply, `INTENTS` `view-worker.js:115-125`) and calls (`id`, a `reply`, `CALLS` `:127-141`).

| kind | posted | handled | fields read by handler | who calls the poster | verdict |
|---|---|---|---|---|---|
| `start` | view.js:54 | vw:51 | canvas, meta, decode, keepMs, size (product); `lab.settle`, `lab.check` (lab) | viewer.js:102 | product (`lab.*` lab) |
| `show` | view.js:122 | vw:120 | i | viewer.js:121 | product |
| `exact` | view.js:127 | vw:121 | - | viewer.js:118 | product |
| `display` | view.js:131 | vw:122 | display | viewer.js:143 | product |
| `size` | view.js:135 | vw:123 | size | viewer.js:206,466 | product |
| `trigger` | view.js:78 | vw:124 | - | `watchPage` consumer.js:258 | product |
| `play` | view.js:164 | vw:104 | fps, t0 (product); `source` always `"timeout"` in product (view.js:162 default) and lab (levers.js:83) | viewer.js:138; levers.js:83 | product; `source` test (C2) |
| `tick` | view.js:168 | vw:118 | t, vsync | **only view.test.mjs:93** | test (C2) |
| `pause` | view.js:173 | vw:110 | - | viewer.js:137; levers.js:85 | product |
| `connect` (call) | view.js:97 | vw:76 | port, issuedAt, sent read; **url, certHash, opts only forwarded to `DownloaderClient.connect` with `dialled: true` (vw:88), which then skips `startAndDial` (consumer.js:88): unread** | viewer.js:344,350 | product; 3 fields none (C3) |
| `connectExact` (call) | view.js:89->97 | vw:99 | port, url, certHash, opts; `issuedAt` (undefined) and `sent: []` posted, unread | viewer.js:371 | product; 2 fields none (C3) |
| `repaint` (call) | view.js:139 | vw:130 | - | lab/viewer/hooks.js:69 | lab (C4) |
| `valueAt` (call) | view.js:143 | vw:131 -> controller.js:501-515 | x, y | **no caller; view.test.mjs:50, controller.test.mjs:95-103,992** | test (C1) |
| `ledger` (call) | view.js:147 | vw:132 | flip | lab/viewer/hooks.js:81 | lab (C4) |
| `telemetry` (call) | view.js:151 | vw:137 | - | viewer.js:235,255,479; screen.js | product |
| `strip` (call) | view.js:155 | vw:138 | - | strip.js:91 (`?strip=1`) | product |
| `cine` (call) | view.js:182 | vw:136 | - | lab/viewer/levers.js:88 | lab (C4) |
| `check` (call) | view.js:187 | vw:139 | phase, args | lab/viewer/hooks.js:71 | lab |
| `close` (call) | view.js:193 | vw:140 | - | lab/viewer/hooks.js:72 only; the product page never closes its view | lab (not proposed, §Not candidates) |

## 2. View worker -> page (`view.js:40` handles)

`{kind:"reply", id, value|error}` (vw:149,151; view.js:48-51): product. `{kind:"event", type, ...}` (vw:30,39), emitted by
controller.js and vw, dispatched to `on[type]` (viewer.js:102, 393-417):

| type | emitted | fields posted | read by (product) | unread |
|---|---|---|---|---|
| `renderer` | vw:61,63 | renderer \| error | viewer.js:395 | - |
| `progress` | controller.js:192 (throttled vw:29-40) | have, total, seen, fillMs, at | have, seen (viewer.js:445-450), fillMs (:399), total (:211) | **`at`**: no reader in client/ or lab/ by grep (none) |
| `shown` | controller.js:264 | i, exact, reason, level, window, drawnMs, firstShownMs, quality, about | i (screen.js:60, viewer.js:405), exact/reason/level (screen.js:9-13), window (viewer.js:179), drawnMs (viewer.js:405, telemetry.js:98), firstShownMs (viewer.js:454), quality+about (viewer.js:434-440) | - |
| `withheld` | controller.js:253 | i, reason, exact? | exact, reason (viewer.js:414 -> screen.js:9); i (view.js:45 while playing) | - |
| `waiting` | controller.js:290,448 | i | view.js:45 (cine's current frame) | handler viewer.js:415 ignores `i`, fine |
| `failed` | controller.js:266,436,446,460,464,469,483; vw:61,64,146; view.js:94,106 | scope, i?, reason | viewer.js:416 | - |

The page also hangs `downloader.onmessage = watch` (view.js:95): after `link` every downloader post goes to the port
(downloader.js:19,919), so the page hears nothing; the listener exists so the viewer check can assert it heard zero
(lab/viewer/hooks.js:27, client/viewer/check.mjs:508). Verdict lab, a deliberate negative check.

## 3. Page / view worker -> downloader (`downloader.js:919-962` `command`)

Posted from consumer.js (in the view worker for the view's downloaders; on the page for `link`, `start`, `dial`).

| kind | posted | read at | fields read | verdict |
|---|---|---|---|---|
| `link` | view.js:71,88 | dl:919 | port | product |
| `start` | consumer.js:253 | dl:924 -> 795 | config (every PRODUCT/LAB key, `cfg.*` reads in dl) | product; LAB_KEYS lab |
| `dial` | consumer.js:254 | dl:925 | url, certHash | product |
| `ask` | consumer.js:188 | dl:933 | index | product (controller.js:419) |
| `want` | consumer.js:195 | dl:938 | indices, decodeFirst | product (store.js:82,89) |
| `check` | consumer.js:229 | dl:942 | - | product (`trigger`) |
| `telemetry` | consumer.js:206 | dl:943 | - | product |
| `ack` | consumer.js:142 | dl:945 | index | product |
| `undelivered` | consumer.js:107 | dl:946 | decoder | product (guard) |
| `close` | consumer.js:216 | dl:950 | - | product file, reached only from `close` call (lab) and lab pages using `DownloaderClient` directly (e.g. lab/av1/delivery/fill/page.js:45) |

Start-config keys: `perDecoder`, `askDepth` sit in `PRODUCT_KEYS` (consumer.js:20-21) but the product page never sets
them; only `?opts` does (viewer.js:52,285 `options = levers.opts`); the defaults live in dl:26. Verdict lab (C9).

## 4. Downloader -> consumer (`consumer.js:98-125` `#fromDownloader`)

| kind | posted | fields | read | verdict |
|---|---|---|---|---|
| `started` | dl:931 | - | c:99 | product |
| `pixel-port` | dl:792 | port, decoder | c:103-107 | product |
| `frame` (coded) | dl:308, only when `cfg.decode` is false (LAB_KEYS `decode`) | index, pixels, wireBytes, stamps, **decoded:false** | c:110 -> #deliver | lab; `decoded` read nowhere (none) |
| `cached` | dl:390 | index, ahead, kept, waitingPeak | c:127-131 | product (telemetry, strip) |
| `kept` | dl:809 | indices | c:112 -> `client.kept` read by controller.js:351 (strip) | product |
| `uncached` | dl:337,752 | index | c:113 | product |
| `telemetry` | dl:943 | link, arrivals | c:114 -> controller.js:326 -> screen.js:62-80, telemetry.js:119-123 | product |
| `resumed` | dl:669 (product survival path) | - | c:115 -> `#resumedAt`, read only by `stats()` (c:199) | lab/test: lab/session-survival/page.js:64, lab/fill-cut/page.js:47, lab/av1/delivery/{top-first,total-time}/page.js; dispatch-rig.ts:1515 (C6) |
| `recycled` | dl:635, only under `recycleAtBytes` (dl:264) or `networkChange:"recycle"` (dl:652), both LAB_KEYS | - | c:116 -> `#recycledAt` -> `stats()` | lab (lab/session-survival/page.js:64; dispatch-rig.ts:1651) (C6) |
| `failed` | dl:107 (index, reason, lost), dl:236 and dl:960 (index -1) | index, reason, lost | c:117-123 | product; index -1 after `started` is posted (dl:236, all decoders lost) and dropped (c:121): the stranded frames fail by name instead (dl:220-224) |
| `closed` | dl:955 | **reason**, always `"closed by the consumer"` | c:124 `#end(m.reason)` -> `#failAll` keeps the `closedReason` that `close()` already set to the same string (c:215,168) | product kind; `reason` has no effect (none) |

`DownloaderClient.stats()` (c:198-200): no product caller. Read by controller.ledger (controller.js:529, lab),
lab/viewer/check-view.js:97, the lab pages above, client/contract/clauses.ts:303-343, dispatch-rig.ts:730,1515,1651. Lab/test.

## 5. Downloader <-> decoder (`decoder.js:46`, `downloader.js:774`) and decoder -> consumer port

| kind | posted | fields | read | verdict |
|---|---|---|---|---|
| `init` | dl:768 | toConsumer, decoder, groupLength, digests, **pixels** | decoder.js:19-24,49 | product; `pixels:"shared"` is LAB_KEYS (c:41) -> lab |
| `decode` | dl:214 | index, key, bytes, stamps | decoder.js:59-65; `key` av1.js:48,54; `index` htj2k.js:49 (levels), decoder.js:31 | product |
| `ready` | decoder.js:52 | - | dl:780 | product |
| `init-failed` | decoder.js:54 | reason | dl:785 | product |
| `done` | decoder.js:69 | index, exact, **byteCount**, buffer | index+exact dl:740-743, buffer dl:775 | `byteCount` read nowhere (`fake-decoder.js:92` posts one too): none |
| `failed` | decoder.js:72 | index, reason, buffer | dl:775,786-789 | product |
| `frame` (port) | decoder.js:67,77-96 | see below | c:105 -> #deliver | product |

Decoded `frame` fields, read by: width/height/bits/components/signed (controller.js:12,22,167,509), min/max
(controller.js:230-231), route/refusal/wireBytes/stamps (controller.js:18,209-217 -> screen.js:16-21 overlay), exact/reason
(controller.js:175,264,421,481), index (c:134). **`byteCount`** (decoder.js:88): test only (dispatch-rig.ts:618) and
lab/decode-bench's own worker. **`mismatchOn`** (decoder.js:93): test only (dispatch-rig.ts:751,1066), lab
(lab/av1/decode/grey-path/page.js:61), documented client/README.md:496.

`stamps` fields, written in dl:205-207,249,299-301 and decoder.js:63,66: decodeStart/decodeEnd/wireMs/cacheRead product
(controller.js:210-217); `lastByte`, `mediaReads`, `boot` lab (ledger controller.js:524-527, check-view.js:103);
`dispatched` lab (lab/harness/index.html:99-101); `decoder` test (dispatch-rig.ts:1127); `ask` test via `timing`.

Consumer's frame object (c:136-144): `frameIndex`, `info`, `ack` read by product (controller.js:165-181, 419);
**`bytes`** and **`timing`** read by no product code: client/contract/clauses.ts:12,117-119,354 (the shared
`TransportSession` frame shape) and lab pages. Per-route `#exact` tally (c:62-63,146-149) read only via `stats().exact`:
lab/test, while controller.js:205-209 (`seen`) counts exact/inexact/unchecked and frames per route for the product, not exactness per route (*Corrected 2026-12-23 (review)*: this said "the same").

## 6. Paint module, clock, telemetry channel

* paint-worker.js:251-266 (`start`->`ready`/`lost`, `paint`->`painted`): runs only when paint-worker.js is its own
  worker under painter.js (client/paint/check.html:8,32). In the product it is imported by the view worker, which
  overwrites the handler (vw:143) and calls `paint()`/`start()` directly. Verdict test (the paint check).
* clock.js:63-83 MessageChannel sources `channel`/`wait`: already covered (moving the lab's code out of the product).
* `BroadcastChannel("wtpacs-telemetry")`: client/telemetry/session-telemetry.ts:20-22 answers `"harvest"` with `{report}`;
  posted only by lab/harness/shell.js:165. Not built for nor shipped by the product (deploy/web-files.sh;
  client/scripts/check_telemetry_absent.sh guards it). Verdict lab; it already sits outside the product's files.
* lab/viewer/levers.js:74-87 (phase worker), lab/viewer/check-view.js:10: lab.

## MERGE list

| # | what | evidence |
|---|---|---|
| M1 | `repaint`, `cine`, `ledger` calls are three lab hooks beside a fourth, `check`, that already runs a lab module inside the view worker with `{controller, port}` (vw:139) | lab/viewer/check-view.js:31,55 already calls `controller.repaint()` itself; `ledger` needs vw's `boot` (vw:13), `cine` needs vw's `cine` (vw:23): pass both in the check context |
| M2 | consumer `#exact` (c:146-149) and controller `seen` (controller.js:205-209): two tallies of the per-frame `exact`/`route`, not of the same thing. *Corrected 2026-12-23 (review)*: this row said "of the same"; `seen` holds `exact`/`inexact`/`unchecked` and a count per route, `#exact` holds exactness per route, a split `seen` cannot give back | readers: product reads `seen` only (viewer.js:445-450, telemetry.js:116); `stats().exact` lab/test only: lab/viewer/check-view.js:97, lab/viewer/levers.js:66 (`checked`) → lab/av1/delivery/top-first/run.mjs:382,483, lab/av1/delivery/top-first/page.js:61, lab/av1/delivery/total-time/page.js:53, client/contract/dispatch-rig.ts:730 |
| M3 | `resumed`/`recycled` kinds carry only a time the page stamps (c:115-116); the `telemetry` reply already carries the downloader's counters (`arrivals`, dl:943) | readers of the stamps lab/test only (§4) |
| M4 | `connect`'s url/certHash/opts duplicate what the page already used in `View.dial` (view.js:65-73), which started and dialled the downloader | §1; `configOf` runs twice on one config (view.js:65, consumer.js:85) |
| M5 | `shown.firstShownMs` is the `drawnMs` of the first `shown` with `exact === true` or `level` (controller.js:263); the page sees every `shown` | read once, viewer.js:454. Not proposed: one line either side, no kind gone |
| M6 | `renderer {error}` and `failed {scope:"worker"}` always posted together on a painter that throws (vw:63-64) | both needed: status line's renderer (viewer.js:395) and the error list (:416). Not proposed |
| M7 | Name: `decode` is a frame count in the view's `start` (viewer.js:102, presets.js:8-11) and a boolean "deliver coded" in the downloader's start config (c:33, dl:26) | one word, two meanings on two adjacent messages; not a capability change |

## CANDIDATES

| # | what goes | lines (est.) | kinds gone | a product reader loses | fix-row sketch |
|---|---|---|---|---|---|
| C1 | `valueAt` call: view.js:142-144, vw:131, controller.js:500-515; `reference.js` leaves the product web set (web-files.sh:11,16; moves to the dev set, check-view.js:83 imports it); tests controller.test.mjs:95-103,992, view.test.mjs:50; design.md:11 and ARCHITECTURE.md:514 lose the word | ~20 product + 1 shipped file (+~10 test) | `valueAt` | nothing: no page or UI calls it (git grep `valueAt`); a pixel readout is built when asked | *value at out*: drop the view's `valueAt` and ship `reference.js` to dev only |
| C2 | `tick` intent and `View.tick` (view.js:167-169, vw:118); `play`'s `source` field and the `SOURCES` lookup once moving the lab's code out of the product leaves one source (view.js:158-165, vw:103-107, clock.js:14,19,42-43); Cine keeps a no-timer form for clock.test.mjs:43,54 | ~10 | `tick` | nothing: product and lab both pass `"timeout"` (view.js:162, levers.js:83); `tick` has one caller, view.test.mjs:93. Adjacent to the complexity summary item 3 (three of four sources), which leaves `tick`/`posted` | *cine one clock*: one timer, no `source`, no posted ticks; tests drive `Cine.tick` directly (done 2026-12-25) |
| C3 | `connect`'s url, certHash, opts (view.js:73,92,97 for connect; vw:76,82-88 pass them, with `want`/`decodeFirst`, into a dialled connect that sends nothing); `connectExact`'s `issuedAt`, `sent`; View.connect's url/certHash/opts params when `dialled` is given (viewer.js:344) | ~6 | none (3+2 fields) | nothing: the page started and dialled the downloader (view.js:72), consumer.js:88 skips the rest | *connect port only*: `connect` carries `{port, issuedAt, sent}`; config validated once on the page |
| C4 | `repaint`, `cine`, `ledger` calls folded into the lab's `check` module (view.js:138-140,146-148,180-183; vw:130,132-136; controller.js:517-530 to lab/viewer) | ~25 product lines move to lab/ | `repaint`, `cine`, `ledger` | nothing: callers are lab/viewer/hooks.js:69,81, levers.js:88 only (M1) | *lab calls in check*: the view worker's one lab door is `check`; `boot`, `cine` passed in its context |
| C5 | consumer per-route `#exact` and `stats().exact` (c:62-63,146-149,199) | ~6 | none | nothing for a reader; the lab loses its per-route exactness (M2). *Corrected 2026-12-23 (review)*: this row said the product counts the same in `seen` and that check-view.js:97 reads `controller.seen`; it reads `controller.client.stats().exact`, and `seen` has no per-route exactness. Stays unless each lab reader counts the split from the `route` and `exact` of the frames it receives | *exact counted once*, conditional |
| C6 | `resumed` and `recycled` kinds (dl:635,669; c:55,58,115-116,199) as stamps the downloader keeps and returns in its `telemetry` reply | ~4 net | `resumed`, `recycled` | nothing: readers are lab/test (§4); `recycled` is posted only under LAB_KEYS | *survival in telemetry*: lab reads resumes/recycles from `client.telemetry()` |
| C7 | four fields nobody reads: `progress.at` (controller.js:192), `done.byteCount` (decoder.js:69; fake-decoder.js:92), coded `frame.decoded` (dl:308), `closed.reason` (dl:955; c:124 -> `#end` with the reason `close()` set) | 4 fields, ~0 lines | none | nothing (grep: no reader in client/, lab/, scripts/) | *unread fields out* |
| C8 | paint-worker.js:250-266, its own `onmessage` and the `ready`/`lost`/`painted` kinds, into a check-side worker that imports paint-worker.js (client/paint/check.html is its only user via painter.js) | ~16 out of a product file | `start`/`paint`/`ready`/`lost`/`painted` (painter's) | nothing: the view worker overwrites it (vw:143). Partly the complexity summary item 3 (painter.js); moving the lab's code out of the product moves painter.js but keeps this handler (its diff edits :258) | *paint handler to check* |
| C9 | `perDecoder`, `askDepth` moved from `PRODUCT_KEYS` to `LAB_KEYS` (consumer.js:20-21) | 0 net | none | nothing: only `?opts` sets them; defaults stay in dl:26 | *keys true*: the product list names what the product sets |

## Not candidates (lab/test, with why)

* `byteCount`, `mismatchOn` on the decoded frame: the contract's only observation of a whole frame (dispatch-rig.ts:618) and
  of the second decode taken (dispatch-rig.ts:751,1066); removing them loses a test's claim, not dead weight.
* Consumer frame `bytes`, `timing` (c:135,139): the frame shape `DownloaderClient` shares with the `TransportSession`
  contract (clauses.ts:12,117-119); dropping them splits the contract.
* Stamps `lastByte`, `mediaReads`, `boot`, `dispatched`, `decoder`: one assignment each, read by the lab's ledger, harness
  and rigs (§5); removing loses lab measurements, saves ~3 lines.
* `close` chain: View.close/`close` call are lab-only (hooks.js:72), but consumer `close` and the downloader's `close`
  serve every lab page that uses `DownloaderClient`. Product gap, for the owner: the deployed page never closes its sessions
  on leave (no `pagehide` in client/viewer/).
* view.js:95 downloader `watch`: the viewer check's proof that no downloader message reaches the page (check.mjs:508).
* `failed` index -1 after `started` (dl:236, c:121): the same kind carries the start's failure before `started`; no line saved.
* `client/telemetry/` BroadcastChannel: already outside the product's files; moving it to lab/ is a folder question.

## Already covered (not candidates here)

* Moving the lab's code out of the product: `raf`/`channel`/`wait` clock sources (clock.js:44-83, the only MessageChannels in the product's own
  code), paint `settle` (`lab.settle` in `start`, `settle` in `paint`, settle.js), painter.js out of the product.
* the complexity summary item 3: the 100 ms progress throttle (vw:10-11,29-40), the deferred GPU start (vw:93, `startPainter`),
  the JS range pass. Item 8 (WebSocket race) is in the transport, not these messages.
* Removing unused code, moving lossless AV1 to the lab, the one-downloader question: nothing of theirs is in these messages, except
  that the `levels`/lossless decoder paths ride `init.decoder` unchanged.

Counts: 9 candidates (C1-C9), 7 merge items (M1-M4 feed C3-C6; M5-M7 not proposed).
