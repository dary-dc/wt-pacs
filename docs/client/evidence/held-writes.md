# Whether holding the cache's writes until the downloader is quiet still pays

The question (HELD-WRITES): the downloader's cache writes a kept frame to disk only once the downloader is quiet
(`client/transport/cache.js` `write`, `downloader.js` `quiet`). The reason was a slower first open, measured on the page
view, since removed. On today's client, does holding still pay, and what does it lose?

## 1 · Protocol, pre-registered 2026-12-05 by the HELD-WRITES session, before any run

### Theory and sources first

* **What is held** (*source*: `cache.js` `write`): every frame the cache keeps waits in `pending`, its bytes counted in
  `waiting`, behind `quiet()`; `quiet` resolves when nothing is wanted but the keep part, nothing is queued or owed and
  every decoder is idle (`downloader.js` `isQuiet`). Then one write at a time: an XXH3-64 of the bytes, a file created,
  written and closed in OPFS.
* **Why it was added** (*measured*, `cache-plan.md` §11.15, quoted): "Added because the first build, writing at each
  `done`, slowed the first open's fill on the page view by ×1.46". One write at a time from `done` measured ×1.09 on
  the page view (every round slower) and ×1.04 (0.80–1.26) on the worker view, against an A/A of ×1.09 (0.86–1.22) on
  the worker. Fixture: 200 frames of 160 × 160 HTJ2K (38 331 bytes each), loopback, SwiftShader, 4 vCPUs, CPU-bound.
* **Today's client** has the worker view alone (the page view is gone, `docs/client/design.md` §Rules). The phone's
  coded writes kept up during a fill, its writer idle 60–70 %, the fill +41 ms (*measured*, CACHE-INV-DECODED cell S,
  writes not made by the downloader).
* **The fill** is the memory window's frames, not the series (`controller.js` `#fillSize`): 15 or 16 of `dbts_b1`'s 50
  slices, 17.0 MB decoded each in 256 MiB (*derived*, `revisit-cost.md` §1).
* **What holding costs** (*derived*): memory, up to the coded bytes of every frame kept before quiet, beside the 256 MiB
  window: for a fill, about 16 × 0.46 MB ≈ 7 MB on `dbts_b1-q8-g8` and 16 × 2.1 MB ≈ 34 MB on its exact series; up to the
  series' 23 MB and 107 MB for a reader who keeps the downloader busy; and a tab closed before quiet keeps nothing
  written (*theory*, `cache-plan.md` §11.15: "not measured").
* **What writing from `done` costs** (*theory*): per kept frame, the XXH3 of its bytes on the downloader's thread
  (a view frame ~0.46 MB, an exact frame ~2.1 MB; XXH3 in WebAssembly runs at GB/s, so well under 1 ms and ~1 ms) and
  OPFS's file create, write and close, asynchronous, their I/O off the downloader's thread. During a fill the
  downloader's thread also parses arrivals and dispatches decodes; one write in flight at a time bounds the overlap.
* **Predictions** (*theory*, written before any row):
  * **H1.** First picture: no difference beyond the A/A on any cell (the first frame's write starts only after its
    decode, so after its paint is under way).
  * **H2.** Fill: no difference beyond the A/A on loopback or on the shaped link. Each write costs the downloader's
    thread about a millisecond against a frame's decode of tens to hundreds; the ×1.46 was the page view's thread,
    which painted as well, now gone.
  * **H3.** `waitingPeak`: today's arm holds about the fill's coded bytes (~7 MB view, ~34 MB exact); writing from
    `done` holds one to a few frames (under 3 MB view, under 10 MB exact).
  * **H4.** A tab closed at a quarter, a half or three quarters of the fill: today's arm keeps **0** frames on reopen
    (the downloader is not quiet during a fill); writing from `done` keeps about the frames decoded by then, less the
    one being written.

### The arms

* **`held`**: the product as it is, writes held until quiet.
* **`done`**: one write at a time from each kept frame's `done`, nothing else changed: the harness serves
  `client/transport/downloader.js` with `openCache(cfg.cache, { quiet })` replaced by `openCache(cfg.cache, {})`
  (`quiet` defaults to an already-resolved wait). The lab's switch, off by default; no product module changes
  (`docs/client/design.md` §Rules: lab settings never load in a product module). Each arm's page tree is a copy under
  `target/held-writes/<arm>/`, served by its own static host (the browser driver does not route a worker's nested
  worker, where the downloader runs).
* **`AA`**: `held` again, interleaved in the same rotation: the noise rule's A/A arm.

Both trees carry one lab edit to `client/view/controller.js`: each `progress` and `shown` event carries the
downloader's cache counters (`cached`, with `waitingPeak`), which the page cannot otherwise read.

**A row checks its arm.** A `held` or `AA` row of cell F holds only if its `waitingPeak` reached 0.9 of the fill's
coded bytes (the series' bytes × the fill's frames ÷ 50, *derived*); a `done` row only if it stayed under half of them. A row that fails is kept, marked, not
counted.

### Cells

Fixtures: `dbts_b1-q8-g8` (the AV1 view of `dbts_b1` at Q 8, groups of 8, 50 frames of 2560 × 3328) and its exact
series (HTJ2K, `?delivery=exact`), both from `scripts/demo-series.sh`. Two links: **loopback**, and the **`LTE` form**
of `lab/scripts/link_impair.py` (19 ms one way, 50 Mbit/s, a 3 300-packet queue, 0.1 % loss), on both planes, as
`lab/revisit-cost/run.mjs`. One visit is one fresh headless Chromium (an empty OPFS), 1024 × 768; the browser on
cores 0–2, the relay on core 3 at real-time priority.

| cell | what happens | recorded | arms |
| --- | --- | --- | --- |
| **F** | open at slice 0, wait for the fill, then 3 s, then a step to slice 1 (in the window) whose `shown` event carries the counters | first picture (the first `shown` event's `drawnMs`), fill (`fillMs`), `waitingPeak`, the frames on disk | `held`, `done`, `AA` |
| **C25**, **C50**, **C75** | open at slice 0; at the first progress event the page hears whose `have` reaches a quarter, a half, three quarters of the fill, the page calls the harness, which closes the tab (`page.close()`: the tab and its workers end, not frozen); a new tab on the same origin and profile | the frames kept: the numbered files in the series' OPFS directory, as the reopen lists them; `have` when the close was asked | `held`, `done` |

Each of the 2 series × 2 links is a block; within a round, the arms of each cell are interleaved by `lab/order.mjs`.

*Amended 2026-12-05 22:50 UTC, before any counted row, after two smoke runs (not counted, not kept):* the first picture
is the first `shown` event's `drawnMs` (the product's `firstShownMs` counts only a frame checked exact, so it is empty on
the view); each arm is served from its own tree (a route did not reach the downloader); the arm check's thresholds as
above (an exact fill on loopback queued 8.6 MB behind one write at a time, past the first draft's quarter); the close is
asked from the page's own event, not a poll. A limit seen in the smoke: on loopback the exact series' progress reaches
the page in bursts (a first event at 7 or 15 of 15), so a close cell there closes later than its share; `have` at the
close is in every row.

### Rounds, and the rule

* **F**: a pilot of 6 rounds sizes the run: 12 rounds in all if the A/A's |ratio − 1| of medians is under 0.15 in every
  block, else 21.
* **C25–C75**: 3 rounds; a count, reported per round.
* **The noise rule** (`measurement-noise-floor.md`): `done` differs from `held` when its ratio of medians lies outside
  1 ± max(0.10, the A/A's |ratio − 1| in that block and measure); every pass and miss reported.
* **Adopt when no regression** (the queue's standing rule): `done` replaces today's hold if its first picture and fill
  are slower than `held` beyond the rule on **no** block; a slowdown on any block keeps today's. The gains it would bring
  (`waitingPeak`, frames kept on close) are reported, not weighed against a slowdown.
* **Scope**: one cloud host (4 vCPUs, headless Chromium, software GL), one DBT volume; nothing here is claimed for a
  phone, whose command is §3.

## 2 · Results

Not run yet.

## 3 · The phone's command, for the owner's next phone round

Not run here. The same harness drives the phone's Chrome over adb, with no relay: the link is the phone's own Wi-Fi.
The pages are served on the phone's `127.0.0.1` through `adb reverse` (a secure context), WebTransport goes to this
machine's Wi-Fi address; each visit clears the origin's OPFS first. A phone's tab is closed as on the cloud
(`page.close()` over the DevTools protocol), which ends it, not freezes it.

```bash
# On the laptop, the phone on USB with USB debugging on, Chrome open on it, both on the same Wi-Fi.
git fetch origin claude/held-writes && git checkout claude/held-writes
cargo build --release -p series-server -p pack-series && bash client/transport/ts/build.sh
[ -f demo-series/dbts_b1-q8-g8.sbnd ] || scripts/demo-series.sh demo-series dbts_b1   # ingest/tools.sh's build first
adb forward tcp:9222 localabstract:chrome_devtools_remote
for p in 8774 8775; do adb reverse tcp:$p tcp:$p; done
HOST=$(ip -4 route get 1.1.1.1 | awk '{for(i=1;i<=NF;i++) if($i=="src") print $(i+1)}')
CDP=http://127.0.0.1:9222 HOST=$HOST LINKS=phone TREE=. DIR=demo-series CELLS=F,C25,C50,C75 RUNS=6 \
  OUT=docs/phone-rows/raw/held-writes-$(date -u +%F).jsonl NODE_PATH=$(npm root -g) node lab/held-writes/run.mjs
node lab/held-writes/summary.mjs docs/phone-rows/raw/held-writes-*.jsonl docs/phone-rows/raw/held-writes-*.jsonl
adb forward --remove-all; adb reverse --remove-all   # and USB debugging off on the phone
```

About 30 visits a round, so 6 rounds are roughly half an hour to an hour of the phone (the cloud's pace is about 4
minutes a round; a phone decodes slower), plugged in, screen on. The firewall must let UDP 4433 and 4434 in from the
phone.
