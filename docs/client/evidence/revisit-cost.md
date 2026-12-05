# What a reader waits for when stepping back past the memory window

The question (REVISIT-COST): a reader steps back to a slice the view no longer holds decoded. How long until it is
painted, and which part is the cache's read, which the decode, which the paint? And is a store the lever at all, or the
window's size, the group length, or the order the want refills behind the reader?

## 1 · Protocol, pre-registered 2026-12-05 by the REVISIT-COST session, before any run

### Theory and sources first

* **The window** (*source*: `client/view/controller.js` `memoryWindow`, `VIEW_MEMORY`): the decoded frames that fit
  256 MiB. `dbts_b1` is 2560 × 3328 at two bytes a sample, 17.04 MB a frame, so **15 frames of 50** (*derived*); at
  G = 8 the store holds whole groups, at least two, so 16 frames (*derived*, `FrameStore` budget `max(15, 2·8)`).
* **A frame let go** is asked again; the downloader finds it kept and reads it from OPFS, never from the wire
  (`downloader.js` `fromCache`); at G = 8 the want asks **whole groups** (`wholeGroups`), and a frame mid-group is
  decoded after every frame before it in its group (AV1 inter frames).
* **Costs, theory and derived.** A cache read: 0.53 ms for a 0.52 MB synthetic frame, desktop Chromium (*measured*,
  `cache-io-thread.md` S1); a view frame of `dbts_b1` is about 0.46 MB coded (*measured*, `docs/design/client.md` §4).
  A decode: 48 to 173 ms a frame on the round's phone (*measured*, `docs/design/delivery.md` §2, two measures); on this
  cloud host, to be measured here. The wire on the relay's `LTE` form (19 ms one way, 50 Mbit/s, 0.1 % loss): about
  0.46 MB × 8 ÷ 50 Mbit/s = 74 ms plus one round trip of 38 ms, **~110 ms a frame** before its decode (*derived*).
* **Predictions** (*theory*, written before any row):
  * **T1.** Read from the cache, the read is under 5 % of the wait; the decode dominates.
  * **T2.** At G = 8, a slice mid-group (the fifth of its group, five decodes) waits roughly five decodes; on a
    keyframe, about one. At G = 1 the two slices cost alike.
  * **T3.** Asked of the wire on `LTE`, the wait is the cache's plus about 110 ms at G = 1, and more at G = 8 mid-group,
    where five frames cross the link (2.3 MB, ~370 ms, overlapped with their decodes).
  * **T4.** Held in memory, the wait is the paint alone.
  * **T5.** Stepping back one slice at a time, the want refills behind the reader (`wantFrom`: the current frame, then
    alternately ahead and behind), so at a reading pace the reader waits on few steps or none; a fast scroll back waits
    where decode per step exceeds the dwell. So the store is not what a reader feels; the decode per frame, the group
    length and the refill order are.

### Cells

The fixtures: `dbts_b1-q8-g1` and `dbts_b1-q8-g8` (AV1 views of `dbts_b1` at Q 8, 50 frames), each served with its
exact series by `scripts/demo-series.sh`. One visit is one fresh browser (an empty OPFS):

1. open at slice 0 and wait for the fill (the window: slices 0–14 at G = 1, 0–15 at G = 8);
2. walk forward to slice 49, each step once the last is painted plus 150 ms, so every frame passes through and is kept;
3. wait until the downloader is quiet and the cache holds the frames walked (3 s, then checked by the row itself, below);
4. then the cell's step.

| cell | the step | arms |
| --- | --- | --- |
| **K** | from 49, one step to slice 16 (a keyframe at G = 8) | `memory`, `cache`, `wire` |
| **M** | from 49, one step to slice 20 (the fifth of its group at G = 8; a keyframe at G = 1) | `memory`, `cache`, `wire` |
| **S** | from 49 back to 0, one slice each 100 ms after the last was painted (a fast scroll back) | `cache`, `wire` |

The arms, forced by the store's levers, never by page-cache eviction (`CLAUDE.md` §Measurement):

* **`memory`**: the step goes to slice 44 instead, which the window holds (the paint alone; one per G, as K and M's
  reference).
* **`cache`**: the product as it is: the frame is let go, kept coded in OPFS, read and decoded.
* **`wire`**: the downloader's cache turned off (`?opts={"cache":null}`, the lab's levers): the frame is asked of the
  server again over the relay.
* **`AA`**: `cache` again, interleaved in the same rotation (the noise rule's A/A arm), in cells M at G = 8 and S at G = 8.

Every visit goes through `lab/scripts/link_impair.py`'s relay on the `LTE` form (as `lab/window-v0/jump.mjs`): the
cache and memory arms never touch it for their step; the wire arm does. Arms interleaved by `lab/order.mjs` within a
round, cells and G nested in the round.

### What is recorded, from the client's own telemetry

The lab harness reads each painted frame's stamps (the downloader's `ask`, `cacheRead` or `lastByte`, the decoder's
`decodeStart` and `decodeEnd`, the store's arrival and the paint's draw), all on `now()`'s epoch clock, shared by the
page and its workers. For a step issued at `t0`, the target frame's wait splits into parts that sum to the total by
construction:

| part | from | to |
| --- | --- | --- |
| want | the step (`t0`) | the downloader's record of the ask (`ask`) |
| read (cache) or wire | `ask` | `cacheRead` or `lastByte` |
| queue (the group before it, decoders busy) | `cacheRead` or `lastByte` | `decodeStart` |
| decode | `decodeStart` | `decodeEnd` |
| hand-over | `decodeEnd` | the view worker's store arrival |
| paint | arrival | the draw |

`memory`'s wait is the paint alone (its frame's stamps predate `t0`). **A row checks its arm**: `cache` only counts when
the target frame carries `cacheRead`; `wire` only when it carries a wire time and no `cacheRead`; `memory` only when the
target's decode ended before `t0`. A row that fails its check is kept, marked, and not counted.

Nothing in the product changes: the harness serves `controller.js` to the browser with one lab edit, the shown event's
`about` carrying the frame's stamps and arrival (the same patch on every arm).

### Rounds, and the rule

A pilot of 6 rounds of the whole rotation sizes the run: 12 rounds in all if the A/A arm's |ratio − 1| of medians is
under 0.15 in both its cells, else 21. The noise rule (`measurement-noise-floor.md`): a comparison differs when its
ratio of medians lies outside 1 ± max(0.10, the A/A's |ratio − 1| in that cell); every pass and miss reported. Medians,
with p10 and p90.

### What the verdict will say, and its scope

T1 to T5 each confirmed or refuted on this host; the share of read in the `cache` wait; `cache` against `wire` and
against `memory`; mid-group against keyframe at G = 8; S's count of steps waited and their p90. Scope: one 4-vCPU cloud
host, headless Chromium, software decode and a software GPU, one relay form, one DBT volume. **Nothing for the phone is
claimed from it**: §3 holds the phone's command for the owner's next round.

## 2 · Results

*Pending: the run below fills this section.*

## 3 · The phone's command, for the owner's next phone round

Not run here. The same harness drives the phone's Chrome over adb; no relay: the link is the phone's own Wi-Fi, so the
`wire` arm is the home link, not `LTE`. The page is served on the phone's `127.0.0.1` through `adb reverse` (a secure
context), WebTransport goes to this machine's Wi-Fi address; each visit clears the origin's OPFS first.

```bash
# On the laptop, the phone on USB with USB debugging on, Chrome open on it, both on the same Wi-Fi.
git fetch origin claude/revisit-cost && git checkout claude/revisit-cost
cargo build --release -p series-server -p pack-series && bash client/transport/ts/build.sh
[ -f demo-series/dbts_b1-q8-g8.sbnd ] || scripts/demo-series.sh demo-series dbts_b1   # ingest/tools.sh's build first
adb forward tcp:9222 localabstract:chrome_devtools_remote
for p in 8770 8771; do adb reverse tcp:$p tcp:$p; done
HOST=$(ip -4 route get 1.1.1.1 | awk '{for(i=1;i<=NF;i++) if($i=="src") print $(i+1)}')
CDP=http://127.0.0.1:9222 HOST=$HOST TREE=. DIR=demo-series GS=1,8 CELLS=K,M,S RUNS=6 \
  OUT=docs/phone-rows/raw/revisit-cost-$(date -u +%F).jsonl NODE_PATH=$(npm root -g) node lab/revisit-cost/run.mjs
adb forward --remove-all; adb reverse --remove-all   # and USB debugging off on the phone
```

About 6 minutes a round (the cloud's pace; a phone may be slower), so 6 rounds take about 40 minutes of the phone,
plugged in, screen on. The firewall must let UDP 4433, 4434, 4443 and 4444 in from the phone.
