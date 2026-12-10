# The client's two APIs for V0: options

The downloader's messages and `View`'s surface as the product would keep them, with a typed configuration, the exact
frame's path and the native protocol's place. **Options and recommendations; nothing is decided here and nothing built.**
Written 2026-12-06. Code read at `claude/release-2026-12-07` `972b5fe3b` (the newest gathered release; `main` is
`ab2cc0fb0`), the deletion probes at their branches' tips. Labels: **read** (from the code), **measured** (a run, named),
**derived**, **theory**. Each probe is evidence about why a thing exists, never the decision.
§9, every message set end to end, added 2026-12-10 from `claude/release-v0` `95c78e0e9`.

## 1 · What it is

```
 page: viewer.js                 view worker: view-worker.js                 downloader workers          server
 ┌────────────┐  intents ──────▶ ┌────────────────────────────────┐  port   ┌──────────────────┐  WT   ┌────────┐
 │ View       │  calls   ──────▶ │ Controller · FrameStore · paint │ ──────▶ │ view downloader  │ ════▶ │ view   │
 │ (view.js)  │ ◀────── events   │ DownloaderClient ×2 (consumer)  │ ◀────── │ want ack check … │       │ series │
 └─────┬──────┘ ◀────── replies  └────────────────────────────────┘  port   ├──────────────────┤  WT   ├────────┤
       │ makes both downloader Workers, starts and dials the view one ──────▶│ exact downloader │ ════▶ │ exact  │
       └──────────────────────────────────────────────────────────────────▶ │ ask              │       │ series │
                                                                             └──────────────────┘       └────────┘
```

Two APIs: **the view API**, the page's `View` (`client/view/view.js`) speaking to the view worker; **the downloader API**,
the messages between a `DownloaderClient` (`client/transport/consumer.js`) and a downloader Worker
(`client/transport/downloader.js`). The page makes both downloader Workers and hands each a port; after `connect`, only
the view worker talks to them (read).

## 2 · The answer

| # | choice | recommendation | what it removes | evidence's quality |
| --- | --- | --- | --- | --- |
| D1 | the downloader's messages | **take** `fill`, `cancel` and the request generation out; **take** the consumer's own-Worker mode out; keep `recycleAtBytes` until an iPhone is checked | 2 commands, 1 reply, the `gen` stamps; the `worker` option; product −96 +35 and −16 +5 lines | both probes: the whole gate green, mutants killed, reviewed blind with no blocker; **nothing timed** (theory: no product path sends them) |
| D2 | `View`'s surface | **take** `tick` out; **probe** one lab door in place of `ledger`, `check`, `cine`, `repaint`, `close` and the constructor's `lab`, and `valueAt` out by the same probe | 1 method now; 5 methods and 1 option after a probe | `tick`: probed, gate green; the rest: **not probed**, a design |
| D3 | configuration | **one typed product config**, every key named and an unknown one refused; `?opts` stays the lab's; `?window=v0` stays until the ask bound is decided | the silent copy of any key into the downloader's `cfg` | **read** only |
| D4 | the exact path | **keep A** (two downloaders) for V0, with its levers once their branch is in a release; C stays the owner's trade-off | nothing now | C −39 to −50 % against A on a first press during a download, clean links; +28 to +116 % under 1 % random loss (**measured**, one cloud host, relay) |
| D5 | the native protocol | **take** `--raw-quic` off by default and `client/native` out of the default build (PR 496) | an open protocol surface on every deployed server | reviewed blind, no blocker; the gate `--quick` green; not timed (no frame path moved) |

## 3 · D1, the downloader's messages

**Today** (read): the downloader hears 12 kinds and says 12.

* in: `link`, `start`, `dial`, `want`, `ask`, `fill`, `cancel`, `ack`, `undelivered`, `check`, `metrics`, `close`
* out: `started`, `pixel-port`, `frame`, `failed`, `cancelled`, `kept`, `cached`, `uncached`, `metrics`, `resumed`, `recycled`, `closed`

The product sends the view's downloader `want`, `ack`, `check`, `metrics`, `close` (and `undelivered` when a port fails), the
exact one `ask`; the page sends both `link`, `start`, `dial`. **No product path sends `fill` or `cancel`**: `view.js` and
`view-worker.js` pass `fill: undefined` (read). `DownloaderClient`'s methods are `connect`, `requestFrame`, `want`, `fill`,
`cancel`, `stats`, `metrics`, `check`, `close`; the view worker calls `requestFrame`, `stats`, `metrics`, `close`, its store
`want`, and the page's triggers `check` (read).

**Options.**

* **K, keep.** Costs ~15 sites of a generation counter that is constant for a downloader's life once nothing cancels
  (read), 11 contract tests of a path the product never takes, and a second way to say what to fetch.
* **P1, delete `fill`, `cancel` and the generation** (`claude/delete-fill-cancel` `363632e45`). What broke, and why
  (measured, the gate step by step): tests and rigs that reached the downloader through `fill`; two jobs the generation did
  besides cancel, both kept and now tested by name: dropping the start's index −1 failure after the start, and the AV1
  decoders' chain check (now keyed on the index). Exposed: the transport's `endStream` has no product caller left, and
  `resume()`'s "nothing owed" return is untested (read): the next candidates.
* **P2, P1 and `recycleAtBytes`** (`claude/delete-lab-hooks` `b8e35c57b`): also removes the `recycled` reply. It is the one
  workaround for WebKit's 16 MB stall (`ARCHITECTURE.md` §Recycling before the stall), an outside fact; Safari is unchecked.
* **P3, one verb for both downloaders** (`want([i])` in place of `ask`). Considered, not recommended: a `want` replaces the
  wanted set and an `ask` adds one frame (read), and the exact path rests on one exact ask in flight; no probe.
* **The consumer's own Worker** (`claude/delete-own-worker` `7a5c4c600`): `connect` makes a Worker when given no `port`. No
  product path reaches it: `view-worker.js` always passes the page's port (read). Deleting it found one real job: a refused
  `connect` never left a Worker behind; the rig now ends its own (mutant killed). Gate whole, green (measured).

**Recommendation: P1 and the own-Worker deletion**, which leave 10 in (`link`, `start`, `dial`, `want`, `ask`, `ack`,
`undelivered`, `check`, `metrics`, `close`), 11 out, and a consumer of `connect(url, hash, {port, …})`, `requestFrame`,
`want`, `stats`, `metrics`, `check`, `close`. **Not P2** until an iPhone or Mac says whether the stall exists. The cost:
the three probe branches start from `claude/release-2026-12-04` and share test files (`downloader.test.mjs`,
`dispatch-rig.ts`), so adoption is a rebase with conflicts; their reviews' minors (lab rigs naming deleted options,
`client/README.md` lines on `opts.worker`, a `?tree=` arm booting two workers) are fixed in the same commits;
`ARCHITECTURE.md` §Messages lists whichever set is taken.

**Taken 2026-12-09 (the owner): P1 and the own-Worker deletion**, merged together on `claude/api-v0-d1` with their reviews'
minors; `ARCHITECTURE.md` §Messages lists the 10 in and 11 out.

## 4 · D2, `View`'s surface

**Today** (read): the page calls `View.boot`, `View.dial`, the constructor, `connect`, `connectExact`, `show`, `exact`,
`setDisplay`, `resize`, `play`, `pause`, `playing`, `metrics`, `strip` and reads `current`. **Lab and tests only**:
`ledger`, `check`, `cine`, `repaint`, `close`, `valueAt`, `tick`, and the constructor's `lab {watch, settle, check}`, which reach the view
worker's `ledger`, `check` (it imports the module a URL names), `cine`, `settle`. `close`'s one caller is the lab's harness
(`lab/viewer/hooks.js`); the product page never closes its view. `View.valueAt`'s one caller is its own failure test
(`view.test.mjs`); nothing in `lab/` calls it (read).
*Corrected 2026-12-06 (API-V0-OPTIONS-REVIEW, B1). Was*: "the page calls […] `strip`, `close` and reads `current`", and
"`valueAt` has no caller outside the controller's tests and the lab's check".

**What the probes found** (`claude/delete-lab-hooks` `b8e35c57b`, `docs/client/evidence/lab-hooks.md` there): `tick` goes with nothing
broken; `lab`, `ledger`, `check` and the worker's half are **the viewer check's only channel** into the view worker: deleting
them fails the gate's behaviour check (`view.check is not a function`) (measured).

**Options.**

* **V1, keep**, minus `tick`. Seven names a reader of `view.js` must learn are not the product.
* **V2, one lab door** (theory): the constructor's `lab` and a single `View.lab(kind, args)` call carry `ledger`, `check`,
  `cine`, `repaint`, `close`; `valueAt`, which nothing but its own test calls, goes like `tick`; the worker's lab half is
  imported only when `lab` was given. The product's surface is then the 14 names above (*corrected*, B1; was 15, with
  `close`, and `valueAt` behind the door). Cost: `lab/viewer/hooks.js` and `check-view.js` rewritten to the door; the channel itself stays. **Not
  probed.** In a deployed page none of it is reachable today: `head.js` loads the lab's levers only for a lab parameter, and
  the deployed host does not serve `/lab/` (`deploy/check_equivalence.sh` lists `/lab/viewer/levers.js` as hidden) (read).
* **V3, a lab-only view** (a second `View` in `lab/`): removes the door too, at the price of a second view to keep true;
  the lab-hooks page names it, not tried. Not recommended: the check would then judge a view the product does not run.

**Recommendation: V1 now, V2 by a probe** (the door built, the gate whole, the viewer check green, mutants on the door).

## 5 · D3, the configuration

**Today** (read): the downloader's `cfg` starts from `{decoders, decode, perDecoder, survival, askDepth}` and `start` copies
**every** key the page sends into it (`downloader.js` `start`); 22 keys are read. The page builds that object in `startOf`
(`viewer.js`): `transport`, `transportFile`, `digests`, `groupLength`, `frameCount`, `levels`, `cache`, `keepAhead`, the lab's
`?opts` spread in, `decoder`, `firstWant`. `refuseUnstartable` checks three things (codec, group length, isolation). A
mistyped key is copied and ignored, silently. `?opts` is already the lab's alone: the deployed host refuses it (above).

The URL's product switches: `?series`, `?delivery=view|exact|level`, `?fill=0`, `?window=v0`, `?client=ts|ws|wasm`,
`?strip=1`, `?metrics=1`, `?port` (a dialling link).

**Options.**

* **C1, keep.** Cheapest; the downloader's real configuration is spread over `startOf`, the defaults and the levers.
* **C2, one typed config**: a JSDoc type naming every product key with its unit, one `configOf` (grown from
  `refuseUnstartable`) that refuses an unknown key by name, and the lab's keys (`survival` deadlines, `readMin`,
  `startOnNeed`, `recycleAtBytes`, `decoderWorker`, `pixels`) accepted only from the levers. Removes the silent copy. Cost: one list to keep
  true, and a test per refusal.
* **The URL switches**: `?fill=0` (on demand) stays: it beats the default on single-frame volumes under loss and the
  head-first re-check did not recover that (measured, `claude/modes-one` `6de386331` `docs/client/evidence/one-mode.md`, one cloud host,
  software decode). `?window=v0` stays off by default (the same run: worse on `g1` reading, ties on `g8`) and **stays
  built** until the ask bound (`docs/client/evidence/ask-during-a-fill.md` on `claude/ask-bound`) and the window's kept part
  are decided: removing it now would remove the only built candidate for that question. `?delivery=` and `?client=` are
  the owner's (the deliveries' default and the three clients).

**Recommendation: C2**, with the lab's keys listed beside the product's; the switches as they are.

**Taken 2026-12-09 (the owner): C2**, built on `claude/api-v0-d3` from `claude/api-v0-d1`. `consumer.js` lists the 15 product keys
and the 7 lab keys (`decode: false` among them) with their units, as code (`PRODUCT_KEYS`, `LAB_KEYS`), not a JSDoc type: nothing
type-checks the client's JS, and a test holds the lists equal to the `cfg.<key>` reads in `downloader.js`. `configOf` grows from
`refuseUnstartable` and refuses an unlisted key by name; `View.dial` and `connect` call it before anything starts, so every key
the downloader copies into `cfg` is listed. The copy itself is unchanged: it skips an unset key, which direct starts rely on. The viewer's decoder levers (`refuseWebCodecs`, `copyBuffer`, `pack`) go to the
decoder only. Keys a lab page sends are not refused by where they come from: the deployed host refuses `?opts`, and the lab's pages
are not deployed.

## 6 · D4, the exact path: A or C

**A** (today): the exact series on a downloader and a WebTransport session of its own (`View.connectExact`). **C**: the exact
frame on the view's session, ranked first (`docs/queue/EXACT-PATH-OPTIONS/page.md` on `claude/work-ledger` `7aaf5d1b5`, §1-2).

**Evidence** (`claude/exact-race-run` `6941f78f6` `lab/exact-race/README.md`; one 4-core cloud host, headless Chromium, the userspace
relay, `dbts_b1` with its view at Q 8 G 1; no phone, no ultrasound clip, no second exact series), press to *Lossless*,
median, C against A at their best (measured):

| link | first press during a download | second press during | first at rest |
| --- | --- | --- | --- |
| clean, 18 and 103 Mbit/s, 46 ms, five queues | −39 to −50 % | −50 % to +2 % (the rule not met on four of five) | −5 to −37 % |
| 1 % random loss, 18 / 103 Mbit/s | +28 % / +32 % | +61 % / +43 % | +41 % / +39 % |

Under loss C sat at the one-connection Mathis bound (about 6 s) and A under it; why is theory (A's idle session restarting
its window; one window cut by the view's losses), not tested. C's build cost (theory, read): the wire names no series, a
server session holds one store, and an exact stream ranked above the view's is not adopted (PR 473; ranked streams
measured faster on jumps, ×0.15-0.47, `claude/ask-bound`).

**Recommendation: A for V0.** The settled target is a phone on a lossy wireless link, the one cell where C lost; one phone on
home Wi-Fi measured its loss congestive, not random, so the relay's iid loss is not that link either. A's own levers (the
exact frame pausing the download, a 38 400 B start) are on `claude/exact-levers`, reviewed with no blocker, in no release
yet. **For the owner**, once the mechanism row has run: whether C's clean-link gain is worth its lossy-link cost.

## 7 · D5, the native client and `wt-pacs/1`

**Today** (read): the server offers `wt-pacs/1` beside HTTP/3 on its one port, and `client/native` is in the
workspace's `default-members`. The native line is paused (`docs/lines/native.md`).

**Options.** **N1, keep.** **N2, off by default** (PR 496, `claude/native-off` `3919e7d04`): the ALPN offered only under
`--raw-quic`, a client offering only it refused in the handshake (`no_application_protocol`); `-p native-client` builds the
crate; a test that the default server refuses the ALPN, mutants killed both ways. **N3, delete** the native crate and the raw
mapping (~2 310 lines of `client/native`, read from the inventory's sizes): a commit history keeps, but the line is paused,
not closed.

**Recommendation: N2.** It closes the surface no user needs and keeps the paused line one flag away. N3 is the owner's.

## 8 · What this page does not decide

The three transport clients (TS, WebSocket and WASM, the owner's), the server's lab levers (compiled out of the default build,
kept for the gate's performance counts), `recycleAtBytes` (an iPhone), the next deletions D1 exposed (`endStream`,
`resume()`'s untested return), and the docs that describe the APIs (`ARCHITECTURE.md` §Messages lists 7 + 4 kinds against
today's 12 + 12; the client docs' corrections are on their own branch).

## 9 · The messages, end to end (2026-12-10)

Every message set of `claude/release-v0` at `95c78e0e9`, read from the code (MESSAGES-REVIEW, the owner: "the messages are as
much the design as the classes"). Labels as above: **read** unless marked. Nothing built.

### 9.1 · The sets

**The page and `View`** (`client/viewer/viewer.js`, `client/view/view.js`): calls on one object, and an `emit(type, event)`
callback. The page calls `View.boot`, `View.dial`, the constructor, `connect`, `connectExact`, `show`, `exact`, `setDisplay`,
`resize`, `play`, `pause`, `playing`, `metrics`, `strip` and reads `current` (§4). It hears the six events below.

**`View` and the view worker** (`view.js`, `view-worker.js` `INTENTS`, `CALLS`, `emit`): three kinds on one `postMessage`.

| kind | message | the capability | product sender | lab or test only |
| --- | --- | --- | --- | --- |
| intent | `start {canvas, meta, fillMode, keepAhead, size, lab}` | the canvas and the series to the thread that paints | constructor | `lab.settle`, `lab.check` |
| intent | `show {i}` | a step or a jump | `show` | |
| intent | `exact` | the current slice lossless, from now on | `exact` | |
| intent | `display {display}`, `size {size}` | window, level, pose; the canvas's size | `setDisplay`, `resize` | |
| intent | `play {fps, t0, source}`, `pause` | the cine on the worker's clock | `play`, `pause` | `source` other than `timeout` |
| intent | `trigger` | the page's lifecycle a worker cannot see, forwarded as `check` to both downloaders | `watchPage` in `connect` | |
| intent | `tick {t, vsync}` | a cine driven by the page's ticks (`source: "posted"`) | none | no caller at all (§4: D2 takes it out) |
| call | `connect`, `connectExact` | join a downloader the page started | `connect`, `connectExact` | |
| call | `metrics`, `strip` | `?metrics=1` and the visit report; `?strip=1`, polled each animation frame (`strip.js`) | the page | |
| call | `repaint`, `ledger`, `cine`, `check`, `close` | the viewer check's channel | none | `lab/viewer/hooks.js`, `levers.js` (§4 D2) |
| call | `valueAt` | a sample under the pointer | none | its own test only (§4) |
| event | `renderer`, `progress`, `shown`, `withheld`, `waiting`, `failed {scope}` | what the page shows; `progress` at most every 100 ms | the view worker | |
| reply | `{id, value \| error}` | a call's answer | the view worker | |

**The view worker and the downloaders** (`consumer.js` `DownloaderClient`, `downloader.js` `command`, `toConsumer`): 10 in, 11
out, as `ARCHITECTURE.md` §Messages lists them, plus the decoder's `frame` arriving on a pixel port. Who uses each:

| message | direction | the capability | used by the product | read only by the lab |
| --- | --- | --- | --- | --- |
| `link {port}` | page → downloader | the consumer moves off the page | `View.dial`, `connectExact` | |
| `start {config}`, `dial {url, certHash}` | consumer → | decoders boot and the first want is set before the URL is known | the page for the view's series, the view worker's client for the exact one | |
| `want {indices, decodeFirst}` | consumer → | the view's whole intent, in order; replaces the last | `FrameStore.want`, `link` | |
| `ask {index}` | consumer → | one frame by name | `Controller.#fetchExact`, the exact downloader only | |
| `ack {index}` | consumer → | the record forgotten once the store holds the frame (a decoder lost before it re-asks) | both clients | |
| `check` | consumer → | look at the session now | `trigger` | |
| `metrics` / `metrics {link, arrivals}` | both | the session's counters | `?metrics=1`, the visit report, view series only | |
| `undelivered {decoder}` | consumer → | a pixel port's `messageerror` names no frame, so the decoder is replaced | `consumer.js` | |
| `close` / `closed {reason}` | both | an orderly end | none: the product page never closes its view | `View.close` (lab) |
| `started` | → consumer | `connect` resolves | both | |
| `pixel-port {port, decoder}` | → consumer | each decoder's frames on a port of their own, never through the downloader | both | |
| `frame` (decoder, pixel port) | → consumer | a decoded frame, checked against its digest | both | |
| `frame {decoded: false}` | → consumer | coded bytes | none | `decode: false`, a lab key |
| `failed {index, reason, lost}` | → consumer | a frame refused or lost; −1 before `started` is the start failing | both | |
| `kept {indices}`, `uncached {index}` | → consumer | the consumer's mirror of the cache, for `strip` | `?strip=1` | |
| `cached {index, ahead, kept, waitingPeak}` | → consumer | adds to that mirror and counts writes for `metrics` | `?strip=1`, `?metrics=1` | |
| `resumed`, `recycled` | → consumer | a time pushed onto `resumedAt`, `recycledAt` | none | `stats()`: every reader is listed in the correction below the table |

*Corrected 2026-12-10 (MESSAGES-REVIEW-FIX, B2). Was*: "`stats()`, read by `Controller.ledger` and `lab/av1/delivery/*/page.js`". Found by searching `client/`
and `lab/` for `stats()` called on a `DownloaderClient`, `stats()` has these readers: `Controller.ledger` (`client/view/controller.js:474`,
the whole object), which `lab/viewer/hooks.js` hands to `lab/viewer/levers.js:66` (`resumedAt`, `exact`); `lab/av1/delivery/top-first/page.js:61`
and `total-time/page.js:53` (`resumedAt`, `exact`); `lab/session-survival/page.js:48` (`resumedAt`, `recycledAt`: the survival lab, the
only reader of `recycled`'s times); `lab/viewer/check-view.js:97` (`exact`, the viewer check); `lab/harness/index.html:77` (`inFlight`);
`lab/downloader-cost/page.js:95` (the whole object into its rig, read at `reads.mjs:119-121`); and the contract rigs the gate runs,
`client/contract/dispatch-rig.ts:730`, `1515`, `1651` (`exact`, `resumedAt`, `recycledAt`) and `downloader-rig.ts:39`, which hands it to
`clauses.ts`'s `inFlight` checks. No product path reads it.

**The downloader and the decoders** (`downloader.js` `spawn`, `client/decode/decoder.js`): `init {toConsumer, decoder,
groupLength, digests, pixels}` and `decode {index, key, bytes, stamps}` in; `ready`, `init-failed {reason}`, `done {index, exact,
byteCount, buffer}` and `failed {index, reason, buffer}` back, each returning the wire buffer to the transport's ring; the
picture goes to the consumer on the port `init` carried. Every one is used.

**The painter**: in the product, function calls inside the view worker (`painter.start`, `painter.paint`), no message. The paint
worker's own protocol (`start`, `paint` in; `ready`, `lost`, `painted` out) and its page half `client/paint/painter.js` (62 lines)
serve only `client/paint/check.html`, the painter's check, which also imports the module directly.

**The wire** (`docs/WIRE.md`; `common/fod`, `client/transport/ts/frame-session.ts`, `server/src/transport/server.rs`
`forward`, `planner.rs`): the opening ask in the session URL (`?ask=fill:A-B`, `?ask=frame:N`; *Corrected 2026-12-10 (MESSAGES-REVIEW-FIX, m5)*: the server
takes both, but no client sends `frame:N`: `openingAskUrl` and the WASM session build `fill:` only); on the control stream
`request_frame`, `stream_frames`, `end_stream`, `end_session` from the client and `frame_error` from the server; one envelope a frame
on the media streams; the goodbye is a close, never a message.

| message | the capability | product sender | otherwise |
| --- | --- | --- | --- |
| `?ask=` | the first run rides the dial, served behind the accept | `openSession` when a want's run is known before the dial | |
| `request_frame` | one frame by name, served next | `ask()` in `downloader.js`: the want's head outside a run, up to `askDepth`, and every exact ask | |
| `stream_frames` | a contiguous run, recited until any other message ends it | `issueFill()`: every run of the want, not only fill mode's | |
| `end_stream` | end a run, keep the session | none | `endStream()` in the TS and WASM sessions, called only by `client/contract/clauses.ts` (three clauses); `lab/client-telemetry/parse.ts` |
| `end_session` | end the session | none (WIRE: "No client sends `end_session`") | `lab/window-harness/src/client.rs:232` sends it before closing; server tests use it to end a loop |
| `frame_error` | a refusal | the server | one sent by a client is read and ignored (`forward`) |

### 9.2 · Four paths through all of them

Read from the code; the arrows are the messages above. The view's series opened from a dialling link:

```
page                 view worker            view downloader          decoders            server
 │ View.boot ──────▶ (script loads)
 │ View.dial: link{port1} ─────────────────▶│
 │            start{config, want} ─────────▶│ init{port} ──────────▶│ (spawn, at start)
 │                                           │ pixel-port ×D (queued on port2)  ready ◀──│
 │            dial{url, hash} ─────────────▶│
 │                                           │ ═══ session, ?ask=fill:A-B ════════════════▶│
 │ new View: start{canvas, meta} ─▶│         │ started (queued on port2)
 │ connect{port2, sent} ──────────▶│ DownloaderClient hears pixel-port, started
 │ ◀─────────────────── reply{id} ─│ want{…} only if the store's misses differ from `sent`
 │ ◀────────────────── renderer ───│ (renderer and the reply in either order)
 │                                  │         │ ◀══════ envelopes ═══════════════════════════│
 │                                  │         │ decode{index} ───────▶│
 │                                  │ ◀────────────── frame (pixel port) ──│  done ──▶│ (buffer to the ring)
 │                                  │ store.put; ack{index} ─▶│ (record forgotten)
 │ ◀─────── progress, shown ───────│         │ stream_frames{from,to} ════════════════════▶│ (the next run)
```

*Corrected 2026-12-10 (MESSAGES-REVIEW-FIX, m1). Was*: `dial{url, hash}` drawn on the line of `pixel-port ×D`, and `renderer` after `connect`'s reply.
`spawn` posts each `pixel-port` when `start` boots the decoders (`downloader.js:762`), before the dial; and the view worker starts
the painter in a `setTimeout` (`view-worker.js:93`) while `connect`'s reply waits for the port's queued `started`, so `renderer`
and the reply have no fixed order.

A jump outside what is held:

```
page            view worker                       view downloader                         server
 │ show{i} ───▶ │ controller.show → store.want
 │              │ want{order from i, decodeFirst} ─▶│ setWant; the run in flight no longer serves the head:
 │              │                                    │ its frames marked ended
 │              │                                    │ request_frame{i}, … up to askDepth ═══▶│ the run ends at a frame
 │              │                                    │ ◀══ what was in flight, then i ═══════════│ boundary; i served next
 │              │                                    │ on the last ask's envelope head: stream_frames{rest} ═▶│
 │ ◀── shown{i} ── frame, ack as above (`waiting` is the exact path's alone)
```

*Corrected 2026-12-10 (MESSAGES-REVIEW-FIX, B1).* The diagram above is wrong after its second line: it was not read from `serveWant`. As the code
sends it (`downloader.js` `serveWant`, `landed`, `ask`, `forgetEnded`; **measured** in order by
`claude/work-ledger:docs/queue/MESSAGES-REVIEW-REVIEW/jump.mjs`, a fake transport, 40 frames, `askDepth` 4, a jump to 20 during the
run 0-39: `jump-out.txt`):

```
page            view worker                       view downloader                         server
 │ show{i} ───▶ │ controller.show → store.want
 │              │ want{order from i, decodeFirst} ─▶│ setWant → serveWant: the run no longer serves the head:
 │              │                                    │ its frames move to `ended`, `wanted` cleared
 │              │                                    │ request_frame{i} ═══════════════════════▶│ the run ends at a frame
 │              │                                    │ (only frames no record covers are asked, │ boundary; i served next
 │              │                                    │  and the ended run's records still stand)│
 │              │                                    │ ◀══ what was in flight, then i ══════════│
 │              │                                    │ i's envelope head: ask's release → issueFill: `wanted` empty, nothing sent
 │              │                                    │ i lands: forgetEnded (the ended run's late frames dropped), serveWant:
 │              │                                    │  the unsent want ascends askDepth frames or more from its head:
 │              │                                    │   stream_frames{that run} ════════════════════▶│
 │              │                                    │  else request_frame, askDepth owed at a time,
 │              │                                    │   one more on each landing, no run at all ═════▶│
 │ ◀── shown{i} ── frame, ack as above (`waiting` is the exact path's alone)
```

The probe's two wants: ascending (keep-ahead's order toward +1), `ask 20 | head 20 | land 20 | run 21-39`; fill mode's alternating
order (`wantFrom`, G 1), `ask 20` and then 37 more asks, never a run. `docs/ARCHITECTURE.md` §A jump says the same ("the remainder
as a new run (or asks), once no ask is owed").

The exact frame on *Lossless*:

```
page          view worker                         exact downloader                         server (exact series)
 │ exact ───▶ │ showExact → exactClient.requestFrame(i)
 │            │ ask{i} ────────────────────────────▶│ wholeGroups([i]) → request_frame{i} ════▶│
 │            │                                      │ ◀════ envelope ═════════════════════════│
 │            │ ◀── frame{exact: true} (pixel port); ack{i} at once (a waiter holds it)
 │ ◀── shown{quality: "lossless"} ── store.hold(i): the slice's view frame replaced
 │            │ failed{i, reason, lost} instead: lost → waiting, asked again after a pause; else failed{scope: frame}
```

A close, the lab's only (`View.close`); the product page never closes its view, and unloading the page ends every worker and the
server reads the session's close as a goodbye:

```
page                    view worker               downloaders                        server
 │ close (call) ──────▶ │ client.close() ×2: close ──▶│ session.close() ═════════════════▶│ goodbye (INFO)
 │                      │ ◀──────────────── closed ────│
 │ ◀──────── reply ─────│ each consumer ends its port
 │ after CLOSE_DEADLINE_MS (1 s): the page terminates both downloader Workers
```

*Corrected 2026-12-10 (MESSAGES-REVIEW-FIX, m2).* `CALLS.close` returns at once (`DownloaderClient.close` posts `close` and returns nothing), so the
reply is posted first and `closed` comes after it:

```
page                    view worker               downloaders                        server
 │ close (call) ──────▶ │ client.close() ×2: close ──▶│ session.close() ═════════════════▶│ goodbye (INFO)
 │ ◀──────── reply ─────│
 │                      │ ◀──────────────── closed ────│ each consumer ends its port
 │ after CLOSE_DEADLINE_MS (1 s): the page terminates both downloader Workers
```

### 9.3 · Candidates

What each deletes is read from the code at `95c78e0e9`; none is probed (no gate run on a deletion), so each count is **read**,
not a measured consequence. A capability the owner may not want kept is named, not decided.

| # | candidate | what it deletes | the capability it costs | note |
| --- | --- | --- | --- | --- |
| M1 | `tick` and the `posted` clock source | `View.tick`, the `tick` intent, `Cine`'s `posted` path and its tests | a page-driven cine, used by nothing | already D2's (§4), probed on `claude/api-v0-d2`; listed, not re-proposed |
| M2 | `valueAt`, and the lab's calls behind one door | as §4 D2 V2 | none in the product | D2's, the owner reads the probe |
| M3 | `end_stream` on the wire | `FodMsg::EndStream`, `Command::EndStream` and its planner arm, `forward`'s arm, the planner test `end_stream_stops_a_fill_before_the_next_frame` and `server.rs`'s `EndStream` test, `endStream()` in `frame-session.ts` (4 lines) and the WASM session (9 + 4), the contract's `cancellable` and `endStreamIsAPromise` clauses and `pushedFill`'s tail, `parse.ts`'s arm, `WIRE.md`'s row; *Corrected 2026-12-10 (MESSAGES-REVIEW-FIX, m4)*: also the `endStream` stubs of the fakes, `client/view/window.test.mjs:41`, `lab/proposals/r3_arm.test.mjs:26` (and the `wake` line `r3_arm.sh` patches in), `client/transport/downloader.test.mjs` (ten), `wire.ts`'s `end_stream` op and `common/fod`'s round-trip test; `client/contract/fake-transport.ts` and `worker-fake.ts`, named by the review, have none (their `endStreams` is `serverClose`'s flag) | ending a run without asking for anything: no product path does (the downloader ends a run only by its next ask or `stream_frames`); a client that sends it to a server without it would end its session | D1 named `endStream` as exposed (§3); a wire change, so the owner's; row 249's candidate 1 keeps `end_stream` as "still ends one", so it goes only if that design is not taken |
| M4 | `end_session` on the wire | `FodMsg::EndSession`, `Command::EndSession` and its arms; the window harness closes its connection instead; the server tests that end a loop with it rewritten to drop the sender | none: every shipped client ends by closing | a wire change, the owner's; `WIRE.md`'s "No client sends `end_session`" is true of the shipped clients only (the harness sends it) |
| M5 | `resumed`, `recycled` and `stats()` | two kinds out, their consumer branches and arrays, `stats()` (its `closed`, `inFlight`, `exact` route counts and the two arrays): the downloader keeps the times and the route counts, and answers them in `metrics` | none in the product: only `Controller.ledger` and two `lab/av1/delivery` pages read `stats()`; they would await `metrics`. *Corrected 2026-12-10 (MESSAGES-REVIEW-FIX, B2, m3)*: every reader §9.1's correction lists would await `metrics`: the ledger and `levers.js`, both delivery pages, the survival lab, the viewer check, the harness, the downloader-cost rig and the contract rigs. The route counts are **moved**, not kept: the consumer counts each frame's `route` and `exact` as it arrives on a pixel port, which never crosses the downloader, so the downloader would count them from the decoders' `done`. And `metrics()` on a closed client answers the consumer's own `cached` counts (`#ended`), which the visit report reads; moved into the downloader they would read zero once it has closed | `recycled` lives as long as `recycleAtBytes` (§3: kept until an Apple device is checked) |
| M6 | `cached` folded into `kept` | one kind out and `#cache`: a frame written and kept is `kept {indices: [i]}`, the write counts and `waitingPeak` ride the `metrics` answer | none; *Corrected 2026-12-10 (MESSAGES-REVIEW-FIX, m3)*: the visit report's `cached` counts after a close, as M5's correction says, unless the consumer keeps the last answer | the mirror itself stays: `strip` is polled each animation frame, so a downloader round trip a poll would cost more than the messages it saves (**theory**) |
| M7 | the controller's series branch | `refused`'s `i < 0` line: the consumer turns a −1 before `started` into `connect`'s rejection and drops one after it, and `onError` only ever names a frame (`#failOne`) | none: the series' failures reach the page through `connect`'s rejection and `View.#join`'s `unstarted` | one line and its comment; checked only by reading |
| M8 | the paint worker's own protocol | `painter.js` (62 lines), the paint worker's `onmessage` (16 lines), the painter check rewritten to run the module in a worker of its own | the painter checked through the same message hop a page would use; the product has no such hop since the view worker | the check's channel, like D2's door: named, not recommended |
| M9 | the wire's want (row 249, `WIRE.md` §Proposed) | in the client the run's rebuild: `asksInFlight`, the hold-and-release in `ask()`, `ended`, `forgetEnded`, the head callback through `requestFrame`; in the planner the end of a run on any message. *Checked 2026-12-10 against §9.2's corrected jump (MESSAGES-REVIEW-FIX, B1)*: the list stands; on a jump the rebuild is `serveWant`'s `ended` and `forgetEnded`, the rest sent on the head's landing as one run or as asks; the hold-and-release and the head callback find `wanted` empty there and send nothing, and re-issue a run only for an ask that comes while a run's remainder stays wanted (`askFor`); which product path reaches that was not traced (**read**) | **an ask that ends a run** goes, which is the capability the owner may not want kept; nothing a reader sees is lost | measured 2026-10-16 and 10-22 a trade-off (the gain was the send window's, `docs/client/evidence/ask-during-a-fill.md`); RANKED-DEEP-CAUSE and MODES-ONE-WINDOW are open on the same cost; a server change, the owner's |
| M10 | the fill's own messages | none of the wire's: `stream_frames` carries every run of the want, the head's included, so fill mode going (MODES-ONE-WINDOW) removes code in the controller's `wantFrom`, not a message | **fill mode** itself, the owner's question there | named so the two questions are not mixed |

**Kept, with the reason the code shows.** `start` and `dial` as two messages (the decoders boot before the URL; measured a tie,
`ARCHITECTURE.md` §Messages); `want` beside `ask` (a `want` replaces a set, an `ask` adds one frame; §3 P3); `ack` (a decoder lost
after delivering re-asks only what the store does not hold); `check` and `trigger` (a worker sees no page lifecycle); `undelivered` (a
port's `messageerror` names no frame); `pixel-port` (pixels never cross the downloader); `metrics` (the browser's counters live in
the downloader's session); `kept` and `uncached` (the strip's mirror, above); the client's `frame_error` ignored rather than a second
enum.

**Fixtures and limits.** A reading of one commit's code, the page, the view worker, the consumer, the downloader, the decoders, the
painter, the TypeScript and WASM sessions and the server's FoD reader and planner; no probe, no gate on a deletion, nothing timed.
The WebSocket and the raw QUIC mappings carry the same FoD messages (`WIRE.md`), so M3 and M4 reach them too. Lab callers were
found by searching `client/` and `lab/`; a caller outside both (another repository, a script not in the tree) would not be.

**For the owner, in plain words.** Five conversations run inside the viewer: the page with its view, the view's thread with the two
downloaders, each downloader with its decoders, the painter, and the client with the server. Reading every message in each, most
earn their place: each one carries something the receiver cannot learn any other way. What is left over is small. Two words on the
wire, `end_stream` and `end_session`, are sent by no shipped client, only by tests and a lab harness; deleting them is a change to the
protocol, so it is yours, and `end_stream` stays if you take the one-queue design of row 249. Three downloader replies (`resumed`,
`recycled`, `cached`) report things only the lab reads, and could ride the existing `metrics` answer. One line of the controller
handles a case that can no longer arrive. The bigger question is not a message but a behaviour: today an ask for a slice ends the
download in progress and the client rebuilds it; a server that kept one ordered queue would remove that rebuild from the client, and
it was measured in October as a trade-off rather than a win. *Corrected 2026-12-10 (MESSAGES-REVIEW-FIX)*: the rebuild waits for the
asked slice to arrive, then asks for the rest, as one download if the rest runs upward from there, else a few slices at a time. None of this was probed or timed: each count is from reading the code.

## For the owner, in plain words

Your viewer has two conversations inside it. The page talks to the view's thread through `View`: show this slice, play, pause,
make it lossless. The view's thread talks to the downloaders through messages: these are the slices I want, I got that one,
are you alive. Over the weeks both grew words nobody uses any more. Three experiments each deleted one group and ran the whole
test gate; a second session checked each. Two can go with nothing lost: the downloader's old "fill these" and "forget
everything" commands, and a way for the downloader's front end to start its own thread, which the viewer never used. Both
experiments found one hidden job the old code did by accident and kept it on purpose. On `View`, one method (`tick`) can go;
five others serve only the test that checks what the screen painted (one more, `valueAt`, serves nothing but its own test), so the proposal is to put them behind one lab door
rather than delete them, and to try that before deciding. The settings the page hands the downloader should be one named list
that refuses a typo, instead of an open bag. For the lossless frame, today's separate line (A) stays: the shared line (C) was
about twice as fast on clean simulated links but slower on a lossy one, and lossy wireless is the target. The native client's
protocol should be off unless asked for. None of this was timed, because none of it changes what a reader's page does; each
claim stands on the code read and the gate run on a cloud machine with headless Chromium.

**Your decisions**, one line each: (1) take D1's two deletions; (2) keep `recycleAtBytes` until an Apple device is checked;
(3) a probe of D2's lab door; (4) the typed config of D3; (5) A for V0, C's trade-off after its mechanism is measured; (6) N2
for the native protocol, or N3.
