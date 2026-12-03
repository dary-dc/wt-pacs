# Decoded frames in slots

**Question** (FRAME-RING, `claude/work-ledger:docs/queue-2026-11-30.md`): [`frame-memory-ownership.md`](frame-memory-ownership.md)
chose a ring of slots (one block carved once for the series, each slot reused) over transferred buffers, on Chromium and Firefox, in a
lab stand-in (M5, 2026-11-03, *measured*). The release has neither; [`navigation-memory.md`](navigation-memory.md) §7 measured what that
costs and fixed it with transferred buffers on `claude/memory-churn`. **What would the slots be on the release's view worker, and do
they hold there?**

The code calls them **slots** (`pixels: "slots"`), the glossary's word: `ring` is already io_uring's there, and the transport has a ring of
wire buffers.

## 1. The mechanism, in plain words

Today each decoded frame gets a fresh block of memory, and when the viewer lets a frame go, the block is garbage that the browser frees
*when it next cleans up*. With slots, the page carves **one** block once, cut into frame-sized slots: as many as the 256 MiB window
holds, plus six for frames on their way. Decoders write each frame into a free slot; the view worker keeps the frame there while it is in
the window; when the window lets it go, the slot is free again and the next frame is written into it. No frame memory is ever allocated
again, so memory cannot grow however long a cine runs: the bound is the block, by construction, not a collector's habit.

```mermaid
sequenceDiagram
  participant P as page
  participant D as decoder (3 of them)
  participant V as view worker (store and paint)
  P->>V: the slots: one SharedArrayBuffer and a count per slot
  P->>D: the same slots, with the downloader's start
  D->>D: claim a free slot as the decode begins (compareExchange)
  D->>D: decode into it, check its XXH3 there
  D->>V: frame k is in slot s, take t (a number, no pixels copied)
  V->>V: the store holds k; the paint uploads from slot s
  V->>V: the window lets its farthest frame go: slot freed
  Note over D,V: every slot held: D posts "dry" and waits; V answers at the next free, shedding its farthest frame if its store is full
```

**Who owns a slot, at each moment.** Each slot has one 32-bit count, `takes`: even while free, odd while held, and +1 at every claim and
every free, so a count also names *which* take a frame came from.

| moment | owner | what moves it on |
| --- | --- | --- |
| free (count even) | nobody | a decoder's `compareExchange(even → odd)`: two decoders cannot both win |
| claimed (odd), decoding | that decoder | the decode ends: the frame is posted with `{ slot, take }`; or it fails, or outgrows the slot: the decoder posts `free` |
| posted, in the port | in flight | the view worker reads it |
| held by the store | the view worker | the window lets it go, a whole replaces its level picture, or it arrives twice: `free` (odd → even) |
| freed | nobody | the next claim |

**How a decoder gets one.** It claims as its decode *begins*, so a decoder holds at most the frames it has begun. **When none is free** it
posts `dry` on its port and waits on a promise; it blocks no thread. The view worker, the only thread that frees, answers at once if a
slot is free by then, else at the next free, and if its store is full it lets its farthest frame go to make one. A free always answers
every waiting decoder, so no wake-up is lost.

**What stops a slot being reused while it is painted.** Only the view worker frees, and it frees only a frame the store no longer holds.
The paint takes its frame from the store and uploads it (`texSubImage2D`, a synchronous copy into the GPU) with nothing in between that
yields; the controller now picks the frame only once the paint module is up, so no frame waits for the GPU after being picked. Before the
upload, one `Atomics.load` checks the frame's slot is still held under its take, and refuses the paint otherwise. A frame painted again is
drawn from the texture, not the slot.

**What it guarantees that a collector cannot.** A ceiling fixed when the series opens: (budget + 6) × the frame's bytes, 21 × 16.25 MiB =
341 MiB carved for `dbts_b1`. A collector's bound is a habit: V8 counts a shared buffer as zero bytes (M2, §7: 9 GB within 90 s), and
even counted, a transferred buffer lives until the next collection (§7: 0.85–1.0 GB for the same cine, *measured*).

**What it costs.** A table, a claim and a free per frame (atomics, *theory*: nanoseconds); six frames carved beyond the window; the page
must be cross-origin isolated (it already is: the downloader refuses to start otherwise). A frame no longer travels as a transfer, so no
allocation and no zero-fill per frame (*theory*: a 16 MiB `ArrayBuffer` is zeroed before the decoder's copy).

**How it fails.** (1) A decoder killed while it holds a slot (a crash, the 10 s decode deadline) loses that slot until the series is
closed; the six spare slots absorb that many, then each further claim sheds a window frame. Memory never grows; the window shrinks.
(2) A view worker that stops for 10 s while decoders wait trips the downloader's decode deadline, which replaces them. (3) Two frame
sizes on one view, or a second viewport, are not designed: a frame larger than a slot takes its own transferred buffer outside the
slots (counted by the collector, as on `claude/memory-churn`). (4) A slot's frame is read in place: a reader that keeps a frame's
samples across an `await` must look it up again after (`valueAt` now does).

**Transferred buffers, the step before.** `claude/memory-churn` makes each frame an `ArrayBuffer` transferred from decoder to view worker:
four lines, no new invariant, and the collector counts it, so memory stays near the window plus the collector's slack. The slots replace
that slack by a fixed ceiling at the price of the rules above. This branch is built on that one: transferred frames are its default, and
the slots run beside them under `pixels: "slots"`.

## 2. The port (`claude/frame-ring`, from `claude/memory-churn` `0299a59c7`)

| file | what it does |
| --- | --- |
| `client/decode/frame-buffer.js` | `carve`, `claim`, `held`, and `SlotLender`, the view worker's side: `free` (a double free throws), `heard` (`dry`, `free`) |
| `client/view/view.js` | under `pixels: "slots"` the page carves the slots (`slotsFor(meta)`) before it starts the downloader, whose decoders take them as they start |
| `client/decode/decoder.js` | claims a slot as a decode begins, waits while dry, hands back a slot its frame failed or outgrew; a frame decoded again after a mismatch stays in its one slot, and the frame sent is what the slot holds |
| `client/decode/htj2k.js`, `av1-frame.js`, `av1.js` | write into `unit.slot` where the frame fits (`frameBuffer`), else into a buffer of their own; return the frame's `byteOffset` |
| `client/transport/consumer.js` | routes a decoder's `dry` and `free` to the view worker with its port; frees the slot of a frame dropped for a stale generation |
| `client/view/store.js` | `letGo(frame)` for each frame let go or turned away; `shed()` |
| `client/view/controller.js` | lends the slots, frees on `letGo`, on a refused cut frame and a late level picture; `owns(info)`; samples read at their offset |
| `client/view/view-worker.js` | the paint refuses a frame whose slot was let go; the controller picks a frame only once the paint module is up |

**Where it departs from the 2026-11-03 proposal** ([`frame-memory-ownership.md`](frame-memory-ownership.md), *Proposed for the owner*):
the page carves, not the store, because the page starts the downloader and its decoders before the view worker joins; six slots beyond
the store's budget, because the store holds its whole window while frames are still in flight (the lab's view held none); the claim at
the decode's start, not its end, so the slot reaches the codec as an argument and a failed decode frees it in one place; one take check
before the upload, not two, because only the view worker frees and the upload does not yield; no check in the cache, which keeps coded
bytes in the downloader and never reads a slot.

## 3. The races, and a test for each

`node client/decode/frame-buffer.test.mjs`, `decoder.test.mjs`, `client/view/controller.test.mjs`, `client/transport/consumer.test.mjs`.
Each mutant below was applied alone and its test run: **14 of 14 caught**.

| race | test | mutant, caught |
| --- | --- | --- |
| two decoders claim one slot | four threads claim 20 000 slots at once: each once | the claim's `compareExchange` a plain store (20 080 claims, 20 000 distinct) |
| a slot freed twice: one frame shown under another's index | a free under an old take throws, the new holder keeps its slot | the free's check removed |
| a lost wake-up | `dry` with a slot free answered at once; with none, at the next free, once | the immediate answer removed; the waiters kept after a free |
| a full store, every slot held: a stall | the store sheds its farthest frame for a dry decoder | no shed |
| a slot lost: the window lets go | evicted frames' slots free, held frames' not | the store's let-go without its free |
| a slot lost: a frame turned away | a frame held already, a level picture after its whole: both free | each free removed |
| a slot lost: a stale frame | a frame of an old generation frees its slot | the consumer's free removed |
| a slot lost: a failed or outgrown decode | the decoder hands the slot back | each hand-back removed |
| a decode without a slot | a dry decoder decodes nothing until `freed` | the wait removed (the test runs out of memory: caught) |
| a frame decoded twice: pixels and description disagree | the frame sent is the second decode's, in the one slot | the first decode's description sent |
| a frame read at another's offset | `valueAt` and the ledger's digest read the slot's own bytes | the offset dropped |

**Not tested in node:** the paint's take check and the controller waiting for the paint module (no GPU in node); they are one line each,
and the browser's viewer check runs the paint.

## 4. Timed against the release and `claude/memory-churn`

Pre-registered here before any row. Rig: `lab/viewer/frame-slots.mjs`, `navigation-memory.md` §7's (a fresh headless Chromium a load,
renderer PSS every 2 s, a forced collection at the end), serving three trees in turn: `release` (`claude/eval-release` `c5b811b9b`,
shared frames), `transfer` (`claude/memory-churn` `0299a59c7`), and `slots` and `slots′`, this branch under `pixels: "slots"` twice,
the A/A. Cells, each arm once a round, the order rotated by round and reversed in odd rounds: `cine-past`, `dbts_b1-q8-g1` (window 15 of
50) with a 30 s cine after the fill; `cine-whole`, `dbts_a1-q8-g1-cut` (held whole) with a 30 s cine; `scroll`, the lab's sawtooth at 25
steps a second (`lab/viewer/trace.js`) from the first picture on `dbts_a1-q8-g1-cut`. Six rounds.

**Predicted** (*theory*):

* `cine-past`, peak PSS: `release` 4.7–5.5 GB as §7; `transfer` 0.85–1.0 GB; `slots` flat from the fill on: the fill's level plus the six
  spare slots once written, about 450 + 100 MiB, and not growing with decodes.
* `cine-whole`: all four within 64 MiB of each other (nothing decoded after the fill; the slots' carve is touched only where written).
* Fill: `slots` ≤ `transfer` on `dbts_b1` (no allocation or zero-fill per frame), a tie on `dbts_a1`; first picture a tie; the scroll's
  waits a tie.

**VOID** if the median |`slots′` − `slots`| peak exceeds 64 MiB or the median `slots′`/`slots` fill lies outside 0.90–1.10. **The slots
hold on this host** if, in every round not VOID, every frame is checked exact, `cine-past`'s peak during the cine is within 64 MiB of its
peak at the fill's end, and `slots`'s medians are within 1.10 × `transfer`'s for the fill and the first picture and within its + 16.7
ms for the scroll's forward wait.

## 5. Results (*measured*, 2026-12-03)

`lab/viewer/rows/frame-slots.jsonl`, 72 loads (6 rounds × 3 cells × 4 arms), no error; `python3 lab/viewer/frame-slots-summary.py
lab/viewer/rows/frame-slots.jsonl` prints every number here. Renderer PSS in MiB, median [range] over the 6 rounds.

| `cine-past` (`dbts_b1-q8-g1`, 30 s cine) | fill ms | at the fill's end | peak in the cine | after the forced collection | decodes in the cine |
| --- | --- | --- | --- | --- | --- |
| `release` (shared) | 1 872 [1 739–2 001] | 584 | 5 391 [5 025–5 408] | 450 | 300 |
| `transfer` | 1 620 [1 485–1 797] | 580 | **798** [753–840] | 450 | 300 |
| `slots` | 1 896 [1 551–1 954] | 572 | **844** [813–896] | 546 | 300 |
| `slots′` (A/A) | 1 829 [1 639–2 023] | 583 | 858 [826–874] | 546 | 300 |

| `cine-whole` (`dbts_a1-q8-g1-cut`, held whole) | fill ms | peak in the cine | after the collection |
| --- | --- | --- | --- |
| `release` | 1 434 | 565 | 362 |
| `transfer` | 1 376 | 580 | 362 |
| `slots`, `slots′` | 1 428, 1 532 | 564, 565 | 362, 362 |

Per-round fill ratios, median [range]: `cine-past` slots/transfer **1.11** [0.96–1.32], faster in 1 of 6; slots/release 0.98
[0.86–1.08]; transfer/release 0.87 [0.77–1.03] (§7.2 measured 0.84). `cine-whole` slots/transfer 1.04 [0.91–1.16]; scroll cell 0.98
[0.88–1.08]. A/A: peaks 4–70 MiB apart, median 38; fill 0.96, 1.06, 0.97 by cell. **Not VOID.**

**By the rule: the slots do not hold on this host.**

* **Memory during the cine is not flat.** The slots' peak rose 206–311 MiB above the fill's end in every round (the bar: 64). The
  transferred arm rose 173–278 over the same cine. So what grows is not the frames' memory, which the slots fix: some other garbage per
  decode, the same in both arms (*not established* which; *theory*: the decoders' own per-frame transients, a WebCodecs frame's planes or
  the copies before the frame's buffer). *Corrected 2026-12-03 (§7.1, measured)*: it is WebCodecs' copy buffer, 24.4 MiB a decode; and about 97 MiB of the
  slots' rise is their six spare slots written for the first time, which this bar counted as growth. The slots remove the frames' share, which transferred buffers had already made collectable.
* **The resting cost is the six spare slots**: 546 against 450 MiB after the collection (+96; six frames are 97.5 MiB), as predicted.
* **The fill on `dbts_b1` is 1.11 × transfer's**, over the 1.10 bar, and a tie with the release (0.98). Why the slots fill slower than
  transferred frames is not established; the A/A spread (0.86–1.30 a round) is wide on this cell. *Corrected 2026-12-03 (§7.3, measured)*: 1.28 over
  12 more rounds, slower in every one; the time is in writing the picture into the slot, not in waiting for one. On `dbts_a1` a tie.
* **Exactness was not checked** in any arm: the AV1 views carry no frame digests (the status line's *no digest*), so that clause of the
  rule could not be met by any arm; the decoders' own tests check the slots' bytes (§3).
* **The scroll says nothing**: on `dbts_a1` the sawtooth's frames were all held when stepped to, in every arm (wait 0, live share 0). The
  first picture is not on the status line for an unchecked view frame, so it was not compared.
* **Predictions**: the release and transfer arms as §7 (5.0–5.4 GB, 0.75–0.84 GB); `cine-whole` within 64 MiB (it was within 16); the
  slots' flat cine **failed**, and their fill ≤ transfer's **failed**.

**Where the host saturates**: the 4-vCPU container was 0.44–0.92 busy through the cines, decoding the cine's 10 frames a second (300 in
30 s) in every arm. Nothing is claimed past it.

**Fixtures and limits.** `dbts_b1` (50 × 2560×3328, 10-bit; its AV1 view at Q 8, G 1, window 15 frames) and `dbts_a1` (56 × 1142×1785,
its cut view Q 8, G 1, held whole), made here by `scripts/demo-series.sh`; one 4-core, 15 GiB container; headless Chromium of
Playwright's build with SwiftShader and software decode; loopback; PSS, not RSS + swap; Firefox, WebKit and phones not run. **What a cloud
host cannot say of a phone**: whether a phone's collector reaches the transferred frames as soon (its heap limits differ), and so whether a
fixed ceiling matters more there than it does here; what its hardware decoder's buffers add.

## 6. In plain words

Every decoded slice needs a block of memory. Today's release takes a fresh block per slice and Chrome does not count those blocks, so a
cine on a large series piles up gigabytes. `claude/memory-churn` fixes that by handing each block over in a way Chrome counts, so it
cleans up as it goes. The slots are the stricter idea: carve all the memory once and reuse it forever, so the ceiling is fixed whatever
Chrome does. Built into the release's viewer, they work (every race tested, frames land in slots and are reused), but on this host they buy
nothing over the hand-over fix: a 30-second cine peaks at 844 MB with slots against 798 MB with the hand-over, because the rest of the
growth is other garbage the slots do not touch; they also keep about 96 MB more at rest and opened the largest volume about 11 % slower.
**Recommendation**: keep transferred frames as the release's fix (MEMORY-CHURN-CLOUD's, under review) and leave the slots on this branch,
behind `pixels: "slots"`, unmerged; revisit only if a phone shows its collector reaching the transferred frames too late (round 2's cell
M2). Owner decision: none needed now.

## 7. Why the slots did not behave as expected (FRAME-RING-WHY, 2026-12-03)

**Question** (the owner, through FRAME-RING-WHY): the slots won the November test (M5: Chromium growth 576 MiB against 881 for transferred
frames) and not §5's. The cause, not a new verdict, in three parts: (1) what grows that is not decoded frames; (2) which difference of the
November workload moves the gap; (3) the fill's 1.11.

**Candidates for (1), from the code at `dcd217509`**, each with its memory kind in Chromium's dumps (*theory*):

| candidate | where | per decode on `dbts_b1` (*derived*) | allocator | in both arms |
| --- | --- | --- | --- | --- |
| WebCodecs' copy buffer | `av1-webcodecs.js` `readFrame`: `new ArrayBuffer(frame.allocationSize())`, then `copyTo` | I420P10 2560×3328: 17.0 + 8.5 MB = 24.4 MiB | `partition_alloc/partitions/array_buffer` | yes |
| the decoded frame | `frameBuffer`: a transferred `ArrayBuffer` (transfer), a slot (slots) | 16.25 MiB, transfer only | `array_buffer` | transfer only |
| the decoder's own picture | the `VideoFrame` until `close()` | held by the media pool, reused | `malloc`, media | yes, bounded |
| coded bytes | the wire record, the cache's copy (`downloader.js` `rec.bytes.slice()`) | the view's frame at Q 8, under 1 MiB | `array_buffer` | yes, small |
| the cache's writes | OPFS, coded bytes only | small | browser process, not the renderer | yes |
| textures | the paint's `texSubImage2D` | one frame's texture, reused | the GPU process (SwiftShader), not the renderer's PSS | yes |
| small garbage | messages, stamps, promises | kilobytes | `v8` heaps | yes |

**What would show it**: Chromium's memory dumps (`Tracing.requestMemoryDump`, category `disabled-by-default-memory-infra`) at the fill's
end, every 3 s of the cine, after it and after a forced collection, by allocator, per process; and each candidate that can be switched off,
switched off in turn: the copy buffer (`frame-slots-why-staging.patch`, a lab patch reusing four buffers a decoder), WebCodecs as a whole
(`refuseWebCodecs`: dav1d's WASM writes its pictures into its own heap, no per-decode buffer), the cache (`cache: null`).

**Predicted** (*theory*, before any row): the cine's growth over the fill's end lies in `array_buffer` in both arms; reusing the copy buffer,
or dav1d's route, takes the slots' cine growth under the 64 MiB bar and leaves transfer's rising by its frames' garbage alone; the cache's
switch moves nothing. For (2): November's decoder was HTJ2K in WASM, which allocates nothing per frame but the frame, so the frame was all
the garbage there was and the slots removed it; on `dbts_b1`'s exact HTJ2K series the slots' cine is flat and transfer's grows, the
November ordering back. For (3): the 1.11 is the spread of a fill of 2 s on a busy 4-core host (A/A 0.86–1.30 a round), and more rounds
of the fill alone bring it within 0.95–1.05.

**Rig and rows** (*measured*, 2026-12-03): `lab/viewer/frame-slots-why.mjs`, §4's load (a fresh headless Chromium a load, the fill, a 30 s cine,
5 s, a forced collection) with a memory dump of every process by allocator at each sample, every 3 s. All arms on this branch at `dcd217509`'s
code (`transfer` its default, `slots` under `pixels: "slots"`), four rounds of nine arms, interleaved, 36 loads, no error:
`lab/viewer/rows/frame-slots-why.jsonl`, `python3 lab/viewer/frame-slots-why-summary.py` on it prints every number below. Renderer, MiB,
median over the four rounds; growth is the cine's peak minus the fill's end, per round.

### 7.1 What grows that is not decoded frames: WebCodecs' copy buffer

| arm (route) | PSS peak in the cine | `array_buffer` growth | `malloc` growth | `media` growth | PSS after the collection |
| --- | --- | --- | --- | --- | --- |
| `transfer` (WebCodecs) | 813 | 251 [190–352] | 24 | 50 | 448 |
| `slots` (WebCodecs) | 846 | **168** [141–176] | 24 | 50 | 546 |
| `slots`, cache off | 850 | 171 [132–209] | 26 | 50 | 540 |
| `transfer`, copy buffer reused | 988 | 157 [143–166] | 114 | 50 | 740 |
| `slots`, copy buffer reused | 1 000 | **26** [25–29] | 140 | 42 | 840 |
| `transfer` (dav1d) | 696 | 288 [268–359] | 4 | 0 | 438 |
| `slots` (dav1d) | **584** | **32** [32–34] | 4 | 0 | 531 |

* **The slots' growth is the copy buffer.** On WebCodecs the slots' array buffers rise 168 MiB through the cine. Reuse the copy buffer, or
  take dav1d's route (which writes its pictures into its own WASM heap), and the rise falls to 26–32 MiB. With no copy to make, the slots
  hold, as designed. `readFrame` allocates 24.4 MiB a decode (I420P10 at 2560×3328, *derived*), 1.5 × the frame. At 10 decodes a second,
  that is about 240 MiB/s of collectable garbage, in both arms. The slots remove only the frame's 16.25 MiB of each decode's ~41 MiB.
* **The rest is not garbage.** The `media` pool rises 50 MiB on the first cine frames and holds (WebCodecs' own pictures, bounded).
  `v8` stays flat, so small garbage is not it. The GPU process (SwiftShader, outside the renderer's PSS) rises 18–83 MiB in every arm.
  **The cache moves nothing** (171 against 168).
* **About 97 MiB of the slots' PSS rise is the carve being written for the first time** (*derived*). On dav1d the slots' PSS rises
  134 MiB while their allocators account for about 37. The difference matches the six spare slots (97.5 MiB), which the fill does not
  reach and the cine does. After the collection, the slots keep 93–98 MiB more than transfer in every route. §4's bar ("the cine's peak
  within 64 MiB of the fill's end") therefore counted the ceiling being reached as growth. The fair reading is each arm's peak.
* The lab patch that reuses the copy buffer keeps four buffers in each decoder (12 × 24.4 MiB), so its resting level is high. It also
  moves some per-decode work into `malloc` (+114 to 140 MiB, cause not established). It shows *where* the growth is. It is not a fix.

### 7.2 What of November's result was the workload: the decoder's route

| arm | route | PSS peak in the cine | `array_buffer` growth | fill ms |
| --- | --- | --- | --- | --- |
| `transfer` | HTJ2K, `dbts_b1`'s exact series | 661 | 168 [129–189] | 560 |
| `slots` | HTJ2K, the same | **636** | **39** [32–46] | 554 |
| `transfer` | dav1d, the view | 696 | 288 | 1 978 |
| `slots` | dav1d, the view | **584** | **32** | 1 838 |

**M5's ordering comes back on every route whose decoder allocates nothing per frame but the frame.** That is HTJ2K in WASM, M5's own
decoder, and dav1d in WASM. On both, the slots' array buffers stay flat, their peak is the lower (by 25 and 112 MiB), and their fill ties
or is faster. M5 measured that case. §5 measured the release's view, whose default route is WebCodecs, and whose copy buffer is garbage
the slots do not touch. The gap is smaller than M5's 305 MiB, for reasons not separated here: M5 had no spare slots (its view held
nothing, so the window was the ring), against 97 MiB of spare slots here; and M5 timed an 80-frame fill of 27 MiB frames to disk,
against a 30 s cine of 16 MiB frames. **Not varied here**: the frame's size, M5's writes of decoded frames to OPFS, and a view that holds
nothing.

### 7.3 The fill's 1.11: writing into the slot, not waiting for one

`lab/viewer/rows/frame-slots-why-fill.jsonl`: the fill alone, 12 rounds × `transfer`, `slots`, `slots′`, `transfer′`, interleaved, 48
loads, no error. Fill medians: 1 677 and 1 606 ms (transfer, its A/A), 2 133 and 1 983 ms (slots, its A/A). Per round, slots/transfer is
**1.28** [1.12–1.42] pooled, and **slower in 12 of 12** rounds. The A/As are 0.98 (transfer′/transfer) and 0.88 (slots′/slots).
**The prediction (spread) failed.**

Where the time goes (`lab/viewer/frame-slots-why-log.patch`, which logs each decode; `frame-slots-why-decodes.jsonl`, 6 rounds; `-stages.jsonl`, 2):

* **No decoder ever waited for a slot** (`slotWaitMs` 0 in every load). The 21 slots cover the 15-frame window plus the six in flight.
* **Three or four decodes a load take 600–800 ms instead of about 300**, in every slots round. These are each decoder's third decode
  (frames 7–9), often its fifth as well. Transfer has one such decode in six loads.
* **WebCodecs' own work is unchanged in those decodes**: about 100 ms to decode and 20 ms to copy out. The extra ~400 ms is in
  `place`, which writes the picture into the slot: 520–660 ms there, against 72–226 ms for every transferred frame.
* **Not the shared memory itself.** A page writing a frame's samples into a `SharedArrayBuffer` and into a fresh `ArrayBuffer` took 38
  and 37 ms, a median of 10 interleaved calls each. Carving the 341 MiB took under 1 ms.
* **A lead, not a cause.** V8's traces (`WHY_JSFLAGS="--trace-opt --trace-deopt"`, one load an arm) show `place` compiled 40 times under
  slots against 25 under transfer, in a cycle of on-stack replacements and deopts ("exit from OSR'd inner loop"). The slowed calls fall
  where a hot function is typically optimised (each worker's third call). That points to V8's compiled code for the slot's typed array.
  Not established.
* On HTJ2K and dav1d (§7.2) the fill ties or is faster. Their pictures are written into the slot by other code.

### 7.4 When a fixed ceiling is worth its machinery

*Derived from §7.1–7.3.* A fixed ceiling bounds the decoded frames, and nothing else. It pays where the frame is most of what a decode
allocates, and where a collector reaches transferred frames late.

* **Worth it**: on the WASM routes (HTJ2K exact frames, dav1d), measured here; and on WebCodecs only once its copy goes into the slot or
  into a bounded buffer (*theory*: `copyTo` with a `rect` per plane, or a buffer reused per decoder), so that the decode allocates
  nothing per frame. On the release's WebCodecs route as written, no: the copy buffer is 1.5 × the frame, in both arms.
* **Its cost, measured**: 97 MiB held at rest (the six spare slots); a slower fill on WebCodecs (1.28, the place step); B1 and B2 of
  FRAME-RING-REVIEW still open.
* **What a phone must show**: that the transferred arm's peak, copy buffer included, stands well above the slots' ceiling *on the phone*.
  Its collector may run later than this host's, where transfer's slack stayed at 150–290 MiB.

**The phone cell, designed** (not run: no phone here). `dbts_b1-q8-g1`, a 30 s cine; four arms (`transfer`, `slots`, and each with the
copy buffer reused); four rounds, interleaved. The rig drives the phone's Chrome over CDP, so there is a tab per load, not a fresh
browser, and no PSS: the private footprint and `array_buffer` come from the dumps. **Pre-registered**: the slots are worth taking up on
phones if `slots`-copy-reused's peak footprint is at least 64 MiB under `transfer`'s, with its fill within 1.10 × in the median. If only
the copy-reused arms separate, the copy is the first change, not the slots.

```bash
git worktree add --detach ../ring-staging claude/frame-ring && git -C ../ring-staging apply "$PWD/lab/viewer/frame-slots-why-staging.patch"
scripts/demo-series.sh /tmp/series dbts_b1                       # after ingest/tools.sh and lab/av1/fetch_data.sh dbts_b1
adb forward tcp:9222 localabstract:chrome_devtools_remote && adb reverse tcp:8765 tcp:8765   # Chrome open on the phone, USB debugging on
CDP=http://127.0.0.1:9222 DIAL=<the laptop's Wi-Fi address> NODE_PATH=$(npm root -g) node lab/viewer/frame-slots-why.mjs /tmp/series 4 30 \
  "transfer=$PWD" "slots=$PWD@{\"pixels\":\"slots\"}" "transfer-copy=$PWD/../ring-staging" "slots-copy=$PWD/../ring-staging@{\"pixels\":\"slots\"}" \
  >> lab/viewer/rows/frame-slots-why-phone.jsonl
python3 lab/viewer/frame-slots-why-summary.py lab/viewer/rows/frame-slots-why-phone.jsonl   # PSS columns read 0 on a phone: use footprint
```

**Fixtures and limits.** `dbts_b1`: 50 × 2560×3328, 10-bit. Its AV1 view is Q 8, G 1, with a window of 15 frames; its exact HTJ2K series
was served alone for §7.2. All made here by `scripts/demo-series.sh`. One 4-core, 15 GiB container; Playwright's headless Chromium with
SwiftShader and software decode; loopback. Four rounds for §7.1–7.2, twelve for the fill, six and two for the decode logs, one load an
arm for the V8 traces. Allocator sizes are what each allocator reports, not resident pages. The copy-buffer patch reuses four buffers a
decoder and is lab-only; views carry no frame digests, so its exactness was not checked. `dbts_a1`, Firefox, WebKit and phones were not
run.

## 8. In plain words (FRAME-RING-WHY)

The slots promised that decoded pictures would never pile up, because their memory is set aside once and reused. They kept that promise
here. They still did not beat handing each picture over, because the picture is not the biggest thing a decode throws away. On the
release's default decoder, the browser's video decoder, every decode first copies its picture out into a fresh buffer one and a half
times the picture's size. That copy is thrown away a moment later, whatever happens to the picture. So at ten pictures a second about
240 MB a second of rubbish reaches the collector in both versions, and the slots remove only the smaller part of it. When that copy is
reused, or the other decoders are used (the WASM ones, which write into memory they keep), the slots' memory stays flat through the cine,
and their peak drops below the hand-over's. That is what the November test saw: it used the WASM decoder for exact frames, where the
picture was the only thing thrown away.

Part of the slots' apparent growth in the earlier test was not growth at all. Six spare slots are set aside but not written until the
cine reaches them, so writing them looked like 97 MB of growth. At rest the slots do keep those 97 MB.

The slower open (now about 1.28× over twelve rounds, every one slower) is not the slots running out: no decoder ever waited for one. It
is the step that writes each decoded picture into its slot. On a few decodes per load that step takes 600 ms instead of 150. The traces
point at the JavaScript engine recompiling that step over and over; that is not proven.

So: the slots are worth their machinery only once the decoder stops making its throwaway copy, or on the WASM decoders, and only if a
phone's collector proves slower than this host's. The phone cell above answers that, with its command ready.
