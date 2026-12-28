# Who owns a frame's memory

**Question:** How is the memory of decoded frames bounded: a window, a ring of slots, transferred buffers, or the disk
alone?

*Moved 2026-11-14 from `docs/adr/frame-path.md` at `e5b20cba` (§Who owns a frame's memory, §Options, and what each
costs, §Questions for the owner, §Sources, 2026-10-22, §Sources, 2026-10-27), word for word but for queue-row names. A
bare §N or §Name is a section of that ADR: [its map](../../adr/frame-path.md) names the file each now lives in.
Choices 1–8 are [the cache's](cache-in-opfs.md#the-choices-and-what-decides-each). The design these findings shape is
[`../design.md`](../design.md).*

## Who owns a frame's memory (2026-10-28)

**Status:** theory and a reading of the engines' sources; nothing built, nothing run. *Corrected 2026-10-30:* M5 has
run, on Chromium and Firefox; its results are below (*M5, run 2026-10-30*), and Firefox again with the rig's driver fixed (*Firefox, run again*); *corrected 2026-11-03:* both engines again under a fill bar amended before data, where the rule chooses `ring` (*M5 under the amended bar*). The shape it assumes is the
owner's of 2026-10-28, written nowhere else yet: one dedicated **view worker** holds the frame store (the memory window,
OPFS behind it), the controller and the paint; the decoders, nested in the downloader worker, post each checked frame
straight to it. The question: who owns a decoded frame's memory, so that the window bounds peak memory during a fill on
every engine. The finding it answers is M2's (*Fixes*, above); choice 2 names the ring.

**What each engine's collector sees** (pinned sources below):

| engine | a `SharedArrayBuffer`'s backing store | a transferred `ArrayBuffer` | what starts a collection |
| --- | --- | --- | --- |
| V8 | **counted as 0 bytes** in every isolate that holds it, "to avoid GC thrashing" (a TODO) | counted at its length in the isolate that holds it; the sender's count is cleared on detach | external memory past limits set from the last GC (the soft one 64 MiB over its low since then) starts marking or a collection. *Corrected 2026-10-29 (independent review):* the soft limit is defined there and called nowhere in the files read; an allocation past its low since the last GC + 128 KiB starts marking only once the global limit is reached, which grows that low by a factor (`heap-controller.cc` 307–315, 487–490): proportional, not 64 MiB |
| SpiderMonkey | counted at its length, once per zone (each worker is its own), whatever the holders | counted at its length | a zone's malloc bytes past max(retained, 38 MiB) × 1.5–3.0 |
| JavaScriptCore | counted at its length by every wrapper ("probably overcounts") | the same | the heap, extra memory included, past a proportional multiple of the last live size |

So M2's failure is V8's alone by source: a dropped frame weighs nothing there, and only a collection the JS heap
itself asks for frees it. Gecko and JSC should collect a dropped frame on pressure, with slack in proportion to what is
held. No web API forces a collection; V8's `ExternalMemoryAccounter` is the embedder's, not a page's. *Not measured:*
M2 never ran on Firefox, and WebKit not at all.

**The candidates.** Copies are of the decoded samples, in script, from the decoder's output to the store, per frame;
the paint's upload (GL) and the OPFS write (the kernel) are the same in all. Today, counted from the code
(`htj2k.js` `decodeWith`, `av1-frame.js` `begin`, `av1-webcodecs.js` `read`, `viewer.js` `write`): HTJ2K **2** (the heap
into a new `SharedArrayBuffer`, then the page's copy for the store, *Fixes*), dav1d **2** (its pack is the first),
WebCodecs **3** (`copyTo`, the pack, the page's). The decode-side count of
[`../ARCHITECTURE.md`](../../ARCHITECTURE.md) §The container campaign, *Per frame, counted from the code* (3 for HTJ2K, the coded bytes' two included) rises to 4
with the store's copy.

| | **(a)** a `SharedArrayBuffer` a frame, collected sooner | **(a′)** a transferred `ArrayBuffer` a frame | **(b)** a ring of largest-frame slots | **(c)** slots carved once per series |
| --- | --- | --- | --- | --- |
| memory during a fill | V8: unbounded, as M2; Gecko and JSC: window + collector slack | window + collector slack on every engine: V8 64 MiB and its marking's length (*corrected 2026-10-29:* V8's is proportional too, above), Gecko up to 0.5–2 × the window, JSC proportional | **fixed**: the ring | **fixed**: the ring |
| copies, HTJ2K / dav1d / WebCodecs | 1 / 1 / 2 | 1 / 1 / 2 | 1 / 1 / 2 | 1 / 1 / 2 |
| what the window holds at 256 MiB | the budget | the budget | the study's largest frame sets every slot: with a mammogram in it, 9 slots, so a CT series keeps 9 frames, not 512 | the series' own: 512 at 512², 9 at 3328×4096 |
| new machinery | none, and nothing to build it with on V8 | the decoder's output type and a transfer list | a slot table, backpressure, the races below | the same as (b) |
| races | none (single-threaded reads, frames never reused) | none: a transfer detaches the sender | below | below |

The copy falls by one under every candidate, and the fall is the **shape's**, not the owner's choice: in one thread the
store writes OPFS from what it holds, so the page's copy for the store goes. Against each other the four copy the same.
Writing into a slot is the copy the decoder already makes: `set(out)` into the slot's view in place of a new buffer;
dav1d's pack writes its output view over the slot. WebCodecs' `copyTo` takes a shared view (`AllowSharedBufferSource`),
so it could write the slot directly, but a grey 4:2:0 frame brings its chroma (a slot half as large again at 8 bits)
and the split and offset still want a pass: not counted. (b) wastes the window whenever a study mixes frame sizes;
(c) does not, because one series has one frame size (choice 3). A tab shows one series today (a server serves one), so
(c) carves one `SharedArrayBuffer` of the budget once; several series on screen would share it, re-carved only with
every slot free, which is not designed here. A second buffer is never allocated: on V8 the first would never be freed.

**How (c) works.** A slot table of one `Int32` a slot, in a small `SharedArrayBuffer` sent once with the ring: free,
or the decoder writing it, or held by the store, with a take count. A decoder takes a slot by `compareExchange` when it
**begins** a frame (not when one is queued, so at most one slot a decoder, three of nine on a mammogram), decodes,
hashes the slot (the exactness check, unchanged, while the decoder still owns it), and posts `{ index, slot, take }`.
The store frees a slot on eviction. A decoder that finds none free says so on its port and the store answers when one
frees; the store checks on receipt, so no wake-up is lost, and no thread blocks. A read back from OPFS takes a free
slot the same way, reads into it (sync access handles take shared views, §4) and re-checks it there.

* **Every slot held.** With OPFS a slot frees one synchronous write after its frame lands, so a fill dries the ring
  only when nothing can be dropped: no OPFS, or a write refused. Then the decoders stop, their two frames each stay
  queued, and dispatch stops. That reaches the wire only through the reader pause, proposed and not built
  ([`../ARCHITECTURE.md`](../../ARCHITECTURE.md) §The downloader, *Memory*); until it is, coded bytes queue, at most the
  series' coded size. Under (c) question 2's *keep everything* cannot be had: past the budget the fill stops or drops
  the farthest. An ask outranks the window: the store evicts the farthest frame for it, on disk or not.
* **Races.** The paint's `texSubImage2D` and the OPFS `write` both read the slot synchronously in the view worker, so
  neither can see it reused mid-read; nothing else in that thread yields between them. A decoder writes only a slot it
  took, and a frame decoded again after a mismatch reuses its own. Three cases need a rule: an AV1 preview layer stays
  its own transferred buffer outside the ring (a slot would be overwritten by the exact frame while the preview is shown); a
  cancelled frame's decoder frees its slot itself; a dead decoder's slots are freed by the store only once the
  downloader has terminated it. A double free would paint another frame silently, after the check: the store compares
  the slot's take count before and after each read (two `Atomics.load`), and drops and re-asks on a change.

**Recommendation: (c).** *Closed 2026-12-26:* out by the owner's rule that frame memory follows the device, never a constant; reuse, if ever needed, takes the hand-back of *Reusing a let-go frame's buffer* below. It is the only candidate that bounds a fill by construction on V8, where M2 failed, and
on the other engines by a number we choose instead of a growth factor. Its cost is the slot table and the rules
above, on the decoders' output and in the store. **What would turn it over:** (a′) meeting the same rule on
Chromium and Firefox in the protocol below: then the collector's slack is small enough in practice, and (a′) needs no
table, no backpressure and no new failure mode. Also: the ring losing fill time beyond its A/A (decoders waiting on
slots); a hanging protocol putting series of different frame sizes on screen at once, which wants a byte allocator,
not slots; a budget under four of a series' frames (three decoders and the frame shown), which (c) cannot serve.

**Protocol, M5, pre-registered 2026-10-28, before any build or data** (amended 2026-10-29, *M5 amended* below). M2's rig (`lab/opfs-cache/run.mjs` at `0920153d`, cell `m2`)
and its rules carry over: the 4-vCPU container, the 80 × 3328×4096 series (2.03 GiB) on loopback, a 256 MiB window,
a fresh profile an arm, the browser tree's PSS each second, peak less the value before the dial; every frame checked
by the decoder's XXH3 and the rig's SHA-256; arms ordered per round by `lab/order.mjs`; ≥ 7 rounds; each arm's
settings printed with its rows; CPU busy recorded. Chromium as M2; Firefox on Xvfb, which needs the rig's Firefox
driver taken from M3 to `m2` (a rig change, made in the later row). WebKit is not run (no build in the container). *Corrected 2026-10-29:* `browser` already sends `m2` to the
Firefox driver under `--engine firefox`; what `m2` lacks is the engine in its settings and rows. The arms are three
client trees, and the rig serves one (`today`'s `was` was a stand-in): serving them side by side is a rig change too.

| arm | build |
| --- | --- |
| `ring`, `ring′` | the view worker with (c); `ring′` the same, run again: the A/A |
| `today` | `claude/opfs-cache-fixes` as measured 2026-10-28 (the page's window, the store handed copies) |
| `transfer` | the view worker with (a′): the same shape, the decoder posting a transferred `ArrayBuffer` |

* **Measured:** growth, the fill's time (~~dial → last frame checked~~; *amended 2026-11-02, before its data:* navigation → the last frame written to disk, every arm read the same way, *M5's fill bar, amended* below), exactness, and on `ring` the decoders' slot waits
  (count and total ms).
* **Predicted:** `ring` 530–600 MiB on both engines: the floor once everything is collected, 531–537 MiB (*Fixes*), holds
  the window and the workers already, and the ring adds nothing to it. `today` on Chromium as on 2026-10-28,
  2.6–3.2 GiB; on Firefox bounded by collection, 0.6–1.2 GiB. `transfer` 600–800 MiB on Chromium, 650–1 100 on
  Firefox. (*Corrected 2026-10-29:* Chromium's 600–800 rested on the 64 MiB slack, which the sources do not give: a
  guess, not a derivation.) Fill: `ring` ≤ `today` (one copy and one hop fewer); slot waits near zero with OPFS.
* **VOID**, per engine: the median |`ring′` − `ring`| over 64 MiB, or the median `ring′`/`ring` fill time outside
  0.90–1.10.
* **Rule.** On each engine, (c) **holds** if in every round not VOID the fill is complete, every frame exact by both
  checks, `ring`'s growth ≤ 608 MiB (the budget + 352: the floor's 537 and the A/A bar's 64, rounded up), and the median
  `ring`/`today` fill time ≤ 1.10. It **fails** otherwise, and choice 2 returns to the owner with the numbers.
  **Turned over to (a′)** if `transfer` also meets the 608 MiB bar and the time bar in every round not VOID, on both
  engines. (*Corrected 2026-10-29:* VOID is the engine's cell, not a round: read "in every round of a cell not VOID";
  a VOID cell decides nothing on that engine.) `today` is reported, not ruled: on Firefox it may already be bounded, which tests the source reading above.
* **Mutants**, each a stand-in as M2's: the store never frees a slot, which must stall the fill (predicted after nine
  frames, the ring's count) and fail completeness within 120 s, 15 × today's fill; and a ring that allocates a fresh buffer when dry,
  which must fail the 608 MiB bar. *Corrected 2026-10-29 (independent review):* with OPFS the ring is predicted
  near never dry (slot waits near zero, above), so that mutant may allocate nothing and pass: it runs with the store
  off (the `off` stand-in), where the ring dries after nine frames. The 120 s is a rig change too: `fill` waits 1 800 s.
* **After it, if (c) holds:** the 13 GiB series on `ring`, Chromium only: growth as at 2 GiB and the fill complete,
  where every earlier arm stopped at ~12 GiB, the container's limit (M2).

**Sources, 2026-10-28**, fetched for this section and added to [`frame-path-sources.txt`](sources.txt).
V8 at `f428bb0` (Chromium `52c75e5`'s `DEPS`); Gecko and WebKit at §9's pinned commits; WebCodecs at `2b849bb`.

| claim | source |
| --- | --- |
| V8: a shared backing store counts 0 bytes per isolate | `src/objects/backing-store.h` 203–209; `src/objects/js-array-buffer.h` 291–298 |
| V8: an array buffer's count added on attach, removed on detach; 0 skipped | `src/heap/array-buffer-sweeper.cc` 358–372, 388–402, 426–438 |
| V8: what external memory starts; the 64 MiB | `src/heap/heap.cc` 1389–1401, 6976–7022; `include/v8-internal.h` 1233 |
| V8: the start is the global limit, external memory's low × a factor (*added 2026-10-29*) | `src/heap/heap-controller.cc` 307–315, 482–490; `src/heap/heap-controller.h` 219; `src/heap/heap.cc` 5607–5611, 5646 |
| V8: the accounting API is the embedder's | `include/v8-external-memory-accounter.h` 15–49 |
| Gecko: a shared buffer counted once per zone, at its length; the trigger checked | `js/src/vm/SharedArrayObject.cpp` 777–800; `js/src/gc/Zone.cpp` 89–113 |
| Gecko: an array buffer's contents counted and released as cell memory | `js/src/vm/ArrayBufferObject.cpp` 1885–1910 |
| Gecko: the malloc trigger, base and growth | `js/src/gc/GC.cpp` 2158–2188; `js/src/gc/Scheduling.h` 409–431; `js/src/gc/Scheduling.cpp` 466–497, 580–597 |
| JSC: each wrapper counts the whole buffer, shared or not | `runtime/JSArrayBuffer.cpp` 45–50; `runtime/ArrayBuffer.h` 379–383; `heap/Heap.cpp` 646–653 |
| JSC: the next collection, proportional | `heap/Heap.cpp` 171–203, 1905–1911 |
| WebCodecs: `copyTo` takes a shared view | `index.src.html` 3446–3448 |

**Not traced:** Blink's own accounting of a shared buffer outside V8; whether Gecko's high-frequency mode holds during a
fill (it picks 1.5 or 3.0); JSC's growth factor on a phone; `Atomics.waitAsync` per engine, which the design avoids.

**M5 amended, 2026-10-29, before any data.** Two reviews on PR #235 bear on M5: the red team's finding 3 (no
backpressure; the revised Target adopts credits, K open) and the independent design's *no frame memory* (the disk the
only frame store, one reused read buffer per viewport, the OS page cache as the window, predicted there at 530–600 MiB
like `ring`). The question stays one: which frame memory bounds a fill. The pre-registration above stands as written;
the arms, the bar and the rule below replace its own. The arms are built in `lab/opfs-cache/` only, nothing in
`client/` changes, and M5 is not run here: its runs are a separate row.

**The build.** A stand-in view worker (`arms-view.js`, page `arms.html`) runs the product's downloader with its decoder
seam pointed at `arms-decoder.js`: the product's OpenJPH build and frame check, then each exact frame written to an
OPFS file of its own **before** it is posted. Every arm so writes the same bytes from the same threads (who writes is
not this row's question), and the arms differ in one lever, what the view holds:

| arm | what the view holds | build |
| --- | --- | --- |
| `ring`, `ring′` | (c): ⌊256 MiB / frame⌋ slots of one `SharedArrayBuffer` carved once, 9 at 3328×4096 (234 MiB), with `arms-slots.js`'s table. A decoder takes a slot by `compareExchange` as it begins a frame (*corrected 2026-10-29, independent review:* once its decode ends, before the copy into the slot, as `arms-decoder.js` does); with none free it tells the view, which evicts the frame farthest from the current one, and waits for one to free | `arms-*.js` |
| `transfer` | (a′): a new `ArrayBuffer` a frame, transferred; past 256 MiB the farthest dropped | `arms-*.js` |
| `transfer-k` | `transfer` under credits: the downloader dispatches only while fewer than K frames are unacknowledged, and each ack dispatches again | `downloader.js` through the rig's stand-in `credits` |
| `disk` | nothing: no samples are posted; a frame asked or stepped to is read back into the one read buffer and checked | `arms-*.js` |
| `today` | as pre-registered: the product page, its window, the store handed copies | the product |

The lab's simplifications: a decoder waiting for a slot blocks in `Atomics.wait` (the design blocks no thread; the
decoder has nothing else to do, and the downloader's 10 s decode deadline still guards it); the view paints nothing
(the upload is the same in every arm); the current frame is 0 until the first ask, then the frame last asked.

**What disk-only costs on the asked-frame path.** Every frame shown that is not in a buffer is a read and a check: M1
measured 22.3 ms to read and re-check a 3328×4096 frame with the page cache warm (row *§7's rule, from M1*, above), the
cost the independent design's comparison concedes. M5 times it on two paths, each from the frame being at the view
to its samples checked in hand, the wire and the decode being the same in every arm: three asks during the fill
(frames 79, 69, 59, once 10, 30 and 50 frames are in, each becoming the current frame) and three steps after it (the
three frames before the last asked, inside the window around it). In `ring` and `transfer` both are a lookup; in
`disk` both are a read and an XXH3. *Corrected 2026-10-29 (independent review):* the 22.3 ms is M1's R / n, a 32-frame
reopen's time from the store worker's start divided by its frames, on Chromium only: a throughput, not one read's
latency, and 5.6 ms over the bar. That `disk` misses the time bar is predicted, not shown; Firefox's read is not measured.

**Credits, and where they matter.** The consumer acks a frame when the view takes it, and every frame is on disk
before it is posted, so "held within budget or written" holds at receipt in every arm. What credits bound is what
waits in the view's port before then: live frames no collector can free, in a queue HTML gives no bound. That matters
only where a waiting message carries samples, `transfer`: in `ring` the slots are the credits (a dry ring stops the
decoders), and in `disk` a message carries none. So credits cross `transfer` only, at two loads: the main cell, and
**`m5-busy`**, the view held 200 ms a frame, twice M2's measured delivery period (7.87 s over 80 frames), a stand-in
for a view busy reading, checking and painting (red team, 4). **K = decoders × `perDecoder` = 6** on this host: the
most frames the decoders hold at once, so credits bind only once the view falls behind, and a fill under them holds at
most the window and K frames more. K is not swept: if `transfer-k`'s median fill time at full speed falls outside
0.90–1.10 × `transfer`'s, K was too small, and `m5-busy` runs again at 12.

**Measured**, each round and arm, besides the pre-registration's: the host's page-cache growth (`Cached`, which no
PSS counts and which holds `disk`'s window); the SHA-256 check as every OPFS file read back after the fill, outside
the PSS sampling; the asked frame's times; and the view's own counts: peak bytes held, frames taken outside the ring,
the most frames waiting in its port at once (from each frame's decode-end and receipt stamps), slot waits.

**The bar and the rule, restated.**

* **Memory bar**, per engine: every round's growth ≤ the median `disk` growth on that engine + 320 MiB (the budget
  and the A/A's 64). It replaces 608 MiB, which rested on Chromium's floor of 2026-10-28 (531–537 MiB, a window
  included): Firefox's floor was never measured, and `disk`, holding no frame, measures each engine's floor in the
  same rounds. `disk` itself must hold nothing (peak bytes held 0). *The order, said plainly:* this bar was set after
  a Firefox smoke round showed the engines' floors apart; its reason does not rest on that round.
* **Time bar:** an arm's median asked-frame time ≤ `ring`'s + 16.7 ms, one display period: the bar the independent
  design set for its own read-back (its protocol, 3).
* **An arm qualifies** on an engine if, in every round not VOID, the fill is complete, every frame exact by both
  checks, the memory bar met, its own check true (`ring`: no frame outside the ring; `transfer-k`: never more than K
  waiting), and over the rounds the median fill time ≤ 1.10 × `today`'s and the time bar met. VOID as pre-registered.
  *Amended 2026-11-02, before its data:* ~~the fill time as each page stamped it~~ (the arms' at their last frame
  received, after its write; `today`'s at its last frame delivered, ahead of its store's writes); the fill time is now
  from navigation to the last frame written to disk, in every arm (*M5's fill bar, amended*, below).
* **Rule.** The simplest arm that qualifies on both engines is chosen: `disk` (no frame memory), then `transfer` (no
  table), `transfer-k`, `ring`. None: choice 2 returns to the owner with the numbers. `m5-busy` rules credits: needed for
  `transfer` if there `transfer` misses the memory bar and `transfer-k` meets it with never more than K waiting.
  `lab/opfs-cache/summary.py` (at `0920153d`) applies both.

**Predicted, from the sources** (cited above and below; *floor* is an engine's growth with no frame held, which
`disk` measures):

| arm | V8 (Chromium) | SpiderMonkey (Firefox) | JavaScriptCore (WebKit, not run) |
| --- | --- | --- | --- |
| `ring` | floor + the ring: the one shared buffer counts 0 and is never garbage; 530–600 MiB as pre-registered. **Qualifies** | floor + the ring: counted once per zone that holds it (the view and three decoders), which raises each zone's trigger and frees nothing. **Qualifies** | floor + the ring: each wrapper counts it, so collections come sooner, not memory larger |
| `transfer` | floor + up to 260 MiB of window + V8's slack: a received buffer counts in the view's isolate, a sent one stops counting at detach, and 64 MiB of external memory past the last collection starts one. At the bar (floor + 324–350 against + 346): the rule decides. *Corrected 2026-10-29 (independent review, merged from §Who owns a frame's memory):* the 64 MiB is not V8's trigger; external memory starts marking past a limit that grows its low by a factor (`heap-controller.cc` 307–315, 487–490), so the slack is proportional and the + 324–350 is not sourced: the rule decides | floor + window + 1.5–3.0 × what survived the last collection: the contents count as cell memory, removed from the sender at the transfer. + 128–512 MiB over the window: **misses**. *Corrected 2026-10-29 (independent review):* the excess is (1.5–3.0 − 1) × what survived (the trigger is that × the factor; the 128–512 is already so); at 1.5 on a 234 MiB window, floor + 351 against + 346, inside the A/A's 64: the rule decides there, and misses at 3.0 | the sender's estimate falls to 0 at the transfer; the next collection proportional to the live heap: misses, as Gecko (the factor 2 under a quarter of RAM, 1.5 under a half: `runtime/OptionsList.h` 219–226, added in review) |
| `transfer-k` | as `transfer` at full speed; in `m5-busy` the window + ≤ 6 frames (156 MiB), where `transfer` holds every frame waiting, about half of them at 200 ms against 98 | the same | the same |
| `disk` | floor + one read buffer, 300–370 MiB (the floor's 531–537 less a window, plus 26; *corrected 2026-10-29, independent review:* that is 301–329, the 370 from `ring`'s predicted 600): the sync handle writes through the renderer's own file, so the samples sit in the page cache, outside PSS. Meets the memory bar; **misses the time bar**, ~22 ms in hand (M1) against ~0 | the write a stream copy into the content process's file, returning the bytes copied; floor + one read buffer; misses the time bar alike | the write and read through the handle's file; not run |
| `today` | as pre-registered, 2.6–3.2 GiB | as pre-registered, 0.6–1.2 GiB | — |

**Predicted outcome:** `disk` misses the time bar on both engines (22.3 > 16.7 ms), `transfer` misses the memory bar on
Firefox, so `ring` is chosen: (c), as recommended above. *Corrected 2026-10-29 (independent review):* neither miss follows
from the sources alone (both corrections above); `ring` is chosen only if `disk` and
both `transfer` arms each miss on an engine. On 512² frames the read is 0.7 ms (M1) and `disk` would meet
the time bar; M5 runs only the mammogram, where the two bars disagree, and says nothing of a CT series.

**Mutants**, each a stand-in written over its file by the rig, each caught in one smoke round on both engines (no
smoke number here is a result): `slots-never-freed`, the view never frees a slot, stalls the fill after nine frames
(completeness, within 120 s); `fresh-when-dry`, a decoder takes a fresh `SharedArrayBuffer` when the ring is dry
(frames outside the ring); `credits-ignored`, the ack dispatches but the gate is gone (in `m5-busy`, more than K
waiting); `disk-keeps-frames`, the decoder posts a copy in `disk` and the view keeps a window (peak bytes held).

**Amended 2026-10-29, before any data**, closing the independent review's four open items on the harness (PR #241):

* **`m5-busy` has its own A/A.** It runs `ring` and `ring′` interleaved with the two `transfer` arms, and is VOID by the
  main cell's thresholds: the median |`ring′` − `ring`| over 64 MiB, or the median `ring′`/`ring` fill time outside
  0.90–1.10. A VOID busy cell decides nothing about credits. `ring` there is reported, not ruled.
* **The time bar holds on each path.** An arm meets it if its median ask is within `ring`'s median ask + 16.7 ms, and
  its median step is within `ring`'s median step + 16.7 ms. `summary.py` used to pool the six times into one median.
  That reading let through an arm whose steps alone miss, so this changes the rule's meaning, not just its code.
* **A decoder that fails after taking a slot frees it.** The view reports the slots still marked as decoding at its
  end (`slotsDecoding`). A fixture, `throws-after-slot` (the fill's last frame fails after its decoder takes a slot),
  must end with 0. Its mutant, `throws-slot-kept`, drops the release and must end with 1.
* **`--mutant` on an M5 cell without a valid `--arm`** is refused with the arms listed (it crashed before).

**What smoke changed in the rig**, before this text was final: a stand-in routed by Playwright never reached a script
loaded by a worker's own worker, so the credits build had not bound; every stand-in is now written over its file and
put back after each browser, in both engines, M2's included. M5's series (2.03 GiB) is over the 1 300 MiB site limit
the rig set for M3, where Gecko's write comes back short without throwing (above), so M5's cells set 4 096 MiB and the
decoder counts a short write as not stored. Firefox now runs any cell (the pre-registration's "rig change, made in the
later row"). Not run: M5 itself, WebKit, and the 13 GiB follow-up, which keeps its condition on `ring` being chosen.
*Corrected 2026-10-30:* M5 has run (below); WebKit and the 13 GiB follow-up have not.

| claim, 2026-10-29 | source |
| --- | --- |
| Chromium: a sync handle reads and writes through a file the renderer holds | `third_party/blink/renderer/modules/file_system_access/file_system_access_regular_file_delegate.cc` 22–25, 51–61, 63–90 |
| Gecko: a read or write is a stream copy on an I/O queue into a stream deserialized in the content process; it returns the bytes copied | `dom/fs/api/FileSystemSyncAccessHandle.cpp` 523–630, 633–642 |
| WebKit: read and write through the handle's file | `Source/WebCore/Modules/filesystem/FileSystemSyncAccessHandle.cpp` 128–170 |
| Gecko: a transferred buffer's contents leave the sender's count | `js/src/vm/ArrayBufferObject.cpp` 3110–3123 |
| JSC: a transferred buffer's contents detached from the sender; a wrapper's estimate is its contents | `Source/JavaScriptCore/runtime/ArrayBuffer.cpp` 498–522; `runtime/JSArrayBuffer.cpp` 81–86; `runtime/ArrayBuffer.h` 379–383 (added in review) |
| JSC: the heap's growth factors (added in review) | `Source/JavaScriptCore/runtime/OptionsList.h` 219–226 |
| HTML: a port's message queue, with no bound given | `source` 134810–134816 |

**M5, run 2026-10-30.** The rows are [`lab/opfs-cache/rows/m5/`](https://github.com/dary-dc/wt-pacs/tree/91069eb31e8816bcd4460322e38e8f719a5c0c07/lab/opfs-cache/rows/m5), with the smoke
rows beside them in `m5-smoke/`, at `claude/core-m5@91069eb3`, not in this tree; `python3 lab/opfs-cache/summary.py
lab/opfs-cache/rows/m5` there prints every number below. The host is the 4-vCPU, 16 GiB container. The browsers are Chrome for Testing 153.0.8010.12 headless, and
Firefox 159.0 on Xvfb. The decoders are the pinned builds of `claude/decoders-committed`, each file checked against
`manifest.sha256`. Each cell ran 7 rounds in `lab/order.mjs`'s order. WebKit did not run.

**The verdict, by the rule as written:**

* **Chromium: `ring`.** It is the only arm that qualifies. The cell is not VOID: the A/A differs by a median 4 MiB,
  and `ring′` fills in 1.05 × `ring`'s time.
* **Firefox: VOID.** The A/A differs by a median 92 MiB, over the 64 MiB limit, because three of its seven pairs hold
  a run that never received a frame (*Firefox's fills that never start*, below). A VOID cell decides nothing on Firefox.
* **M5 as a whole cannot be applied.** The rule wants the simplest arm that qualifies on both engines, and Firefox
  gives no verdict. Choice 2 returns to the owner with Chromium's verdict and the numbers below.
  *Corrected 2026-10-30:* Firefox, run again with the driver fixed, is not VOID and qualifies no arm (`ring` misses
  only the fill bar), so the rule now applies on both engines and says the same: choice 2 returns to the owner
  (*Firefox, run again*, below).

| arm | Chromium growth, median [range] | fill / `today` | in hand, ask / step (ms) | Chromium | Firefox growth, median [range] | fill / `today` | in hand, ask / step (ms) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| bar | `disk` + 320 = **684 MiB** | ≤ 1.10 | `ring`'s + 16.7 | | `disk` + 320 = **881 MiB** | ≤ 1.10 | `ring`'s + 16.7 |
| `ring` | 580 [572–581] | 1.01 | 0.03 / 0.03 | **qualifies** | 810 [158–877] | 1.41 | 0.02 / 0.03 |
| `ring′` | 576 [562–580] | 0.98 | 0.03 / 0.03 | A/A | 815 [166–851] | 1.37 | 0.02 / 0.02 |
| `transfer` | 957 [828–1 021] | 1.02 | 0.02 / 0.01 | misses the memory bar | 1 037 [957–1 191] | 1.72 | 0.02 / 0.00 |
| `transfer-k` | 885 [767–1 007] | 0.99 | 0.02 / 0.01 | misses the memory bar | 1 078 [902–1 176] | 1.75 | 0.02 / 0.00 |
| `disk` | 364 [357–369] | 0.93 | **19.5** / 10.1 | misses the time bar on asks | 561 [178–608] | 1.39 | **26.1** / 13.4 |
| `today` | 2 748 [2 687–2 866] | 1 | — | reported | 2 226 [155–2 288] | 1 | — |

Every round of every arm on Chromium filled, and every frame was exact by both checks. On Firefox, `transfer` and
`transfer-k` have six rounds, not seven (below). Both engines' `transfer` arms qualify on the time bar and
miss only on memory.

* **`disk` misses only because the time bar holds on each path**, amended before any data, above. Its asks during
  the fill take a median 19.5 ms (10.2–29.5) against a bar of 16.7. Its steps after the fill take 10.1. Pooled, the
  six times have a median of 11.1 ms, which would have passed, so the reading is said here. The doc's own words, "an
  arm's median asked-frame time", give a miss too. The asks run while three decoders hold the CPU; the steps run on a
  quiet host. M1's 22.3 ms (R / n) and this cell's 19.5 sit 13 % apart.
* **`ring` waits for a slot 71 times a fill**, every frame past the ring's nine, against "slot waits near zero with
  OPFS" (predicted, pre-registration). That prediction was wrong for this build: the lab's window is the whole ring, so a
  slot frees only when the ring runs dry. It costs no fill time (1.01 × `today`).
* **Firefox does not bound `today`**: 2 226 MiB against the 0.6–1.2 GiB predicted from the sources' collection
  triggers. The source reading in *What each engine's collector sees* does not hold for this page on Firefox 159;
  why is not traced.
* **The other predictions:** `ring` on Chromium, 530–600, holds at 580. `disk` on Chromium holds at 364 inside the
  pre-registered 300–370, but not the corrected 301–329. `transfer` misses on both engines, the case the rule had
  left open.

**Firefox's fills that never start.** Five of the 40 runs in Firefox's `m5` stopped at the start and received no frame
in 120 s, with the CPU idle: `ring` and `disk` in round 1, `ring′` in round 4, `today` and `ring′` in round 5. The
same happened to one run in `m5-busy`. `today` is the product's own page, which said "decoders: none yet": so the
fault sits beneath the lab's arms, in the downloader with its nested decoders or in Firefox's WebTransport dial.
~~Which, is not traced: the page logs nothing before its first frame.~~ Chromium never did this, in its 70 timed runs.
*Corrected 2026-10-30: traced, and it was the rig's driver* (*Firefox's start fault, found*, below).

Firefox also twice failed to start a WebDriver BiDi session in 60 s, which killed the cell. *Rig changes during the
run, which change no measurement:* each BiDi call fails in 60 s instead of hanging, a browser that does not start
is started once more, and `--first-round` resumes a cell in its order. Firefox's `m5` resumed at round 3, after the
first hang held for 52 min, and at round 6. `m5-busy` resumed at round 5. Rounds 5 of `m5` and 4 of `m5-busy` kept
the arms run before the cell died, so `transfer` and `transfer-k` have six Firefox rounds, not seven.

**Firefox, with the runs that never received a frame set aside.** This is descriptive, not the rule:
`summary.py --set-aside-start-hangs`. The A/A becomes 39 MiB and 1.02, not VOID. The bar becomes 882 MiB, from
`disk`'s 562. Still no arm qualifies on Firefox:

* Every arm misses the fill-time bar, at 1.37–1.75 × `today`.
* `ring` meets the memory bar (822 [798–877] against 882) and the time bar.
* `disk` also misses the time bar on asks (26.1 ms).

Read that way, the rule says *none: choice 2 returns to the owner*.

The fill bar compares different ends. `today`'s fill ends at its last frame delivered, ahead of its store's writes,
while each arm writes a frame before posting it. When `today`'s fill ended, 68–75 of 80 frames were on disk on
Chromium and 50–54 on Firefox. Firefox's page cache had grown 1 394 MiB for `today` against ~2 000 for the arms.
The rig's wall time to `today`'s last write on Firefox, page load included, was 9.5–10.9 s, about the arms'
fills (8.0–9.9 s). On Chromium the writes keep
up and the bar compares like with like; on Firefox they do not. The bar is pre-registered, so it is reported as run;
how much of Firefox's miss is that gap is not measured.

**`m5-busy`**, the view held 200 ms a frame:

| arm | Chromium growth | most waiting | Firefox growth | most waiting |
| --- | --- | --- | --- | --- |
| `ring`, `ring′` (A/A) | 571, 577: 4 MiB apart, fill 1.00 | 5–6 | 778, 808: 30 MiB apart, fill 0.99 | 5–6 |
| `transfer` | 1 722 | 40 | 1 835 | 46.5 |
| `transfer-k` | 854 | 6 = K | 1 030 | 6 = K |

Neither engine's busy cell is VOID. Credits hold the port at K exactly, and halve `transfer`'s growth on Chromium and
cut it 44 % on Firefox. Still, `transfer-k` misses the memory bar on both engines (854 against 684; 1 030 against
881). By the rule credits are *not shown needed*: credits are not enough to qualify `transfer`, and neither
`transfer` arm qualifies anyway. K = 6 stands: at full speed `transfer-k` fills in 0.98 × `transfer`'s time on
Chromium, inside 0.90–1.10, so `m5-busy` did not run again at 12.

On Firefox, `ring′` in round 4 stopped at 46 of 80 frames, every one exact and stored, with no error and the CPU idle.
That is either a slot deadlock that only Firefox's timing reaches, or the start fault met mid-stream; which is not
traced. `ring` never stopped on Chromium, in 28 runs. *Corrected 2026-10-30:* still not traced; the re-run below
says whether it recurs without the BiDi driver.

**The host.** Nothing stopped on the 1 536 MiB floor of available memory. The CPU is 0.66–0.80 busy through the main
cell's fills on both engines, and 0.34–0.45 in `m5-busy`. Three decoders on four vCPUs set the main cell's pace, so
its fill times say nothing of a faster decode; the busy cell is paced by the view's hold.

**The harness, checked live.** The review's mutants ran on stub decoders; here each ran once on the live rig (rows in
`m5-smoke/`, at `claude/core-m5@91069eb3`), and every one was caught:

* `slots-never-freed` stalled at 9 frames on both engines, as predicted.
* `fresh-when-dry` took 28 frames outside the ring on Chromium and 29 on Firefox. Firefox's first run of it never
  started (the fault above) and was run again.
* `disk-keeps-frames` held 293 MiB on both engines.
* `credits-ignored`, in `m5-busy` on Chromium, had 34 frames waiting against K = 6.

The fixture `throws-after-slot` held on both engines, with 0 slots lost. Its mutant `throws-slot-kept` was caught on
Chromium, with 1 slot lost; it was not run on Firefox.

**What this decides.** On Chromium, transferred buffers miss the memory bar at full speed, credits or not, and the
ring meets every bar: for the view-worker target, the ring on Chromium. On Firefox nothing is decided, by the rule
or out of it: the cell is VOID, and set aside it qualifies no arm. So the owner decides:

* **Choice 2** (ring or transferred buffers).
* **K.** Credits bound the port exactly; on `transfer` they do not bring memory under the bar.
* **The fix for M2 (#204):** `ring` holds Chromium's fill at 580 MiB, against 2 748 for `today`.

Two things would let the rule decide on Firefox: the start fault found and fixed, and the fill bar's two ends made
the same. Both are changes to the protocol after data, and so a new pre-registration.

**Firefox's start fault, found (2026-10-30).** It was the rig's driver, not the product and not the lab's arms.

* **Where it stops.** Stage marks logged to Firefox's stdout, in four hung starts on the live pages (BiDi-driven, as the
  M5 rig drove), all show the same thing: the downloader's worker entered its second or third `new Worker(...)` for a
  decoder and never returned. Its thread so never took the `dial` message the consumer had already posted, and no
  session reached the server; the decoders already made came up and idled. The marks are in
  [`rows/m5-start/hung-stages.txt`](https://github.com/dary-dc/wt-pacs/tree/91069eb31e8816bcd4460322e38e8f719a5c0c07/lab/opfs-cache/rows/m5-start/hung-stages.txt) (at `claude/core-m5@91069eb3`, as are the rows below).
* **Why, from Gecko's source (Firefox 159, a reading, not stepped through):**
  * A WebDriver BiDi session registers a worker-debugger listener in every content process
    (`remote/shared/messagehandler/RootMessageHandler.sys.mjs`, its constructor; `WebDriverWorkerListenerChild.sys.mjs`).
  * With any listener present, a worker that creates a worker blocks in `WaitForIsDebuggerRegistered` until the main
    thread registers the child (`dom/workers/WorkerDebuggerManager.cpp` 227–250).
  * The main thread ends that wait with `mCondVar.Notify()`, which wakes one waiter (`dom/workers/WorkerPrivate.h`
    303–312, 340–353). The child's own thread is already started by then (`WorkerPrivate.cpp` 3278–3298) and waits on
    the same condition variable for its events (4824–4832). When the one wake-up goes to the child, the parent sleeps
    forever, with the CPU idle.
  * The product never meets this outside automation or a debugger: without a listener the parent does not wait.
    Firefox's DevTools register listeners too, so a developer with them open might. Not tested.
* **Measured.** On a page whose worker starts 300 workers one after another
  ([`test/nested-workers.html`](../../../lab/opfs-cache/test/nested-workers.html)), 10 rounds interleaved: under BiDi every
  round hung, after 3–273 starts; under Marionette every round reached 300, in 1.8–3.6 s
  ([`rows/m5-start/nested-workers.jsonl`](https://github.com/dary-dc/wt-pacs/tree/91069eb31e8816bcd4460322e38e8f719a5c0c07/lab/opfs-cache/rows/m5-start/nested-workers.jsonl)). The rule, fixed
  before the rows: Marionette cleared if all its rounds reach 300 and BiDi hangs in ≥ 8 of 10. A first such run was
  discarded whole: a mutant test put the BiDi driver in place under it for a moment, and one of its Marionette rounds
  stopped at 83 ([`nested-workers-discarded.jsonl`](https://github.com/dary-dc/wt-pacs/tree/91069eb31e8816bcd4460322e38e8f719a5c0c07/lab/opfs-cache/rows/m5-start/nested-workers-discarded.jsonl)).
  On the live pages themselves, 50 starts each, BiDi hung 2 and a browser with no driver at all 0
  ([`live-pages.jsonl`](https://github.com/dary-dc/wt-pacs/tree/91069eb31e8816bcd4460322e38e8f719a5c0c07/lab/opfs-cache/rows/m5-start/live-pages.jsonl)); the rule set for those (BiDi ≥ 3)
  was not met, so they alone decide nothing.
* **The fix.** The rigs drive Firefox over Marionette, which registers no listener
  ([`browser.mjs`](../../../lab/opfs-cache/browser.mjs)); `lab/opfs-arms` (at `0920153d`) shares the driver.
  [`browser.test.mjs`](../../../lab/opfs-cache/browser.test.mjs) checks its framing and, with `FIREFOX_PATH`, the 300 nested
  workers; the gate runs it. Both mutants were caught: framing that counts characters, not bytes, and the driver put
  back on BiDi (stopped at 3 of 300).

**Firefox's fill, ×1.41 of `today`: where the time goes.** One `ring` and one `today` fill per engine, twice, on the
M5 run's code with per-frame stage marks added and no driver at all (the browser opened on the page's URL, its console
read). The marks, the patch and the reader are in [`rows/m5-profile/`](https://github.com/dary-dc/wt-pacs/tree/91069eb31e8816bcd4460322e38e8f719a5c0c07/lab/opfs-cache/rows/m5-profile), at `claude/core-m5@91069eb3`, not in this tree. Two
fills an arm: indicative, not a measurement by the protocol.

| fill | decoders' first decode → last post | decode | samples into place¹ | OPFS write in the decoder | the store's writes |
| --- | --- | --- | --- | --- | --- |
| Firefox `ring` | 12.0 s, 9.1 s | 13.7 s, 14.8 s | 2.4 s, 2.6 s | **18.6 s, 8.9 s** (median 186, 38 ms a frame) | — |
| Firefox `today` | 7.9 s, 9.2 s | 17.3 s, 18.3 s | 5.1 s, 7.9 s | — | 10.8 s, 11.8 s; the last ends 11.9 s, 13.4 s after the first decode |
| Chromium `ring` | 9.9 s, 8.2 s | 14.4 s, 13.9 s | 4.6 s, 4.7 s | 9.4 s, 5.0 s (median 127, 31 ms) | — |
| Chromium `today` | 8.3 s, 8.6 s | 17.6 s, 16.8 s | 6.4 s, 7.5 s | — | 8.7 s, 7.7 s; the last ends 10.8 s, 9.7 s after |

Sums are over the three decoders' frames. ¹ `ring`: the slot taken, the copy and the range pass; `today`: the new
buffer, the copy and the range pass. Hashing is 0.6–0.9 s in every fill; posting nothing.

* **It is the rig, not the ring.** The ring's own work, a slot taken and the samples copied in, is 0.7 s over a whole
  Firefox fill, less than `today`'s own allocation and copy. What `today`'s decoders never do is the arms' OPFS write
  before posting, which every arm does (`disk`, with no ring, reads ×1.39 too). On Firefox that write is the slowest
  and most variable step: 38–186 ms a frame, against 31–127 on Chromium.
* **And the bar compares different ends.** `today` defers the same writes to its store worker, which on Firefox
  finishes them 11.9–13.4 s after the first decode: after the ring's last post (9.1–12.0 s). Measured to the last
  frame on disk, the ring is not slower than `today` in these four fills. That is the gap *M5, run* already named;
  closing it is a change to the protocol, and so a new pre-registration.

**Firefox, run again 2026-10-30, with the driver fixed.** The same protocol, rule and bars, run from the M5 run's
own code (its arms, its `today` with #212's store, its server build) with only the driver swapped to Marionette, so
both engines' rows come from the same build. Rows: [`rows/m5-rerun/`](https://github.com/dary-dc/wt-pacs/tree/91069eb31e8816bcd4460322e38e8f719a5c0c07/lab/opfs-cache/rows/m5-rerun), at `claude/core-m5@91069eb3`, not in this tree, beside
a copy of Chromium's, so `python3 lab/opfs-cache/summary.py lab/opfs-cache/rows/m5-rerun` there applies the rule over both
engines. The first run's VOID rows in `rows/m5/` stand as run.

* **Not VOID now.** All 42 runs of `m5` and all 28 of `m5-busy` filled, every frame exact by both checks: no start
  hang, and `ring′`'s stall at 46 frames did not recur (so it was most likely the same fault; not shown). The A/A is
  22 MiB and 1.01 (`m5`), 24 MiB and 1.00 (`m5-busy`).

| arm | Firefox growth, median [range] | fill / `today` | in hand, ask / step (ms) | Firefox |
| --- | --- | --- | --- | --- |
| bar | `disk` + 320 = **862 MiB** | ≤ 1.10 | `ring`'s + 16.7 | |
| `ring` | 828 [790–850] | **1.30** | 0.04 / 0.04 | memory, checks and time bars met; **misses the fill bar** |
| `ring′` | 810 [756–841] | 1.33 | 0.02 / 0.02 | A/A |
| `transfer` | 1 061 [982–1 175] | 1.50 | 0.02 / 0.00 | misses the memory and fill bars |
| `transfer-k` | 1 078 [957–1 168] | 1.57 | 0.02 / 0.00 | misses the memory and fill bars |
| `disk` | 542 [528–584] | 1.27 | **29.1** / 16.1 | misses the fill bar and the time bar on asks |
| `today` | 2 351 [2 202–2 646] | 1 | — | reported |

* **`m5-busy` on Firefox:** `transfer` 1 588 MiB with up to 36 waiting, `transfer-k` 986 MiB with at most 5 (K = 6):
  credits *not shown needed*, as on Chromium; `ring` 823, `ring′` 790.
* **The verdict, by the rule as written: none qualifies on Firefox, so none on both engines: choice 2 returns to the
  owner.** Chromium's verdict stands: `ring`. On Firefox `ring` meets every bar but the fill time, and the fill bar
  is the one *M5, run* and the profile above show comparing different ends: `today`'s fill ended with 42–52 of 80
  frames on disk, its page cache up 1 202 MiB against ~2 070 for the arms.
* **Every Firefox fill was slower than in the first run** (`ring` 9.8 s against 8.4, `today` 7.5 against 5.8,
  medians); the two runs were not interleaved, so the driver and the host are not told apart, and nothing here rests
  on the absolute times. The ratio to `today`, which is interleaved, fell from 1.41 to 1.30.
* **What would let the rule choose:** the fill bar measured to the last frame on disk in every arm, `today` included.
  That is a change to the protocol after data, and so a new pre-registration; read that way, the four profiled fills
  put `ring` at or under `today` on Firefox.
* *Corrected 2026-11-03:* done (*M5's fill bar, amended*, and *M5 under the amended bar*, below). Measured to the last
  frame on disk, `ring` qualifies on Firefox and on Chromium, and the rule chooses `ring`. The verdict above stands
  as the verdict of the bar it was run under.

**M5's fill bar, amended 2026-11-02, before any data.** *(Folded 2026-11-14 from `claude/core-m5b:docs/adr/frame-path.md`, 38765097 and fba512c5, with the run below
 and the build proposed under* What building it into the core would change*.)* The bar above compares different ends: the arms write each
frame before posting it, so their fill ends after its last write; `today`'s ends at its last frame delivered, with its
store's writes still to come. The amendment changes that one measurement and nothing else.

* **The fill's time** is from navigation (the page's time origin) to the **last frame written to disk**: the latest end
  of a frame's write, stamped in the thread that writes it as its write returns, less the page's time origin. In the
  arms that thread is the decoder, after its sync handle's `write`; in `today` it is the store worker, after the
  frame's write and its record. Each page keeps the latest stamp as `lastWrittenAt`, and the rig reads that one value
  once the page shows all 80 frames on disk. Every arm is read the same way, `today` included.
* **A fill with fewer than 80 frames on disk has no fill time and is not complete**, `today` included; before, `today`
  was complete without its writes.
* **The A/A's time** is `ring′`/`ring` on the same fill time. Its thresholds, and VOID, are unchanged.
* **Every other bar is unchanged:** every frame exact by both checks; growth ≤ the median `disk` growth on that engine
  \+ 320 MiB; `ring` with no frame outside the ring, `disk` holding nothing, `transfer-k` never more than K waiting; the
  median ask and the median step each within `ring`'s + 16.7 ms; the median fill time ≤ 1.10 × `today`'s. The rule is
  the same: the simplest arm that qualifies on both engines (`disk`, `transfer`, `transfer-k`, `ring`), else choice 2
  returns to the owner. `m5-busy` rules credits as before.
* **The stamp's own check.** In every complete row the rig's own poll must see the 80th frame on disk 0–500 ms after
  the stamp: one 100 ms poll and one call into the page. A row outside that is not complete. The mutant,
  `written-at-delivery`, stamps `today` at the page's delivery instead of at the write. It is predicted to be caught on
  both engines, because the profile's writes trailed the last delivery by 1.1–2.5 s on Chromium and 2.7–5.5 s on Firefox.
* **What the rig changes.** `today`'s status line now refreshes on each write. Before, it froze at the last delivery,
  which is why `today`'s rows read 42–52 frames on disk. The stamps are the rig's stand-ins (`written-at` in the
  product's store, `written-at-page` in its page), so no product file and no default changes.
* **How it runs.** Both engines, `m5` then `m5-busy`, 7 rounds each, arms in `lab/order.mjs`'s order. The engines
  alternate round by round, and the engine that goes first alternates too, so the host's drift falls on both. The
  tree is the M5 run's own (`claude/frame-memory-m5-run@1a90eb9`, whose `today` carries #212's store), with this
  branch's `lab/opfs-cache/` rig and the decoders checked against `manifest.sha256`. Chromium is Chrome for Testing
  153.0.8010.12 headless, as M5. Firefox is Playwright 1.63's, **155.0, not M5's 159.0**, headed on Xvfb and driven over Marionette. So these
  Firefox rows are compared among themselves, not with M5's.
* **Where the host saturates.** The 4-vCPU host is 0.66–0.80 busy through a fill, with three decoders. Its fill times
  so say nothing of a faster decode, and nothing is claimed past this host. A fill that takes the host under
  1 536 MiB available stops and is recorded as saturated.

**Predicted, before the data.** The rerun's fill ratios to `today` were 1.30 for `ring`, 1.27 for `disk` and 1.50–1.57
for the two `transfer` arms on Firefox, and 0.93–1.02 on Chromium. The amended bar adds `today`'s trailing writes to
its time. Each arm's writes come before its posts, so the arms' times grow only by the page's own start, which every
arm shares.

| arm | Chromium, amended | Firefox, amended |
| --- | --- | --- |
| `ring` | fill ≈ 0.85–0.95 × `today`, the writes trailing 1.1–2.5 s. **Qualifies**, as before | fill ≈ 0.80–0.95 × `today`, the writes trailing 2.7–5.5 s. Memory 790–850 against a bar of 862 (rerun), the closest bar. **Qualifies** |
| `transfer`, `transfer-k` | memory bar missed, as before: **miss** | memory bar missed, as before: **miss** |
| `disk` | asks 19.5 ms against `ring`'s + 16.7: **misses** the time bar, as before | asks 29.1 ms: **misses** the time bar, as before |
| `today` | reported | reported |

So the rule is predicted to choose **`ring` on both engines**. The prediction fails if `ring` misses on Firefox,
whether on the fill bar or on the memory bar, where its rerun range ended 12 MiB under it.

**M5 under the amended bar, run 2026-11-02 to 11-03.** The rows are
[`rows/m5-disk-bar/`](https://github.com/dary-dc/wt-pacs/tree/2f8f63ebcef0deab2f9d95773ed80a9930499a95/lab/opfs-cache/rows/m5-disk-bar), with the smoke
rows beside them in `m5-disk-bar-smoke/`, at `claude/core-m5b@2f8f63eb`. `python3 lab/opfs-cache/summary.py
lab/opfs-cache/rows/m5-disk-bar` prints every number below. Each cell ran 7 rounds per engine, and every round of
every arm filled with all 80 frames exact by both checks. The decoders matched `manifest.sha256`.

* **The verdict, by the rule as amended: `ring`, on both engines.** It is the only arm that qualifies on either.
  Neither cell is VOID. The A/A differs by 4 MiB with `ring′` at 0.96 × `ring`'s time on Chromium, and by 30 MiB at
  0.98 on Firefox.
* **On Firefox, the amendment alone turned the verdict.** Read by the struck bar, the same rows put `ring` at 1.23 ×
  `today`, a miss. Read to the last frame on disk, `ring` is at 0.85. `today`'s writes ended a median 3.5 s after its last
  delivery (11.09 s against 7.57 s).
* **As predicted for every arm but one figure.** Chromium's `ring` came in at 0.96 × `today`, just over the predicted
  0.85–0.95. `today`'s writes there trailed by 0.6 s, not the profile's 1.1–2.5 s.

| arm | Chromium growth, median [range] | fill to disk / `today` | ask / step (ms) | Chromium | Firefox growth, median [range] | fill to disk / `today` | ask / step (ms) | Firefox |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| bar | `disk` + 320 = **681 MiB** | ≤ 1.10 | `ring`'s + 16.7 | | `disk` + 320 = **760 MiB** | ≤ 1.10 | `ring`'s + 16.7 | |
| `ring` | 576 [571–580] | 0.96 | 0.03 / 0.03 | **qualifies** | 702 [673–710] | 0.85 | 0.04 / 0.06 | **qualifies** |
| `ring′` | 574 [567–582] | 0.94 | 0.03 / 0.03 | A/A | 699 [670–708] | 0.83 | 0.04 / 0.04 | A/A |
| `transfer` | 881 [847–942] | 1.00 | 0.02 / 0.01 | misses the memory bar | 926 [846–1 078] | 1.02 | 0.04 / 0.02 | misses the memory bar |
| `transfer-k` | 961 [870–1 018] | 0.96 | 0.02 / 0.01 | misses the memory bar | 971 [866–1 046] | 1.06 | 0.04 / 0.00 | misses the memory bar |
| `disk` | 361 [353–371] | 0.88 | **18.7** / 12.0 | misses the time bar on asks | 440 [429–450] | 0.85 | **29.8** / 17.2 | misses the time bar on asks |
| `today` | 2 791 [2 688–3 240] | 1 | — | reported | 2 331 [2 060–2 467] | 1 | — | reported |

The medians of the fill to disk are 8.78 s (`ring`) against 9.35 s (`today`) on Chromium, and 9.77 s against 11.09 s
on Firefox.

* **The stamp's check did not separate cleanly.** It flagged one real row: Firefox `transfer-k` in round 4, whose
  80th frame the rig's poll saw 569 ms after the stamp, over the 500 ms bound. That row is counted incomplete, and its
  arm misses on memory anyway. Over the other 83 rows the lag was 5–135 ms on Chromium and 48–368 ms on Firefox, all in
  the two `transfer` arms above 200 ms. The smoke mutant was caught at 529 ms on Chromium, where `today`'s writes
  trailed only 0.66 s, and at 1 324 ms on Firefox. The Chromium mutant's lag is under that one real row's, so the bound
  sorts the two only by where each falls. It would not catch a stamp off by less than about half a second. No row the
  verdict rests on is near the bound: every `ring`, `ring′` and `today` lag was under 200 ms.
* **Firefox is 155.0 here, not M5's 159.0.** Its floor (`disk`, 440 MiB) sits 102 MiB under the rerun's, and with it the bar.
  `ring`'s largest round, 710 MiB, is 50 MiB under this bar. Against the rerun's 862 MiB bar, 159.0's `ring` had 12 MiB to spare.
  Whether 159.0 under the amended bar also qualifies `ring` is not measured.
* **Where the host saturates.** The CPU was 0.77–0.91 busy through Chromium's fills and 0.65–0.80 through Firefox's.
  So Chromium's fills ran close to this host's limit, above the 0.66–0.80 the amendment quoted from M5. Nothing stopped
  on the memory floor. The ratios hold for three decoders on four vCPUs, and nothing here speaks to a faster host.

**`m5-busy` under the amended bar** (the view held 200 ms a frame):

| arm | Chromium growth | most waiting | Firefox growth | most waiting |
| --- | --- | --- | --- | --- |
| `ring`, `ring′` (A/A) | 571, 577: 4 MiB apart, fill 1.01 | — | 693, 701: 17 MiB apart, fill 0.98 | — |
| `transfer` | 1 575 | 37 (24–41) | 1 550 | 39 (24–41) |
| `transfer-k` | 848 | 5 | 966 | 5–6 (K = 6) |

Neither busy cell is VOID. Credits hold the port at K or under and roughly halve `transfer`'s growth. Still,
`transfer-k` misses the memory bar on both engines (848 against 681; 966 against 760). So credits are **not shown
needed** on either engine, as before. All 56 busy fills were complete and exact. The CPU was 0.36–0.62 busy, so the
view's hold set the pace, not the host.

* **In this cell the stamp's check reads the wrong thing, by construction.** The rig's poll counts frames as the view
  receives them, and the busy view receives each frame up to K × 200 ms after its decoder wrote it. So the poll
  trails the stamp by 0.2–0.8 s for `ring` and by 5–9 s for `transfer`, and `summary.py` counts 4 of `ring`'s 7 rounds
  complete on each engine, and 1 of `ring′`'s on Firefox. The busy rule reads only growth and frames waiting, and the
  A/A reads growth and the fill time, so its verdict does not touch completeness. Not foreseen in the amendment: the 0–500 ms
  bound fits a view that takes frames as they come, which `m5-busy` is not.
* Chromium's busy round 5 was cut by a container restart after two of its four arms. Those two rows are kept, unread,
  in `m5-busy-interrupted.jsonl`, and the round was run again whole.

**How the ring works**, in plain words, as M5 built it in the lab: [`arms-slots.js`](https://github.com/dary-dc/wt-pacs/tree/0920153d2a44916c6832a9d8dd0befabc0923681/lab/opfs-cache/arms-slots.js)
(the table), [`arms-decoder.js`](https://github.com/dary-dc/wt-pacs/tree/0920153d2a44916c6832a9d8dd0befabc0923681/lab/opfs-cache/arms-decoder.js) (who takes a slot),
[`arms-view.js`](https://github.com/dary-dc/wt-pacs/tree/0920153d2a44916c6832a9d8dd0befabc0923681/lab/opfs-cache/arms-view.js) (who frees one).

* **The slots.** At the fill's start the view worker carves one `SharedArrayBuffer` into as many frame-sized slots as
  the 256 MiB budget holds: 9 for a 3328×4096 frame (234 MiB). Beside it sits a small table, shared too: per slot a
  state (*free*, *decoding*, *held*) and a take count, and one count of frees. The view and the three decoders all see
  both. No other memory is ever allocated for samples.
* **Who takes a slot.** A decoder, once its decode ends: it walks the table and claims the first free slot with one
  `compareExchange` (*free* → *decoding*), so two decoders cannot claim the same one. It copies the samples in, checks
  them, writes the frame to OPFS, and posts the view the slot's number, not the samples. The view marks the slot
  *held*. The view also takes a slot to read a frame back from disk when it wants one it no longer holds.
* **Who frees one.** Only the view, when it lets a frame go: the one farthest from the frame being looked at. It sets
  the slot *free*, adds one to the free count and wakes any decoder waiting on it. A decoder that fails after taking a
  slot frees it itself (the `throws-after-slot` fixture checks this). Each take adds one to the slot's take count, so
  the view can tell that a slot under a frame it holds was reused since, and read that frame from disk instead.
* **What bounds memory.** The ring is all there is. The samples can never exceed the 234 MiB carved at the start,
  however fast the wire or the decoders, and however slow the view. A message carries a slot number, so nothing grows
  in the ports between threads. That is what M5 measured: 580 MiB on Chromium against 2 748 MiB for `today`, which
  holds a fresh shared buffer per frame that V8 counts as 0 bytes, so it never collects them in time (M2).
* **When the slots run dry.** A decoder that finds no free slot tells the view (a `BroadcastChannel` message, "dry"),
  then sleeps on the free count (`Atomics.wait`, a second at a time). The view lets its farthest frame go, which frees a
  slot and wakes the decoder. So a slow view slows the decoders, and they stop taking frames off the wire: the ring
  is its own backpressure. In M5 it ran dry for every frame past the ninth, about 71 times a fill, because the lab's
  window is the whole ring. That cost no fill time on Chromium (1.01 × `today`). A view that never frees stalls the
  fill at 9 frames: the `slots-never-freed` mutant.
* **What credits K add.** Credits belong to the downloader. It hands a decoder a frame only while fewer than K frames
  are decoded but not yet taken by the view; K = 6 here (3 decoders × 2). With the ring they add nothing: a dry ring
  already stops the decoders, and no message carries samples. In `m5-busy` (the view held 200 ms a frame) the ring's
  port never held more than 5–6 frames, with no credits at all. Credits matter only where each message carries a
  frame's samples, as with `transfer`: there K held the port at exactly 6 and roughly halved the growth, still over
  the bar.
* **What building it into the core would change.** The core's frame store (`client/view/store.js`) keeps frames in a
  `Map` and lets a frame go by dropping it, leaving the memory to the collector. Its decoders allocate a fresh buffer
  per frame (`client/decode/frame-buffer.js`). With a ring:
  * The store would own the slots and the table, sized from its budget. Letting a frame go would mean freeing its slot.
  * The decoders would take their table at `init` and claim a slot instead of allocating.
  * The store's eviction would also answer a dry ring.
  * Every holder of a frame's samples, the paint above all, would check the slot's take count, or copy, before using
    it. A slot is only valid until it is reused.
  * The decoder's wait on a dry ring would block its thread. The lab accepts that (the decoder has nothing else to
    do), the Target says no thread blocks, so the product would need an `Atomics.waitAsync` or a message instead.
  * A series whose frames differ in size, or a second viewport, would need the ring re-carved or a ring each.
  * Cross-origin isolation stays required: the ring is a `SharedArrayBuffer`. `transfer` would not need it.
  * Credits K would stay off on this path.

  None of this is built. M5 decides only which frame memory bounds a fill. Building the ring in is a change to the
  core's frame store and decoders, proposed for review first.

  *Proposed for the owner, 2026-11-03, now that `ring` qualifies on both engines under the amended bar (above).
  Not built: the change is structural.* The steps, each behind the setting `opts.pixels` with a new value `ring`, so
  that `shared` stays the default until the owner flips it:

  1. **The ring, owned by the store.** `client/view/store.js` carves one `SharedArrayBuffer` at the first frame's
     shape: ⌊budget bytes / frame bytes⌋ slots, and the slot table beside it, taken from `arms-slots.js` into
     `client/view/`. The store's budget counts frames today (`#frames.size`), so it is restated in bytes, the unit the
     ring is cut in. Letting a frame go frees its slot.
  2. **The decoders claim, not allocate.** `frameBuffer` (`client/decode/frame-buffer.js`) becomes a claim on the
     table, handed over at the decoders' `init`. Claims happen in `htj2k.js` and `av1-frame.js` once a decode ends,
     with the copy into the slot as M5 built it. A decoder that fails after its claim frees the slot (the
     `throws-after-slot` fixture, carried as a test). An AV1 preview layer stays a buffer of its own, outside the ring.
  3. **A dry ring without a blocked thread.** The decoder tells the store over its port and waits on
     `Atomics.waitAsync`, or for the store's reply, never on `Atomics.wait`. The store answers by evicting its
     farthest frame. That is the one behaviour the lab's version does not have, and it wants its own test and mutant
     (`slots-never-freed` as the stall).
  4. **A slot used only while its take count holds.** The paint's upload and the cache's write read a slot in the
     view worker. Each compares the take count before and after, and drops and re-asks on a change: two
     `Atomics.load`s a frame.
  5. **Only one frame shape.** One series of one shape is on screen, as today. A second shape, or a second
     viewport, re-carves only with every slot free, or refuses `ring` and stays on `shared`. That is not designed here.
  6. **Kept as it is:** cross-origin isolation, which the core already needs; credits off on this path, since M5's
     `m5-busy` shows the ring's port bounded without them.
  7. **Before the default flips:** the core's own fill, `?view=worker` with `opts.pixels=ring` against `shared`,
     interleaved, on both engines, with this section's memory bar, its amended fill bar, and exactness by both checks.
     M5 measured the lab's stand-in view, not the core.

## Reusing a let-go frame's buffer (2026-12-26)

**Status:** theory and a reading of sources; nothing built, nothing run. Written 2026-12-26 from the measurement on
`claude/copies-socket-to-screen` (`docs/app/evidence/copies-socket-to-screen.md`, PR 931, run at `922998be9`: one
ubuntu-24.04 runner, headless Chromium 141 on SwiftShader, `dbts_a1`, 5 rounds, 280 frames; ratios only, never a
phone's). There, the decoder's fresh frame buffer (`frameBuffer` in `client/decode/frame-buffer.js`, called by
`htj2k.js:71` and `av1-frame.js:34`) cost 1.205 ms a 4.08 MB frame over a copy into a kept buffer, 11.4 % of the
10.553 ms decode (*measured*). Since then the owner ruled that decoded frames' memory follows the device's free memory
and our own use, never a constant: a ring of a fixed size, (b) or (c) above, is out. The question here: when would
reusing the buffer of a frame already let go help a reader?

### 1. What the 11.4 % is

*Sources, read 2026-12-26 at Chromium tag 141.0.7390.0, WebKit tag WebKit-7626.1.17.10.8, man-pages:*

* Chromium gives V8 its array buffers from gin's allocator, zeroed: `partition_alloc::AllocFlags::kZeroFill |
  partition_alloc::AllocFlags::kReturnNull` (`gin/array_buffer.cc:38-42`).
* PartitionAlloc buckets nothing above about 1 MiB: "The largest bucketed order is 20, storing nearly 1 MiB (983040
  bytes precisely)" (`partition_alloc/bucket_lookup.h:171-172`). Above it the allocation is a mapping of its own,
  `PartitionDirectMap(root, flags, raw_size, slot_span_alignment)`, after which "Memory from PageAllocator is always
  zeroed" and `*is_already_zeroed = true` (`partition_bucket.cc:1306-1312`), so the `memset(object, 0, usable_size)`
  is skipped (`partition_root.h:2239-2240`). On Linux the mapping is `mmap` with `MAP_ANONYMOUS | MAP_PRIVATE`
  (`page_allocator_internals_posix.h:79,101`), whose "contents are initialized to zero" (mmap(2), `MAP_ANONYMOUS`).
  When the last slot of a direct mapping is freed it is unmapped: `PartitionDirectUnmap(this)`
  (`partition_page.cc:204-207`).
* WebKit allocates a zeroed array buffer through `Gigacage::tryZeroedMalloc(Gigacage::Primitive, allocationSize)`
  (`Source/JavaScriptCore/runtime/ArrayBuffer.cpp:205-206`). Whether a 4–17 MB request there is a fresh mapping or
  heap memory zeroed by the allocator was not traced.

*Theory, from those lines:* on Chromium every frame buffer over 983 040 bytes (every fixture's but `usb_cine`'s
262 KB) is a new mapping, about 1 000 pages for `dbts_a1`'s frame. The decoder's copy into it touches each page for
the first time, and each first touch is a fault in which the kernel zeroes a page; the mapping is undone when the
collector frees the buffer, in the view worker that holds it, not on the decode's wait. So the 11.4 % is mostly the
kernel's faults and zeroing, plus the mapping call; the split was not measured. 0.30 ms a MB on that runner
(*derived*) is about what zeroing and faulting a page in costs, which is consistent and proves nothing more. The 1.205 ms
was taken against `copy-kept`, whose one kept buffer is warm in the cache; a handed-back buffer is a frame 15 or more
frames old and cold, so at `dbts_a1`'s 4 MB the 1.205 ms is an upper bound on what a hand-back saves, and at 17 MB both
miss the cache (*theory*).

* **A reused buffer removes** the mapping, the faults and zeroing, the unmapping, and the collector's share: a frame let
  go stops being garbage the collector must find before its memory returns.
* **It only moves, or cannot touch,** the memory of a frame that is kept. A frame held needs its own pages whoever
  hands them out; a ring carved up front, as (c), takes the same faults at each slot's first use. So reuse can act
  only on the frames that replace frames let go.

### 2. When it can help a reader

A buffer can be reused only once its frame has left the store (`client/view/store.js:64`, the farthest from the
current frame past the budget). The budget today is 256 MiB of whole frames (`memoryWindow`,
`client/view/controller.js:81`); the fill decodes at most that many (`#decode = Math.min(decode, budget)`).

| fixture | frames | a decoded frame | the series | held at 256 MiB |
| --- | --: | --: | --: | --: |
| `usb_cine` | 64 | 0.26 MB | 17 MB | all |
| `dbts_a1` | 56 | 4.08 MB | 228 MB | all (65 fit) |
| `dbts_c1` | 69 | 4.91 MB | 339 MB | 54 |
| `dbts_b1` | 50 | 17.04 MB | 852 MB | 15 |

*Derived* from the sizes in `docs/av1/snr-preview.md` (1142×1785, 976×2513, 2560×3328, two bytes a sample) and
`docs/av1/groups.md` (512×512, one byte). What a gesture would gain is scaled from the runner's ratios onto the phone's
*predicted* HTJ2K decode, 18–25 ms (`dbts_a1`), 22–31 (`dbts_c1`) and 78–109 (`dbts_b1`) a decoder at three decoders
([`exact-decode-and-frame-memory-on-a-phone.md`](exact-decode-and-frame-memory-on-a-phone.md) §1, *theory*, not run).
Per frame, the runner spent on the wait 1.385 × the decode with the fresh buffer and 1.271 × without it (the copy out,
the cache's copy, the check and its copies, the rows of PR 931's second-clause table; *derived*). The cache's copy (row 6,
0.478 ms) is taken only for a frame not yet in the cache, so for bytes already on the device the factors are 1.340 and
1.226 (*derived*). Every number in this
table is *derived* on *theory*: the phone's share of the fresh buffer is assumed to be the runner's, which nothing
measures. The lines a reader sees by: 25 slices a second for a scroll ([`scroll-rate-and-skipping.md`](scroll-rate-and-skipping.md),
IHE's "at least 25 frames per second" and the one measured rate, 25–30), and 100 ms where a response stops feeling
instant (`../design.md` §Decided).

| gesture | frames let go? | what sets the pace | today → with reuse, on a phone | seen? |
| --- | --- | --- | --- | --- |
| the opening fill | no: every frame decoded is kept, up to the window | the link: `dbts_a1`'s exact series is 5.3 s at 103 Mbit/s and 1.8 s at 309 ([`../../transport/link-conditions.md`](../../transport/link-conditions.md) p50 and p90, cellular), against a decode floor of 0.47–0.65 s | unchanged: no buffer to reuse | no, on every fixture |
| scroll inside the window | no decode | the paint | unchanged | no |
| scroll past the window, first pass, below ~430 Mbit/s (cellular p50–p90 world, 103–309; Wi-Fi p50, 218 world, 387 US) | yes, one a step | the link: `dbts_b1`'s 2.15 MB a coded frame is 167 ms at 103 Mbit/s, 56 ms at 309, 79 ms at 218, 44 ms at 387, against 36–50 ms of decode a frame (three decoders); at 387 the decode sets the pace in part, but the link caps the scroll at 22.5 slices a second | unchanged under 344 Mbit/s; at 387, 19.9–22.5 → 21.7–22.5 | no: under 25 slices a second either way |
| scroll past the window, first pass, from ~430 Mbit/s (Wi-Fi p90, 468 world, 474 Europe, 618 US; US cellular p90, 625) | yes, one a step | the decode: the same frame is 37 ms at 468, 28 ms at 618 and 625 | `dbts_b1`: 20–28 → 22–30 slices a second, capped at 27.2 at 468; `dbts_c1`, whose coded frame is at most 2.15 MB: over 27 either way, the link or its 70–99 → 76–107 setting it | `dbts_b1` only, in the same band as the next row: today's rate 22.9–25 |
| scroll past the window over frames already here (the disk cache, or *wider* and *whole series*' keep) | yes, one a step | the decode | `dbts_b1`: 20.5–28.7 → 22.4–31.4 slices a second; `dbts_c1`: 72–102 → 79–111; `dbts_a1` and `usb_cine` never let a frame go | `dbts_b1` only, and only if today's rate falls in the ~2 slices a second below 25 that reuse lifts over it; elsewhere both sides of 25 alike |
| a jump to a frame not held, its bytes here | yes, one | one decode | `dbts_b1`: 105–146 → 96–134 ms; `dbts_c1`: 29–42 → 27–38 | barely: `dbts_b1` crosses 100 ms only for a decode under 82 ms, the band's lowest 12 %, where 105 ms becomes 96 (a jump is a common gesture, so the reopening cell below names it too); `dbts_c1` under 100 ms either way |
| the next series of the same frame size | the whole last series, at teardown | the link at first open; the decode when reopened from the disk | a reopened `dbts_a1`: about 38–53 ms off a 0.45–0.63 s decode-bound fill, and only if the decoders outlived the series | no: under 100 ms, and a hand-back across series is more code |

So in theory one gesture could show it: scrolling a `dbts_b1`-sized series (17 MB frames, a window of 15) past its
window on a phone, over frames already on the device, or on a first pass where the link brings a frame faster than it
decodes, from about 430 Mbit/s (25 frames of 2.15 MB a second, *derived*): the p90 of a phone's Wi-Fi tests and of
US cellular in `link-conditions.md`, Ookla's multi-stream tests, faster than the 27–85 Mbit/s of one stream that page also
gives. There reuse would raise the scroll by about 9 % (12.4 ms of 146–151 a decoder at the slow end), and a reader
would notice only if that carried the scroll over 25 slices a second; the predicted band is 20–29 and reuse crosses
the line in about a quarter of it (22.9–25, 26 %, on either gesture; *derived*). Every input to that is *theory*: the
phone's decode is predicted, its fresh-buffer share assumed. On the three smaller fixtures nothing a reader does shows
it. Apart from what a reader sees: where frames are let go, reuse saves the phone about a tenth of its decoding work
(battery), and keeps a scroll's memory at the window and one frame a decoder, where today the let-go frames wait for
the collector. That memory is C9's question ([`exact-decode-and-frame-memory-on-a-phone.md`](exact-decode-and-frame-memory-on-a-phone.md)),
pre-registered and not run; this page does not answer it.

### 3. The least code that reuses, against (c) and against nothing

*Theory, from the client at `claude/release-v0` 2c2fc1849; not built.*

* **The hand-back.** The store, evicting a frame, posts its buffer, transferred, back on the port the decoder sent it
  on; the decoder keeps at most one spare; `frameBuffer(bytes)` takes the spare when its `byteLength` is `bytes` and
  allocates otherwise. The budget decides how many buffers exist: the store's frames, plus at most one a decoder,
  which is what a decoder holds while it decodes today. A frame let go otherwise (its exact frame takes its place, `store.hold`'s `set`, or `store.drop`) is not handed back: as written it covers eviction only, and an exact frame's 16-bit size rarely matches the view's 8-bit one (2026-12-26). About fifteen lines over `frame-buffer.js`, `decoder.js`,
  `store.js` and `view-worker.js`, and three tests (a let-go buffer is reused, a size mismatch allocates, the frame
  last painted is never handed back), each mutated. WebCodecs' read takes no `frameBuffer` but a fresh `new ArrayBuffer(size)` for `copyTo`
  (`client/decode/av1-webcodecs.js:169`), which takes any buffer of the size, so the spare serves it too, on the route a
  phone takes first for AV1; the lab's `pixels: "shared"` branch would need (c)'s table and is left alone.
* **What stops a buffer being written while it is used.** A transfer detaches the sender's buffer, so once handed
  back, the view worker can no longer read it: a stale read finds the buffer empty and the upload fails; it never paints
  another frame's pixels. The paint uploads synchronously before its first `await` (`client/paint/paint-worker.js:243-262`),
  and the texture keeps the picture, so a frame painted and then let go is safe to hand back; the rule is never
  the frame on screen, nor one queued for its first paint before the GL context is ready
  (`client/view/view-worker.js:50`, `gl.promise.then(draw)`). The exactness check runs in the decoder before the post (`decoder.js:65-67`), on a buffer
  the decoder alone holds. Nothing decoded goes to disk: the cache keeps coded bytes (`client/transport/cache.js`).
* **When the budget shrinks** (it follows the device once the owner's rule is built), the store lets several frames go
  at once; each decoder keeps one and the rest go to the collector, as every let-go frame does today. Reuse never
  holds memory the store gave up.
* **Against (c).** (c) needs a slot table, `Atomics` take counts, a dry ring's wait and a re-carve for a second frame
  size, and fixes the memory by construction, which the owner's rule now forbids. The hand-back needs none of those:
  no decoder ever waits (no spare, a fresh buffer), and the race (c) guards with take counts is excluded by the transfer.
* **Against doing nothing.** No code. The cost is the one gesture above, on the largest frames, if the phone shares
  the runner's ratio.

### Verdict, and what would reopen it

**No change proposed** (*theory*, scope: the four fixtures, the 256 MiB window, the phone's predicted decode, the
runner's ratio, `link-conditions.md`'s multi-stream rates). By the brief's rule, no change is proposed for a gain a
reader would not see in a common gesture; if one is seen, the page names the one cheapest cell on a phone and builds
nothing. The opening fill, every scroll inside the window and every first pass below about 430 Mbit/s are untouched,
and a jump only at the band's lowest edge. A first pass through a `dbts_b1`-sized series is a common gesture, and from
about 430 Mbit/s (a little more than the fastest tenth of a phone's multi-stream Wi-Fi tests worldwide, and of US cellular; to a near server only: one stream to a cloud region measures 27–85 at the country medians, Q75 at most 207, `link-conditions.md`, so a single session there rarely reaches it, *derived*) it is decode-bound like the scroll over frames already here:
there a reader could see the gain, but only if the decode falls in a quarter of a predicted band. So one gain may be
seen in a common gesture, on the largest frames and the fastest links, by theory; the rule's answer is the cell below,
not a change. **The ring of frame slots
is closed**: (b) and (c) are out by the owner's rule, and the hand-back above is the form reuse would take.

*What would reopen it*, one cell on a phone, not queued here (nothing in this queue runs on a phone): PR 931's two
worker arms, `copy-out` and `copy-kept` (`claude/copies-socket-to-screen:lab/copies-socket-to-screen/`, at `922998be9`), at
`dbts_b1`'s 17 MB frame in Chrome on Android (Chromium, the engine §1 traces; an iPhone's Chrome is WebKit, untraced), beside the cached `dbts_b1` decode the phone protocol already times.
If the fresh buffer is over a tenth of that decode and the decode puts the scroll within a tenth of 25 slices a
second, or the jump within a tenth of 100 ms (a cached `dbts_b1` decode under about 82 ms; added 2026-12-26), a fix row for the hand-back follows; otherwise this stays closed. The first pass changes nothing in the cell: the
same decode decides it, and the link's share comes from `link-conditions.md`.

**In plain words, for the owner.** Every time the phone decodes a picture it asks for brand-new memory, and on the
test machine that costs about an eighth of the decoding. Reusing the memory of a picture already thrown away would
save it, but only when a picture is thrown away, and in most of what a reader does none is: a series that fits in
memory is opened and kept whole, and on most connections the network, not the decoding, sets the pace while pictures
arrive. The one place it could matter is a very large tomosynthesis series, whose pictures are 17 MB each, scrolled
on a phone either back and forth once it is on the device or for the first time on a very fast connection (about
430 Mbit/s and up, roughly the fastest tenth of phone speed tests on Wi-Fi, and only to a nearby server: to a distant cloud server one connection rarely gets that fast). The first scroll through a series is something every reader
does, so I had understated it; there the scroll might run about 9 % faster, which a reader would notice only if it
is right at the edge of smooth. That rests on predictions, not phone measurements, so I still propose no change and
close the ring of memory slots. One small measurement on an Android phone would settle it; the change it would lead
to is about fifteen lines. Two costs are left to the memory question on a phone and not counted here: the battery the extra allocations spend, and the thrown-away 17 MB pictures waiting to be cleaned up, memory a phone may close a tab for.

## Options, and what each costs

| option | changes | costs | switch later |
| --- | --- | --- | --- |
| **packed file per series** (choice 3) | one handle, quota failure up front, no index | eviction by series only; one tab per series writes | a format change inside OPFS: drop the cache, refill |
| file per frame (§8.3) | per-frame eviction, several writers | a handle opened per access; quota failure mid-fill | the same |
| window by distance, `Map` (choice 2) | memory bounded by a constant | depends on collection; one constant for every device | the constant is configuration |
| slot ring (choice 2; *closed 2026-12-26*, a constant the owner ruled out: *Reusing a let-go frame's buffer*) | memory fixed by construction | the decoders' hand-off changes | structural |
| the engine's limit, LRU to fit, by series (choice 5; *corrected 2026-10-27*, was "own LRU budget by series: the browser never evicts us") | multi-GB studies held up to each engine's quota; fit tested by `truncate` | the browser may still clear the origin unless persisted | configuration |
| ~~a budget of our own (fixed, or a fraction of `estimate()`)~~ *cut 2026-10-28* (`claude/opfs-multigb` 07ffd873): the row above's choice 5 weighs and rejects it, so it is not a second option | a margin we choose | refuses multi-GB studies or never binds; `estimate()` means three things | configuration |
| without OPFS: drop and re-ask | the tab survives | a second decode of a dropped frame | configuration |
| without OPFS: keep all | no frame decoded twice | today's ceiling, the tab at risk | configuration |

## Questions for the owner

1. **The packed file per series, revising §8.3?** It rests on one size per series, which the ingest enforces.
2. **Without OPFS** (Firefox and Safari private windows, a quota too small): past the window's budget, drop the farthest
   frame and ask for it again, or keep everything as today? Per engine: choice 8.
3. **The window's starting budget:** 256 MiB until D5 says what a phone kills a tab by, or D5 first? *2026-10-27:* the
   owner's reply on budgets concerns the store on disk (choice 5); the window, RAM per tab, stays at 256 MiB.
4. **Eviction across series:** plain LRU inside a budget of ours (proposed), or the size- or link-weighted variant now?
   *Answered 2026-10-27 (choice 5):* no budget of ours; least recently opened first, only when a `truncate` is refused;
   a series open in any tab never.

   *A contradiction for the owner (2026-11-14):* `claude/opfs-multigb` 07ffd873 (2026-10-28, the newer text) rewrites
   question 4's note to "choice 5 proposes no budget of ours, eviction only to fit; still the owner's" and drops
   question 3's "the window, RAM per tab, stays at 256 MiB". This file still prints both as answered. Which is the
   owner's answer is the owner's to confirm.
5. **`persist()`** (§8.5): ask for it on the first series opened, or never? Per engine: choice 8. *2026-10-27:* choice 5
   recommends asking, for multi-GB studies; still the owner's.
6. **A series already whole in OPFS:** dial the session anyway (ready for asks, one handshake), or only on a miss?

## Sources, 2026-10-22

Fetched 2026-10-22 for choice 8 and added to [`frame-path-sources.txt`](sources.txt); source files at §9's
pinned commits, MDN at mdn/content `468fcd1`.

| claim | source |
| --- | --- |
| a grant is a permission; persistent buckets cleared only with the user | storage `storage.bs` 498–508, 573–579, 686–690 |
| Chromium: top level only; cookies; installed; 10 important sites; a refusal not stored | `chrome/browser/storage/persistent_storage_permission_context.cc` 68–79, 88–105, 116–128, 130–156 |
| Chromium: what makes a site important | `chrome/browser/engagement/important_sites_util.cc` 190–194, 341–352 |
| Chromium: eviction skips the persisted default bucket | `storage/browser/quota/quota_database.cc` 642, 663–668 |
| Gecko: private windows refused; the prompt; no gesture | `dom/quota/StorageManager.cpp` 318–329, 651–667; `browser/modules/PermissionUI.sys.mjs` 267–269, 1853–1925 |
| Firefox for Android: the dialog, default ask | `…/feature/sitepermissions/SitePermissionsFeature.kt` 936–945; `mobile/android/fenix/…/utils/Settings.kt` 1873–1876, 1929 |
| WebKit: the grant is ITP's exempt set | `NetworkProcess/storage/NetworkStorageManager.cpp` 914–944; `NetworkProcess/NetworkProcess.cpp` 837–846; `Classifier/ResourceLoadStatisticsStore.cpp` 791–800, 2895–2897; `Classifier/WebResourceLoadStatisticsStore.cpp` 775–781, 1590–1597; `UIProcess/WebsiteData/WebsiteDataStore.cpp` 2091–2101 |
| WebKit: quota eviction spares persisted; clearing all data removes the grant | `NetworkStorageManager.cpp` 566–567, 607, 1474–1476; WebKit blog 14403 |
| user clearing; Firefox's persisted quota; engines' prompting | MDN *Storage quotas and eviction criteria* (`index.md` 44, 50–52, 91, 164); web.dev *Persistent storage* (2020-05-12) |

**Not traced:** Gecko's rule for a third-party frame; Firefox for Android's quota; which installs count on Android
Chrome; ITP in third-party iOS browsers and in-app web views; `SFSafariViewController`.

## Sources, 2026-10-27

Fetched 2026-10-27 for choice 5 at §9's pinned commits and added to [`frame-path-sources.txt`](sources.txt).

| claim | source |
| --- | --- |
| the quota must not follow free space | storage `storage.bs` 543–552 |
| `removeEntry` takes no lock | fs `index.bs` 993–1035 |
| Chromium: `estimate()` reports usage + 10 GiB, static by default | `storage/browser/quota/quota_manager_impl.cc` 136–155, 1170–1200; `quota_features.cc` 38; `content/browser/quota/quota_manager_host.cc` 26–31; `content/browser/storage_partition_impl.cc` 1414–1426 |
| Chromium: the enforced limit, its override, and the eviction round's trigger | `quota_manager_impl.cc` 250–256, 1346–1380, 1670–1683; `quota_settings.cc` 127–141; `quota_features.cc` 18–35; `quota_temporary_storage_evictor.cc` 25, 188–211 |
| Chromium: `truncate` and growing writes ask for quota; the file sized by `ftruncate` | `…/file_system_access_regular_file_delegate.cc` 76–81, 112–123; `base/files/file_posix.cc` 450–456 |
| Gecko: the limits, `estimate()`, eviction skipping persisted and open origins | `dom/quota/ActorsParent.cpp` 1413–1440, 2137–2172, 8377–8390, 8410–8455 |
| Gecko: `truncate` checks quota | `dom/fs/api/FileSystemSyncAccessHandle.cpp` 322–356; `dom/quota/FileStreams.cpp` 27–42, 84–97 |
| WebKit: the reported quota, doubled with usage, capped | `NetworkProcess/storage/OriginQuotaManager.cpp` 34, 175–185; `NetworkStorageManager.cpp` 750–785 |

**Not traced:** each engine's `removeEntry` on a file another tab holds; WebKit's `truncate` at the OS; WebKit's
standard volume capacity; how often a phone's free disk binds before its quota.
