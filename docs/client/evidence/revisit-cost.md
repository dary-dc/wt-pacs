# What a reader waits for when stepping back past the memory window

The question: a reader steps back to a slice the view no longer holds decoded. How long until it is
painted, and which part is the cache's read, which the decode, which the paint? And is a store the lever at all, or the
window's size, the group length, or the order the want refills behind the reader?

## 1 · Protocol, pre-registered 2026-12-05 by the session that ran it, before any run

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
| **K** | from 49, one step to slice 16 (a keyframe at G = 8) | `cache`, `wire` (`memory` is run in M only, below) |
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

## 2 · Results, 2026-12-05, cloud (*measured*)

**Fixtures and where the host saturates.** One 4-vCPU cloud host: the browser, both series servers and the static host
pinned to three cores, the relay alone on the fourth at real-time priority (`chrt -f 50`); headless Chromium,
WebCodecs' software AV1 decode, a software GPU; `dbts_b1-q8-g1` and `-g8` (50 frames, 2560 × 3328, 23 MB each), one
relay form (`LTE`). During a refill three decoders share those three cores with the page and the servers: **the host is
CPU-bound there**, so every decode time below is this host's and none is a phone's. 21 rounds (6 the pilot), 336 rows,
320 counted: 10 void (the relay late, p99 over 1 ms), 6 failing their arm's check (below). Each counted row's parts sum
to its total exactly (checked over all 320). Raw rows:
[`cloud-2026-12-05.jsonl`](../../../lab/revisit-cost/rows/cloud-2026-12-05.jsonl), summary
[`summary-2026-12-05.txt`](../../../lab/revisit-cost/rows/summary-2026-12-05.txt).

**One step from slice 49 back past the window**, median ms [p10 p90], n counted:

| G, cell | `memory` (slice 44) | `cache` | its parts: read · queue · decode · paint | `wire` (`LTE`) | its parts: wire · decode · paint |
| --- | --- | --- | --- | --- | --- |
| 1, K (slice 16) | — | 287 [252 344], 19 | 7 · 0 · 243 · 31 | 373 [360 406], 21 | 225 · 123 · 23 |
| 1, M (slice 20) | 24 [22 33], 21 | 269 [252 328], 20 | 7 · 0 · 227 · 34 | 369 [353 449], 20 | 221 · 127 · 24 |
| 8, K (slice 16, a keyframe) | — | 302 [265 327], 21 | 11 · 1 · 252 · 30 | 363 [349 393], 18 | 213 · 123 · 23 |
| 8, M (slice 20, fifth of its group) | 25 [23 27], 20 | 1036 [960 1168], 21 | 15 · 644 · 339 · 30 | 1005 [946 1029], 21 | 847 · 130 · 24 |

The want and the hand-over are 0 to 1 ms in every cell. The A/A (`cache` again) in 8 M: 1020 [913 1224], |ratio − 1|
0.016, so the tolerance is the floor, ±0.10. `wire`/`cache`: 1.30 (1 K), 1.37 (1 M), 1.20 (8 K) differ; 0.97 (8 M)
does not. Mid-group against keyframe from the cache at G = 8: ×3.43.

**The scroll back** (cell S, 49 steps, one each 100 ms after the last was painted). A **stall** is a step whose frame
was not decoded before the step (the row's own `decodedBefore`): the reader waited for a frame. Per pass, median
[p10 p90]; the stalls' wait over all passes:

| G | arm | stalls per pass | stall p50, p90 ms | time stalled per pass | n |
| --- | --- | --- | --- | --- | --- |
| 1 | `cache` | 0 [0 0] | — | 0 s | 15 |
| 1 | `wire` | 26 [24 28] | 320, 447 | 8.4 s | 21 |
| 8 | `cache` | 3 [3 4] | 85, 141 | 0.3 s | 20 |
| 8 | `AA` | 4 [3 4] | 94, 132 | 0.3 s | 21 |
| 8 | `wire` | 4 [4 4] | 2686, 3179 | 10.3 s | 21 |

At G = 8 from the wire the scroll freezes four times a pass, 1.2 to 3.4 s each (p50 2.7 s), while a group crosses the
link; from the cache a stall is 29 to 229 ms, a decode or two. At G = 1 from the wire 26 of 49 frames come too late.

**Re-run by the review**, cell S at G = 8 on a second 4-vCPU cloud host (Xeon 2.10 GHz), the same harness, 3 rounds
interleaved, 9 rows, none void
([`review-rerun-g8-S-2026-12-05.jsonl`](../../../lab/revisit-cost/rows/review-rerun-g8-S-2026-12-05.jsonl), summary
[`review-rerun-summary-2026-12-05.txt`](../../../lab/revisit-cost/rows/review-rerun-summary-2026-12-05.txt)): stalls per
pass `cache` 4, 2, 1 (p50 56, p90 178 ms; 0.1 to 0.3 s a pass), `AA` 1, 2, 1 (79, 103 ms; 0.1 to 0.2 s), `wire` 4, 4, 4
(2378, 2986 ms; 8.4 to 10.1 s). It reproduces.

**Steps slower than 50 ms**, the measure first reported (a threshold chosen at the summary, not pre-registered), is
**paint on that host**, not a wait for a frame: at G = 8 most of them are frames already decoded (166 of `cache`'s 227,
74 of `wire`'s 158), at G = 1 all of `cache`'s (86 of 86); and its p90 cannot see four stalls in 49 steps. On the run's host
it counts 6 (`cache`) against 28 (`wire`) at G = 1 and 11, 9 (`AA`) and 7 at G = 8; on the re-run's host, where a
decoded frame paints in about 50 ms (p50 48 to 52 against about 33), 20 to 32 in every arm. It is kept in the summary
for that reason only.

**The predictions.**

* **T1, confirmed.** The read is 1.4 to 3.8 % of the wait from the cache (7 to 15 ms of 269 to 1036); the decode and,
  mid-group, the group before it are the rest. The read never decides what the reader feels here.
* **T2, confirmed in shape.** At G = 8 mid-group waits 3.43 times the keyframe: 644 ms queued behind the four frames
  before it, then its own 339. At G = 1 the two slices cost alike (0.94).
* **T3, refuted in part.** At G = 1 and on a keyframe the wire adds 60 to 100 ms, near the 110 predicted. Mid-group at
  G = 8 the wire is **no slower** than the cache (0.97): the group's frames cross the link while the ones before them
  decode, so the decodes hide behind the transfer; from the cache they all queue at once.
* **Not predicted: from the cache a frame's own decode takes about twice as long** (227 to 339 ms against 123 to 130 on
  the wire). The cache hands the whole refill to the three decoders in a few milliseconds and they share three cores;
  the wire spaces the frames out. *Likely, not shown*: no row records how many decodes ran at once.
* **T4, confirmed.** A slice still held paints in 24 to 25 ms, eleven to forty-one times faster than one let go.
* **T5, refuted for a fast scroll back.** The store's read is not what the reader feels, but **keeping the frames is**:
  from the cache the refill behind the reader keeps up (no stall at G = 1; 3 a pass of about 85 ms at G = 8, 0.3 s a
  pass), from the wire on `LTE` it does not (26 stalls a pass, 8.4 s, at G = 1; 4 of about 2.7 s, 10.3 s a pass, at
  G = 8). T5's "the store is not what a reader feels" holds for the read's speed only. Read at first through the 50 ms
  count, this line said G = 8 waits alike whatever the source; that was paint, and is corrected here (§2, the scroll).

**The premise, answered on this host.** A faster store is not the lever: the read is under 4 % of the wait. What a
reader feels on a step back is (1) **whether the frames are kept**: for a fast scroll back on `LTE`, about 8 to 10 s
stalled a pass from the wire against 0 to 0.3 s from the cache, at both G; on a single step, 60 to 100 ms, nothing
mid-group at G = 8; (2) **the group length**, ×3.4 on a slice mid-group, and from the wire a stall of a whole group's
transfer in the scroll; (3) **the decode under the refill's burst**, about twice a lone decode, which the refill order
could spare by decoding the reader's slice before its neighbours (theory; not built); (4) **the window's size**, which
decides how often it happens: `dbts_b1` held whole needs 852 MB (*derived*, 50 × 17.04 MB), 3.2 times the 256 MiB
budget (268.4 MB).

**Scope.** One cloud host, CPU-bound during a refill, and for cell S at G = 8 a second 4-vCPU cloud host (the review's re-run, 3 rounds); one DBT volume of 50 frames; Chromium only; one shaped link and
no radio; steps from the series' end. **Nothing here is claimed for a phone**: its decode is 48 to 173 ms a frame, its
cores and cache read are its own; §3 is its command.

**Deviations from §1, each recorded.** (1) The smoke test's rows were void (the relay late): the harness then pinned the
relay to its own core at real-time priority, as `lab/window-v0/jump.mjs` does, before the pilot. (2) Cell S's arm check
was wrong for frames prefetched before their step: G = 1's six `cache` passes of the pilot failed it and are not
counted; the check, corrected at `3d47c0f39` before round 6, judges the frames decoded once the scroll began. Their
50 ms counts (4, 4, 4, 3, 13, 4) against the counted median 6 show that leaving them out does not move the reading. (3) §1 did
not name S's A/A measure; steps waited was used, 0.17 in the pilot, so 21 rounds. (4) The 50 ms threshold for a wait
was chosen at the summary. (5) **After the review**, cell S is read by its stalls (`decodedBefore`, recorded
from the first row) instead of the 50 ms count, which measured paint; no row changed, no run added for it.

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

## 4 · Could frames already decoded serve the decoder? (2026-12-07)

The owner's idea: leaving the window costs a decode from the group's key frame; could frames the window already holds
serve the decoder as its references, so that only the new frame is decoded? Theory from sources, the product's code read
at `claude/revisit-cost` `2e57336ce`, and a headless count of the decodes a move costs; nothing built, nothing timed.

### 4.1 · What a frame decodes against (*sources*, quoted)

* **AV1**, the specification as published at aomediacodec.github.io/av1-spec (read 2026-12-07). A frame names its
  references in slots: "ref_frame_idx[ i ] specifies which reference frames are used by inter frames." The slots hold
  more than samples. §7.20, the reference frame update process: "The output from this process is an updated set of
  reference frames and previous motion vectors." Per refreshed slot it saves the samples ("FrameStore[ i ][ 0 ][ y ][ x ]
  is set equal to LrFrame[ 0 ][ y ][ x ]"), and also "SavedMvs[ i ][ row ][ col ][ comp ] is set equal to
  MfMvs[ row ][ col ][ comp ]", "SavedGmParams", "SavedSegmentIds", "The function save_cdfs( i ) is invoked", "The
  function save_loop_filter_params( i ) is invoked", "The function save_segmentation_params( i ) is invoked". And
  "primary_ref_frame specifies which reference frame contains the CDF values and other state that should be loaded at
  the start of the frame." Only an error-resilient frame drops that state: "if ( FrameIsIntra || error_resilient_mode )
  { primary_ref_frame = PRIMARY_REF_NONE }" and "if ( error_resilient_mode || !enable_ref_frame_mvs ) {
  use_ref_frame_mvs = 0 }". "NUM_REF_FRAMES 8 Number of frames that can be stored for future reference."
* **Our encoder's settings** (`ingest/coded-frames/ingest.py` `lossy_args`: aomenc `--good --cpu-used=6
  --lag-in-frames=0 --auto-alt-ref=0 --kf-min-dist=G --kf-max-dist=G`): no look-ahead and no alternate reference, so
  decode order is display order. *Measured* on a synthetic stream with the same flags through ffmpeg's libaom 3.8.2,
  not the product's 3.15.1 (`lab/revisit-cost/refs.py`, `testsrc2` at 256 × 256 grey, 24 and 32 frames, the ffmpeg command in its header, re-made
  byte-identical 2026-12-07; rows
  [`refs-g8-2026-12-07.txt`](../../../lab/revisit-cost/rows/refs-g8-2026-12-07.txt),
  [`refs-g16-2026-12-07.txt`](../../../lab/revisit-cost/rows/refs-g16-2026-12-07.txt)): **frame k references every
  earlier frame of its group, at most the seven before it**, takes its CDFs from frame k − 1, and every inter frame has
  `use_ref_frame_mvs` 1. So a frame mid-group needs the decoded state of the whole chain before it: samples, motion
  vectors and CDFs, not samples alone.
* **WebCodecs** (W3C Editor's Draft, w3c.github.io/webcodecs, read 2026-12-07). The decoder's whole surface:
  "undefined configure(VideoDecoderConfig config); undefined decode(EncodedVideoChunk chunk); Promise<undefined>
  flush(); undefined reset(); undefined close();". No member takes a decoded frame. `configure` and `flush` each "Set
  [[key chunk required]] to true", `reset` sets the state "unconfigured", and `decode`: "If [[key chunk required]] is
  true: If chunk.[[type]] is not key, throw a DataError." So after a flush a decoder takes a key frame next, whatever
  it held.
* **dav1d** 1.5.4, the product's pin (`client/decode/wasm/dav1d/build.sh`), `include/dav1d/dav1d.h`: thirteen
  `DAV1D_API` functions; data goes in only through `dav1d_send_data(Dav1dContext *c, Dav1dData *in)`, coded bytes.
  `dav1d_flush`: "Flush all delayed frames in decoder and clear internal decoder state, to be used when seeking." No
  function puts a picture into a reference slot.
* **What our decoders do today** (code). `av1-webcodecs.js` keeps one `VideoDecoder` a stream and flushes it at its
  group's last frame and before a key frame while it holds a group, and inside one only when a frame is not out within
  `STALL_MS`, an error path (corrected 2026-12-07: it read "never inside one"); `av1-dav1d.js` flushes at every
  key frame. `downloader.js` sends a frame that is not a key frame only to the decoder that took the frame before it
  (`decoderFor`), and a want's misses become whole groups, from the key frame or from where a decoder's chain already
  stands (`wholeGroups`, `takenOn`), **to the group's end**. The store holds `max(W, 2G)` frames (two whole groups at
  least) and lets the frame farthest from the reader go first, one frame at a time (`FrameStore`), so it can hold part
  of a group: always where its budget is not a whole number of groups, and for a while in any budget (§4.3).
* **The element** (`claude/us-element:docs/video-containers/evidence/element-step.md` §3,
  *measured* in two engines on one synthetic clip): a seek flushes the decoder and every decoded frame, and a step
  decodes k − key + 1 frames on every move, forward, back or a jump.

### 4.2 · Each movement, under each option (*theory*)

| movement | today's window | a decoder kept alive at the window's edge | held frames given to the decoder as references | the element |
| --- | --- | --- | --- | --- |
| forward past the window's end | where the window ends on a group's end, the next slice is a key frame: **1 decode** before it, then its group; where it ends mid-group, the next slice's group is decoded from its key (corrected 2026-12-07: it read "the window ends on a group's end, so the next slice is a key frame", true only where the budget is a whole number of groups, §4.3) | nothing to save: a key frame needs no state | nothing to save where the next slice is a key frame; where the window ends mid-group, the held frames of that group | k − key + 1 every step, even inside the window |
| backward past its start | the slice is its group's last: **G decodes** before it | the decoder must already hold the state of the G − 1 frames before it, so it has decoded them: their memory (*derived*, at G 8 seven slots, about 7 × 17.04 = 119 MB for `dbts_b1` at two bytes a sample) is what holding those G − 1 frames decoded costs, which serves G − 1 steps back where the state serves one; and it keeps one of three decoders out of the fill | the frames before it are the previous group's, never in the window: nothing to give | G |
| a jump | k − key + 1, (G + 1) / 2 on average | only if a decoder happens to stand in that group | only where the window holds the start of the target's group: never in a window at rest on whole groups, but a budget that is not a whole number of groups does, and any budget can for a while (corrected 2026-12-07: it read "which a whole-group window never does", §4.3) | k − key + 1 |

What would make the owner's idea work at all: a decoder that accepts references (a patched dav1d, software only, never
WebCodecs or a phone's hardware decoder), and either the saved state beside each held frame (motion vectors, CDFs,
segmentation; *not sized*) or an encoder writing error-resilient frames, whose cost in bytes is *not measured*. The
window would also have to hold part of a group, which it does where its budget is not a whole number of groups (§4.3).

### 4.3 · The count (*measured headless*, a model of time)

`lab/revisit-cost/decodes.mjs` drives the product's own `FrameStore`, `wantFrom` and `downloader.js` (three decoders,
two outstanding each) with a stand-in transport that serves every frame at once and stand-in decoders where every busy
decoder ends one decode a tick. Fixture: 50 frames, the window W = 15 of `dbts_b1` (§1), G 1, 8 and 16; the visit as §1
(open at 0, walk to 49, each step settled), then: K (49 → 16), M (49 → 20), the scroll back 49 → 0 settled and at one
tick a step, then forward again, a rocking 29 → 10 → 30 four times at one tick a step, and a jump from 0 to each slice
16 to 49 on a fresh visit. Deterministic (two runs byte-identical). Rows
[`decodes-2026-12-07.jsonl`](../../../lab/revisit-cost/rows/decodes-2026-12-07.jsonl), summary
[`decodes-summary-2026-12-07.txt`](../../../lab/revisit-cost/rows/decodes-summary-2026-12-07.txt).

| G | K: ticks to the slice | M: ticks to the slice | a jump not held: ticks, mean (max) | fast scroll back: steps waited of 49 | decodes of frames the store held | of those, before a miss of their group |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | 1 | 1 | 1.00 (1), 34 jumps | 0 | 0 | 0 |
| 8 | 1 | 5 | 4.32 (8), 34 jumps | 4 | 26 | **0** |
| 16 | 1 | 0 (held: the window is 32 frames) | 7.72 (16), 18 jumps | 1 | 70 | **0** |

* **Held frames as references would save nothing within one move here** (corrected 2026-12-07: it read "would save
  nothing here"; counted across a visit's moves they save 8 decodes at G 8, in the rocking, §4.3.1). In every move counted, no frame the store held was decoded
  before a missing frame of its own group; the held frames decoded again (26 at G 8, 70 at G 16) were all decoded
  *after* the group's last miss, because a group is decoded to its end. The counter is checked twice: on a built case,
  and with the store's budget cut to 12 frames at G 8, below the want's two whole groups (a lab lever, `BUDGET=12`,
  [`decodes-budget12-summary-2026-12-07.txt`](../../../lab/revisit-cost/rows/decodes-budget12-summary-2026-12-07.txt)):
  then 473 decodes are of held frames a later miss decodes against, and a step forward costs 8 decodes. Reuse pays only
  where the window cuts a group (corrected 2026-12-07: it read "…, which the product's budget prevents"; it does not,
  §4.3.1).
* **Mid-group costs its position**: M at G 8 is five ticks, as the cloud's 3.43 × (§2) and T2 predicted; a jump costs
  (G + 1) / 2 on average.
* **A smaller change the count found** (*theory*, not built): ending a group's decode at its last miss, not its end,
  would spare those 26 and 70 decodes. None of them comes before the slice asked (the ticks do not move), but they share
  the cores during a refill, where §2 saw a frame's own decode take about twice as long (*likely, not shown*). The
  decoder already supports stopping mid-group (`av1-webcodecs.js` flushes before its next key frame).

#### 4.3.1 · Windows that cut a group (2026-12-07, *measured headless*)

The count above ran one window, W = 15, whose budget `max(W, 2G)` is a whole number of groups at G 1, 8 and 16. The
store evicts a frame at a time, so a budget that is not a whole number of groups holds part of one, and the product's
own rule then decodes held frames on the way to a miss of their group. The counter now also counts across each visit's
moves (a decode of a frame held at that moment that its decoder's chain then carries to a frame not held, the chain cut
by that decoder's next key frame), says which of those fell while the reader waited for the slice asked, and its seven
built checks stop each of six mutants of its two counts
([`decodes-counter-mutants-2026-12-07.txt`](../../../lab/revisit-cost/rows/decodes-counter-mutants-2026-12-07.txt)).
Same fixture and cells as above; rows `decodes-w<W>-g<G>-2026-12-07.jsonl` and their summaries in
[`lab/revisit-cost/rows/`](../../../lab/revisit-cost/rows/).

| W | G | budget | whole groups | held frames decoded | before a miss of their group, within a move | across a visit | while the reader waited |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 15 | 1 | 15 | yes | 0 | 0 | 0 | 0 |
| 15 | 4 | 15 | no | 18 | 3 | 6 | 0 |
| 15 | 8 | 16 | yes | 26 | 0 | 8 (rocking) | 0 |
| 20 | 8 | 20 | no | 52 | 4 | 32 | 0 |
| 15 | 16 | 32 | yes | 70 | 0 | 0 | 0 |
| 40 | 16 | 40 | no | 102 | 8 | 48 | 0 |

A sweep of W from G to 3G at G 4, 8 and 16 (59 cells,
[`decodes-sweep-2026-12-07.txt`](../../../lab/revisit-cost/rows/decodes-sweep-2026-12-07.txt)): across a visit, **zero
only at W 24 G 8 and at G 16 with a budget of 32 or 48**; every budget that is not a whole number of groups gives some
(2 to 84), and so do the whole budgets of 8 and 12 at G 4 and of 16 at G 8, there only in the rocking (a group partly
evicted while the reader turns). None of these decodes fell while the reader waited, in any cell; with the lab's budget
cut to 12 at G 8 the same field reads 10, so it can
([`decodes-budget12-waiting-2026-12-07.txt`](../../../lab/revisit-cost/rows/decodes-budget12-waiting-2026-12-07.txt)).
So reuse could spare background decodes in most windows, a handful to a few dozen in these walks, and none on the
reader's path; W is 256 MiB over a frame's bytes, so which cell a series falls in depends on its frame size.

### 4.4 · The verdict, with its scope

1. **Not through WebCodecs, not through dav1d's API**: neither takes a decoded frame as a reference (quoted above).
   Only a patched software decoder could, and it would need each reference's motion vectors and CDFs, or error-resilient
   frames; no phone's hardware decoder could.
2. **And it would save only background decodes under today's window** (corrected 2026-12-07: it read "And it would
   save nothing under today's window. The window holds whole groups, …"). The store evicts a frame at a time, so it
   holds part of a group wherever its budget is not a whole number of groups, and in some whole budgets while the reader
   rocks; there held frames are decoded again on the way to their group's miss: 6 to 48 decodes, every visit of a cell together, in §4.3.1's
   cells, zero only at W 15 G 1 and 16, W 24 G 8 and G 16 with a budget of 48, none while the reader waited.
3. **A decoder kept alive at an edge** buys a step back for the memory that holds G − 1 frames decoded, which buy G − 1
   steps: dominated (*derived*). Forward it has nothing to save.
4. **The element cannot match today's window**: every step is a seek, k − key + 1 decodes (*measured*,
   `element-step.md` §3), so it pays a group's chain where the window pays nothing.
5. The levers that remain for a step back or a jump are those §2 named: G, the window's size, and the refill order;
   one more is ending a group's decode at its last miss (above).

Scope: theory from the quoted sources; the reference structure read on one synthetic stream from a libaom older than
the product's; a headless count with the product's store, want and downloader and stand-in decoders of equal cost, one
series length (50), the window 15 at G 1, 4, 8 and 16, 20 at G 8, 40 at G 16, and W from G to 3G at G 4, 8 and 16 in
the sweep (§4.3.1); one walk, settled scrolls, one tick a step and one rocking, not a reader's own pace; ticks are
decodes, not milliseconds, and nothing here speaks for a phone's time, memory or hardware decoder.
