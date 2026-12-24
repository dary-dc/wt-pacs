# The client: what the app calls, where the view runs, what it asks, what it keeps

Four decisions about the browser side, one screen each: **the app's one entry, `View`** (§1), **the view worker**
(§2), **the window ahead of the reader** (§3) and **the cache of coded frames** (§4). Written 2026-12-02 by row
DESIGN-PAGES-CLIENT from pushed results and the code at `claude/eval-release` `d15ef333c`; nothing was run for it.
Every number keeps its label: **measured** (a row timed it), **derived** (computed from measured inputs), **theory**
(a model or a source, untested here), **source** (quoted), **assumed** (a value chosen where no source or
measurement gives one). Fixtures and limits close the page (§5). Words are the [glossary](../glossary.md)'s; the map
of all decisions is [`README.md`](README.md); every part and thread is drawn in [`ARCHITECTURE.md` §The
system](../ARCHITECTURE.md). Corrected 2026-12-02 by DESIGN-PAGES-FIX against the state of 15:10 UTC; §1 and §2
corrected 2026-12-06 against the code at `claude/release-2026-12-04` `abc59e2c7`, and §2 given the life of one frame.

## 1 · One entry for the app: `View`

**What it is.** A host application drives the viewer through one small object,
[`client/view/view.js`](../../client/view/view.js) `View`: `show(i)` (the scroll: show frame *i*), `exact()` (the
current slice from the exact series, from then on: there is no way back to the view, the owner's rule of 2026-12-03),
`setDisplay(d)` (window and level, invert, pose), `resize`, `repaint`, `valueAt(x, y)` (a pixel's stored value),
`play(fps)` and `pause()` (cine), and `telemetry()` and `strip()` (the live numbers and the strip, `?telemetry=1` and
`?strip=1`). To start it: `View.boot()` (the view worker's script loads while the page fetches the metadata),
`new View(booted, canvas, …)`, `connect(…)` (the page starts the downloader and dials, the first want riding the
start; or `View.dial(…)` before the view exists and `join(dialled, issuedAt)` once it does), and `connectExact(…)` for a pair's exact series; `close()` ends it. It answers with events: `renderer`,
`progress`, `shown`, `withheld`, `waiting` (a slice shown exact whose frame is asked again) and `failed {scope:
frame | series | worker}`. A lab's own calls, none in the product: `ledger`, `check`, `cine`, `tick`.
Nothing else of the client is the app's: not the transport, the decoders, the window or the cache.

**The mechanism.** `View` keeps only the index last asked for and posts each intent to the view worker (§2); the
calls that answer (`repaint`, `valueAt`, `telemetry`, `strip`) are replies matched by id. Everything below it may change
without the app noticing, which is why §2–§4 could be built in this release without touching it.

```mermaid
flowchart LR
  app["host app<br/>keys, wheel, slider"] -- "show(i), exact(), setDisplay(d), play(fps)" --> V["View"]
  V -- "intents and calls (postMessage)" --> W["view worker:<br/>controller, decoded store, paint"]
  W -- "events: shown, progress, withheld, waiting, failed" --> app
```

**Open.** Several series side by side under one arbiter are not designed: one viewport in this release, and a host
serving several series opens one at a time from its list (PR 476). The cine runs on the view worker's timer, the one
round 2 measured, since PR 466 (§2).

**"Can our application embed this without knowing about QUIC or AV1?"** Yes, by
design: the app calls `View` and hears events; which wire, which decoder and what is cached are below that line.

## 2 · The view runs in a worker, off the page's thread

**What it is.** The *view worker* holds the controller, the decoded frames and the painter (WebGL2 on a canvas handed
over with `transferControlToOffscreen`); the page sends it intents and never touches a pixel. The alternative, the
*page view*, ran the controller on the page's thread with a separate paint worker. **Decided 12-02 for phones and
desktops** by the coordinator under the owner's rule of Amendment 2 (one view is picked for this release), from phone
round 2 ([VIEW-DECISION](https://github.com/dary-dc/wt-pacs/blob/b659abd1aa939424644d31967270d87144d0553d/docs/queue/VIEW-DECISION.md)).
PR 466, rebuilt, re-timed and re-reviewed with no blocker, removed the page view on 12-02; `?view=page` is refused by
name, and the page view's last commit is tagged `view/page-last` (`23367a270`).

**The mechanism.** A cine frame is due every period; on the page view its paint waits behind whatever else the page's
thread is doing. In the worker nothing of the page's stands between the decoded frame and the paint.

```mermaid
flowchart LR
  subgraph page["page thread"]
    UI["the app's own work<br/>(a 100 ms task every 250 ms in the round)"]
    V2["View"]
  end
  subgraph vw["view worker"]
    C["controller + decoded store"] --> P["paint (WebGL2)"]
  end
  DL["downloader worker"] -- "frames, via decoder workers (up to 3)" --> C
  V2 -. "show(i)" .-> C
```

**The numbers** (**measured**, round 2, 12-01, `dbts_b1-q8-g8` held whole, ABBA pairs, the worker minus the page,
median and its interval, [`read.txt`](https://github.com/dary-dc/wt-pacs/blob/a733fb7012f89b3b817d1edcfda0fabe0a063e9e/docs/phone-rows/raw/2026-12-01/read.txt)):

| measure | the phone (32 pairs) | the laptop's Chrome on its GPU (32 pairs) | read |
| --- | --- | --- | --- |
| cine frames dropped of 100, page busy | page 6.0, −6.0 [−9.0, −6.0] | page 5.5, −5.5 [−6.0, −4.0] | **worker better** on both |
| fill, ms | page 2 406, +16.2 [−61.7, 101.3] | page 1 273, +39.6 [5.7, 61.2] | tie (margin 220 ms) |
| frame change, page busy, ms | page 15.1, −1.9 [−5.5, −0.7] | page 15.4, −3.2 [−4.5, −1.3] | tie |
| the exact frame, idle, ms | page 214.0, +1.4 [−9.8, 8.1] | page 74.7, +1.4 [−2.5, 2.9] | tie |
| first picture | not decided: timed from the navigation, so a relaunch's wait is in it; timed as round 1 did, a tie, +0.8 [−12.7, 18.9] ms ([VIEW-DECISION](https://github.com/dary-dc/wt-pacs/blob/b659abd1aa939424644d31967270d87144d0553d/docs/queue/VIEW-DECISION.md)'s re-read, not `read.txt`'s) | page 1 838 ms, +2.6 [−12.6, 16.6] | tie |

Memory after worker loads (cell M, the phone): every pair the worker lower by 2.1 to 3.9 GB, but worker loads ran
first on each renderer, so this can hide a worker cost, and the phone ran 9.3 GB into swap with two renderer kills
(**measured**; read, not explained, row ROUND2-MEMORY-READ).

**Alternatives, and why not.** The page view: it tied everything but lost cine under a busy page. A third shape, the
view worker with a separate paint worker: not built; round 2 gave no paint-time result that calls for it. Both views
kept: twice the code for one choice (the audit's P5).

**Open.** The busy page is synthetic: it stands for the viewer's own interface, a host application around it, a
slower phone's longer tasks (**theory**). On the cloud's software GPU, PR 466's tree fills a small test series ×1.26
[1.17–1.33] slower than the parent's *page* view and ties the parent's *worker* view (**measured**, 12 rounds, 200
frames of 160 × 160, [its status file](https://github.com/dary-dc/wt-pacs/blob/b659abd1aa939424644d31967270d87144d0553d/docs/queue/SIMPLIFY-BUILD-VIEW.md)):
the cost of the choice on that host, not of the change; its review judged it no blocker by round 2's fill cells (a
tie on both devices). Round 2's devices showed no such fill cost.

**"If everything else tied, why the worker?"** Because a real page is never idle:
the viewer's interface, the host application and a slower phone all put work on the page's thread, and under that
work the page view dropped about six cine frames in a hundred more than the worker (6.0 on the phone, 5.5 on the
laptop, **measured**).

**The life of one frame**, from the reader's step to its paint: a view frame not yet held, not kept in the cache,
on the default window (`?window=v0` off). Read with the code at `abc59e2c7`; nothing was run for it.

1. `client/viewer/viewer.js` `show(i)` (a key, the wheel, the slider, a finger) → `client/view/view.js` `View.show`
   posts `{kind: "show", i}` to the view worker.
2. `client/view/view-worker.js` `INTENTS.show` → `client/view/controller.js` `Controller.show`: the current frame, the
   reading direction, the store's centre; `Controller.want` cuts the one order (`wantOrder`: the frame, its group,
   then nearest first each side, the reader's side first while moving) at the preset's decoded part (`decodedCount`).
3. `client/view/store.js` `FrameStore.want`: the want's misses (not held, not withheld, not a slice shown exact); if
   they differ from what is owed, `client/transport/consumer.js` `DownloaderClient.want` posts `{kind: "want",
   indices, decodeFirst}` to the downloader over its port.
4. `client/transport/downloader.js` `command` → `setWant` → `serveWant`: a frame the cache keeps is read, never
   asked (`fromCache`, `read`); the rest are records, asked one by one (`ask`, up to `askDepth`, 4) or as one run
   (`issueFill`) through the transport session (`client/transport/ts/`).
5. The frame's bytes arrive on the media stream: `arrived` → `landed` (its wire time stamped) → `inHand`, queued.
6. `pump` → `dispatch`: the coded bytes transferred to a decoder worker, a copy kept for the cache.
7. `client/decode/decoder.js` `decode`: the codec's `decodeFrame` (AV1: WebCodecs, dav1d after a refusal; HTJ2K:
   OpenJPH), `checked` (the samples' XXH3-64 against the frame's digest: `exact` true, false or unchecked), then
   `picture` posted on the pixel port, its pixels transferred; `done` back to the downloader, whose `keep` writes the
   coded copy to the cache once nothing is owed.
8. `consumer.js` `#deliver`: the frame `{frameIndex, info}`, its ack held, handed to `onFrame` →
   `Controller.take`.
9. `Controller.take` → `FrameStore.put` → `hold` (over the budget, a frame outside the want goes first, then the farthest from the reader) →
   `Controller.#arrived` (a `progress` event, and `Controller.repaint` if it is the current frame) → the ack posted,
   and `downloader.js` forgets the record.
10. `view-worker.js` `paint` → `client/paint/paint-worker.js` `paint` (the texture upload, the window pass through the
    VOI table, the place pass) → a `shown {i, quality, …}` event → `View`'s `onmessage` → `viewer.js` `on.shown`: the
    label and the slice number.

## 3 · A window ahead of the reader

**What it is.** The client cannot hold every decoded frame: `dbts_b1`'s view is 50 frames of 17.0 MB decoded, 852 MB
(**derived**, `cache-plan.md` §11.2). So it holds a *memory window*: the whole decoded frames that fit in **256 MiB**
(`controller.js` `memoryWindow`), as whole groups of the view (a keyframe and its seven followers), at least two, the
nearest to the reader first: 16 of `dbts_b1`'s 50 (**derived**: 15 × 17.04 MB fit in 256 MiB, and the two-group floor
makes 16). Today a series whose decoded frames fit is fetched whole (the fill); one that does not, `dbts_b1`'s view
among them, is fetched only as far as the window, the rest when the reader scrolls there. Movement is by scroll,
not random jumps (the owner, Amendment 1).

**Window v0: built behind `?window=v0`, timed, not this release's default.** One mechanism for both cases
([`ask-model.md` §12](https://github.com/dary-dc/wt-pacs/blob/3e46568e3eb9aa1761f88d46ed658e136a52a99b/docs/client/evidence/ask-model.md),
designed and reviewed twice, no blocker open; built in PR 468, merged 12-02 behind the setting after its fix's review; the swap refused, PR 472):

```mermaid
flowchart LR
  R["reader: show(i)"] --> C["controller: rank the groups,<br/>ahead first when moving"]
  C -- "order + W" --> D["downloader"]
  D -- "first W frames" --> DEC["decoders"] --> S["decoded store, 256 MiB"] --> P["paint"]
  D -- "next frames, up to G·T bytes" --> K["cache of coded bytes (§4)"]
  K -- "a kept frame entering the first W" --> DEC
```

The nearest frames are decoded; the next ones, as many bytes as the measured goodput *G* carries in *T* = 10 s
(**assumed**, no source gives how long a reader stays), are downloaded and kept compressed, not decoded. When the
whole series fits in *G*·*T*, that is the old fill: one rule, no second mode (`?fill=0` would go only if v0 became
the default). Asks are whole groups.

**The numbers** (**derived** in §12 from measured sizes and the relay's lines, unless marked):

* Today, scrolling back on emulated LTE: waits at frames 31, 23, 15, 7 (**measured**, MEASURE-3's browser rows); the
  stand-in reproduces them at about 0.40 s each with 300 ms a frame (**measured**, node, at `1fdb51eb`). Their cause
  is the link's rate under loss, ~6–11 Mbit/s (**derived** from MEASURE-3's group crossings), fitted by Mathis
  (**theory**; the congestion controller unidentified) ([WINDOW-REFETCH-DIAGNOSIS](https://github.com/dary-dc/wt-pacs/blob/2bc18d9f0c9f16d9487082d3f311a6a65f350713/docs/queue/WINDOW-REFETCH-DIAGNOSIS.md)).
  v0 predicted none once the series is held.
* Under v0 the three *views* fill whole on home Wi-Fi (**derived**, §12.3); `dbts_b1`'s view in about 2.1 s on CLEAN
  (90 Mbit/s), 8.4 s on LTE at 22 Mbit/s. The exact `dbts_b1` (107 MB) is not fetched whole on open below about
  86 Mbit/s; a reader scrolling through still gets every frame.
* Fetching whole groups wastes at most seven frames at each end of the reader's path, about 3.2 MB each, 14 % of
  the series, an upper bound; nothing is fetched twice (the cache, §4).
* **The cost, predicted**: a jump far ahead while the keep part is on the wire waits behind up to one group: +0.33 s
  on CLEAN, up to +4.9 s at 6 Mbit/s (**derived**). The swap rule, written before any run, counts that as a regression.
* **Timed, 12-02** (**measured**, `dbts_b1-q8-g8` and `dbts_c1`, interleaved, the cloud stand-in on a userspace relay,
  [WINDOW-V0-TIMED](https://github.com/dary-dc/wt-pacs/blob/e1f56458408749b092ebdc3298a5e54042adfd4c/docs/queue/WINDOW-V0-TIMED.md)): **refused, as
  predicted**. A jump far ahead during the keep part: LTE 584 → 2 048 ms (×3.51), LOSS 1 521 → 6 981 ms (×4.59);
  a jump inside the keep part ×0.73 and ×0.57; a jump after the series is held did not gain (LTE ×1.06, LOSS ×1.41),
  and the view's later frames proved as large as its keyframes, against §12.4's premise. v0 stays behind
  `?window=v0`; this release keeps today's window.
* Already in the release, PR 453 (a group in flight not asked again from its keyframe): a fast forward scroll put 34
  frames on the wire against 58 and waited about 0.7 s against 11.4 s (**measured**, the 50 ms-a-step scroll of 6 ABBA
  rounds on the node stand-in, synthetic 1×1 frames,
  [cells](https://github.com/dary-dc/wt-pacs/blob/2bc18d9f0c9f16d9487082d3f311a6a65f350713/docs/queue/WINDOW-REFETCH-DIAGNOSIS-REVIEW/cells.jsonl)).

**Alternatives.** Fetch every series whole: a multi-gigabyte series is not fetched on open (the owner: large series
are a main use case, Amendment 3). Ask frame by frame: whole groups cost at most a group's tail at each turn and keep
the decoder's chain simple. The fix for the jump's cost is the transport's, the jump's ask on a stream ranked above the
keep part's (**theory**), the first v0 cell still to run.

**Open.** The jump's cost is the first v0 cell still to run (above). One provisional rule waits for the owner (§12.12
R4, recommended yes, moot for this release): *keep a frame downloaded ahead in the cache before its first decode, checked
at that decode, so nothing ahead is fetched twice?* A group still decoding when the want moves is still asked from its
keyframe: fixed and merged 12-02 (PR 471).

**"Why not just download the whole series?"** For the three views on home Wi-Fi
v0 would (**derived**); today `dbts_b1`'s view is windowed, since its decoded frames do not fit. And the decoded series does not fit in memory, and a series of gigabytes must not cost the
server and the link its whole size each time someone opens it and leaves; the window is the rule that covers both.

## 4 · The cache keeps the coded bytes, and never evicts

**What it is.** The downloader keeps every frame's **coded** bytes once its decode did not fail, in the browser's
private file area (OPFS), a file a frame with its XXH3-64 after the bytes, in memory where OPFS refuses (a private
window); a kept frame is read and decoded again, never asked of the wire again, and nothing is evicted
([`client/transport/cache.js`](../../client/transport/cache.js), [`cache-plan.md` §11](../client/evidence/cache-plan.md)).
**Merged** into the release 12-02 (PR 458). It replaced the view's decoded cache and its three writers.

**The mechanism.** Every way to the wire asks the cache first: the scroll's want, an ask, the opening run, and a
decoder's crash.

```mermaid
flowchart TD
  N["a frame is needed"] --> H{"kept?"}
  H -- yes --> RD["read it, check its XXH3"] --> DEC["decode"]
  H -- no --> WIRE["ask the server"] --> DEC
  DEC --> OK{"decode did not fail?<br/>(exact: digest matched)"}
  OK -- yes --> KEEP["keep the coded bytes,<br/>written once the downloader is quiet"]
```

**The numbers.**

* A coded frame of `dbts_b1`'s view is about 0.46 MB, a decoded one 17.0 MB, **37×** (**derived**: 852 ÷ 23.2, from
  **measured** sizes).
* On the round's phone during a fill (cell S, 6 loads each, **measured**): writing coded frames kept up, 9.9 MB/s, one
  frame behind at the end, the fill +41 ms against no cache; writing decoded frames did not, 127 MB/s, 40 behind,
  4.2 s to drain, the fill +186 ms. So coded frames in this release; decoded ones per device later.
* In the cloud, 24 rounds against the parent beside a 16-round A/A: **no cell differs from the A/A** on first picture
  or fill (**measured**, 200 × one 160 × 160 HTJ2K frame, loopback, CPU-bound). The store opens in 34 ms cold, 5–12 ms
  warm (**measured**), before the dial (CACHE-BUILD-MINIMAL-REVIEW,
  [rows](https://github.com/dary-dc/wt-pacs/tree/1d341e10f6d7f49d107982ec243ad6a436ab9580/lab/cache-build/rows)).
* The code: +257 −998 lines in the client and its lab, tests included (**measured**, `git diff --shortstat`).

**Alternatives.** Keep decoded frames and skip the re-decode: 37× the writes, and the phone fell behind (above).
Evict old series: the owner chose none (Amendment 1); a full store keeps a new series in memory for that tab. A
digest of each view frame from the ingest instead of the stored bytes' own. Each of the three is a row in this release in
theory and cloud checks (CACHE-INV-DECODED, -DIGEST, -QUOTA); only their phone cells wait for a later phone
round.

**Open.** On one phone over home Wi-Fi a reopen took its window's 16 frames from the cache and none from the wire
(**measured**, 12 pairs, [`README.md`](README.md) §Memory and the cache). Not yet timed on the three DBT volumes, on a
shaped link, on a phone's step back past the memory window, or in Firefox (owed to a later phone round). A tab closed before the downloader goes quiet keeps nothing (**theory**). The cache is keyed by the
server's address, so frames kept from one address do not carry to another. The browser's quota and a full store:
CACHE-INV-QUOTA in this release (theory, headless Chromium), a phone later.

**"A revisit still decodes. What did we gain?"** The server and the link send each
frame once per device, whatever the reader does: scrolling back, a second *Lossless* press and a reopen read locally
(a read under 5 ms, **measured** on synthetic frames, against round trips of tens to hundreds of milliseconds,
**source**: [link profiles §1](https://github.com/dary-dc/wt-pacs/blob/1d237ba9513e444f75a8d687a82b6e789f40b44a/docs/transport/link-profiles.md)),
and the client and its lab lost about 740 lines (**derived**, 998 − 257).

## 5 · Fixtures and limits

Three timed DBT volumes of one dataset (`dbts_a1`, `dbts_b1`, `dbts_c1`); the largest, `dbts_b1`, 107 MB exact, 50
frames, its view `dbts_b1-q8-g8`, the series every device number above ran on. One premium phone and one laptop's
Chrome on one home Wi-Fi link (round 2); a 4-core cloud container without a GPU (SwiftShader) for the cache's and
PR 466's timings, on 200 small HTJ2K frames over loopback; the window's waits on the stand-in over an emulated LTE
relay. Window v0 is built and timed in the cloud only (two volumes, a userspace relay, SwiftShader). No Safari, no Firefox timing, no radio link, no large series, no breast ultrasound
clip in any cell here.
