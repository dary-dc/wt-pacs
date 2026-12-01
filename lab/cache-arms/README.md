# cache-arms

The rig for the cache's four survivors, as `docs/client/evidence/cache-plan.md` §8 (`claude/cache-plan` at `f26a78f0`)
pre-registers it: the shared input, the seam, the rules above it, the floor probe and the
cells. This directory holds the harness, the control arm `none` and a stand-in arm `stub`; each survivor's arm is
added under `arms/` by its own build row. Nothing here is a result: rows from `none` and `stub` are smoke.

## The pieces

* **The ring** (`ring.js`): M5's one `SharedArrayBuffer` carved into frame-sized slots (`claude/core-m5:lab/opfs-cache/arms-slots.js`),
  256 MiB by default, here with a count of holders a slot. A feeder claims a slot for two holders, the view and the store
  worker; it is free once both let go. The view lets a frame go at once unless it keeps it (the warm frames it paints),
  the store once the arm has written it, or earlier when the arm holds its own copy (§8.1). A read takes a free slot for
  the view alone. Beside the slots, a count of reads waiting, for an arm that writes in pieces and serves reads first (§7.1).
* **The feeders** (`feeder.js`): three, standing in for the decoders without their CPU: each copies its frame from one of
  four synthetic 16-bit fields (`fields.js`) into a slot and posts the slot number to the store worker and to the view,
  at 125 MB/s in all or on credit. A full ring stalls a feeder, timed apart: the delivered rate.
* **The view** (`view.js`): paints the warm frames from their slots at its `requestAnimationFrame` (WebGL2, as
  `lab/opfs-arms/view.js` at `c99ba492`), the shown frame changing every tick at S1 and every 6th at S2–S3; a miss is a
  read asked of the store worker and painted from the slot it answers in. It writes nothing.
* **The store worker** (`store-worker.js`): one arm behind the seam and the rules above it (`store.js`), writes in
  arrival order, a read served before the next write, the floor probe, and the test levers (damage a frame, list the
  series on disk).
* **The page** (`page.js`, `index.html`): makes the ring, starts and wires the workers, runs one cell's steps, and holds
  no frame. `run.mjs` drives it, per cell, in Williams order (`lab/order.mjs`).

## The seam

An arm is a module under `arms/` whose default export makes an object with:

| call | does |
| --- | --- |
| `open(series, meta, {create})` → `{present, meta}` | opens or (a writer only) creates the series; `meta` holds the digest list, `frameBytes`, the shape and `lastOpen`, and the stored one comes back; a series that does not fit throws `QuotaExceededError` |
| `write(i, bytes, {release, readsWaiting, serveReads})` | frame `i` from its slot (`bytes` is a view of shared memory); `release()` once the arm holds its own copy; `readsWaiting()` and `serveReads()` for reads first |
| `settle()` → lost indices | an arm whose `write` returns before its frame is stored (OPFS-ASYNC, CACHESTORAGE at `inflight=3`): every write in flight lands or is refused; a refused frame is named and no longer read from the arm's copy. `close()` throws a refusal it finds, the frames in its `lost` |
| `read(i, into)` → `bool` | frame `i` into a slot; `false` when absent |
| `drop(i)` · `evict(series)` · `list()` → `[{series, lastOpen}]` · `close()` | |
| `damage(i)` | the test lever: one byte of a present frame changed through the arm's own API (cell K) |
| `floor(bytes, into, count)` → `{writeMs, readMs}` | the floor probe: `count` writes then reads by the raw API alone |

`drop`, `list`, `damage` and `floor` are the harness's additions to §3's seam, the same for all four: the re-check needs
to clear one frame, eviction needs to know what is there, cell K needs a lever, and §8.2 the floor.

**Above the seam, once** (`store.js`, tested in `store.test.mjs` on an arm kept in memory): every read re-checked
(XXH3), a damaged frame dropped and reported; a digest list that differs at open drops the series; a series that does
not fit evicts, least recently opened first, never one open in any tab (a shared Web Lock per open series), then
waits for `estimate()` to show the room, at most 5 s (§8.1); a write refused mid-fill evicts one and retries once,
else writing stops, and nothing escapes; a second tab on a series (the exclusive lock held) reads what is present,
writes nothing, and takes a failed re-check as a miss (§8.1); a miss on a frame still pending is copied from its slot
until the arm lets the slot go, then read through the arm. **Reads first** (`readsFirst`): the view counts a read
before posting it, so a write that finds the count above its queue yields a task (a `MessageChannel` ping, at most
20 ms) for the message to arrive, then serves it; the reads served inside a write are taken out of its busy time
(`readsMs`). **A late refusal** reaches the store: before the verify the page calls `settle`, and the frames lost
there (or in a refused `close`) are unwritten in the rows and stop the fill, so a row's *written* is what is on disk.

## The cells

`run.mjs --cell` with `--size 512|2560|3328` (S1 512², S2 2560 × 3328, S3 3328 × 4096); parameters in `cells.mjs`.

| cell | steps |
| --- | --- |
| L | a fill at 125 MB/s for 10 s; the shown frame (missed ticks, paint delay p99), the delivered rate, frames unwritten 5 s after the last post, the tree's PSS growth, every frame read back |
| W | 1 000 MB on credit (three a feeder, returned when written); MB/s first arrival to last write |
| R-idle · R-busy | 16 misses after a fill of 32, or during L's fill; intent → read → re-check → painted, the free-slot wait apart |
| B | R-busy with a 50 ms long task every 100 ms on the page's thread |
| O | a fill, then a reopen in a new tab (warm) and in a new browser on the kept profile (process-cold) |
| E | M3's sequence, quota 1 300 MiB, B held open in a second tab; the sets on disk after each open |
| K | 64 frames; `SIGKILL` of the browser's tree at ≥ 32 written; odd rounds damage the first present frame; a reopen, the rest fetched |
| Q | quota = the series + 64 MiB, a ballast file growing 1 MiB every 10 ms (`ballast.js`); then a reopen |
| T | tab 1 fills 50 × S2; at 20 written, tab 2 reads every frame and fetches the rest |
| P | 32 frames in a private window (Chromium's incognito context; Firefox `browser.privatebrowsing.autostart`) |

A quota cell first checks that the override holds (Chromium `Storage.overrideQuotaForOrigin`, Gecko
`dom.quotaManager.temporaryStorage.fixedLimit` at five times the site's limit, as M3 set it), and does not run where it
does not. The check is a refusal (`quota-probe.js`: half the quota taken, 16 MiB over refused), not
`estimate()`, which on Chromium 153 still reports 10 GiB under the override (*run once*, 2026-11-15) — so §8.6's
`estimate()` check cannot pass there, and §8.1's bounded wait for `estimate()` to show the room ends at once. Nor is
the override's whole room usable by one sync handle: under 877 MiB a `truncate` to 660 MiB was taken and to 800 MiB
refused; under 1 300 MiB, 860 taken and 1 284 refused (*run once*, Chromium 153, a fresh profile each). Q's quota of
the series + 64 MiB may refuse OPFS-SYNC's `truncate` at open for that alone: CACHE-RUN's amendment, before any row.

## OPFS-ASYNC as built

`arms/opfs-async.js` is §7.2 as amended, with what a sequential store worker forces on it:

* `write` returns once its `write()` is issued. The store worker writes one frame at a time and W's feeders hold 9
  credits, under S1's G = 15, so a `write` that waited for its group's close would never return. A frame is on disk
  when its group's `close()` resolves; until then the arm answers its reads from its own copy (§8.1).
* A copy goes back to the pool when its group commits, not when its `write()` resolves, since a frame in an open
  group's swap cannot be read back: the copies are an open group's frames (≤ 8 MiB) and the writes in flight.
* `inflight` bounds the calls at once: a frame's `write()`, or for the frame that makes its group whole, that and the
  group's `close()`.
* Only a new series is probed (as OPFS-SYNC sizes only a new one): a reopen reads what is present, its rest left to
  the mid-fill rule.
* A `write()` or `close()` refused after its call returned is thrown by the next `write`; the store's retry writes
  the group again from its copies, and a refusal during that retry leaves the group to the next one. With no next
  write, `settle` names the refused group's frames lost and drops their copies. A group still short of frames at
  `close` is aborted.
* For CACHE-RUN: a row's *written* is *handed to the arm*. At G = 15 a kill loses up to an open group besides the
  writes in flight, more than K's `kept` check allows; K runs at S3, where G = 1.

Pilot: `--pilot 'group=8MiB&inflight=3&read=sync'`; the defaults are `group=1`, `inflight=1`, `read=file`.

## IDB as built

`arms/idb.js` is §7.3 as amended: one database, `frames` keyed `[series, i]` holding a `Blob` of the samples, `series`
holding the manifest; each frame copied out of its slot into one reused scratch, a `Blob` made of it, the slot let go
(§8.1), then one `readwrite` transaction `{durability: "relaxed"}` with one `put` and `commit()`. With the seam's
sequential store worker:

* `write` resolves at the transaction's `complete`, so one write transaction is in flight and the next is made after
  it; a read waiting meanwhile is served before the next write, but behind the write in flight (IndexedDB 1130–1133).
* A refused frame keeps its value, since its slot was let go: the store's retry of the same frame writes that value.
* `estimate()` at the open of a series not present only; a reopen reads what is present, its rest left to the mid-fill
  rule. On Chromium 153 `estimate()` does not show the quota override (above), so under E's and Q's override the check
  at open never refuses there and the refusal comes mid-fill: CACHE-RUN's amendment to §8.3 E's "refusal at the
  design's point" for IDB on Chromium, before any row.
* Eviction is one transaction over both stores, `delete(IDBKeyRange.bound([s, 0], [s, Infinity]))` and the record;
  §7.3's Web Lock is the store's (`store.js`), not the arm's.
* The floor probe adds `writeBufferMs`, a `put` of an `ArrayBuffer` beside the `Blob` (§8.2); the store worker reports
  the median of every series an arm times.

* Chromium's backend (§7.3 asks a run to record it): list the profile's `Default/IndexedDB/` after the run. Chromium
  153's fresh profile has `<origin>.indexeddb.leveldb` (LevelDB) beside `<origin>.indexeddb.blob`, a Blob's file
  (*run once*, 2026-11-15); any other layout is recorded as found.
* For CACHE-RUN: L's memory bar. At S2 a fill grew the tree's PSS by 1 601 MiB with Blobs and 553 MiB with
  `value=buffer`, against `none`'s 263 and a bar of `none` + one frame + 64 MiB (*smoke*, one round each, Chromium 153).
  Where the Blobs' bytes stay (the blob registry, §7.3's untraced item, or the worker's uncollected Blobs) is not
  traced.

Pilot: `--pilot value=buffer` (Gecko only), the value an `ArrayBuffer`; the default is `value=blob`.

## CACHESTORAGE as built

`arms/cachestorage.js` is §7.4 as amended: a `Cache` named `frames <series>`, a response per frame keyed by the string
`/frame-cache/<series, URI-encoded>/<i>` (no `Request` built), no header on a frame's response. The manifest
(`…/manifest`, JSON) is a record of one more `Cache`, `frames-index`, so `list`, `open`'s manifest read and `evict`
open no series' `Cache`: a live `Cache` object keeps the space its delete frees (§7.4 eviction, ServiceWorker 2353;
the review's blocker 3, *observed* there). A departure from §7.4's layout, the design's own reason. With the seam's sequential store worker:

* **buffered** (the default): the slot copied into an `ArrayBuffer` of the arm's own, the slot let go (§8.1), then
  `put(key, new Response(buffer))`; the buffer goes back to a pool once its put resolves. `inflight` bounds the puts at
  once: at 1 `write` resolves when its put does; at 3 it returns once fewer than 3 are in flight, so a refusal is
  thrown by a later `write`, whose retry puts the refused frames again from their kept buffers first. As OPFS-ASYNC,
  a row's *written* is then *handed to the arm*; a read of a frame in flight waits for its put, a refused one is
  answered from its buffer until `settle`, which names it lost.
* **streamed** (`body=streamed`): a `ReadableStream` of the slot's own 1 MiB views; the slot stays held until the put
  resolves (the store's hold, §7.0), so one put is in flight whatever `inflight` asks; a read is the body's reader,
  each chunk copied into the slot at its offset.
* `estimate()` at the open of a series not present only, as IDB; on Chromium 153 it does not show the override, so the
  refusal comes mid-fill (IDB's amendment holds for this arm too). A reading tab opens nothing it does not find
  (`caches.has` first), so it makes no `Cache`.
* Eviction is `caches.delete(name)`; the Web Lock is the store's. The floor probe puts and matches in a `Cache` named
  `floor`, deleted after, buffered only.

* E on Chromium, *corrected 2026-11-15*. The build's smoke (two runs, Chromium 153) found the space `caches.delete`
  frees coming back late: in C a put refused at the sixth frame evicted A, the retry was refused again and writing
  stopped (5 of 20 written), and this README put it on the engine and proposed an amendment to §8.1's wait for all
  four. The review traced it to this build: `list()` opened every series' `Cache` to read its manifest, and that live
  object kept A's space (its blocker 3). With the manifests in `frames-index` (above), E's smoke (one run, Chromium
  153, S3, quota 1 300 MiB) leaves §8.3's five sets and every frame exact, IDB beside it the same: the amendment is
  withdrawn.
* `body=streamed` on Chromium 153: a body of shared views was taken and read back exact in L at S2 (*smoke*, one
  round), so §8.4's first check passes there; Firefox not run.

Pilot: `--pilot 'inflight=3&body=streamed'`; the defaults are `inflight=1`, `body=buffered`.

**Not built: O's F**, the fresh fill over `link_impair.py` the reopen is judged against. Synthetic frames have no
coded form, so a fetch of their bytes would not be a fill; F is M1's (`lab/opfs-cache/run.mjs --cell m1` at
`c99ba492`, the product's viewer and a packed series), owed to CACHE-RUN or taken from M1's *measured* F.

**Mutants** (`--mutant`): `drop-writes`, `no-recheck`, `slot-held`, `evict-newest` and `tab-writes` in `store.js`,
`view-copy` in `view.js`. Each row carries `checks`, what its mutant must break (`cells.mjs`). A mutant runs in the
arm only, `none` clean: L's bars against `none` (§8.3: missed share, delay p99, delivered rate, the backlog, PSS) are
computed by `lBars` per round and written as the run's last row (`summary`), each met in ≥ 75 % of rounds, every frame
exact in every round, with `balanced` per arm; an arm's errored round counts as a round with no bar met, and a round
whose `none` errored judges no arm and is listed in `unjudged`; `view-copy` fails the delay p99 there. K damages a frame in odd rounds
only, so a `no-recheck` run of K needs two rounds or more. The backlog is sampled at the last post + 5 s, while the
writer may still be behind; L's PSS window opens once the page's floor probe is done (`floorDone`).

```bash
node lab/cache-arms/store.test.mjs && node lab/cache-arms/cells.test.mjs
node lab/cache-arms/arms/opfs-sync.test.mjs && node lab/cache-arms/arms/opfs-async.test.mjs && node lab/cache-arms/arms/idb.test.mjs
node lab/cache-arms/arms/cachestorage.test.mjs
NODE_PATH=$(npm root -g) node lab/cache-arms/run.mjs --cell L --size 2560 [--engine chromium|firefox] [--throttle 4] \
  [--rounds N] [--arms none,stub,stub-aa] [--mutant NAME] [--pilot SETTINGS] [--out rows.jsonl]
```

Needs the decoder builds (`client/decode/wasm/built`, for XXH3), Playwright's Chromium, and for Firefox an Xvfb display
and `FIREFOX_PATH` (`lab/opfs-cache/browser.mjs`). `--rounds` defaults to one Williams period of the arms; `-aa` names
an A/A twin. Rows go to `work/`, not tracked; a run takes a fresh profile, removed after, unless the cell keeps one.

## Fills of the timed volumes (CACHE-WRITE-CELLS, 2026-12-01)

The question (`docs/queue-2026-11-30.md` row CACHE-WRITE-CELLS; `cache-plan.md` §11.7's rule on
`claude/cache-design-1130`): does writing a fill's decoded frames, rather than its coded ones, fall behind or slow the
fill on Chromium? Protocol and rule written first, in `claude/work-ledger:docs/queue/CACHE-WRITE-CELLS.md`.

**The cell.** L, with `--size` a fill key (`FILLS` in `cells.mjs`): the 4 warm frames, then one volume's frames fed at
its loopback fill time, so the feed is the rate at which a decode-bound fill hands frames over. Each key's numbers:

| key | frames | frame | fill time (source) | feed (derived) |
| --- | ---: | --- | ---: | ---: |
| `a1-decoded` · `a1-coded` | 56 | 1142 × 1785 × 16 bit, 4.08 MB · 81 920 B (4.6 MB / 56) | 1.7 s | 134 · 2.7 MB/s |
| `b1-decoded` · `b1-coded` | 50 | 2560 × 3328 × 16 bit, 17.04 MB · 463 872 B (23 208 296 B / 50) | 4.6 s | 185 · 5.0 MB/s |
| `c1-decoded` · `c1-coded` | 69 | 976 × 2513 × 16 bit, 4.91 MB · 88 064 B (6 085 KB / 69) | 2.0 s | 169 · 3.0 MB/s |

Sources: the loopback fills of `dbts_a1-q8-g8-cut`, `dbts_b1-q8-g8` and `dbts_c1-q8-g16-cut` (`docs/lines/proposals.md`,
MEASURE-1's saturation line); the shapes, `docs/FIXTURES.md`; the coded bytes, `docs/devices.md`, `cache-options.md` §3
and the R1 jump rows. A coded frame is the series' mean, not each frame's own size.

**Measured** (Chromium 158 headless, one 4-vCPU cloud container, throttle 1, `pilot-chromium.json`; arms `none`,
`opfs-async`, `opfs-sync` in Williams order, 6 rounds a key, 108 runs; rows `rows/chromium-1201/`). Fill time is the
first fill frame's post to the last's; the ratio is the arm's over `none`'s in the same round (median, max):

| key | arm | fill ms | ratio | stall | unwritten at +5 s | write MB/s | PSS growth MiB | exact |
| --- | --- | ---: | --- | --- | --- | ---: | ---: | --- |
| `a1-decoded` | none · async · sync | 1672 · 1674 · 1674 | 1.001, 1.003 · 1.000, 1.003 | 0 in 6/6 | 0 in 6/6 | 136 · 136 | 8 · 44 · 54 | 6/6 |
| `b1-decoded` | none · async · sync | 4505 · 4503 · 4504 | 1.000, 1.001 · 0.999, 1.001 | 0 in 6/6 | 0 in 6/6 | 189 · 189 | 22 · 99 · 115 | 6/6 |
| `c1-decoded` | none · async · sync | 1973 · 1971 · 1971 | 0.999, 1.002 · 0.999, 1.002 | 0 in 6/6 | 0 in 6/6 | 171 · 172 | 9 · 40 · 42 | 6/6 |
| `a1-coded` | none · async · sync | 1673 · 1670 · 1673 | 0.999, 1.002 · 1.000, 1.002 | 0 in 6/6 | 0 in 6/6 | 2.7 · 2.7 | 4 · 16 · 10 | 6/6 |
| `b1-coded` | none · async · sync | 4511 · 4512 · 4511 | 1.000, 1.001 · 1.000, 1.001 | 0 in 6/6 | 0 in 6/6 | 5.1 · 5.1 | 11 · 43 · 36 | 6/6 |
| `c1-coded` | none · async · sync | 1975 · 1975 · 1975 | 1.000, 1.000 · 1.000, 1.000 | 0 in 6/6 | 0 in 6/6 | 3.1 · 3.1 | 4 · 19 · 12 | 6/6 |

Missed paint ticks stayed at 0–0.35 % of ticks in every arm, paint delay p99 1.6–3.8 ms (medians over rounds).

**By the rule, every key keeps up on this host**, decoded and coded, in both OPFS arms: the write rate equals the
feed, no feeder waited on the ring, nothing was left unwritten 5 s after the last frame, every frame read back exact.
What decoded frames cost here is memory, not time: the tree's PSS grew by 77–93 MiB more than `none`'s on `dbts_b1`
(the ~90 MiB constant of `cache.md` §2), 32–45 MiB on the smaller two; coded frames 6–32 MiB.

**Where the host saturates** (amendment 1, cell W at S2, 1 000 MB on credit, 2 rounds, same host): OPFS-ASYNC wrote
402 and 380 MB/s, OPFS-SYNC 2 266 and 3 360 MB/s, every frame exact (`rows/chromium-1201/W-2560.jsonl`; §9 had 493 and
2 422 on Chromium 153). The largest decoded feed, `dbts_b1`'s 189 MB/s, is 0.47–0.50 of OPFS-ASYNC's ceiling here
(*derived*): the fills ran below saturation, and nothing is claimed above it.

**Limits.** Synthetic frames (the rig's four fields), so the write is the only work modelled: no decode CPU beside
it, no wire; the feed is a fill's average rate, not its bursts. First picture is not on the rig's path (the warm
frames are handed over before the fill starts) and is not measured here; CACHE-BUILD-MINIMAL's N2 cells time it in
the product. One cloud host whose OPFS-ASYNC ceiling is about twice the largest feed: **nothing here speaks for a phone**, whose
sustained write is unmeasured (P1, P2).
