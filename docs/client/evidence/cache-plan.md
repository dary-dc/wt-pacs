# The cache: the plan, theory then empirical

**The question:** which store keeps a reader's frames across a session and across visits, on a phone over lossy
wireless, and does it win as the option or only as the implementation we happened to build? Written 2026-11-14 from
[`cache-options.md`](cache-options.md) (the survey: OPFS leads), [`cache-in-opfs.md`](cache-in-opfs.md) (the store as
built, M1–M4), [`cache-io-thread.md`](cache-io-thread.md) (the writer arms, run: no arm passed) and
[`frame-memory-ownership.md`](frame-memory-ownership.md) (M5, the ring of slots). **Theory and a plan only: nothing
here is built or timed.** Every quote is from those files' pinned sources, verbatim; every number marked *measured* is
theirs, with their fixtures.

## 1 · Why a method, not only a run

The last round compared implementations, and every one lost (cache-io-thread §Arm D, Results). Several losses were the
build's, not the store's:

* **C**, the store worker, failed the shown frame on Chromium at S2 and S3 at 1× because the view thread copied each
  frame out of shared memory before posting it: 9.1–14.4 ms on Chromium, 32.6–47.6 ms on Firefox, *measured*, against
  2–6.8 predicted. The sync handle takes a shared view (`AllowSharedBufferSource`): the copy was the build's.
* **D**, the decoders writing, failed on Firefox at ~50 ms a frame at S1, *measured*: a handle created and closed per
  frame, because one packed file admits one writer. That is D's layout, not OPFS's write.
* **A paint first** wrote on the view thread, which the 2026-10-28 shape now rules out ([`../design.md`](../design.md)
  §Rules: "no write runs on the view worker's thread").
* **The window bounds nothing** with a fresh `SharedArrayBuffer` per frame (M2), whichever store sits behind it: a
  store blamed for that memory is blamed for the decoders' allocation.

So the plan separates **the store** (where bytes live: the option) from **its design** (writer, layout, frame memory,
copies), screens only stores, and gives each survivor its best design before any run.

## 2 · Step 1, the screen: sourced hard constraints only

The constraints, and only these: **an engine refuses it** (one of Chromium, Gecko, WebKit has no such API for a page);
**no re-decoding** (the owner, 2026-10-10: [`../design.md`](../design.md) §Decided, "An OPFS cache for both web
clients, no re-decoding"); **bit-exact** (every frame shown as exact is checked: "The cache stores only frames checked
`true` and re-checks each on read", §Rules); **off the paint's thread** ("Paint first: the frame on screen is painted
before its cache write, and no write runs on the view worker's thread", §Rules).

| candidate | verdict | why, quoted |
| --- | --- | --- |
| **OPFS, sync access handle** | **survives** | in dedicated workers ("`[Exposed=DedicatedWorker]`", fs `index.bs` 426–431), so writable off the view worker; shipped everywhere: "chrome_android": { "version_added": "109" } · "firefox": { "version_added": "111" } · "safari": { "version_added": "15.2" } (browser-compat-data `api/FileSystemSyncAccessHandle.json` 11–27) |
| **OPFS, `createWritable`** | **survives** | "`[Exposed=(Window,Worker), SecureContext, Serializable]`" (fs `index.bs` 426–431); Safari `"version_added": "26"` (`api/FileSystemFileHandle.json`). Its cost on a packed file (below) is a design matter, not a refusal |
| **IndexedDB** | **survives** | in workers, all three engines; it refuses a shared buffer ("If forStorage is true and serialized.[[AgentCluster]] is not null, then throw a "DataCloneError" DOMException.", html `source` 11025–11026), which costs a copy, not the option |
| **Cache Storage** | **survives** | "[SecureContext, Exposed=(Window,Worker)] interface Cache {" (ServiceWorker `index.bs` 1992–1993); its body refuses a shared view ("If the conversion is not to an IDL type associated with the [AllowShared] extended attribute, and IsSharedArrayBuffer(V.[[ViewedArrayBuffer]]) is true, then throw a TypeError.", webidl `index.bs` 9237–9240): a copy, not a refusal |
| Storage Buckets | **out**: engines refuse | "chrome": { "version_added": "122" } · "firefox": { "version_added": false … } · "safari": { "version_added": false } (`api/StorageBucketManager.json` 10–25). Not a store but a partition around one; it could wrap the winner on Chromium later, unweighed |
| The user-picked directory | **out**: engines refuse, and the page's thread | "If \|global\| is not a Window, then throw a "SecurityError" DOMException." · "If \|global\| does not have transient activation, then throw" (file-system-access `index.bs` 146–149, 330–334); Chromium only (`api/Window.json` 7217–7218) |
| Memory only | **out as a cache: re-decodes** | nothing survives the tab, so every reopen fetches and decodes every frame again. **Kept as the control arm** (`none`) in every cell |
| Coded bytes, in any store | **out: re-decodes** | a decode on every reopen ([`cache-options.md`](cache-options.md) §3: "Coded bytes break the owner's rule (no re-decoding, 2026-10-10) on every reopen"). Its deciding number, a phone's cold read + XXH3 of a 17 MB frame against ~45 ms, is still measured (§6, P1): it is what the owner would need to lift the rule |
| A write on the view worker's thread (arm A, either API) | **out: the paint's thread** | §Rules above. A *read* there stays allowed: a miss is painted after its read in every design |

**Four survivors: OPFS-SYNC, OPFS-ASYNC, IDB, CACHESTORAGE**, every one storing decoded samples and re-checking on
read. Nothing else is eliminated here: copies, IPC, WebKit's main-thread hops, quota behaviour are costs to be
designed against and measured, not grounds to drop an option.

## 3 · Step 2, a best-effort design per survivor

CACHE-DESIGN writes one design per survivor in §7 of this file, each from that option's own sources, before anything
is built. **What every design shares**, so that no option pays for another's infrastructure:

* **The same input.** A checked frame in a slot of M5's ring (frame-memory-ownership §How the ring works: one
  `SharedArrayBuffer` carved into budget-sized slots, freed only by the store), handed to the writer by slot number,
  never copied on the view thread. A store that needs non-shared bytes pays that copy itself, in its writer, and it is
  counted as the store's. *M5 measured the ring qualifying on Chromium and missing only its fill bar on Firefox (1.41 ×
  `today`)*: the ring is shared input here, not a candidate; if the protocol finds it binds a cell, it says so for
  every arm alike.
* **The same seam**: `open(series, digests) → present`, `write(i, slot)`, `read(i) → frame or miss`, `evict(series)`,
  `close`. Each arm differs only behind it. The XXH3 re-check, the eviction order (least recently opened first, only
  to make room; never a series open in a tab: cache-in-opfs choice 5) and the failure table (choice 7) sit above the
  seam, once.
* **Its own writer, chosen by its sources**: a store worker, the decoders, or a worker the decoders post to ("one
  writer the decoders post to", named as the arm to add and never run, cache-io-thread §Arm D (1)).

**What each design must answer from its own sources**, and what the earlier work already gives it:

| survivor | must decide | already known (reuse) | changed by a best effort |
| --- | --- | --- | --- |
| **OPFS-SYNC** | writer: store worker posted a slot, or the decoders posting to it; packed file per series (one writer, `truncate` at open) or a file per frame; reads in the view worker or the writer | the store and its rules as built (`client/view/cache.js` (removed 2026-12-01, last at `709c3096`), `frame-file.js`; `client/view/store-worker.js`); M1 reopen ≤ 0.028 × a fetch, M3 eviction holds on Chromium and Firefox, M4 a torn frame caught 4 of 4 (*measured*); sync read 40.1 ms against async 83.4 at S3 (R, Chromium) | C wrote a copy, not the slot: by source no copy is needed ("Read and write take a view of shared memory", cache-in-opfs §4). D opened a handle per frame: a packed file with one writer avoids it |
| **OPFS-ASYNC** | file per frame (a packed file is ruled out by its own cost: "One writable per frame on one series file copies n²/2 frames: 21 GB for `dbts_b1`'s 50 × 17 MB", cache-io-thread *What this rules out*); `keepExistingData` off; who writes; reading by `getFile()` or by a sync handle | B's two copies on the calling thread; Chromium's `.crswap` and move; WebKit's copy at close and "`callOnMainThread(`" for every call (cache-io-thread (a), (b)) | B ran on the view thread on a packed-file-free rig; off it, its copies cost the writer, not the paint |
| **IDB** | value per frame or chunked; `ArrayBuffer` or `Blob`; one transaction per frame or a batch; `durability: "relaxed"` ("Web applications are encouraged to use "relaxed" for ephemeral data such as caches", IndexedDB `index.bs` 940–942); keys (series, index, version); how it answers "does it fit" with no `truncate` | Chromium's Snappy and blob file above 64 KiB, Gecko's file above 1 MiB, WebKit's SQLite column (cache-options §2.1); writers on one store run in turn (`index.bs` 1148) | never built: everything |
| **CACHESTORAGE** | a `Cache` per series (eviction by `caches.delete`), keys as synthetic URLs per frame, the digest in a header; `put` batch; read by `match` then `arrayBuffer()` | a body is `BufferSource`, copied ("Set source to a copy of the bytes held by object.", fetch `fetch.bs` 8256–8257); a batch rolled back on an exception | never built: everything |

Not traced and owed by the design rows, each from its option's sources: whether WebKit's IndexedDB or Cache Storage in
a worker pass through the page's main thread; WebKit's handling of a large IndexedDB value; each engine's Cache
Storage disk path; whether IndexedDB keeps a Firefox private window's data (where OPFS is off:
"`dom.fs.privateBrowsing.enabled` … value: false"). A survivor that works where OPFS does not has an advantage the
verdict must weigh. *Traced 2026-11-14 in §7 (7.3, 7.4, 7.6), each from its engine's source; what is still not traced is listed there.*

## 4 · Steps 3 to 5, and what keeps an option from losing to its build

3. **An advocate per survivor** (CACHE-ADVOCATE-<survivor>), a session that wrote none of the designs: it makes that
   option as good as its sources allow, amends its design in place with each change and its source, and lists every
   implementation disadvantage left. Its fixes go in before the protocol is written.
4. **A protocol written by a session that builds nothing** (CACHE-PROTOCOL), pre-registered, §5's cells.
5. **Builds, a review, the run, the verdict**: one lab arm per survivor on `claude/cache-arms`, a build review by a
   session that wrote none, the run interleaved, and a verdict review that asks each loser once more whether its loss
   is its implementation (§5, *The loser's question*).

What the method adds over the last round, each against a way an option lost to its build:

* **Absolute bars from the product, then a ranking.** An arm passes on the product's needs (the shown frame on time
  against `none`, the write keeping up with the fill, a miss painted in time, a reopen faster than a fetch); among
  passers the protocol ranks. Bars are written before any arm is built.
* **Each arm's floor beside it.** A raw probe of the store's own API (one write and one read of the cell's frame, in
  the arm's own worker, nothing else) runs interleaved with the integrated arm. The integrated cost minus its floor is
  the implementation's; the floor is the option's. A loss whose gap over its floor is most of it is a build's loss.
* **One tuning budget, the same for all.** Each arm may run a pilot (not counted) over at most the settings its design
  names (e.g. IDB's batch size, OPFS-ASYNC's writer); the setting picked by a rule stated before the pilot, then
  frozen for the counted run.
* **Shared parts identical**: the seam, the input slot, the re-check, the eviction rule, the harness, the arm order.
* **The harness's own mutants** for every cell (a write that never happens, a read without its re-check, a slot never
  freed), and the write-before-paint bar fixed: it passed the unmutated arm (cache-io-thread, *Mutants*).

## 5 · The protocol's frame (CACHE-PROTOCOL fills it: §8)

**Cells**, each with its prediction written before data, per survivor and `none`:

| cell | what it shows | from the earlier rig |
| --- | --- | --- |
| **write** during a fill, off the view's thread | the shown frame (missed ticks, paint delay p99) against `none`; the write rate against the fill's decoded rate; the backlog; the tree's PSS growth | L, W (`lab/opfs-arms/` at `c99ba492`), M2/M5 |
| **read to paint** | a miss: intent → read → re-check → painted, p50 / p99 | R |
| **reopen**, warm and process-cold | the series whole and exact in hand from the store, against a fresh fill over the relay | M1 (`lab/opfs-cache/`) |
| **eviction** over the store's limit | the sets on disk after each open; none open evicted; every frame exact | M3, the engine's quota made small (DevTools' `Storage.overrideQuotaForOrigin`; Gecko's `fixedLimit`) |
| **a kill and a torn write** | present on reopen ≥ shown at the kill; a damaged frame caught and asked again | M4; damage injected through the seam's test lever, the same for every arm |
| **quota near full** | a write refused mid-fill: what the arm does, every frame exact | (9), never run |
| **two tabs** | the second tab on an open series: what it reads and writes, both exact | choice 7's row, never run |

**Rules carried** (`CLAUDE.md` §Measurement): arms interleaved in Williams order (`lab/order.mjs`), an A/A arm per
cell and VOID by it; one of latency or throughput per cell; **saturation**: a cell where `none` misses more than 5 %
of ticks claims nothing for any arm (the 4-vCPU host saturated at S2 and S3 at 4× on Chromium, and at S3 1× on
Firefox: cache-io-thread, *Where the host saturates*). **Cold** on a cloud host is a new browser process on a kept
profile with the page cache as it is, and is labelled so: page-cache eviction is not a lever (`CLAUDE.md`); a
flash-cold read is the phone's (§6).

**Engines**: Chromium and Firefox in the cloud first; WebKitGTK where the protocol finds a build the host can run
(the last rounds had none), else its cells say not run. WebKit's main-thread hops (cache-io-thread (a), (h)) want a
busy-page cell there before any survivor is adopted on WebKit.

**The loser's question** (CACHE-VERDICT-REVIEW): for each arm that fails a bar, its gap over its own floor, the cell
that failed, and whether a change its sources allow would close it. If the reviewer names one, it is written down as
an amendment for one more interleaved run against the leader, owed, not run in this queue: the verdict says which
losses are the option's and which are open.

## 6 · The phone cells (for the phone protocol)

Pushed for PHONE-NEXT-PROTOCOL's cell (4), in this order; one phone, Chrome for Android, `dbts_b1` frames (17.0 MB):

* **P1, the cold read.** In a new browser process, a series written in an earlier one and not read since: the first
  read + XXH3 of each frame by OPFS-SYNC's sync handle in a dedicated worker, then a second read of the same frames
  beside it. Against ~45 ms a frame (the measured decode across three decoders): under it, decoded samples win on
  reopen as well as by rule (cache-options §5 (1)). How "cold" is reached and checked (the first read against the
  second) is the phone protocol's, never a page-cache eviction.
* **P2, the sustained write.** A fill of `dbts_b1-q8-g8` with three decoders writing through OPFS-SYNC's design,
  against the ~358 MB/s the decode rate asks; the store's backlog and the tab's memory through the fill.
* **P3, the other survivors**, only those that pass the cloud cells: their P1 and P2.

## 7 · Designs

*Written by CACHE-DESIGN, 2026-11-14, before anything is built; each CACHE-ADVOCATE row amends its survivor's design in
place, each change with its source and* advocate *beside it.* **Theory only.** Sources are §7's table at the end, at
pinned commits, quoted verbatim; a number marked *measured* is from the file it names, with that file's fixtures.

### 7.0 · What every design takes as given (§3, not re-decided here)

The input is a checked frame in a slot of M5's ring, named by its slot number. The seam is §3's. Above it, once for all
four: the XXH3 re-check on every read, eviction least recently opened first and only to make room, never a series open
in a tab, and the failure table of 7.5. One rule the ring needs from every arm alike: **a slot under a frame not yet
written stays held** until its writer says written (as built: "A frame leaves the window only once the store worker
says it is written", cache-in-opfs §The mechanism proposed); a writer that falls behind therefore dries the ring and
slows the decoders, the same backpressure for all four. The writer is in each case a **store worker** the decoders post
slot numbers to on a port each: the view thread posts nothing for the cache, and no arm writes on a decoder's clock (D's
loss on Firefox, ~50 ms a frame at S1, *measured*, cache-io-thread §Arm D, Results). A read is served by the same store
worker into a free slot and answered by slot number; the re-check runs where §3's seam puts it.

The series' key is the session URL as built (`client/view/store-worker.js` (removed 2026-12-01, last at `709c3096`)); one manifest per series holds the digest list
it was written for, `frameBytes`, the shape and the last open. A digest list that differs at open drops the series.

### 7.1 · OPFS-SYNC: one packed file, one sync handle, written from the slot

| | design | from its sources |
| --- | --- | --- |
| writer | the store worker holds one `FileSystemSyncAccessHandle` per open series for the session and writes **from the ring's slot itself**: `write(slotView, {at: i × frameBytes})`, in pieces of the pilot's size (*advocate*: below, *reads first*) | "unsigned long long write(AllowSharedBufferSource buffer," (fs 1425): a shared view is taken, so **no copy in script**; nor in the engine, *advocate*, traced: Chromium writes the view with one `backing_file_.Write(offset, data)` in the renderer (`file_system_access_regular_file_delegate.cc` 84), Gecko streams it "`NS_ASSIGNMENT_DEPEND`" (`FileSystemSyncAccessHandle.cpp` 593–595) |
| layout | as built: frame i at i × frameBytes, then a 3-int record per frame (min, max, present), one file; the manifest beside it | cache-in-opfs choice 3 |
| copies | one, the engine's into the page cache; none in script | — |
| transactions | none; the record written after its frame, never flushed | the re-check guards a torn frame (choice 6; M4 caught 4 of 4, *measured*) |
| does it fit | `truncate(n × (frameBytes + 12))` at `open` of a series not present (*advocate*: was at its first frame; at open the answer comes before any byte is fetched, and WebKit's one main-thread wait (below) and Chromium's one capacity request leave the fill); a refusal (`QuotaExceededError`, or Gecko's `NS_ERROR_FILE_NO_DEVICE_SPACE`) evicts and retries | fs 1587–1588: "If newSize − oldSize exceeds the available storage quota, throw a QuotaExceededError." |
| reads | the store worker `read(slotView, {at})` into a free slot: no copy in script, no new buffer. **Reads first** (*advocate*): a pending read is served before the next write piece (below) | fs 1423; "offers synchronous methods" (fs 611): a read posted during a write waits for it, so the order is the design's to choose |
| eviction | close the handle, then `removeEntry(series, {recursive: true})`; another tab's handle on the victim refuses, so it is skipped | as built (`evictOne`); Chromium refuses removal under any handle, *run once* (choice 5) |

**Reuses** `client/view/store-worker.js` (removed 2026-12-01, last at `709c3096`) whole (open, `create`, `evictOne`, the records) and the packed file's measured
rules (M1 reopen ≤ 0.028 × a fetch, M3 eviction on both engines after the Gecko fix, M4). **Changes** two things. (1)
The store worker writes from the ring's slot, not from a copy: C's view-thread copy, 9.1–14.4 ms on Chromium and
32.6–47.6 ms on Firefox at S2–S3 (*measured*), was there only because a fresh `SharedArrayBuffer` per frame was never
collected in the store worker (cache-in-opfs choice 2, corrected 2026-10-28); the ring is one buffer, allocated once.
(2) The decoders post the slot number to the store worker directly ("one writer the decoders post to", cache-io-thread
§Arm D (1)), so the view thread neither copies nor posts.

**Per engine, from source.** Chromium: within the granted capacity a write sends one note and does not wait; the first
`truncate` asks for the capacity once (cache-io-thread (h)). Gecko: every 1 MiB block of a write is a synchronous quota
IPC, growing or not (h): 17 a frame at S2, 26 at S3; nothing in its sources avoids it. WebKit: a handle's capacity is the
file's size when it is created, and growing past it waits on the page's main thread (h); the handle is created on an
existing, already-truncated file at reopen, and on a new file grows once, at the first `truncate`: one main-thread wait
a series, not a frame. `createSyncAccessHandle` itself also passes the main thread (h): once a series.

**Reads first** (*advocate*, 2026-11-14). The handle's methods block the store worker, so in the design as written a miss
posted during a frame's write waited for the whole write, ~21–33 ms at S2–S3 (the floor below), on top of its own read:
the miss would pay for the writer's layout, not for OPFS. The view worker raises a count in shared memory beside the
ring with every read it posts (`Atomics.add`); the writer checks it (`Atomics.load`) after each piece and, if it is not
zero, returns to its event loop, serves the reads, and resumes the frame at the next piece. A miss then waits at most one
piece. A frame's record is still written only after its last piece. Nothing in the engines prices a piece apart from
its bytes: Chromium asks no capacity for a write inside the file's length ("if (write_end_offset > file_size_before)",
`file_system_access_regular_file_delegate.cc` 77–80, true for every write after the `truncate`), and Gecko already cuts
any write into 1 MiB blocks, each with its quota IPC ("aSource, aSink, aIOTarget, aMode, kStreamCopyBlockSize,",
`FileSystemAsyncCopy.cpp` 44–45), so a 2 MiB piece adds no IPC. Theory; the pilot decides whether the pieces pay.

**Gecko's quota IPC, re-traced** (*advocate*): every block's `Write` calls
"`FileQuotaStreamWithWrite::mQuotaObject->MaybeUpdateSize(`" (`dom/quota/FileStreams.cpp` 92–94), and the content side
sends it whatever the size: "if (!mActor->SendMaybeUpdateSize(aSize, aTruncate, &result)) {" (`RemoteQuotaObject.cpp`
56). The design's "nothing in its sources avoids it" holds: neither a `truncate` first nor a piece size removes it
(17 a frame at S2, 26 at S3). A **read** sends none: it copies into "FixedBufferOutputStream::Create(AsWritableChars(aData));"
(`FileSystemSyncAccessHandle.cpp` 587–588), straight into the slot.

**Predicted floor** (theory, from the *measured* rates of A on arrival, which wrote from the frame's own buffer on a
sync handle, cache-io-thread §Arm D, Results: Chromium 816 MB/s at S1; Firefox 360 MB/s at S1 and 1 178 MB/s at S2; and
read + re-check 0.10 / 2.3 / 6.3 ms for 0.52 / 9.85 / 27.3 MB, choice 1, warm): write ~0.6 / ~21 / ~33 ms (Chromium) and
~1.4 / ~14 / ~23 ms (Firefox) at S1 / S2 / S3; read under 0.1 / ~4 / ~6 ms, warm. **Pilot** (*advocate*; was "nothing
to tune"): the write piece, the whole frame or 2 MiB; rule, stated before the pilot: 2 MiB wins if its miss p99 at S2 during
a fill is lower and its write cost a frame is within 10 % of the whole frame's; else the whole frame.

**Advocate's list, 2026-11-14** (CACHE-ADVOCATE-OPFS-SYNC; a session that wrote no design). Sources at 7.6.

* *Changes made above*: reads first, with the write in pieces; `truncate` at open; the engine-side copies traced (none
  beyond the page cache in Chromium and Gecko); Gecko's quota IPC re-traced and confirmed unavoidable.
* *Disadvantages it still carries*: **one writer a series.** The exclusive lock ("Creating a FileSystemSyncAccessHandle
  takes an exclusive lock", fs 605) admits one handle, so the three decoders' frames are written in turn by one worker;
  whether one writer keeps up with a phone's ~358 MB/s is P2's (§6), and the cloud floor (~470 MB/s at S2 on Chromium,
  ~700 on Firefox, from the floor above) is not a phone's. **Gecko's 17–26 synchronous IPCs a frame** at S2–S3, above.
  **WebKit's main-thread waits** at `createSyncAccessHandle`, at growth and at `close()` (h): once a series each, but a
  busy page delays a series' first write and its eviction. **No flush**: a frame and its record may reach the disk in
  either order after an OS crash; the re-check catches it (choice 6) at the cost of a re-fetch, not a wrong frame.
  **Sparse space**: the `truncate` at open counts the whole series against the quota before it is filled, so a series
  opened and left early holds quota until eviction, as built.
* *Not adopted, named*: Chromium's `createSyncAccessHandle({mode})` ("readwrite-unsafe" would let a second worker or tab
  hold a handle beside the writer) is Chromium-only and off the standard track ("chrome": { "version_added": "121" } ·
  "firefox": { "version_added": false } · "safari": { "version_added": false } · "standard_track": false,
  browser-compat-data `api/FileSystemFileHandle.json` 143–165); a design for one engine is not this arm's.
* *Proposed for all four alike (a change to 7.5, the rule above the seam; the protocol's author decides whether it
  enters)*: **a second tab reads what is present and writes nothing**, instead of "no cache". For OPFS-SYNC its read is
  `getFile()`, which takes no lock beside the first tab's handle (cache-io-thread (c), *run once* on Chromium 153 and
  Firefox 159), slower than the handle (Gecko pumps it on the main thread, (c)); IDB and CACHESTORAGE read in a
  read-only transaction or by `match`; OPFS-ASYNC by `getFile()` as its own reads. In that tab a re-check failure is a
  miss, never a damaged frame: the first tab may be writing it.
* *What the shared input costs it*: a read needs a **free slot**, so when a slow writer has dried the ring (7.0's
  backpressure) a miss waits for a slot as well as for its read. The same for all four; the protocol's read-to-paint
  cell should run with the ring full as well as idle.

### 7.2 · OPFS-ASYNC: a file per group of frames by `createWritable`, a copy in its writer

*Amended 2026-11-14 by CACHE-ADVOCATE-OPFS-ASYNC; each change is marked* advocate *with its source. The design as
CACHE-DESIGN wrote it was a file per frame with one reused buffer; both are corrected below, the earlier text kept where
it still holds.*

| | design | from its sources |
| --- | --- | --- |
| writer | the store worker copies the slot into an `ArrayBuffer` of a pool of k, one per write in flight, then writes it into its group's writable (below); **a buffer is reused only after its `write()` has resolved** (*advocate*: the design reused one buffer with up to 3 writes in flight, which would write one frame's bytes under another's) | the chunk is `BufferSource` (fs 1103–1107), so the copy is forced and counted as the store's; the bytes are read in a queued task, not at the call: "Enqueue the following steps to the file system queue:" … "let dataBytes be a copy of data." (fs 1213, 1239); Chromium copies them when its sink runs, "STRING_MAY_BE_INVALIDATED_BEFORE_COMPLETION" (`file_system_underlying_sink.cc` 376–379) |
| layout | a directory per series; **a file per group of G consecutive frames**, G = max(1, ⌊8 MiB ÷ (frameBytes + 28)⌋), so one frame a file at S2 and S3 and 15 at S1; frame j of a group at j × (frameBytes + 28), its samples then `frame-file.js`'s 7-int trailer; the manifest beside (*advocate*: the design had a file per frame at every size) | each group file is written by one writable, once, without `keepExistingData`, so none of the packed file's n²/2 copies ("21 GB for `dbts_b1`'s 50 × 17 MB", cache-io-thread *What this rules out*); positioned writes: "If input is a dictionary and input["position"] exists, set writePosition to input["position"]." (fs 1234–1236). Why groups: a fixed cost per file; see *The cost a file*, below |
| copies | in script one (slot → buffer); then the engine's: Chromium a string and a data pipe in 32 KiB pieces, Gecko a vector then 1 MiB blocks, WebKit an IPC carrying the bytes and a file copy at close (cache-io-thread (a)) | — |
| transactions | each group commits at `close()` ("It is expected that this atomically updates the contents of the file on disk", fs 1179): a group is whole or absent; **its frames' slots stay held until that close resolves** (7.0's rule, unchanged), and a read of a frame in an open group is answered from its held slot | so a torn frame needs a crash inside the engine's swap; the re-check stays |
| does it fit | at open, a probe: `createWritable()` on a probe file, `truncate(n × (frameBytes + 28))`, then `abort()`; a refusal evicts and probes again. A check, not a reservation: a group can still be refused mid-fill (7.5). **Chromium refuses at the truncate, before close** (*advocate*, traced): the writable's truncate runs the sandbox's, "if (!AllocateQuota(context, growth))" / "return base::File::FILE_ERROR_NO_SPACE;", after "GetBucketSpaceRemainingAndRunTask(" (`obfuscated_file_util.cc` 568–569; `file_system_operation_impl.cc` 226), and an aborted writer removes its swap ("should_purge_swap_file_on_destruction_" … "= true;", `file_system_access_file_writer_impl.h` 148–149; "&FileSystemOperationRunner::RemoveFile,", `…_writer_impl.cc` 63) | the writable's truncate rejects "with a QuotaExceededError" (fs 1295–1296); Gecko and WebKit still **not traced**: the pilot checks them, and the probe is dropped for an engine that does not refuse before close |
| reads | the store worker, by the pilot's choice per engine: `getFile()`, `slice()` of the frame, `arrayBuffer()` into a new buffer, copied into a free slot; or `createSyncAccessHandle()` on the group's closed file and `read(slotView, {at})` | `getFile()` takes no lock (cache-io-thread (c)); the sync read is A's, ~2× faster on Chromium at S3 (40.1 against 83.4 ms a miss, *measured*), but it creates a handle a read: D's handle calls cost 26.9 ms on Firefox at S1 (*measured*, cache-io-thread §Arm D, Results) |
| present at open | list the series' directory: a group file present holds all its frames; **any other name is removed** (*advocate*: a stale swap, below) | — |
| eviction | `removeEntry(series, {recursive: true})` after the series' Web Lock is taken with `ifAvailable` | a file a group has no series-wide lock: `navigator.locks` as `client/view/cache.js` does |

**Reuses** the trailer of `client/view/frame-file.js` (removed 2026-12-01, last at `709c3096`) (its format; its code is a sync handle's) and the Web Lock of
`client/view/cache.js`; B's measured costs (cache-io-thread). **Changes**: B ran on the view thread; here every copy and
call is the store worker's, off the paint. **Per engine:** WebKit posts every async call a worker makes to the page's
main thread (`getFile`, `createWritable`, each `write`, `close`; cache-io-thread (a), corrected 2026-10-29), so under a
busy page each group waits; Gecko pumps a `getFile()` read on the main thread ((c)); Chromium moves the swap over the
target at close and skips the after-write check for OPFS ((a)). Gecko gives a writable without `keepExistingData` a new,
empty file ("aMode == FileMode::SHARED_FROM_EMPTY", `FileSystemDatabaseManagerVersion002.cpp` 571–572), so it copies
nothing of the old one either.

**The cost a file** (*advocate*; theory, a two-point fit to *measured* rates). B on arrival wrote one file a frame at
Firefox 29 MB/s at S1 and 316 MB/s at S2 (cache-io-thread §Arm D, Results): 18.1 ms for 0.52 MB, 53.9 ms for 17.0 MB.
A line through both is **~17 ms a file plus ~460 MB/s**: at S1 the file, not the bytes, is the cost, and a file a frame
predicts ~29 MB/s against the 125 MB/s a fill decodes, as D's file a frame measured 30 (§Arm D). Fifteen frames a file
predict ~2.3 ms a frame, ~230 MB/s. On Chromium the one point (139 MB/s at S1, 3.8 ms a frame) does not split. The
fixed part is each engine's directory work per file, by source: Chromium creates the file, its swap and the move in the
sandbox's directory database (`obfuscated_file_util.cc`); Gecko resolves the path and locks in SQLite on the parent at
every `createWritable` (`FileSystemManagerParent.cpp` 201–232). Both points include B's view-thread copy and the
paint's contention, so the fit is labelled theory, not a rate of the store worker.

**A kill's leftovers** (*advocate*, traced in Chromium). A page that dies without `close()` loses its writer through the
pipe's disconnect, which destroys it and removes its swap (`…_writer_impl.cc` 153–177, 59–63). Only a browser crash
leaves `<name>.crswap`, a sibling in the series' directory (`url().CreateSibling(*opt_swap_name)`,
`file_system_access_file_handle_impl.cc` 759, 762); the next writable of that name takes `<name>.1.crswap`, and after a
hundred, "Failed to create swap file." (`int max_swap_files_ = 100;`, `…_handle_impl.h` 209; `…_handle_impl.cc` 729–785).
Hence *present at open* removes every name that is not a group. Whether OPFS's listing shows the swap is not traced;
Gecko's and WebKit's leftovers are not traced.

**Predicted floor** (theory; anchor: B on arrival's *measured* rates on the view thread, which include B's view-thread
copy): write ~3.7 / ~120 / ~200 ms a frame on Chromium at S1 / S2 / S3 (S2, S3 not measured: the S1 rate scaled, an
upper bound; groups would lower S1 by an amount the one point cannot give), and on Firefox ~2.3 ms at S1 with groups
(~18 without), ~54 / ~86 ms at S2 / S3; read by `getFile()` ~23 / ~43 ms more than OPFS-SYNC's at S2 / S3 on Chromium
(52.0 − 28.8, 83.4 − 40.1, *measured* miss p50s). **Pilot**, per engine, one setting at a time in this order, each
frozen before the next; a tie within 10 % keeps the first value (*advocate*: the design judged all three by the write at
S2, where the group setting does not exist and the read setting does not act): **G**, 1 or the 8 MiB group, by the
median write cost a frame at S1; **writes in flight**, 1 or 3, by the median write cost a frame at S2; **the read**,
`getFile()` or a sync handle, by the miss p50 at S2.

**Disadvantages the design still carries** (*advocate*), each the option's or its build's as marked:

1. **Two copies of every frame in the renderer** before the engine's own: the forced one in script and the engine's
   (Chromium's string, Gecko's vector), against OPFS-SYNC's none. The option's (fs 1103–1107).
2. **k frames of memory outside the ring**: the buffer pool, 3 × 27.3 MB = 82 MB at S3 with 3 in flight, beside the held
   slots. The build's, by the shared rule below.
3. **WebKit writes every frame twice** (the file copy at close) **and waits on the page's main thread for every call**:
   under a busy page a WebKit fill's writes queue behind its long tasks (cache-io-thread (a), corrected 2026-10-29). The
   option's on WebKit; a busy-page cell on WebKit is owed before adoption there (§5).
4. **Safari from 26 only**: `createWritable` is `"version_added": "26"` (`api/FileSystemFileHandle.json`), and off in
   Lockdown Mode (cache-io-thread (b)); OPFS-SYNC has Safari 15.2. Older Safari has no writer for this arm. The option's. *Moot since 2026-12-23*: the
   product assumes Safari 26 and later on Apple devices ([`../../CLIENTS.md`](../../CLIENTS.md) §Apple versions the product assumes).
5. **Nothing reserves space**: the probe checks and releases; a group is refused mid-fill when another write took the
   room. The option's (no reservation in fs).
6. **A frame is not on disk until its group closes**: up to G − 1 more frames than a file a frame lost by a kill, and a
   group's slots held longer (15 × 0.52 MB at S1). The design's, traded for the cost a file.
7. **A miss allocates a new buffer** (the `getFile()` read: an `ArrayBuffer` the frame's size, then a copy into the slot),
   and on Gecko is pumped on the main thread ((c)); the sync read instead creates and closes a handle a read, ~27 ms on
   Firefox at S1 by D's numbers. The pilot picks per engine; neither is free.
8. **A stale swap holds quota** until its series is opened or evicted (Chromium, after a browser crash). The option's
   in Chromium.

**The shared seam and input, as they handicap this arm**, proposed for all four alike, not applied (7.0 and 7.5 are
one rule for all; adopting either is the protocol's author's or the owner's):

* **A slot held until written** (7.0) costs an arm that copies (OPFS-ASYNC, IDB, CACHESTORAGE) the frame twice in
  memory while it is in flight: the slot and the store's own copy. Proposal: a slot is freed once the store holds its
  own copy, the store's buffers bounded by its writes in flight and counted in the memory cell; a read of a frame in
  flight is answered from that copy. OPFS-SYNC, which writes from the slot, is unchanged by it.
* **Two tabs on one series: no cache in the second** (7.5). A group commits whole, a writable takes a shared lock
  ("Creating a FileSystemWritableFileStream takes a shared lock", fs 540; Chromium's default "mode = "siloed"",
  `file_system_create_writable_options.idl`), and `getFile()` takes none, so two tabs writing the same frame each commit
  the same checked bytes and neither can tear the other's. Proposal: the series' Web Lock taken `"shared"` by every tab
  that has it open, and `"exclusive"` with `ifAvailable` by eviction alone ("If a "shared" lock is held, other "shared"
  locks with that name can be granted — but not any "exclusive" locks.", web-locks `index.bs` 200). It extends 7.1's
  proposal (a second tab reads and writes nothing): the second tab may also write in OPFS-ASYNC, IDB and CACHESTORAGE,
  and stays a reader in OPFS-SYNC, whose handle is exclusive.

### 7.3 · IDB: a record per frame as a `Blob`, one transaction a frame, `relaxed`, one in flight

| | design | from its sources |
| --- | --- | --- |
| writer | the store worker copies the slot into **one non-shared `ArrayBuffer` it reuses** (*advocate*: was a fresh one a frame), makes `new Blob([scratch])`, `put`s the Blob in a `readwrite` transaction opened with `{durability: "relaxed"}`, then calls `commit()` (*advocate*) | the copy is forced: a shared buffer is refused for storage (html `source` 11025–11026, §2) and a Blob part is `BufferSource` (FileAPI 314). The Blob takes its own copy ("get a copy of the bytes held by the buffer source", FileAPI 429–430), so the scratch is free when the constructor returns: no 17 MB allocation a frame for the collector. "relaxed" for "ephemeral data such as caches" (IndexedDB 942); `commit()` "can be used to force a transaction to quickly finish, without waiting for pending requests to fire success events" (4912–4914); shipped: commit Chrome 76, Firefox 74, Safari 15; durability Chrome 83, Firefox 126, Safari 15 (browser-compat-data `api/IDBTransaction.json`) |
| layout | one database; object store `frames`, key `[series, i]`, value **a `Blob` of the samples** (*advocate*: was the pilot's choice; an `ArrayBuffer` stays a pilot alternative on Gecko only); object store `series`, key `series`, value the manifest | every engine sends a Blob to a file of its own and skips its value compression (*advocate*, traced): **Chromium** Snappy-compresses a large value in the renderer, at `put`, with a feature on by default ("BASE_FEATURE(kIndexedDBCompressValuesWithSnappy, base::FEATURE_ENABLED_BY_DEFAULT);", `features.cc` 862–863; "snappy::RawCompress(", `idb_value_wrapping.cc` 191), drops the result "if (compressed_length > uncompressed_length * 0.9)" (81) and then copies the bytes back (201–209): a Snappy pass over 17 MB on the store worker's thread, kept or not; a Blob is serialized as a reference. **Gecko** writes a structured clone above "kDefaultDataThresholdBytes = 1024 * 1024" (`IndexedDatabaseManager.cpp` 117) to a file through "MakeRefPtr<SnappyCompressOutputStream>(" (`ActorsParent.cpp` 21819), but "Compression is only necessary for eStructuredClone" (3880): a Blob is copied uncompressed. **WebKit** keeps an `ArrayBuffer` whole in its SQLite row and a Blob in a file (below). Gecko's compression runs in its parent process, not the page's, so there alone the pilot compares |
| copies | in script one (slot → scratch); then the Blob's (scratch → Blob), then the engine's to its file (*advocate*: the serialization copy and Chromium's Snappy buffer leave with the `ArrayBuffer`) | — |
| transactions | one frame a transaction, **one write transaction in flight**: the store worker creates the next only at the previous one's `complete`, and a read posted meanwhile is served first (*advocate*: was "the pilot may batch 3"; the batch is dropped) | "A read-only transactions tx can start when there are no read/write transactions which: Were created before tx; and have overlapping scopes with tx; and are not finished" (IndexedDB 1130–1133): every write transaction already created on `frames` stands before a miss's read, so a queue of them held by the engine delays a miss by all of them, held by the worker by one at most; a batch of 3 puts three frames' writes before it. Atomicity per transaction: IndexedDB 1072–1076 |
| does it fit | **`navigator.storage.estimate()` in the store worker at `open`** of a series not present: `quota − usage` below n × frameBytes takes the rule (evict, estimate again; else no cache) before any byte is fetched (*advocate*: was "no answer before a byte is written"). A check, not a reservation, as OPFS-ASYNC's probe: a refused transaction (`QuotaExceededError` on its abort) still takes 7.5's mid-fill row | "The estimate() method can be used to determine whether there is enough space left to store content for an application" (storage 72–73); in workers ("WorkerNavigator includes NavigatorStorage;", 609; "Exposed=(Window,Worker)", 619). Usage is "an implementation-defined rough estimate" (536–537), and quota "must not be a function of the available storage space on the device" (545–546): a full disk is still found mid-fill |
| reads | `get([series, i])` in a `readonly` transaction; a `Blob`, then `arrayBuffer()`: a new buffer, copied into a free slot | — |
| eviction | one `readwrite` transaction: `delete(IDBKeyRange.bound([s, 0], [s, n]))` on `frames` and `delete(s)` on `series`, after the series' Web Lock is taken with `ifAvailable`. On Chromium the files leave later (*advocate*, traced): the rule's retry waits for `estimate()` to show the room, at most 5 s | atomic: a series is gone whole or not at all. Chromium's LevelDB store removes a deleted value's files by a journal cleaned on a timer: "kMaxJournalCleanRequests = 50", "kMaxJournalCleaningWindowTime = base::Seconds(5)", "kInitialJournalCleaningWindowTime = base::Seconds(2)" (`leveldb/backing_store.h` 422–429). Whether `usage` drops at the commit or at the cleaning is **not traced**; the build's eviction test finds it |
| present at open | `getAllKeys(IDBKeyRange.bound([s, 0], [s, n]))` | IndexedDB 2787–2788 |

**Reuses** nothing built; the rules above the seam and the Web Lock of `client/view/cache.js` (removed 2026-12-01, last at `709c3096`). **Per engine, traced
here** (the §3 *Not traced* items): **WebKit posts every IndexedDB call a worker makes to the page's main thread**:
`putOrAdd`, `getRecord`, `getAllRecords` each go through `callConnectionOnMainThread`, which runs the call at once on the
main thread and otherwise "postMainThreadTask" (`IDBConnectionProxy.cpp` 220, 228, 236; `IDBConnectionProxy.h`
149–155). So a WebKit IDB write or read waits for a busy page, as OPFS-ASYNC's does. **WebKit keeps a large
`ArrayBuffer` in the row**: the value is bound whole into the `Records` table ("statement->bindBlob(3,
*value.data().data())", `SQLiteIDBBackingStore.cpp` 2005, into "INSERT INTO Records VALUES (?, CAST(? AS TEXT), ?,
NULL);", 2000); only a `Blob` leaves it, as a file listed in `BlobRecords` and `BlobFiles` (82–83, 2030–2045). **Gecko keeps IndexedDB
in a private window**, where OPFS is off: "# Enable indexedDB in private browsing mode with encryption" ·
"dom.indexedDB.privateBrowsing.enabled … value: true" (`StaticPrefList.yaml` 3563–3566), "private browsing databases,
which are only temporary" (`ActorsParent.cpp` 13500–13501); a file it writes may be Snappy-compressed and, with a key,
encrypted (`ActorsParent.cpp` 21810–21819). **Chromium**: a value still "large" after compression "is converted into a
Blob" (`idb_value_wrapping.h` 61–64), and no compression on its SQLite backend ("if (backend_uses_sqlite_) { return
false;", `idb_value_wrapping.cc` 155–157). **Which backend, traced** (*advocate*; was not traced): on disk, LevelDB
unless a field trial says otherwise ("BASE_FEATURE(kIdbSqliteOnDiskRollout, base::FEATURE_DISABLED_BY_DEFAULT);",
`content_features.cc` 555; the stage's default "SqliteRolloutStage::kUseLevelDbForNewStores" (`bucket_context.cc` 101),
which uses SQLite "only if it already exists and LevelDB does not exist" (277)); **in memory, a private window, always
SQLite** ("if (in_memory) {" · "return SqliteRolloutStage::kUseSqliteOnly;", 240–241). So a Chromium private window has
an IndexedDB store, held in memory; its size limit there is not traced. A run records the profile's stage (field trials
can move it): the build row says how.

**Predicted floor** (theory; **no measured anchor**): each engine moves the bytes through an IPC to a file after one copy
in script and the Blob's, so no faster than OPFS-ASYNC's floor at S2–S3: write ≥ ~50 ms at S2 on Firefox, read ≥
OPFS-ASYNC's; the floor probe gives the first number. *Advocate*: with a `Blob`, Chromium's Snappy pass leaves the
floor; a `put` of an `ArrayBuffer` beside it in the floor probe prices what that pass cost. **Pilot** (the rule of 7.2):
on Gecko only, the value, `Blob` or `ArrayBuffer`; nothing else (*advocate*: frames a transaction is fixed at 1, above).

**Advocate's list, 2026-11-14** (CACHE-ADVOCATE-IDB; a session that wrote no design). Sources at 7.6.

* *Changes made above*: the value a `Blob` on every engine (no Snappy pass on Chromium's or Gecko's write, no 17 MB row
  in WebKit's SQLite); one reused scratch buffer instead of a fresh one a frame; `commit()` after the `put`; one write
  transaction in flight, reads served first, the batch dropped; `estimate()` at open answers "does it fit" before the
  fetch; the eviction's retry waits for Chromium's deferred file removal; Chromium's backend traced (LevelDB on disk,
  SQLite in a private window).
* *Disadvantages it still carries*: **a copy in script each way.** A write copies the slot (the store refuses shared
  memory) and the Blob copies again; a read gets a new buffer from `arrayBuffer()` and copies it into the slot: two
  17 MB copies a write and one a read at S2 that OPFS-SYNC does not make, plus a 17 MB allocation a read. **WebKit's
  main thread on every call** (`put`, `get`, `getAllKeys`; above): a busy page delays each write and each miss, and
  nothing in IndexedDB avoids it. **A miss waits for the write in flight**, up to one frame's write (the scheduling
  rule above), where OPFS-SYNC's miss waits one piece. **No reservation**: `estimate()` is quota, not disk, and a
  rough usage; a series can still be refused mid-fill, and two tabs filling two series both see the same room.
  **Eviction frees space late on Chromium** (up to 5 s, above), so a fill that evicts to make room may stall at the
  retry. **A transaction a frame**: an IPC round to commit each, unpriced; with the batch dropped, nothing amortizes
  it. **Chromium's Blob crosses its blob registry** before the IndexedDB file (where it lives meanwhile, memory or
  disk, is not traced). **Gecko's private window encrypts** each file ("EncryptingOutputStream", `ActorsParent.cpp`
  21812–21814), a cost no other survivor pays there because none other runs there. **A frame is read whole**: no
  partial read, irrelevant while a read is a whole frame.
* *Proposed for all four alike (the protocol's author decides whether it enters)*: **a miss on a frame not yet
  written is served from what the store worker holds**: its slot under 7.0 as written, or its own copy under 7.2's
  first proposal (which already answers a read in flight so); either skips the store and its queue. It helps IDB
  most, whose miss queues behind a write transaction, but it is a store-worker rule, the same for all. Under 7.2's
  proposal IDB's own copy is the Blob, bounded by one write in flight. **The rule's retry after an eviction** waits for
  the room to show (`estimate()`, a bounded wait) rather than retrying at once, for all four: only Chromium's IndexedDB
  is traced to free space late, but the others' removal is not traced either.
* *What the shared input costs it*: the ring is shared memory, which IndexedDB refuses to store, so the input alone
  forces the write's first copy; reading into a slot forces the read's. Both are kept: the ring's bound on memory is
  the shared input's purpose (§3), and the copies are counted in IDB's floor, not hidden. OPFS-SYNC's free-slot wait
  under a dried ring (its list) applies here as well.

### 7.4 · CACHESTORAGE: a `Cache` per series, a response per frame

| | design | from its sources |
| --- | --- | --- |
| writer | the store worker builds the body from the ring's slot and `cache.put(base + i, new Response(body))`, base a same-origin `https:` path never fetched (`/frame-cache/<series>/`), the key a string (no `Request` built in script). The body, by the pilot (*advocate*; was a fresh `ArrayBuffer` a frame): **buffered**, one `ArrayBuffer` per put in flight, reused, the slot copied into it; or **streamed**, a `ReadableStream` enqueuing the slot's own 1 MiB views, kept only where the pilot's first check finds the engine accepts a shared chunk | a body's buffer is `BufferSource`, copied ("Set source to a copy of the bytes held by object.", fetch 8256–8257, §2): the copy is made at `new Response`, so the buffer is free to reuse once it returns (*advocate*); `put` reads a stream body by "reading all bytes" (ServiceWorker 2180), whose chunk is checked only as "If chunk is not a Uint8Array object, call failureSteps with a TypeError" and then "Append the bytes represented by chunk to bytes." (streams 7158–7160): whether an engine takes a view of shared memory there is **not traced**; a key must be `http(s)` and `GET`, a `206` refused (ServiceWorker 2167, 2169) |
| layout | `caches.open("frames " + series)`; one record a frame; the manifest as one more record (`…/manifest`, JSON). The digest stays in the manifest, not in a header: one place, as the other three. No header on a frame's response (no `Vary`, no `Content-Type`) | a `Vary: *` is refused (ServiceWorker 2170–2173); nothing else in `put` reads the headers |
| copies | buffered: in script one (slot → reused buffer), then the body's at construction, then the engine's (below). Streamed: none in script; the engine's copy of each chunk, then the engine's (below) | — |
| transactions | each `put` is a batch whose changes the implementation "does undo (roll back)" on an exception (ServiceWorker 4149); WebKit's disk store does not revert a failed batch (below) | the re-check stays |
| does it fit | (*advocate*; was "no answer before a byte is written") at `open` of a series not present, `navigator.storage.estimate()`: if `quota − usage` is under the series' bytes, evict by the rule and estimate again; else no cache. It is an estimate, not a reservation: a refused `put` mid-fill takes 7.5's row. On Chromium a refusal comes **before** the body is written: every batch's bytes are checked against the bucket's remaining space first (`cache_storage_cache.cc` 944, 1011–1013) | "The estimate() method can be used to determine whether there is enough space left to store content for an application" (storage 72–73); but usage is a "rough estimate" (537) and the quota "must not be a function of the available storage space on the device" (545–546): a full disk is not foreseen |
| reads | `cache.match(base + i)`, then, by the pilot's pair: **buffered** `arrayBuffer()`, a new buffer, copied into a free slot; **streamed** (*advocate*) the body's reader, each chunk copied into the slot at its offset as it arrives: no frame-sized buffer allocated a read, and the copy overlaps the read | `match` and `put`: ServiceWorker 2010, 2014 |
| eviction | `caches.delete(name)` after the series' Web Lock is taken with `ifAvailable`: one call, the series whole; then the estimate again (*advocate*), since the space may not be free at once ("the existing DOM objects … should remain functional", ServiceWorker 2353) | ServiceWorker 2272 |
| present at open | `cache.keys()` | 2016 |

**Reuses** nothing built; the rules above the seam and the Web Lock. **Per engine, traced here** (the §3 *Not traced*
items). **WebKit's worker reaches the network process without the main thread after the first call**: creating the
worker's connection waits on the main thread once (`callOnMainThreadAndWait(`, `WorkerGlobalScope.cpp` 587;
`callOnMainRunLoopAndWait(`, `WebCacheStorageConnection.cpp` 53), then each call is a message sent from the worker
("connection()->sendWithPromisedReply<PromiseConverter>(Messages::NetworkStorageManager::CacheStoragePutRecords {", 98).
So under a busy page WebKit's Cache Storage, unlike its IndexedDB and async OPFS, is predicted not to wait. On disk, a
body over a page is a file of its own beside the record ("return bodyData.size() > WTF::pageSize();",
`CacheStorageDiskStore.cpp` 97–99), read back by `mmap` (86), and **hashed with SHA-1 at write and checked on read**
("if (storedInfo->metaData.bodyHash != computeSHA1(sharedBuffer->span(), m_salt))", 383): a second hash of every frame
beside our XXH3; and "// FIXME: we should probably stop writing and revert changes when result becomes false." (586).
**Chromium** loads the response's body "as a blob" in the renderer (`cache.cc` 337) and writes it into a disk-cache
entry of the simple backend, "Use APP_CACHE as opposed to DISK_CACHE to prevent cache eviction." (`cache_storage_cache.cc`
2625, 2639). *Advocate, traced:* no entry-size limit binds a frame: a cache's backend is created with
"`std::numeric_limits<int64_t>::max()`" bytes (2630–2631), "Ultimately, cache size is controlled per storage key by the
QuotaManager." (2628–2629), and an entry may be an eighth of that ("index_->max_size() / file_size_ratio",
`simple_backend_impl.cc` 291). A cache with no path is in memory, "`memory_only_(path.empty())`" (1167), capped at
"`std::numeric_limits<int>::max()`" bytes a cache (2630), ~2 GiB a series; which profiles have no path is not traced.
**Gecko** writes each body to a file under `morgue` through a Snappy stream
("MakeRefPtr<SnappyCompressOutputStream>(fileStream);", `dom/cache/FileUtils.cpp` 74, 177), and keeps Cache Storage
in a private window ("# Enable CacheAPI in private browsing mode with encryption" · "value: true",
`StaticPrefList.yaml` 2736–2739). *Advocate, traced:* every block is compressed, never stored raw
("WriteChunkType(aDest, CompressedData);", `xpcom/io/SnappyFrameUtils.cpp` 110; "snappy::RawCompress(", 124), and
carries a CRC32C of its bytes computed at write (117–118) and checked at read ("if (NS_WARN_IF(readCrc != maskedCrc)) {",
226): a third pass over every frame beside the Snappy pass and our XXH3, and a damaged body fails its read
(`NS_ERROR_CORRUPTED_CONTENT`), a miss before our re-check sees it. The same compression **may shrink a frame on disk**
where its background repeats; not measured on our frames.

**Predicted floor** (theory; **no measured anchor**): as IDB's, plus Gecko's Snappy and CRC32C on write and read and
WebKit's SHA-1 on write and read (SHA-1 is not timed in the repo; at an assumed 0.5–1 GB/s, 17–34 ms at S2, labelled
assumed). **Pilot** (the rule of 7.2, each setting judged alone): `put`s in flight, 1 or 3; the pair, **buffered** or
**streamed** (*advocate*), streamed only where its first check passes (a frame put from shared views reads back equal on
that engine), judged by write plus read cost a frame at S2.

**Advocate's list, 2026-11-14** (CACHE-ADVOCATE-CACHESTORAGE; a session that wrote no design). Sources at 7.6.

* *Changes made above*: the body's buffer reused (the spec copies at construction), or streamed from the slot where an
  engine takes shared chunks; reads streamed into the slot; a string key; `estimate()` at open and after eviction;
  Chromium's quota check before the write, its entry size and its memory-only cap traced; Gecko's Snappy stream traced
  (always compressed, CRC32C both ways).
* *Disadvantages it still carries*:
  **Copies.** A body refuses a shared view ("If the conversion is not to an IDL type associated with the [AllowShared]
  extended attribute, and IsSharedArrayBuffer(V.[[ViewedArrayBuffer]]) is true, then throw a TypeError.", webidl
  9237–9240), so buffered costs two copies in the store worker before the engine's own, and a read always lands in a
  new buffer or new chunks before the slot; streamed removes the write's two only if an engine takes shared chunks.
  **No reservation.** `estimate()` is rough and blind to the disk (storage 537, 545–546); only OPFS's `truncate`
  reserves. On Gecko and WebKit, whether a refused `put` has written part of its body first is not traced.
  **Hashes and compression it cannot turn off**: WebKit's salted SHA-1 of every body at write and read
  (`CacheStorageDiskStore.cpp` 383), Gecko's Snappy and CRC32C of every block both ways (`SnappyFrameUtils.cpp` 110–124,
  226). The put spec itself buffers: "we have a full buffered copy of the body in clonedResponse. An implementation
  could optimize by streaming directly to disk rather than memory." (ServiceWorker 2182); Chromium's body passes
  through a blob first (`cache.cc` 337), and whether a 17–27 MB blob is held in memory or paged to disk before the
  entry is written is not traced.
  **WebKit does not roll back** a failed batch (`CacheStorageDiskStore.cpp` 586): a frame half-written there is the
  re-check's to catch. **Space after `caches.delete`** may lag while any `Cache` object for it lives (ServiceWorker
  2353); the estimate after eviction sees it, at the cost of a second round of eviction. **Chromium's memory-only
  cache** holds ~2 GiB a series (2630): a larger series is not cached whole there. **Keys are URLs**: a same-origin
  path the server never serves, or a future service worker's own `fetch` handling could answer it.
* *What the shared seam or input costs it*: 7.0 holds a slot **until its writer says written**; buffered copies the
  slot in under a few milliseconds and then holds it through the IPC, the engine's copies, the hashes and the disk.
  *Proposed for all four alike (a change to 7.0; the protocol's author decides whether it enters)*: a writer that holds
  its own copy of a frame (CACHESTORAGE and IDB buffered, OPFS-ASYNC's reused buffer) frees the slot when its copy is
  made, its copies bounded by its writes in flight and counted in the tab's memory; OPFS-SYNC and a streamed body
  keep the slot until written, as now. It is OPFS-ASYNC's advocate's first proposal (7.2), reached apart. And the read's free slot (OPFS-SYNC's list above) costs it a copy the others
  pay as well: a store that answers in a new buffer could post that buffer to the view worker as a transfer instead,
  for IDB, OPFS-ASYNC and CACHESTORAGE alike; not proposed, since a buffer outside the ring is memory the ring no
  longer bounds, named so the protocol's author can weigh it.

### 7.5 · The failures of cache-in-opfs choice 7, per survivor

What the store sees, and what it does (above the seam, the same rule for all, where a cell says "the rule").

| failure | OPFS-SYNC | OPFS-ASYNC | IDB | CACHESTORAGE |
| --- | --- | --- | --- | --- |
| no store (Firefox private; Safari private by source) | `getDirectory()` rejects: no cache | the same | **a store**: Gecko keeps it in a private window, encrypted, temporary (7.3); Safari private not traced | **a store** in Gecko's private window (7.4); Safari not traced |
| the series does not fit | `truncate` refused at the first frame: the rule (evict, retry; else no cache) | the probe refused at open: the rule; else as the mid-fill row | `estimate()` short at open: the rule; else as the mid-fill row (*advocate*, 7.3) | `estimate()` short at open: the rule; else as the mid-fill row (*advocate*, 7.4) |
| the disk fills mid-fill | a write throws: evict one, retry once, else stop writing | `close()` rejects: the same | the transaction aborts: the same | the `put` rejects: the same |
| Chromium private window | OPFS in RAM, 5–6.7 % of it (choice 5): caches what fits | the same | **a store**, in memory on the SQLite backend (*advocate*, 7.3); its limit not traced | in memory if its path is empty, ~2 GiB a series (7.4); not traced that it is |
| the origin emptied between opens | no manifest: a fresh fill | the same | no `series` record: the same | no `manifest` record: the same |
| the store vanishes while open | a read throws: a miss | the same | a request errors: a miss | `match` rejects or is `undefined`: a miss |
| two tabs, one series | the second's `createSyncAccessHandle` throws: that tab, no cache (*advocate* proposes reads for all four, 7.1's list) | the Web Lock is held: no cache | the same (the engine would order the writes, 1148; one rule for all) | the same |
| a damaged frame | the re-check fails: clear its record, ask again, report | delete its group's file, up to G frames (7.2, *advocate*): the same | delete its record: the same | `delete` its request: the same |

### 7.6 · Sources for §7

Fetched 2026-11-14 at `cache-options.md`'s commits; nothing fetched is committed. Quotes are verbatim, markup stripped.

| source | commit | sha256 (first 12) |
| --- | --- | --- |
| whatwg/fs `index.bs` · w3c/IndexedDB `index.bs` · w3c/ServiceWorker `index.bs` · whatwg/fetch `fetch.bs` | `d76d3455d5af` · `f9f83f196f85` · `57dfd24943fe` · `2696300d95bb` | `e99666c5d561` · `98ca68a462e3` · `36d1f2c746fa` · `478609e29799` |
| WebKit `Source/WebCore/Modules/indexeddb/client/IDBConnectionProxy.cpp`, `.h` | `782d2a977efb` | `583d890554c2`, `210614aeed1d` |
| WebKit `Source/WebCore/Modules/indexeddb/server/SQLiteIDBBackingStore.cpp` | `782d2a977efb` | `6ded8c2e4c1c` |
| WebKit `Source/WebCore/workers/WorkerGlobalScope.cpp`; `Source/WebKit/WebProcess/Cache/WebCacheStorageConnection.cpp` | `782d2a977efb` | `6b13c8bd7f23`; `e214afd35864` |
| WebKit `Source/WebKit/NetworkProcess/storage/CacheStorageDiskStore.cpp` | `782d2a977efb` | `0f49fe0b52e6` |
| Gecko `modules/libpref/init/StaticPrefList.yaml`; `dom/indexedDB/ActorsParent.cpp`; `dom/cache/FileUtils.cpp` | `c72617c01649` | `3f511c2677dd`; `1410d6e13763`; `556e80fdc323` |
| Gecko `dom/quota/FileStreams.cpp`, `dom/quota/RemoteQuotaObject.cpp`, `dom/fs/api/FileSystemSyncAccessHandle.cpp`, `dom/fs/child/FileSystemAsyncCopy.cpp` (OPFS-SYNC's advocate) | `c72617c01649` | `1a157b5d061e`, `f6d4aa60b96a`, `dfb9fe3aeb1b`, `f6aa217fc6e1` |
| Chromium `third_party/blink/renderer/modules/file_system_access/file_system_access_regular_file_delegate.cc` (OPFS-SYNC's advocate) | `b124f80df73f` | `aae56d34329c` |
| mdn/browser-compat-data `api/FileSystemFileHandle.json` (OPFS-SYNC's advocate) | `69fcf3608174` | `86765e16b864` |
| Chromium `content/browser/file_system_access/file_system_access_file_handle_impl.cc`, `.h`; `…/file_system_access_file_writer_impl.cc`, `.h`; `storage/browser/file_system/obfuscated_file_util.cc`; `…/file_system_operation_impl.cc`; `third_party/blink/renderer/modules/file_system_access/file_system_underlying_sink.cc`; `…/file_system_create_writable_options.idl` (7.2, advocate) | `b124f80df73f` | `0801ddcfcf25`, `20d2b9258e37`; `573c92a6dcdc`, `dd589a524648`; `7a7a95b10cb1`; `d74a44713ded`; `9968ec1eec21`; `f0e987c55b1f` |
| Gecko `dom/fs/parent/FileSystemManagerParent.cpp`; `dom/fs/parent/datamodel/FileSystemDatabaseManagerVersion002.cpp` (7.2, advocate) | `c72617c01649` | `6bfe52fb8672`; `f23a77fc31b9` |
| w3c/web-locks `index.bs` (7.2, advocate) | `6dfe272f7b89` | `9aa2b5e625a7` |
| whatwg/storage `storage.bs` · w3c/FileAPI `index.bs` · mdn/browser-compat-data `api/IDBTransaction.json` (IDB's advocate; IndexedDB at the commit above) | `115691c51583` · `528c64a385e0` · `69fcf3608174` | `2617969b9b9f` · `176cb48a5514` · `bcef947da71c` |
| Chromium `third_party/blink/common/features.cc`; `content/public/common/content_features.cc`; `content/browser/indexed_db/instance/bucket_context.cc`; `content/browser/indexed_db/instance/leveldb/backing_store.h` (IDB's advocate) | `b124f80df73f` | `e098b5147f94`; `ed6ed8fd1079`; `034772c30825`; `0ccff8a628d3` |
| Gecko `dom/indexedDB/IndexedDatabaseManager.cpp` (IDB's advocate) | `c72617c01649` | `19572f39e492` |
| Chromium `third_party/blink/renderer/modules/indexeddb/idb_value_wrapping.h`, `.cc`; `…/modules/cache_storage/cache.cc`; `content/browser/cache_storage/cache_storage_cache.cc` | `b124f80df73f` | `18ad474f6be6`, `bc9aa5d9bfe1`; `7a2125968f57`; `d05f03985fbe` |
| whatwg/storage `storage.bs` · whatwg/streams `index.bs` (7.4, advocate) | `115691c51583` · `312b67e396a8` | `2617969b9b9f` · `4dc5a24c9d39` |
| Chromium `net/disk_cache/simple/simple_backend_impl.cc` (7.4, advocate) | `b124f80df73f` | `d02270d0dab1` |
| Gecko `xpcom/io/SnappyFrameUtils.cpp` (7.4, advocate) | `c72617c01649` | `d244627ccf43` |

**Still not traced:** whether a writable's `truncate` is refused before `close()` in Gecko and WebKit (Chromium's is,
7.2; the pilot checks the others); what a browser crash leaves of a writable in Gecko and WebKit, and whether OPFS's
listing shows Chromium's swap; which IndexedDB backend a Chromium profile runs (traced by IDB's advocate: LevelDB on disk unless a field trial
moves it, SQLite in memory); Cache Storage in a Chromium private window, and IndexedDB's limit there; both in Safari's;
whether Chromium's IndexedDB `usage` drops at a delete's commit or at its journal cleaning; SHA-1's rate on a phone; whether an engine takes a view of shared memory as a body's stream chunk (7.4's pilot checks
it); whether Chromium holds a large put's blob in memory or pages it to disk; whether Gecko or WebKit refuses a `put`
before writing any of its body; which Chromium profiles keep Cache Storage without a path (in memory, 7.4).

**Fixtures and their limits.** Nothing was run for this file. The *measured* numbers it quotes come from a 4-vCPU
cloud container without a GPU, Chromium 153 and Firefox 159, synthetic 16-bit series at 512², 2560×3328 and
3328×4096, a warm page cache; and one phone, Chrome 157, one series (`dbts_b1-q8-g8`), one evening, software AV1.
WebKit is read from source only, as are every IndexedDB and Cache Storage path. No breast ultrasound cine.

## 8 · Protocol

*Pre-registered 2026-11-15 by CACHE-PROTOCOL, a session that designed, advocated and built nothing here, before any arm
is built. CACHE-RUN runs it as written; an amendment before any counted row if the host forces one, never after.* Every
prediction below is **theory**, from §7's floors and the *measured* numbers they cite (with their fixtures); none is a
result.

### 8.1 · What enters from the advocates' proposals (for all four alike)

| proposal | enters? | why |
| --- | --- | --- |
| a second tab reads what is present and writes nothing (7.1; 7.5's two-tabs row) | **yes** | the same rule for all four; a re-check failure there is a miss, never a damaged frame |
| the second tab also writes, under a shared Web Lock (7.2) | no | OPFS-SYNC's exclusive handle cannot (fs 605), so the rule would differ by arm; named for the verdict |
| a slot is freed once the store holds its own copy (7.2, 7.4) | **yes** | removes a handicap only from the arms that copy; their copies are bounded by their writes in flight and counted in the memory measure (8.3, cell L) |
| a miss on a frame not yet written is answered from what the store worker holds (7.3) | **yes** | a store-worker rule, the same for all |
| the retry after an eviction waits for `estimate()` to show the room, at most 5 s (7.3) | **yes** | only Chromium's IndexedDB is traced to free space late; the others are not traced, so all wait alike |
| a read answered in a new buffer is transferred to the view worker, not copied into a slot (7.4) | no | memory outside the ring is what the ring exists to bound (§3) |

### 8.2 · Rig, arms, order

* **Rig**: `lab/cache-arms/` on `claude/cache-arms` (CACHE-BUILD-HARNESS), reusing `lab/opfs-arms/` and
  `lab/opfs-cache/` from `c99ba492`. Three feeder workers stand in for the decoders and write checked frames into M5's
  ring (256 MiB, slots carved per series, `claude/core-m5:lab/opfs-cache/arms-*.js`), posting slot numbers to the store
  worker; the view worker paints at its `requestAnimationFrame` from memory, the shown frame changing every tick at S1
  and every 6th at S2–S3. One run at a time on the host; a fresh profile per run unless a cell keeps one.
* **Sizes**: S1 512² (0.52 MB), S2 2560 × 3328 (17.0 MB), S3 3328 × 4096 (27.3 MB), 16-bit synthetic, 4 distinct fields
  cycled. **Throttle**: 1× everywhere; 4× (`lab/scripts/cpu_throttle.mjs`) at S1 only, since S2 and S3 at 4× saturated
  on both engines last round (cache-io-thread, *Where the host saturates*); `none` alone runs one period at S2 4× and S3
  4× to say whether that still holds.
* **Arms**: `none`, **OPFS-SYNC**, **OPFS-ASYNC**, **IDB**, **CACHESTORAGE**, and **OPFS-SYNC′** (the A/A arm: OPFS-SYNC
  again, the arm with the most measured history). Cells without `none` (a read needs a store) run five arms.
* **Order**: Williams order per round (`lab/order.mjs`); each row carries its round, arm and predecessor, and
  `balanced()` is reported per cell. A cell's rounds are **one whole period**: 6 rounds for six arms, 10 for five
  (odd: the mirrored rows), 4 for the four-arm state cells; **L at S2 1× runs two periods (12)**, the mammogram cell the
  phone's P2 extends. "≥ 75 % of rounds" is ≥ 5 of 6, 9 of 12, 8 of 10, and every round for state cells.
* **The floor probe** runs beside every integrated run of a timing cell: in the same round, just before the arm's run,
  in that arm's store worker with nothing else running, 20 writes then 20 reads of the cell's frame from a ring slot by
  the raw API only (OPFS-SYNC `write`/`read`; OPFS-ASYNC `createWritable`…`close` and its read; IDB a one-`put`
  transaction and a `get`, plus a `put` of an `ArrayBuffer` beside the `Blob` (7.3); CACHESTORAGE `put` and `match` +
  read). Recorded: median ms a frame each way. **The gap** = the arm's integrated cost a frame (its writer's busy time a
  frame in L and W; its miss's read + re-check in R) − its floor.

### 8.3 · Cells, predictions, bars

Bars are the product's needs, judged per engine × size × throttle; a ranking among passers follows (8.5).

| cell | measured | bar (an arm passes) |
| --- | --- | --- |
| **L** the write during a fill: 125 MB/s for 10 s | missed ticks (share), paint delay p99, the feeders' delivered rate (ring stalls), frames unwritten 5 s after the last arrival, PSS growth of the browser's process tree, every frame read back exact after the run | missed share ≤ `none` + 1 % of ticks and delay p99 ≤ `none` + 4 ms; delivered rate ≥ 0.95 × `none`'s; nothing unwritten at +5 s; PSS growth ≤ `none`'s + its writes in flight × frame + 64 MiB; in ≥ 75 % of rounds; every frame exact in every round |
| **W** throughput, feeders credit-bound, 1 000 MB, 1× | MB/s from first arrival to last write; exact read-back | ≥ 125 MB/s (this host's fill, cache-io-thread) in ≥ 75 % of rounds; then ranked |
| **R-idle** a miss after a fill of 32 | 16 intents a run, each a frame not in memory: intent → read → re-check → painted, p50 / p99; the free-slot wait apart | p50 ≤ the frame's decode on this host + one display period (S1 3.0 + 16.7 ms; S2 47 + 16.7; S3 69 + 16.7: the exactness ADR's §3 and §9 as cache-io-thread (3) and cache-in-opfs M1 quote them) and p99 ≤ twice that, in ≥ 75 % of rounds |
| **R-busy** a miss during L's fill, S2 and S3 1× | as R-idle, the writer active and the ring as the fill leaves it | as R-idle |
| **B** a busy page: L and R-busy at S2 1× with a 50 ms long task every 100 ms on the page's main thread | as L and R | as L and R. Owed on WebKit before any arm is adopted there (§5); one period on Chromium and Firefox |
| **O** reopen, warm and process-cold: 256 × 512² and 32 × 3328 × 4096, clean link | **F** a fresh fill over `link_impair.py` (20 ms one way, 20 Mbit, 500-packet queue: M1's), as the unit `none`; each arm's reopen: store worker start → last frame read and re-checked | R ≤ 0.5 × F in every round (M1's rule), and R / n ≤ the frame's decode (§7's rule, cache-in-opfs). *Cold* is a new browser process on the kept profile, page cache as it is: labelled so, not a flash-cold read (that is P1) |
| **E** eviction, M3's sequence | four series A–D of 20 × S3 (520 MiB each), quota 1 300 MiB, B held open in a second tab from its open, then closed and A again | after A {A}; B {A, B}; C {B, C}; D {B, D}, B skipped as held; A again {A, D}; the refusal at the design's point (OPFS-SYNC `truncate`, OPFS-ASYNC the probe, IDB and CACHESTORAGE `estimate()`, all at open); every frame exact; every round |
| **K** a kill and a torn write, M4's | 64 × S3 on loopback, kept profile; `SIGKILL` of the process group once the store reports ≥ 32 written; half the rounds damage one present frame through the seam's test lever (the same lever for all four, through each arm's own API) before reopening | present on reopen ≥ written at the kill − the arm's writes in flight; the fill asks exactly the rest; the damaged frame fails its re-check, is reported and asked again; 64 / 64 exact; every round |
| **Q** quota near full | S2, 50 frames; the quota set to the series + 64 MiB; after the open, a ballast file in the same origin grows by 1 MiB every 10 ms until refused | no exception escapes the store; the fill and the paint go on (L's shown-frame bar); each written frame exact on reopen; the store's action is 7.5's mid-fill rule; every round |
| **T** two tabs | tab 1 fills S2, 50 frames; at 20 written, tab 2 opens the same series and asks every frame | tab 2 reads only present frames, each exact, its other frames misses fetched; tab 2 writes nothing (the store's write counter); tab 1 passes L's shown-frame bar; every round |
| **P** private window (Chromium incognito context; Firefox `browser.privatebrowsing.autostart`) | open, write and read back 32 × S2 in one tab | records which arms have a store and whether 32 / 32 read back exact; no bar: weighed by the verdict (§3) |

**Predictions** (*theory*; Chromium / Firefox, 1×; WebKit after them):

| cell | OPFS-SYNC | OPFS-ASYNC | IDB | CACHESTORAGE |
| --- | --- | --- | --- | --- |
| L shown frame | on time everywhere: nothing on the view thread | on time | on time | on time |
| L delivered rate | passes: floor ~21 / ~14 ms a frame at S2 (~810 / ~1 200 MB/s) | Chromium **marginal** at S1–S3 (~140 MB/s by its upper-bound floor, 7.2); Firefox passes with groups at S1 (~230 MB/s), S2–S3 (~310 MB/s) | Firefox S2–S3 ≤ ~340 MB/s, passes; **at risk at S1** (238 transactions/s, one in flight, each a commit round, unpriced); Chromium unknown | as IDB at S2–S3; Firefox adds Snappy and CRC32C in the parent: passes, unpriced; **at risk at S1** |
| W | the highest: ≥ 500 MB/s at S2 on both | ≥ 125 at S2–S3; Chromium S1 marginal | unknown; ≤ OPFS-ASYNC | unknown; ≤ IDB on Firefox (Snappy) |
| R-idle p50, Chromium S2 / S3 | ~29 / ~40 ms (A's *measured* 28.8 / 40.1): passes | ~52 / ~83 ms by `getFile()` (B's 52.0 / 83.4), ~30 / ~42 if the pilot picks the sync read: passes S2, **marginal at S3** (bar 85.7) by `getFile()` | ≥ OPFS-ASYNC's: **at risk at S3** | as IDB, streamed reads lower; **at risk at S3** |
| R-busy | within ~5 ms of R-idle with 2 MiB pieces; up to +21 / +33 ms whole-frame | up to one write in flight | up to one frame's write (7.3) | up to one put |
| B on WebKit | one main-thread wait a series: passes | **fails**: every call waits on the page's main thread (7.2) | **fails**, the same (7.3) | **passes**: no main-thread hop after the first call (7.4) |
| B on Chromium / Firefox | as L and R | as L and R | as L and R | as L and R |
| O warm | R ~0.2 / ~0.7 s against F ~7.5 / ~31 s (M1's *measured*): passes | passes (32 × ~83 ms ≈ 2.7 s at S3) | passes if a read ≤ ~0.4 s | passes as IDB |
| O cold | within 1.2 × warm: a cloud host keeps its page cache | the same | the same | the same |
| E | holds (M3 *measured* on both, after the Gecko fix) | holds if the probe refuses before close (Chromium traced; Gecko the pilot's check) | holds; Chromium's late removal absorbed by the bounded wait | holds |
| K | holds (M4 *measured*) | holds at S3 (G = 1) | holds: a killed process keeps committed `relaxed` writes in the OS's cache | holds; WebKit's unreverted batch caught by the re-check |
| Q | **no mid-fill refusal**: `truncate` at open reserved the series; the ballast is refused instead | a group refused mid-fill: the rule | a transaction aborted mid-fill: the rule | a `put` refused mid-fill: the rule |
| T | tab 2 reads by `getFile()`, slower than the handle | reads, as its own reads | a read-only transaction | `match` |
| P | Firefox: no store; Chromium: in RAM | the same | **a store on both** | **a store on both** (Chromium in memory if its path is empty, not traced) |

### 8.4 · A/A, VOID, saturation, mutants, pilot

* **VOID** (OPFS-SYNC′ against OPFS-SYNC, over a cell's rounds): L when the median |Δ missed share| exceeds 1 % of ticks
  or |Δ delay p99| 4 ms; W, R and O when the median ratio lies outside 0.90–1.10. A VOID cell claims nothing for any
  arm. State cells (E, K, Q, T, P) have no A/A; they are VOID for an arm whose mutant (below) was not caught.
* **Saturation**: an engine × size × throttle where `none` misses more than 5 % of ticks in L's median round claims
  nothing, in every cell at that point. The feeders stand in for three decoders without their CPU, so the host is less
  loaded than a real fill: a pass here is an upper bound on a phone, said in the result.
* **Mutants**, each once per engine and arm before its cell's rows are believed (`--mutant` in the rig):
  *drop-writes* (the store says written, writes nothing): W's read-back and O's present count must fail;
  *no-recheck* (a read skips its XXH3): K's damaged frame must be painted unreported, caught by the harness's own
  SHA-256; *slot-held* (a slot never freed): L's delivered rate must fall under its bar; *view-copy* (the view worker
  copies each frame before the post, C's old copy): L's delay p99 bar must fail at S2 1× on Chromium; *evict-newest*:
  E must fail; *tab-writes* (tab 2 writes): T's counter must fail. A mutant not caught makes its cell VOID for that
  arm until the harness is fixed and the cell rerun whole.
* **Pilot**, not counted, per engine, before its counted rows: only the settings each design names (7.1 the write
  piece; 7.2 G, writes in flight, the read, in that order; 7.3 the value on Gecko only; 7.4 puts in flight, then
  buffered or streamed, streamed only where a frame put from shared views reads back equal), by each design's own rule,
  a tie within 10 % keeping the first value. Each alternative runs 3 rounds alternated (a b b a a b). The picks are
  committed as `lab/cache-arms/pilot-<engine>.json` before the first counted row on that engine, then frozen.

### 8.5 · The rule, stated before any data

Per engine, over the non-VOID, unsaturated cells:

1. **An arm passes** when it meets every bar of 8.3 in every counted cell it ran. A cell an engine cannot run (an API
   absent, a lever missing) is named and judges nothing.
2. **Among passers**, rank by R-busy miss p99 at S2, then O's warm R at S3, then W at S2; a lead counts only at ≥ 10 %.
   All three within 10 %: the arm with fewer copies in script a frame (7.x tables) leads.
3. **No passer**: the result goes to the owner as measured, with every arm's gap over its floor (8.2) beside its failed
   cells, for CACHE-VERDICT-REVIEW's loser's question (§5).
4. **P** is reported beside the verdict: an arm that keeps a private window's frames where the leader cannot is named
   with the cells it passed; the verdict does not rank on it.

### 8.6 · Engines and the host

* **Chromium**: Playwright's bundled build (`/opt/pw-browsers/chromium-1243` on the host this was written on), its
  version printed in every row's first line. **Firefox 159** from Mozilla's release archive (reachable from the host,
  HTTP 200 at `ftp.mozilla.org/pub/firefox/releases/159.0/linux-x86_64/`, checked 2026-11-15), over WebDriver BiDi on
  Xvfb, as the last round ran it. Neither engine's quota lever is assumed: the run's first step on each engine checks
  that `navigator.storage.estimate()` reports the overridden quota (Chromium `Storage.overrideQuotaForOrigin`; Gecko
  `dom.quotaManager.temporaryStorage.fixedLimit`), and E and Q do not run where it does not.
* **WebKitGTK can run on this kind of host**: Ubuntu 24.04's archive offers `libwebkit2gtk-4.1-0` and
  `webkit2gtk-driver` (WebKitWebDriver) 2.52.6 (`apt-cache policy`, checked 2026-11-15); **not installed or run here**.
  CACHE-RUN installs them, then runs an API probe first (cross-origin isolation and `SharedArrayBuffer`;
  `createSyncAccessHandle`, `createWritable`, IndexedDB and `caches` in a dedicated worker); a cell whose API is absent
  is "not run: <API>". No quota lever for WebKitGTK is traced: E and Q are not run there unless one is found and checked
  as above. B is WebKit's first cell.
* **Order of work**, so a cut-short run leaves the most decided: Chromium (pilot, L, W, R, O, B, then E, K, Q, T, P),
  Firefox the same, then WebKitGTK (probe, B, L, R, O, W, K, T, P). Rows are pushed per cell as they land.
* **Host time**, from the last round's run lengths: ~10–12 host-hours an engine (L ~2.5, R ~2, B ~1.5, O ~1.4, state
  cells ~2.2, W ~0.9, pilot and mutants ~1.5), one run at a time. If CACHE-RUN is not done by 11-21 20:00,
  CACHE-VERDICT-REVIEW judges what is pushed (its brief).

### 8.7 · The phone cells

Checked 2026-11-15: P1–P3 (§6) are in `claude/phone-protocol:docs/phone-rows/next-round.md` §4, cell 5, quoted there
verbatim: P2 then P1, run only if CACHE-BUILD-OPFS-SYNC and its review are in the round's commit; P1 after a reboot (a
second sitting, named there as a departure from amendment 5); P3 only for arms that pass the cloud cells here. Nothing
is added to that file by this row.

**Fixtures and their limits.** Nothing has run for this section. It plans: a 4-vCPU cloud container without a GPU
(SwiftShader paint), Chromium and Firefox 159, WebKitGTK if its probe passes; synthetic 16-bit frames at three sizes;
feeders, not decoders; a userspace relay, not a radio; a warm page cache (cold here is a new process, not the disk).
No phone, no Safari, no breast ultrasound cine.

### 8.8 · CACHE-RUN's amendment, 2026-11-18, before any counted row

Forced by the host or by the build as `claude/cache-arms` `03777b30` left it (its README, *run once* and *smoke* notes
of 2026-11-15); written before the pilot's picks are read and before any counted row. Nothing here moves a bar.

1. **Chromium is 153.0.8010.12** (Playwright's bundled build on this host), printed in every row's settings line.
2. **The quota lever's check is a refusal, not `estimate()`.** On Chromium 153 `estimate()` still reports 10 GiB under
   `Storage.overrideQuotaForOrigin` (README, *run once*): §8.6's check is `quota-probe.js` (half the quota taken, 16 MiB
   over it refused), and §8.1's bounded wait for `estimate()` ends at once there.
3. **E on Chromium, IDB and CACHESTORAGE**: their check at open reads `estimate()`, which does not see the override, so
   their refusal comes mid-fill. E's "the refusal at the design's point" is read for those two arms on Chromium as
   *mid-fill, the lever's limit*, named in the result; the five sets and every frame exact still bind.
4. **Q and OPFS-SYNC**: one sync handle cannot use the override's whole room (under 877 MiB a `truncate` to 800 MiB was
   refused, README *run once*), so Q's quota of the series + 64 MiB may refuse OPFS-SYNC's `truncate` at open. Such a
   round is reported as *refused at open, nothing written*: it meets no mid-fill rule and counts as no pass of Q for
   that arm; the cell is not changed to fit.
5. **O's F is not built** (README: synthetic frames have no coded form to fetch). F is M1's *measured* fill, ~7.5 s for
   256 × 512² and ~31 s for 32 × 3328 × 4096 (§8.3's predictions quote it), labelled so in the result; R ≤ 0.5 × F
   judges against it, and R / n ≤ the frame's decode as written.
6. **The pilot's measures**, each design's rule (§7.1–7.4) read on the rig's rows: a write's cost a frame is the store
   worker's busy time p50 (`store.busyMsP50`) on a credit-bound run, W for OPFS-ASYNC's G (S1) and writes in flight
   (S2), and IDB's value (Gecko only); a miss is the intent-to-painted time of R's misses (`misses[].ms`), p99 in
   R-busy at S2 for OPFS-SYNC's piece (its write cost within 10 % as §7.1 says), p50 in R-idle at S2 for OPFS-ASYNC's
   read; CACHESTORAGE's write plus read is `busyMsP50 + readMsP50` in R-idle at S2, streamed only where its three
   rounds read back exact. The driver and the rule are `claude/cache-arms:lab/cache-arms/rows/pilot.sh` and `pilot_pick.py`.
7. **Each arm carries its own picks** (`lab/cache-arms/pilot-<engine>.json`): the rig applied one `--pilot` string to
   every arm, and OPFS-ASYNC and CACHESTORAGE both read `inflight`. A harness change after the build's review
   (`claude/cache-arms` `5b86cbb9`, test first, two mutants killed), named for CACHE-VERDICT-REVIEW; L's PSS slack and
   K's writes in flight follow each arm's own picks.
8. **One job at a time, each under two hours**: the container stops a background job at its two-hour limit, so a cell
   (one engine × size × throttle) is one job, its rows kept whole or renamed `.partial` and counted in no bar.

## 9 · Results (CACHE-RUN, 2026-11-18 to 11-19)

*Measured*, by §8 as pre-registered and §8.8's amendment; a session that wrote none of §1–§8 or the builds. Rows, the
driver and the bars' script are on `claude/cache-arms` (`e988f9c6`): `lab/cache-arms/rows/<engine>/`, `counted.sh`,
`mutants.sh`, `results.py`; each engine's whole table is `rows/<engine>/results.md`. The verdict and the loser's
question are CACHE-VERDICT-REVIEW's.

**Fixtures and limits.** One 4-vCPU, 16 GiB cloud container, no GPU (SwiftShader paint), one run at a time; Chromium
153.0.8010.12 (Playwright's) headless; Firefox 159.0 (Mozilla's release tarball, its SHA256SUMS checked) on Xvfb;
synthetic 16-bit frames at S1 512², S2 2560 × 3328, S3 3328 × 4096; feeders, not decoders (a pass is an upper bound on
a phone, §8.4); a warm page cache (O's *cold* is a new process, not the disk); O's F is M1's *measured* fill (§8.8 5),
not run here. No phone, no Safari, no breast ultrasound cine. Two cells were cut by container restarts and rerun whole
(Chromium R-busy S3, B; the cut rows are kept as `.partial`, counted in no bar).

**Saturation (§8.4).** `none`'s median missed share in L: Chromium 0.0 % at S1–S3 1×, 0.2 % at S1 4×, 1.3 % at S2 4×,
**6.5 % at S3 4×: saturated**, so S3 4× claims nothing (no arm cell runs there). Firefox 0.0–0.2 % at every point
run *but two*: **18.0 % at S2 4× and 34.0 % at S3 4×, saturated** (corrected by CACHE-VERDICT-REVIEW, §10; this line
first said 0.0–0.2 % everywhere). No arm cell runs at either point, so no cell below changes.

**A/A (§8.4).** Within its bounds in every cell but **Chromium W at S1: VOID** (median ratio 0.890), so that cell
claims nothing for any arm.

**Mutants (§8.4).** Chromium: all seven caught in all four arms. Firefox: caught, but *tab-writes* is not caught for
OPFS-SYNC and IDB (tab 2's `readerWroteNothing` stays true), so **Firefox T is VOID for those two arms**; *evict-newest*
did not run (E's lever, below).

**Not run, named (§8.5 1).** Firefox **E and Q**: Gecko's quota lever (`dom.quotaManager.temporaryStorage.fixedLimit`)
does not hold by the run's own check (16 MiB over the quota not refused), so neither runs (§8.6). **WebKitGTK** 2.52.6
(Ubuntu 24.04's `libwebkit2gtk-4.1-0`, MiniBrowser over WebKitWebDriver; `webkit-probe.mjs`,
`rows/webkitgtk/probe.jsonl`): cross-origin isolated, yet **no `SharedArrayBuffer`** on the page or in a worker, and no
OPFS (`navigator.storage.getDirectory` a `TypeError`); IndexedDB and `caches` present. The slot input is shared
memory, so every WebKitGTK cell is *not run: SharedArrayBuffer*.

**Per cell, each arm: pass or fail by §8.3's bar** (*measured*; the A/A arm and `none` apart; medians):

| cell | engine | OPFS-SYNC | OPFS-ASYNC | IDB | CACHESTORAGE |
| --- | --- | --- | --- | --- | --- |
| L S2 1× (12 rounds) | Chromium | fail: PSS 0/12 | **pass** | fail: PSS 0/12 | fail: PSS 7/12 |
| | Firefox | pass | pass | pass | pass |
| L S1 1× | Chromium | fail: PSS 1/6 | fail: PSS 0/6 | fail: PSS 0/6 | fail: PSS 0/6 |
| | Firefox | fail: PSS 1/6 | fail: PSS 3/6 | fail: PSS 0/6 | fail: PSS 0/6 |
| L S3 1× | Chromium | fail: PSS 2/6 | pass | fail: PSS 0/6 | pass |
| | Firefox | pass | pass | pass | pass |
| L S1 4× | Chromium | fail: PSS | fail: PSS | fail: PSS, delivered 0/6 | fail: PSS |
| | Firefox | fail: PSS | fail: PSS | fail: PSS | fail: PSS |
| W S1 / S2 / S3 (MB/s) | Chromium | VOID / 2 422 / 2 535 | VOID / 493 / 480 | VOID / 254 / 270 | VOID / 565 / 554 |
| | Firefox | 871 / 1 844 / 1 635 | 448 / 704 / 813 | 136 / 234 / 238 | 201 / 331 / 319 |
| R-idle S2 / S3 miss p50 (ms) | Chromium | 33 / 33 pass | 33 / 33 pass | 49 / 62 pass | 58 fail (5/10) / 83 pass |
| | Firefox | 34 / 65 pass | 34 / 68 pass | 89 / 152 fail | 101 / 169 fail |
| R-idle S1 1× and 4× | both | pass (16–17) | pass | pass | pass |
| R-busy S2 / S3 miss p50 (ms) | Chromium | 33 / 34 pass | 33 / 50 pass | 50 fail (7/10) / 80 fail (5/10) | 74 / 105 fail (0/10) |
| | Firefox | 34 / 67 pass | 34 / 68 pass | 151 / 222 fail | 115 / 179 fail |
| B S2 | Chromium | fail: PSS 0/6 (R pass) | fail: PSS 3/6 (R pass) | fail: PSS (R pass) | fail: PSS (R pass) |
| | Firefox | pass | pass | fail: PSS, R 0/6 | fail: R 0/6 |
| O S3 warm / cold (ms) | Chromium | 648 / 653 pass | 749 / 743 pass | 1 462 / 1 332 pass | 2 128 / 2 069 fail (7/10, 9/10) |
| | Firefox | 697 / 748 pass | 916 / 1 036 pass | 3 697 / 3 731 fail | 4 158 / 4 287 fail |
| O S1 (256 frames) warm / cold (ms) | Chromium | 93 / 78 pass | 475 / 373 pass | 488 / 405 pass | 695 / 617 pass |
| | Firefox | 142 / 315 pass | 1 173 / 1 314 fail | 707 / 924 fail (cold 1/10) | 870 / 1 080 fail |
| E | Chromium | pass 4/4 | pass | pass | pass |
| K | Chromium | pass 4/4 | pass | pass | pass |
| | Firefox | pass | pass | pass | fail: 2/4 errored (`written` of null) |
| Q | Chromium | fail 0/4: refused at open (§8.8 4) | pass | pass | pass |
| T | Chromium | **fail 2/4: tab 2 read 3 frames not exact** | pass | pass | pass |
| | Firefox | VOID (mutant) | pass | VOID (mutant) | fail: 4/4 a navigation timeout |
| P (no bar) | Chromium | a store, 32/32 exact | the same | the same | the same |
| | Firefox | no store (`SecurityError`) | no store | a store, exact | a store, exact |

L's PSS growth, median MiB, `none` / OPFS-SYNC / OPFS-ASYNC / IDB / CACHESTORAGE: Chromium S1 25 / 125 / 128 / 1 262 /
96, S2 25 / 123 / 94 / 1 248 / 118, S3 34 / 138 / 138 / 1 288 / 126; Firefox S1 165 / 236 / 227 / 500 / 707, S2
178 / 111 / 53 / 182 / 1, S3 180 / 136 / 64 / 125 / 217. The bar's slack is the arm's writes in flight × frame + 64
MiB, so at S1 (0.5 MB frames) it is ~64 MiB, and Firefox's `none` grows ~170 MiB on its own.

**Against the predictions (§8.3), where they missed:** L's shown frame held as predicted (no arm fails a missed-share
or delay bar at 1×); **PSS, which no prediction priced, fails every arm at S1 on both engines**, and Chromium's IDB
grows ~1.25 GiB at every size. W: OPFS-SYNC highest as predicted (≥ 1.6 GB/s); OPFS-ASYNC's "Chromium S1 marginal"
did not happen (287 MB/s, though that cell is VOID). R-idle: OPFS-SYNC ~33 ms at S2 against ~29 predicted; OPFS-ASYNC
with the sync read ~33 / ~33 against ~30 / ~42; IDB and CACHESTORAGE "at risk at S3" passed on Chromium (62, 83 ms) and
failed at S2 as well as S3 on Firefox. R-busy: CACHESTORAGE's "up to one put" was ~+16 / +22 ms on Chromium and failed.
O: CACHESTORAGE and IDB on Firefox exceed R / n ≤ decode at S3 and S1. Q: OPFS-SYNC refused at open, as §8.8 4
foresaw. **T on Chromium's OPFS-SYNC is unpredicted and the most serious row**: tab 2, reading by `getFile()` while tab 1
writes through its handle, ended with 3 frames over 4 rounds that the harness's SHA-256 found not exact
(`verify.notOk` 2, 0, 1, 0) while the arm's own re-check reported none damaged (`read.damaged` empty); where the
bytes went wrong is not traced here. P: as predicted (Firefox's OPFS
has no store in a private window).

**By §8.5.** No arm meets every bar in every counted, non-VOID, unsaturated cell on either engine (L at S1 fails all
four on both), so rule 3 applies: the result goes to the owner as measured, each arm's failed cells above, its floors
(`floor.writeMs`/`readMs` in every timing row) beside them for CACHE-VERDICT-REVIEW's loser's question. P is reported
beside: Firefox's OPFS arms keep nothing in a private window; IDB and CACHESTORAGE do.

## 10 · Verdict review (CACHE-VERDICT-REVIEW, 2026-11-19)

*By a session that wrote none of §1–§9, the designs, the builds or the run.* It ran no cell. It read the rows of
`claude/cache-arms` at `e988f9c6` and the rig's code, and ran one probe of its own (below, T). Every count here was
**recomputed from the raw rows** by a script written for this review, not `results.py`, with §8.3's bars and §8.4's
VOID and saturation rules as written. Fixtures and limits are §9's: one 4-vCPU cloud container, Chromium 153 headless,
Firefox 159 on Xvfb, synthetic 16-bit frames, feeders and not decoders, a warm page cache, O's F taken from M1. No phone,
no Safari, no breast ultrasound cine.

### 10.1 · The recomputation

§9's per-cell table holds **cell for cell**: the same arm passes or fails every cell, with the same round counts and
medians to the millisecond or MiB, and the A/A ratios are the same (Chromium W S1 0.890, VOID; every other cell within
its bounds). There is **one error, now corrected in place in §9**. Firefox's `none` misses 18.0 % of ticks at S2 4× and
34.0 % at S3 4×, so both points are saturated, as the last round found (§8.2). §9 said 0.0–0.2 % at every point. No arm
ran at either point, so no verdict moves.

### 10.2 · The verdict by §8.5, per engine

* **Chromium 153: no arm passes; rule 3.** OPFS-SYNC fails L's PSS bar at S1, S2, S3 and S1 4×, and B's; Q, refused at
  open (§8.8 4); and T, 2 of 4 rounds. OPFS-ASYNC fails L's PSS bar at S1 and S1 4×, and B's (3 of 6 rounds). IDB fails
  L's PSS bar at every point, its delivered rate at S1 4×, and R-busy at S2 and S3. CACHESTORAGE fails L's PSS bar at
  S2 (7 of 12), S1 and S1 4×, and B's; R-idle at S2 (5 of 10); R-busy at S2 and S3 (0 of 10); and O at S3.
* **Firefox 159: no arm passes; rule 3.** OPFS-SYNC fails L's PSS bar at S1 and S1 4× only (T is VOID for it; E and Q
  were not run). OPFS-ASYNC fails L's PSS bar at S1 and S1 4×, and O at S1. IDB fails L's PSS bar at S1 and S1 4×; R at
  S2 and S3, idle and busy; B; O at S3; and O at S1 cold. CACHESTORAGE fails L's PSS bar at S1 and S1 4×; R at S2 and
  S3; B's R; O at S3 and S1; K (2 of 4 rounds errored); and T (4 of 4 rounds timed out).
* **WebKit: nothing judged.** WebKitGTK 2.52.6 has no `SharedArrayBuffer` and no OPFS (§9). B, the cell that would
  separate the arms on WebKit (§8.3), is still owed before any arm is adopted there.

**What the "no passer" rests on** (a reading of the verdict, not a second verdict). On Firefox, OPFS-SYNC fails one bar
in one cell family: L's PSS bar at 512². Its median round sits 7 MiB over the bar at S1 1×, while its own A/A copy
(OPFS-SYNC′) differs from it by up to 23 MiB of PSS in that cell. On Chromium, OPFS-ASYNC fails PSS bars only: L at
S1, L at S1 4× and B. Across the cells, the A/A pair's median |ΔPSS| is 5–39 MiB and its maximum 16–101 MiB, against
a slack of 64 MiB at S1. §8.4 gives PSS no VOID rule, so these failures stand as written. They are failures by a margin
the rig cannot resolve, and the verdict says so rather than re-judging them.

### 10.3 · The loser's question (§5), per arm and failed cell

**The gap** is the integrated cost minus the floor (§8.2), as medians: for a read, `readMsP50` − `floor.readMs`; for a
write, `store.busyMsP50` − `floor.writeMs`. It prices time only. It says nothing about a PSS failure. For OPFS-ASYNC
and CACHESTORAGE it is **negative in every write cell** (Chromium L S2: busy 15.0 against a 54.2 ms floor for
OPFS-ASYNC, 29.1 against 50.7 for CACHESTORAGE), because the integrated arm pipelines writes (`inflight=3`, groups)
while the floor times one at a time. A write gap is therefore not read for those two arms.

| arm, engine | failed cell | gap over floor, or what prices it | whose loss | a change its sources allow (§10.4) |
| --- | --- | --- | --- | --- |
| OPFS-SYNC, both | L PSS at S1 (Chromium also at S2, S3, B) | not a time cost. Chromium: ~+100 MiB over `none` at every size, its A/A copy alike; Firefox: +7 MiB over the bar at S1 | **open**: the growth is not traced to a process, and its size does not scale with the frame | none named until traced: §10.4 (1) |
| OPFS-SYNC, Chromium | Q | refused at open: one handle cannot `truncate` to the series under the override (§8.8 4) | **the option's** on this lever, as §8.8 4 foresaw | none: a stepped `truncate` meets the same limit mid-fill, which is Q's rule |
| OPFS-SYNC, Chromium | T, 2 of 4 | not a time cost: see *T* below | **open**: no row shows a wrong frame painted | §10.4 (3) |
| OPFS-ASYNC, both | L PSS at S1 (Chromium also B) | not a time cost: +37 MiB (Chromium), +10 MiB (Firefox) over the bar at S1 | **open**, as OPFS-SYNC's | §10.4 (1) |
| OPFS-ASYNC, Firefox | O S1 | 4.6 ms a frame against the 3.0 ms bar; floor read 3.9 ms at S1. With `read=sync` the arm opens and closes a sync handle for every frame read (`arms/opfs-async.js` `read`), 256 times for O's series | **the build's**: per-frame cost, not the API's | one handle a group for a reopen: §10.4 (4) |
| IDB, Chromium | L PSS at every size | +1 144 to +1 173 MiB over the bar. The arm's growth over `none` is 1 223–1 254 MiB at every size, and L's fill is 125 MB/s × 10 s = 1 250 MB = 1 192 MiB whatever the frame size: **theory**, every frame's `Blob` held until the run ends. Not traced to the blob store | **the build's** if the theory holds: `valueOf` makes a `Blob` a frame; §7.3 limits the `ArrayBuffer` value to Gecko | `value=buffer` on Chromium: §10.4 (2) |
| IDB, Chromium | R-busy S2, S3 | read 19.6 against a 16.6 ms floor (gap 3.0); the p99, 103 / 169 ms, is a read waiting behind the one write transaction in flight (README, *IDB as built*) | **the option's** with one transaction in flight, as built | none named |
| IDB, Firefox | R S2, S3; B; O S3, S1 cold | read 72.6 against a 66.3 ms floor at S2 idle (gap 6.3), 104.0 against 92.7 at S3: **the floor alone is over the bar** (63.7 / 85.7 ms) | **the option's** on this host | none |
| CACHESTORAGE, Chromium | R-idle S2, R-busy S2/S3, O S3 | read 36.5 against a 33.1 ms floor at S2 idle (gap 3.4); the rest of the miss is shared with every arm (OPFS-SYNC: 33 ms miss for a 7.4 ms read) | **the option's**: floor plus the shared path sits at the bar | none |
| CACHESTORAGE, Firefox | R S2, S3; B; O S3, S1 | read 80.2 against a 74.0 ms floor at S2 idle: the floor alone is over the bar | **the option's** | none |
| CACHESTORAGE, Firefox | L PSS S1 (+477 MiB over the bar) | not a time cost; not traced | **open** | §10.4 (1) |
| CACHESTORAGE, Firefox | K 2 of 4 errored (`written` of null); T 4 of 4 a navigation timeout | the harness's error path or the arm's: not traced | **open** | §10.4 (5) |
| CACHESTORAGE and IDB, Chromium | L PSS S1 4×; IDB delivered rate at S1 4× | as their L rows | as above | as above |

**T, Chromium, OPFS-SYNC.** §9 calls this the most serious row: tab 2 "ended with 3 frames ... not exact while the
arm's own re-check reported none damaged". Reading the code moves two things.

1. The re-check reporting none is **by design, not a miss of the re-check**. In a reading tab a failed re-check is a
   miss and never a damaged frame (`store.js` `read`, §8.1: "a re-check failure there is a miss, never a damaged
   frame"), so `read.damaged` is empty whatever tab 2 read.
2. **The three are `verify`'s count**: SHA-256 run after the cell, over `read.hits`, each re-read through the store
   (`store-worker.js` `verify`). It pushes an index to `wrong` both when that re-read is not a hit (the read failed, or
   its XXH3 failed and became a miss) and when SHA-256 differs. The row cannot tell the two apart. A wrong frame
   passing XXH3 needs either an XXH3 collision or the slot's bytes changing between the check and the hash. The slot
   is claimed atomically (`ring.js` `claim`), and this review found no writer to it.

So **no row shows a wrong frame reaching a paint**; three re-reads during tab 1's fill failed, for a reason the rows do
not record. **Measured** by this review, as a probe and not a cell: Chromium 157.0.8103.78 headless, one page and its
worker; the worker writes 40 frames of 17 MiB through a sync handle at ~130 ms apart while the page reads earlier frames
by `getFile()`. Result: 343 of 343 reads exact, no exception. That does not reproduce it, so the cause is open. The
Chromium build is newer than the run's, the reader is in the same tab, and the probe and its script are not committed
(scratch). T stays a fail for OPFS-SYNC on Chromium as the rule reads it. It needs the record in §10.4 (3) before it
can mean more.

### 10.4 · The amendment for one more interleaved run (owed, not run in this queue)

Written 2026-11-19 by this review, after reading §9's rows. It is pre-registered for **the next run only**: it re-judges
nothing above. Chromium (the run's build, printed) and Firefox 159; arms `none`, OPFS-SYNC, OPFS-SYNC′, OPFS-ASYNC, IDB,
with the picks of `pilot-<engine>.json` unless a line below changes one. Williams order, one period at least.

1. **L at S1 1× and S2 1×, 12 rounds each, PSS by process.** For each process of the tree, record PSS at the baseline
   and at the peak, with its type from its command line (browser, renderer, GPU, utility or storage). Add **a PSS VOID
   rule**: L is VOID for its PSS bar when the A/A pair's median |ΔPSS| exceeds 32 MiB, half the S1 slack. *Predicts*:
   OPFS-SYNC's ~100 MiB over `none` on Chromium sits in one process and does not scale with the frame. If it is in the
   storage or utility process, it is the engine's per-origin cost of opening OPFS and the bar should price it as a
   constant. If it is in the renderer, it is the rig's.
2. **IDB with `value=buffer` on Chromium** (§7.3 limits it to Gecko), beside IDB as built. *Predicts*: L's PSS growth
   over `none` falls from ~1.2 GiB to under the bar, at a write floor of ~73 ms a frame at S2 against the `Blob`'s ~60
   (*measured*, the rows' `floor.writeBufferMs`), still ≥ 125 MB/s in W. If the growth stays, the theory in §10.3 is
   wrong and the cause is open.
3. **T on Chromium, OPFS-SYNC, 12 rounds**, with `verify` recording, for each index, the re-read's `hit`, its `why`,
   the XXH3 result and the SHA-256 result. *Predicts*: every non-exact index is a failed re-read (`hit` false) and none
   is a SHA mismatch after a passing XXH3. A single mismatch after a passing XXH3 is a correctness defect: it blocks
   OPFS-SYNC until it is traced.
4. **OPFS-ASYNC with one sync handle a group for a reopen** (opened at the group's first read and closed after its
   last), O at S1 and S3. *Predicts*: Firefox O S1 falls from 4.6 to under 1 ms a frame (one open per 16 frames) and
   passes. S3 (G = 1) is unchanged.
5. **CACHESTORAGE's K and T on Firefox**, with the error's stack recorded, before any of its Firefox losses are called
   the option's in K and T.

IDB's and CACHESTORAGE's read losses are **the option's** (§10.3: the API's floor alone meets or exceeds the bar on
Firefox, and sits at it on Chromium). They get no line here.

### 10.5 · What this leaves

* **Measured, on this host:** OPFS-SYNC passes every read, reopen and write-rate cell on both engines, and OPFS-ASYNC
  every one but Firefox's O at S1, a per-frame cost of its build (§10.3). What else keeps them from passing is the PSS
  bar at 512², at a margin the rig cannot resolve; T on Chromium for OPFS-SYNC; and B's PSS on Chromium for
  OPFS-ASYNC. IDB and CACHESTORAGE lose R and O on
  Firefox by their own APIs' floors.
* **Not decided here:** a store. The cache stays off; turning it on is the owner's. The phone's P1–P3
  (`claude/phone-protocol:docs/phone-rows/next-round.md` §4, cell 5) and WebKit's B remain owed, and §10.4 is owed
  before any arm is recommended.

## 11 · The cache for the evaluation release (CACHE-DESIGN-1130, 2026-11-30)

Written 2026-11-30 by row CACHE-DESIGN-1130 (`claude/work-ledger:docs/queue-2026-11-30.md`), marked Fable and run by
an Opus session, which wrote none of §1–§10. **Theory and design only: nothing built or timed.** Labels: **source**
(quoted from the file named), **theory**, **derived** (arithmetic on the numbers named), **measured** (the file named,
with its fixtures). Code read at `claude/eval-release` `1fdb51eb`; decisions at `claude/reviews-2026-11-28` `aabe77bf`
(`docs/decisions/cache.md`, `view-target.md`, `docs/proposals/simplify-fable.md` §P7, `docs/reviews-2026-11-27.md`
§5); `claude/docs-client` `6120da78` (`cache-options.md` §3, `design.md`); `docs/adr/exactness-in-production.md`
§*A client cache* and `docs/native/README.md` §8.4 at `claude/eval-release`.

**Fixed in place 2026-12-01** by row CACHE-DESIGN-1130-FIX for §11.13's blockers: how each closed is at §11.13's end.
Three places rest on owner answers still pending, each marked *provisional* (§11.11). Re-reviewed the same day (§11.14): no
blocker; four corrections the build takes as part of §11.6. **Built** the same day (§11.15), with the owner's answers of Amendment 2.

**The owner's requirement** (2026-11-30, the brief): once a frame is held, it is never fetched again; the cache
replaces the refetch paths, it does not sit beside them. Goals in order: latency, then the lowest server and network
cost per reading session (`README.md` §Purpose).

### 11.1 · What fetches a frame twice today

Every path at `claude/eval-release` by which bytes that already reached the tab are asked of the wire again:

| # | path | where | what is lost |
| ---: | --- | --- | --- |
| 1 | a frame let go by the memory window, then wanted again (the two-frame rock: 10 of 96 starts at W = 15, **measured**, WINDOW-WHOLE-GROUPS-MEASURE) | `store.js` `#farthest` lets it go; with no cache `controller.js` `want()` stops at the window and `FrameStore.want` sends the miss | the decoded frame, and no copy of its bytes anywhere |
| 2 | a group's keyframe asked again when the want moves into a group already begun | `downloader.js` `setWant` widens every want to `wholeGroups`; an acknowledged frame's record is deleted (`ack`), so `serveWant` counts the keyframe unsent | the keyframe's bytes, gone with its decode |
| 3 | a late frame of an ended run, dropped on arrival and asked again | `downloader.js` `arrived`: `rec?.state !== "wire"` returns | bytes that arrived and were never decoded |
| 4 | a frame lost with its decoder | `downloader.js` `again()`: "Its coded bytes went with the decoder, so the frame is asked of the wire again" | the only copy, transferred to the decoder |
| 5 | every reopen of a series | the cache is off unless the lab's `?writer=` names one | everything |
| 6 | the exact frame on each press | `controller.js` `showExact` asks `exactClient.requestFrame`; `design.md` §Rules: "never cached" | the exact frame's bytes |

The four backward waits at 31, 23, 15, 7 are not a refetch; they and path 3 are WINDOW-REFETCH-DIAGNOSIS's.

*Shelved 2026-12-11 (KEEP-ARRIVALS-SHELVE; the line above kept, path 3 stays open in the product):* KEEP-ARRIVALS-BUILD closed
path 3 on `claude/keep-arrivals-build` `c71759784` (PR 518): the session handed a frame outside its fill to the fill's callback,
`owed` false (TS and WASM, `frame-session.ts` `deliver`), and the downloader kept a frame whose record was forgotten coded when the
want still named it (`keepLate`). Measured on the relay (`claude/work-ledger:docs/queue/KEEP-ARRIVALS-BUILD/`, `dbts_b1-q8-g8`
alone, cells J1 and J3, 3 rounds, presets interleaved; no real link, no phone): a far jump under read-ahead or whole series threw 5
frames (2.37 MB) away on DEEP18 and LOSS and fetched them again, none after; on demand and window nothing was savable; the jump's
time tied. Its review (KEEP-ARRIVALS-BUILD-REVIEW) found no blocker, but M1 (the timing rule fired on LOSS J1 window, x1.47, and
was overridden by an A/A-armed rerun; the cell is bimodal, so unsettled) and m2 (the lab's telemetry counts unowed frames as
delivered). Not adopted, the owner's word: not for the product; small or no benefit (read-ahead and whole series are not the
default); a cost in the implementation; other costs not yet found. Merged `--no-ff` into `claude/release-v0` at `a5284f2b1` and
reverted by the next commit, so the code is in the history only: revert the revert to bring it back.

### 11.2 · The reasons for a cache, tested

Numbers for `dbts_b1`'s view (`dbts_b1-q8-g8`, 50 frames of 2560 × 3328, 16-bit samples) unless named: coded
23 208 296 bytes the series, ~0.46 MB a frame; decoded 17.0 MB a frame, 852 MB the series; on the one phone a decode of
133–135 ms a frame on one decoder, ~21 frames a second over three, the fill decode-bound (decode floor 0.89–0.91 of
the fill) (all **measured**, `cache-options.md` §3, one phone, one evening). The view is 0.07–0.22 of the exact
series' bytes (**measured**, three volumes, `delivery-per-link.md` §3).

| reason | the mechanism | the numbers | coded kept | decoded kept |
| --- | --- | --- | --- | --- |
| **R1 server reads** (the owner's) | a frame sent once is read from the server's store once a session | the rock: 10 of 96 starts refetched (**measured**); a read down `dbts_b1` and back at W = 15 asks up to 35 of 50 frames twice, ×1.7 the series' bytes (**derived**, window arithmetic); a reopen asks the whole series again, 23.2 MB (**derived**) | survives | survives |
| **R2 network** (the owner's) | the same bytes, off the link | as R1 | survives | survives |
| **R3 radio time and battery** (the owner's) | a phone's radio is on while bytes move; fewer bytes, less radio time | 23.2 MB at LTE's 50 Mbit/s is ~3.7 s of radio at line rate, before any tail (**derived**); the energy is not measured here (**theory**) | survives | survives |
| **R4 decode work** (the owner's) | a held frame not decoded again | coded: a revisit of a let-go 8-frame group costs up to 8 × 133–135 ms of one decoder (**derived**); decoded: one read and XXH3 of 17 MB, unmeasured on a phone; 22.3 ms for 27.3 MB warm in the cloud (**measured**, frame-path) | **does not survive**: it re-decodes | survives, if the phone reads and hashes 17 MB faster than it decodes (P1, unmeasured) |
| **R5 a simpler client** (the owner's) | one owner of "are these bytes here?" | coded, in the downloader: one rule ("a frame whose bytes are kept is dispatched from them") closes paths 1, 2, 4, 5 and 6 in both views, and removes the view's three writers and its read-back path (§11.6: ~1 000 lines out, ~250 in, **derived**); decoded: a writer, a re-check, a lock and a hold-until-written rule in the view, the page view without one | survives | **does not survive** |
| **R6 latency of a revisit** (added) | a held frame skips the wire | an exact frame on CR (400 ms RTT) took 6.2–7.1 s, on LTE 459–689 ms (**measured**, `delivery-per-link.md` §3); a coded revisit pays the decode alone (**derived**) | survives where the wire binds; nothing gained where the decode binds | survives everywhere P1 holds |
| **R7 the link dropping** (added) | held frames stay readable with no link | a lift, a dead zone: the held series is still read (**theory**) | survives | survives |
| **R8 the fill's speed** (added, a cost) | the cache's writes must not slow the fill | a fill writes at its decode rate. **Phone** (`dbts_b1`, ~21 frames a second): decoded ~358 MB/s, coded ~10 MB/s (**derived**), against write rates the CDD promises as floors, "at least 5 MB/s" and class V "at least 150 MB/s" sequential (**source**, Android CDD [8.2/H-0-1], [8.2/H-1-1], as quoted in `cache.md` §4); the owner's phones' sustained write is **unknown**. **Desktop** (the cloud host): a decoded fill writes 125 MB/s (§8.3 W, cache-io-thread), and OPFS-ASYNC wrote 493 / 480 MB/s at S2 / S3 on Chromium (**measured**, §9, one 4-vCPU container, synthetic frames), so decoded frames keep up there ~4× (**derived**) | a write behind holds at most the series' 23 MB in memory, so nothing waits, on any device (**derived**) | the window's fill is not slowed: "frames wait in memory until written" (`cache-options.md` §3, **source**). A frame leaves the window only once written, so where the flash writes under the decode rate the fill past the window (the series written through) slows to the flash's rate, ×2.4 at the class-V floor on a phone (**derived**); on the desktop host, not at all (**derived**). Open on a phone until measured *(corrected 2026-12-01, B3: it read "under ~358 MB/s the fill slows to the flash's rate", without saying which fill, and set the phone against floors as if measured)* |
| **R9 flash and quota** (added, a cost) | bytes written per series first opened | 852 MB against 23.2 MB, 37 times more; ~90 series against ~3 300 at 60 % of a 128 GB phone (**derived**, `cache-options.md` §3) | 1× the wire | 37× the wire |

**What survives.** R1, R2, R3, R6 and R7 survive for any cache that keeps what arrived. R4 survives only for decoded
frames and only where P1 comes out under a decode. R5 survives only for coded bytes kept where the wire is decided.
R8 decides nothing by theory alone: on the desktop host decoded frames keep up ~4× (**derived** from **measured**
rates); on a phone they keep up only if its flash sustains ~358 MB/s, which no phone here was measured at. Coded bytes
keep up on every device at any rate a phone promises, so they are the **base**; decoded frames are an arm that
CACHE-WRITE-CELLS measures (Amendment 1: "measured as an arm, not dropped by theory"), with §11.7's rule for its
result written before it runs. *(Corrected 2026-12-01, B3: it read "R8 is decisive: decoded frames cannot be the
guarantee … on a phone whose flash writes under ~358 MB/s", which this file's §9 rates contradict on the desktop.)*

### 11.3 · The criteria, written before the choice

§8.3's bars measured stores at three frame sizes. The product needs fewer, and some differently. (§11.3 and §11.5 landed
in one commit, `35e39006`: the criteria came before the choice in the text's order, not provably in time. N8 is the
owner's, N9 the release's order; neither is derived from D4.)

| # | criterion | from | why the product needs it |
| ---: | --- | --- | --- |
| N1 | **Once.** A frame whose decode did not fail (`exact` `true`, or `unchecked` for a series without frame digests, the AV1 view; **provisional: the owner's answer pending**, §11.11 question 3) is never asked of the wire again while the tab lives, nor across tabs and visits while the store holds it. Exceptions, each counted: a kept copy that fails its check, asked once; a frame not kept because the memory store is full (§11.6, where OPFS refuses); the opening run, only if §11.6's pre-stated rule falls back. Counted as asks per index | the owner's requirement | the requirement itself |
| N2 | **No slowdown.** First picture, fill and jump no slower than the parent's, interleaved; nothing the cache does is waited on by the fill or the paint | standing rule; replaces L and W | §8.3's L and W asked whether writes keep up without touching the paint; a cache nothing waits on answers both by construction, and the timed cells check it |
| N3 | **A revisit no later than today's refetch** | replaces R and O | R and O's "≤ a decode" bars encoded the no-re-decoding rule; the product needs a revisit never slower than what it replaces |
| N4 | **Exact or refused; the view as it arrived.** Every frame painted as exact passed the check a first arrival passes; a kept view frame is the bytes that arrived, by their stored XXH3, and is never labelled exact; a damaged or torn copy is found before use, dropped and asked once | T, K | the clinical invariant (`exactness-in-production.md`) |
| N5 | **No memory per frame.** The cache's memory does not grow with the frames it keeps; its constant is reported, not barred, in this release | replaces L's PSS bar | the 64 MiB slack was set by the rig's 512² frame, not by a product need; the constant (~90 MiB on Chromium, **measured**, `cache.md` §2) goes to the phone's cell M |
| N6 | **Every engine runs the product.** A store refused (private window, no OPFS, quota) falls back; the view never fails for it | P, Q | readers' browsers |
| N7 | **Nothing evicted** in this release: a full store keeps that series' new frames in memory (**provisional: the owner's answer pending**, §11.11 question 5); after this release, at the least never a series open in a tab | E; Amendment 1, 20:35: "no eviction from the cache" | a tab's revisits, and the owner's word *(corrected 2026-12-01, B3: it read "Never evict a series open in a tab", and §11.6 evicted the others; 2027-01-02: on `claude/store-frees-old-series` a full store frees the least recently opened other series, §11.20)* |
| N8 | **Simpler.** Fewer lines, one place decides wire or local | the owner (R5) | the release is to be simplified before `main` |
| N9 | **Both views.** It works whatever VIEW-DECISION picks | the release's order | the view is decided 12-01, after this design |

**Among passers**, rank by revisit latency, then reopen latency (latency first), then bytes written. Dropped from
§8.3: W's 125 MB/s (the wrong question for coded bytes), R's and O's decode-relative bars (N3 replaces them), B as a
gate (kept as a cell on WebKit after this release, §11.7).

### 11.4 · The options

**What a design can change**, beyond the store: what is kept (coded, decoded, both); where it is kept (the
downloader, which holds a frame's bytes and decides the wire, or the view's frame store, which holds decoded frames);
the in-tab tier (the 256 MiB decoded window only, or also coded bytes); the persistent tier (one of the four stores,
which are the whole field of stores, §2, or none); the window's size.

| design | N1 once | N2 no slowdown | N3 revisit | N4 | N5 | N6 | N8 simpler | N9 both views |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| D0 today: no cache | **fails** (paths 1–6) | — | — | holds | holds | holds | — | holds |
| D1 decoded, OPFS-SYNC store worker, as built (`?writer=store` on) | **fails**: it opens only with frame digests (`view-worker.js` `connect`), so it keeps no AV1 view frame (*corrected 2026-12-01, B1; was "fails under ~358 MB/s flash unless the fill waits", which holds for the exact series alone*) | **fails** where the fill waits (**derived**) | read 17 MB, faster than a decode if P1 holds | holds (**measured**: T, K) | ~90 MiB constant (**measured**) | Firefox private: no store | adds to the view | **fails**: worker only |
| D2 decoded, OPFS-ASYNC | as D1 | as D1 | as D1 | holds | as D1 | as D1 | as D1 | as D1 |
| D3 coded, in tab only (memory) | holds in the tab; **fails** across visits | holds (**theory**) | a decode, ≤ refetch | the decode's check | grows with the series (up to its coded bytes) | holds | simpler | holds |
| **D4 coded, in tab and OPFS-ASYNC, in the downloader; memory where refused** | **holds** | holds (**theory**: a 0.46 MB copy a frame, an async write nothing waits on) | a decode, ≤ refetch where the wire's round trip exceeds the read (**theory**, M2) | the stored bytes' XXH3, then, for an exact frame, the decode's check | writes in flight only (at most the series' coded bytes); **not met where OPFS refuses**: memory up to 256 MiB of coded bytes | memory where refused | **simpler** (§11.6) | **holds** |
| D5 D4 plus decoded frames on flash, written when the flash keeps up (an arm CACHE-WRITE-CELLS measures; not in this release, **provisional: the owner's answer pending**, §11.11 question 4) | holds (D4's) | holds if writes are dropped, never waited on | the fastest, if P1 holds | holds | adds D1's constant | as D4 | adds back a writer | as D4 |
| D6 a larger memory window | **fails** past it | — | — | holds | **fails**: more memory | holds | simplest | holds |

**The store for coded bytes** (frames of ~0.46 MB, the size of §8.3's S1 at 512² × 16 bits):

| store | for coded frames |
| --- | --- |
| **OPFS-ASYNC**, a file a frame by `createWritable` | async, so the downloader's thread never waits; reopen at S1 0.53 ms a frame cold and 0.57 warm on Chromium (**measured**, `cache.md` §2), 4.6 ms on Firefox (**measured**, §9); passes S2 on Chromium; a file appears whole at close on Chromium ("swap at close", `cache-options.md` §4); the owner's leaning |
| OPFS-SYNC | its calls block the calling thread: in the downloader, each write waits the dispatch and the wire behind it, and a handle per file cost ~17 ms on Firefox (§7.2's advocate); a packed file needs an index for frames of varying size |
| IndexedDB | keeps a private window's frames on both engines (P, **measured**); its Firefox read floor (66.3 ms at S2, **measured**) is unmeasured at S1; schema, versions and transactions to build |
| Cache Storage | Firefox K errored 2 of 4 and T timed out 4 of 4, cause open (**measured**) |

**OPFS-ASYNC**, with memory where OPFS refuses. A private window keeping nothing on disk is what a private window
promises (**theory**), so IndexedDB's one advantage is not one here.

### 11.5 · The choice, and its proof chain

**D4: the downloader keeps every frame's coded bytes once its decode did not fail (`exact` `true`, or `unchecked`
for the AV1 view, which carries no frame digests; **provisional: the owner's answer pending**, §11.11 question 3), in
OPFS by `createWritable`, a file a frame, or in memory where OPFS refuses; a frame whose bytes are kept is dispatched
from them, never asked of the wire. The decoded memory window stays as it is.** *(Corrected 2026-12-01, B1: was
"once its decode checks `true`", which keeps no view frame: an optimal-quality series carries `lossy` and
`exactSeries` instead of `digests`, `docs/FIXTURES.md` §Frame digests, so `decoder.js` `checked` answers
`unchecked` for each.)*

1. The requirement is N1. Every refetch path (§11.1) starts where bytes that arrived are dropped: by the window (1), by
   the ack (2), by the transfer to a decoder (4), by the tab's end (5), by the exact frame's rule (6).
2. The downloader is where the bytes arrive and where the wire is decided, in both views (`downloader.js`: one worker
   owns the session, every frame's record and the queue). One rule there closes paths 1, 2, 4, 5 and 6.
3. Coded bytes are written at the wire's rate (~10 MB/s at the phone's fill, **derived**); a write behind holds at
   most the series' coded bytes in memory, so nothing waits on flash, on any device (N2, **derived**). Decoded
   frames ask ~358 MB/s on the phone, where flash rates are unmeasured, and 125 MB/s on the desktop host, where
   OPFS-ASYNC was measured at ~490 MB/s (R8): they may fit on a desktop and are open on a phone, so they are an arm
   added to D4 (D5), not the guarantee. *(Corrected 2026-12-01, B3: it read "either slow the fill or break N1 (R8,
   **derived**), so they cannot be the guarantee".)*
4. A revisit reads and decodes the kept bytes; today's refetch decodes the same bytes after the wire. A mid-group
   revisit re-decodes from the keyframe in both. So a revisit is never later wherever the wire's round trip exceeds
   the read: 0.53 ms a frame at S1 on Chromium, 4.6 ms on Firefox (**measured**, synthetic frames, `cache.md` §2 and
   §9), against round trips of tens to hundreds of milliseconds on every link of the delivery run (N3, **theory**).
   *(Corrected 2026-12-01, M2: it read "today's refetch minus the wire, so never later (N3, **derived**)", leaving
   out the read.)*
5. The bytes' own XXH3, written beside them, finds a damaged copy before any decode (`exactness-in-production.md`,
   *A client cache*: "With a coded-bytes digest, the cache case is found before any second decode", **source**). For
   an exact frame the decode's own check follows, the one every first arrival passes (N4). A view frame has no
   check beyond that: a kept one is exactly as trusted as its first arrival, which had none either, and the
   *Lossless* mark stays the exact frame's (`RELEASE-LABEL`).
6. OPFS-ASYNC is measured at the coded frame's size and never blocks the downloader; memory covers every refusal (N6).
7. The native client already keeps coded bytes, a file a frame, re-checked by the decode (`native/README.md` §8.4,
   built 2026-10-28), so one design serves both clients.
8. **It costs**: R4 (a revisit and a reopen decode again: no decode work saved), and the 2026-10-10 rule "no
   re-decoding" for the persistent tier, which the owner set aside for the cache on 11-30 (Amendment 1: "re-decoding
   from local coded bytes is allowed"; §11.11 question 1, answered).

### 11.6 · The minimal design for this release, and its build brief

**Premise changed.** The brief puts the cache in the view worker (`view-target.md` §3, "the cache's home"). The
coded bytes and the wire decision are the downloader's, in both views, so the cache moves there and the view worker
holds decoded frames only. Nothing of the view decision rides on it (§11.8).

**The mechanism** (*rewritten 2026-12-01 by CACHE-DESIGN-1130-FIX for §11.13's B1, B2 and B3; it read "the downloader
opens the series' cache in parallel with the dial and lets the first want go to the wire until the listing is in",
routed only `serveWant` and `again()` through the cache, wrote only on `exact: true`, and evicted*). One rule in the
downloader: **a frame the cache holds that has no record gets a `reading` record and is read, never asked.**

1. **Every way to the wire checks the cache.** A frame reaches the wire only by a record made in three places, and
   `again()` sends a fourth (code at `1fdb51eb`):
   * `serveWant`, for the want's run and its asks: first, before it takes the head, each frame of `order` with no
     record that the cache holds gets a `reading` record, so neither the head, the run nor the asks carry it;
   * `addToFill`, for the `fill` command and the page view's `cfg.fill` at `start`: a held frame gets a `reading`
     record instead of a `wire` one and stays out of `wanted`;
   * `askFor`, for the `ask` command, which carries **the exact frame** (`controller.js` `showExact` →
     `exactClient.requestFrame`, the exact series' own downloader) and **the page view's misses outside fill mode**
     (`show` → `client.requestFrame`): a held frame with no record gets a `reading` record at `ask` priority, and a
     `reading` record asked again moves to `ask` priority;
   * `again()`, a frame lost with its decoder: item 4.
2. **The `reading` record**, a fourth state beside `wire`, `queued` and `decoding`. `serveWant` drops it from `order`
   (its first line takes every state but `wire` as in hand), `unsent` skips it (it has a record), `runEnd` ends a run
   at it, `arrived` drops a wire copy of it (`rec?.state !== "wire"`), and `orphaned` sees it as a predecessor. So a
   want repeated during a read asks nothing. When the read resolves and the record is still the same one in the same
   generation (a `cancel` clears the records), its bytes are queued as `arrived` queues them. A read refused (its XXH3
   wrong, the file gone, any error) deletes the entry, and the frame goes to the wire once, as `again()` sends one
   today (`wire`, priority `ask`, `ask(index, await live())`).
3. **The opening run, by a rule stated before it is timed.** `start` runs `addToFill(cfg.fill)` and `setWant(cfg.want)`,
   and `dial` builds the opening run from `wanted` (`connect` → `nextRun`), which rides the session URL. Both await the
   cache's open (its directory, its `manifest`, and the listing of kept frames) first: `start` before `addToFill` and
   `setWant`, `dial` before `firstDial`. So the opening run is built after the listing, and a reopen asks nothing. The
   view worker's decoded cache orders it the same way today (`view-worker.js` `connect`: "The cache opens first, so
   the first want asks the downloader for what it lacks alone"). The open's time, added before the dial, is **not
   measured**. **Rule**: the first-open cells (an empty store, below) time it against the parent; if the first
   picture is later beyond the noise rule, the build takes the fallback: the dial does not wait, the opening run rides
   it as today, and on a reopen its frames are asked of the wire (N1's exception, counted). The builder applies the
   rule; it does not choose.
4. **The copy at dispatch, and path 4.** At `dispatch` of a frame the cache lacks, the downloader copies its bytes
   onto the record (`rec.copy`: 0.46 MB a `dbts_b1` view frame, its time assumed under a millisecond, **theory**)
   before transferring them to the decoder. `done`, which now carries `exact`, writes the copy on `true` or
   `unchecked` (**provisional: the owner's answer pending**, §11.11 question 3) and drops it on `false`; a decoder's
   `failed` fails the frame as today, the copy with its record. `again()` re-queues `rec.copy` (`queued`) instead of
   asking the wire; a frame already kept has no copy and is read as in item 2. **Limit at G > 1**: a fresh decoder
   takes a mid-group frame only after its predecessor (`decoderFor`: `d.next === index`), so a mid-group frame whose
   predecessor was already acknowledged has nothing before it and fails by name (`orphaned`), as it does today. Path 4
   closes at G = 1, and at G > 1 for the frames a decoder held from their group's keyframe on; the others fail by
   name, as today, and none is asked twice.
5. **The store.** A series is kept whether or not it carries frame digests. Its identity, in its `manifest`, is the
   XXH3 of the series' metadata as the page read it (frame count, `digests` or `lossy` and `sourceFingerprint`); a
   different identity drops the series' files, as `store-worker.js` does today on a different digest list. **Limit**:
   a view re-ingested with the same metadata and different coded bytes is not told apart (the view carries no digest
   of its payloads); the release's standing assumption (a store's residue is removed by us) covers this release, and §11.7
   names the fix. **No eviction** (**provisional: the owner's answer pending**, §11.11 question 5): a quota refusal
   sends that series' later writes to memory and deletes nothing; the frames already on disk stay readable. OPFS
   refused at open (a private window) keeps the series in memory. Memory is bounded at 256 MiB of coded bytes, ~580
   `dbts_b1` view frames (**derived**, 256 MiB ÷ 0.464 MB), so one series fits; past the bound a frame is not kept
   (N1's exception). With no eviction there is no Web Lock: two tabs on one series each write whole files
   (`createWritable` swaps at close on Chromium, `cache-options.md` §4), the later close wins, and both copies are
   the same bytes.
6. The view's frame store, the controller and the window are unchanged but for what the old cache leaves behind. The
   decoded writers leave after CACHE-WRITE-CELLS has run on them (B3's rule, §11.7).

**Files** (lines **derived** from the code at `1fdb51eb`, ±30 %):

| file | change |
| --- | --- |
| `client/transport/cache.js` (new, ~60) | `openCache({ key, identity })` → `{ has(i), read(i), write(i, bytes) }`. OPFS directory `coded/<encodeURIComponent(key)>/`; a `manifest` holding the identity; the listing at open kept as a set, so `has` answers at once; a file per frame, the coded bytes then their XXH3-64 (8 bytes); `read` re-hashes, a mismatch deletes and refuses; a write in flight is served from its pending copy; `QuotaExceededError` (Gecko's `NS_ERROR_FILE_NO_DEVICE_SPACE` too) sends later writes to memory; OPFS refused at open, memory; memory a `Map` bounded at 256 MiB. No eviction, no Web Locks |
| `client/transport/downloader.js` (+~45) | the open awaited by `start` and `dial`; the `reading` state; the cache checked in `serveWant`, `addToFill` and `askFor`; the copy at `dispatch`, written on `done`, re-queued by `again()`; a refused read to the wire; a buffer from the cache is not released to the wire ring (check `frame-session.ts` `releaseWireBuffer` accepts only its own) |
| `client/decode/decoder.js` (−~13) | `done` carries `exact`; `cache`, `write`, `seriesDir` and the kept map go |
| `client/viewer/viewer.js` (+~3) | `cache: { key, identity }` in the downloader's options, for the series shown and for the exact series |
| `client/transport/consumer.js` (−~10) | `#writes`, `#written`, `writable`, `frame.write` go |
| `client/view/store.js` (−~45) | `cache`, `painted`, `reasked`, `#read`, `#reading`, `#readCache`, `#write` go; a miss is a frame not held |
| `client/view/controller.js` (−~8) | `want()` always the window; `#have`, `#fillSize`, `take()` and the constructor lose their cache branches |
| `client/view/view-worker.js` (−~6) | `openCache`, `writer` and its own `cache:` option go; the page's `cache` passes through |
| removed (−669), after CACHE-WRITE-CELLS has run | `client/view/cache.js`, `cache.test.mjs`, `store-worker.js`, `store-worker.test.mjs`, `frame-file.js` |
| lab and gate | `writer` out of `client/viewer/viewer.js`, `head.js`, `lab/viewer/levers.js` (and its refusals and tests); `check-view.js`'s `cache` and `watchWrites` read the downloader's asks per index; `check.mjs --tabs` reworked (below) and `--writer` gone; `run_check.sh`'s writer loop becomes one `--tabs` row per view; `scripts/gate.sh` 104, 118, 119; `deploy/web-files.sh` |
| docs | `glossary.md` *cache*, *client cache*, *route*; `ARCHITECTURE.md` §The downloader, the record's `reading` state; `design.md` §Rules (the cache lines, "the exact frame … never cached") and §Decided 2026-10-10 superseded, dated, by Amendment 1; `adr/frame-path.md` §3 *Built*; this section's outcome in `docs/decisions/cache.md` |

**Tests**, each mutated before it is believed (the mutant named; the test must fail on it). `downloader.test.mjs`
with a stand-in transport counting asks per index, unless named:

1. A frame kept, acknowledged and wanted again is dispatched from the cache, with no ask. *Mutant*: `serveWant`
   ignores the cache.
2. A want that moves into a group whose keyframe is kept takes the keyframe from the cache and the rest from the wire
   (path 2). *Mutant*: `addToFill` ignores the cache.
3. A decoder lost holding a frame re-dispatches its dispatch copy, with no ask; at G > 1 a mid-group frame whose
   predecessor was acknowledged fails by name and is not asked (path 4). *Mutant*: `again()` always asks.
4. *(Rewritten, B1.)* `done` with `exact` `true` or `unchecked` is written; `false` and a failed decode are not; an
   `unchecked` frame whose stored byte is flipped reads as a miss and is asked once. *Mutants*: write on any `done`;
   write on `true` only.
5. `cache.js` with a stand-in directory handle (node): a flipped byte reads as a miss and the entry is gone.
   *Mutant*: `read` skips the hash.
6. *(Rewritten, B3; provisional, §11.11 question 5.)* A quota refusal sends later writes to memory, deletes nothing,
   and the frames on disk still read. *Mutant*: delete the oldest series on the refusal.
7. OPFS refused at open serves from memory, which refuses past 256 MiB. *Mutant*: no bound.
8. A frame wanted while its write is in flight is read from the pending copy. *Mutant*: no pending copy.
9. *(New, B2.)* The exact frame pressed twice: the second `ask` of a kept exact frame asks nothing. *Mutant*:
   `askFor` ignores the cache.
10. *(New, B2.)* A page-view miss: an `ask` of a kept, acknowledged view frame (`unchecked`) asks nothing. *Mutants*:
    `askFor` ignores the cache; write on `true` only.
11. *(New, B2.)* A want repeated while a read is in flight asks nothing, and a read that resolves after a `cancel`
    queues nothing. *Mutant*: no `reading` state (the record made when the read resolves).
12. *(New, B2.)* A reopen whose wanted frames are all kept dials with no opening run. *Mutant*: `dial` does not await
    the cache's open.
13. The browser check (`run_check.sh --tabs`, both views, Chromium): a fill, a reopen that asks the wire nothing, one
    entry damaged and asked exactly once, a second tab reading the same series, every exact frame exact and every
    view frame painted from kept bytes. *Mutant*: writes dropped, so the reopen asks every frame.

`controller.test.mjs`'s eight "cache: …" tests go; tests 1–3 and 9–13 carry their claims. *(The eviction test, old
6, is gone with the eviction.)*

**Timed cells** (the standing rule: interleaved against the parent, `claude/eval-release`'s tip, ABBA with an A/A
pair, Chromium 1×, the saturation rule). **The rig** (M3): the two builds as arms, a Williams order per round by
`lab/order.mjs`, as `claude/page-runs:docs/reviews/page-runs.md` §For every section runs them on `claude/page-runs`; a builder who
cannot use it says why in the PR before timing on another.

* **Must not move** (a slowdown blocks): first picture and the window's fill, `dbts_a1`, `dbts_b1`, `dbts_c1` views,
  CLEAN and LTE, first open with an empty store (these cells also decide item 3's rule); a jump past the window on
  CLEAN. Predicted: no difference shown (**theory**: one copy a frame, an async write, an open of an empty directory
  before the dial).
* **The gain, reported** (no bar): a two-frame rock and a read down and back at W = 15 on LTE: asks per index (1
  against today's 2) and the revisit's latency; a reopen on CLEAN and LTE: bytes on the wire (0 against the series),
  first picture and fill against the parent; the exact frame pressed twice: asks (1 against 2).
* Firefox 159 the same where the host runs it; where it does not, the result says so.

**Size of the day** (**derived**, re-sized 2026-12-01 for B2 and B3; it read "~1 000 lines out, ~250 in"): ~1 000
lines out (669 in the five files, the rest in the view's branches, the lab and the gate), ~110 in of code and ~300 of
tests (thirteen, about 20–25 lines each). In hours (**theory**): `cache.js` and tests 5–8, 2; the downloader and tests
1–4 and 9–12, 3; the removal and the lab's rework, 2; the browser check and the timed cells, 2–3 of the host's time.
One Opus session's day **without** the eviction and the Web Locks (B3, question 5); with them it would not fit (M3).
If CACHE-WRITE-CELLS is not done when the build reaches the removal, the build ships the cache with the decoded
writers still there behind the lab's `?writer=` (off by default), and the removal is a second PR after the cells.

### 11.7 · After this release, and what decides each open part

| open part | what decides it |
| --- | --- |
| **Decoded frames on flash as an accelerator** (D5): revisits and reopens without a decode (R4) | P1, the phone's cold read and XXH3 of a 17 MB frame against a decode (133–135 ms on one decoder; up to G × that for a mid-group revisit), and P2, the writes dropped whenever behind, the fill timed beside none (`§6`) |
| **CACHE-WRITE-CELLS' result, read by a rule written before it runs** (B3) | D4 is the base under any outcome: D5 adds to it and removes nothing. If decoded writes keep up on the cloud's Chromium (fill and first picture no slower than coded-only beyond noise, no write behind at the fill's end), D5 is a candidate for desktops, and enters this release's build only on the owner's yes to §11.11 question 4 (**provisional: the owner's answer pending**; recommended: later); else later, with the phone's measured write rate. If they fall behind or slow the fill, D5 waits for P1 and P2 on a phone. Either way the decoded writers are removed only after the cells have run on them (§11.6). The cells are one cloud host: they say nothing of a phone |
| **Eviction** (none in this release, **provisional: the owner's answer pending**, §11.11 question 5) | a quota cell per engine; if a store fills in use, the least recently opened series no tab holds, with a Web Lock per series (the design §11.6 carried before 12-01) |
| **The view's identity and check** | the ingest writes its payloads' digest into the metadata (`ingest_coded.py` computes one and prints it), so a re-ingested view is told apart; digests of the view's decoded frames, written at ingest, give it a check of its own (§11.11 question 3's alternative) |
| **Path 4 at G > 1** | a lost decoder's mid-group frame re-read with its group from the keyframe, from the cache, instead of failing by name (§11.6 item 4) |
| **The opening run**, if §11.6 item 3 took the fallback | the open's time, measured on a phone; a listing kept in memory across the tab's series |
| **Bytes ahead of the window**: the wire fills the series' coded bytes past the decoded window, the decoders only the window | LTE and LOSS cells: a read through the series' latency against the bytes of series not read through |
| **G**, which sets a revisit's re-decode (8 frames by no measurement, `docs/defaults.md`) | the G decision; at G = 1 a revisit costs one decode |
| A smaller decoded window on phones, now that a revisit is local | cell M's memory after loads, against revisit latency |
| `navigator.storage.persist()`; each engine's quota and eviction | a quota cell per engine; the browser's own eviction removing a series mid-read is a miss, asked once |
| What the cache leaves on a device | **assumed** removed by us or another process (the release's standing rule); `what-the-cache-leaves-on-a-device.md` option F stays the frame |
| WebKit and Safari: `createWritable` from Safari 26 (**source**, §2); every call through the page's main thread (**theory**, §8.3) | a busy-page cell on Safari; memory until then where the store refuses |
| The Firefox cells (`docs/queue/CACHE-CELLS.md`'s commands) | re-pointed at S1, the coded frame's size |
| Path 3 (late frames of an ended run) and the backward waits | WINDOW-REFETCH-DIAGNOSIS |

### 11.8 · If VIEW-DECISION picks the page view

Nothing moves. The cache is in the downloader, which both views use, so the page view gains the cache it never had
(`view-target.md` §3: "none: the page view's store has no cache"), and option D's "the decided OPFS cache moves: it
undoes a decision" (§3, **source** P5) no longer holds. If the view worker is picked, the same. What leaves the view
worker (the old cache's code) leaves both views' frame store alike. The page view's misses outside fill mode reach
the downloader as `ask`, which §11.6 item 1 routes through the cache, so N9 holds in both modes. *(Added 2026-12-01,
B2: as first written, `askFor` was not covered and N9 held in fill mode only.)*

### 11.9 · What the choice assumes on Firefox

Its cells are unrun on this account. **Measured** on Firefox 159 (§9): OPFS-ASYNC writes at 704 / 813 MB/s at S2 /
S3, against the ~10 MB/s a coded fill writes; its reopen 4.6 ms a frame at S1, the coded frame's size, against a
133–135 ms decode; no store in a private window (`SecurityError`), so memory there. **Assumed**: Gecko's
`createWritable` close leaves a whole file or none (not traced; the XXH3 beside the bytes catches either way); Web
Gecko's quota refusal by one of the two names `store-worker.js` already handles; Firefox's
memory cost of the store, unmeasured.

### 11.10 · For the owner, in plain words

*(Rewritten 2026-12-01 by CACHE-DESIGN-1130-FIX for §11.13's blockers; the earlier text said decoded slices on a
phone "fall behind" as if measured, and that only slices checked exact are kept.)*

Today the viewer keeps decoded frames in memory, 256 MiB of them (15 frames of a `dbts_b1` slice stack). Anything
outside that window is thrown away and, when the reader comes back to it, asked of the server again: a reader
scrolling down and back up a 50-slice stack can pull up to 35 slices twice (derived). Reopening a series fetches it
all again, and so does each press of the exact frame.

The fix is to keep what arrived. A decoded slice is 17.0 MB; the same slice as it arrives (coded) is about 0.46 MB,
37 times smaller (measured sizes). Keeping coded slices means writing what the network delivers, about 10 MB a second
at the phone's measured speed (derived), which every device keeps up with and nothing has to wait for. Keeping
decoded slices means writing about 358 MB a second on the phone during a fill (derived). On the cloud desktop the
browser's file store was measured at about 490 MB a second against a decoded fill of 125, so decoded slices fit there
four times over; on a phone nobody has measured it, and the phone makers' rules promise only 5 to 150 MB a second as
a minimum. So coded slices are the base, and decoded slices are measured in this release as an extra (CACHE-WRITE-CELLS)
rather than ruled out on paper.

So: the downloader, which receives the bytes and decides what to ask the server, keeps each slice's coded bytes once
its decode has not failed, in the browser's private file area (OPFS), or in memory where the browser refuses (a
private window). The AV1 view carries no fingerprint per slice, so a kept view slice is guarded by a fingerprint of
its own stored bytes: it is exactly as trusted as when it first arrived, and the *Lossless* mark stays the exact
frame's. Every road a request can take to the server passes the same check first: the scroll, the exact frame's
button, the page view's misses, the first request that rides the connection, and a decoder that crashes. The server
sends each slice once; a revisit is never slower than today wherever the network's round trip exceeds a local read
(under 5 ms, measured) and, on a slow or distant link, much faster (an exact slice took 0.5–7 s to arrive on
LTE-like links, measured). The price: a revisit and a reopen decode again, about 135 ms a slice on the phone
(measured), which you allowed on 11-30. Nothing is evicted: a full store keeps a new series in memory for that tab.

The change removes more than it adds: about 1 000 lines out and about 400 in, tests included, and it works the same
whichever view was chosen today. Three answers still open (§11.11, questions 3 to 5) each change
only the places marked *provisional*.

### 11.11 · The owner's answers, and the three still open

*(Rewritten 2026-12-01 by CACHE-DESIGN-1130-FIX, B3: questions 1 and 2 were answered on 11-30, after §11 was pushed;
questions 3 to 5 are §11.13's, still open.)*

**Answered** (Amendment 1, `claude/work-ledger:docs/queue-2026-11-30.md`), so CACHE-BUILD-MINIMAL does not wait on them:

| # | the question | the owner's answer, quoted | what it settles |
| ---: | --- | --- | --- |
| 1 | Lift "no re-decoding" (2026-10-10) for the cache | "Yeah. At this point, we don't know which one is going to win" | re-decoding from local coded bytes is allowed for the cache; `design.md` §Decided superseded, dated |
| 2 | The exact frame is kept too (`design.md` §Rules: "never cached") | "I don't see a reason why not to cache the lossless frame too" | path 6 closes through `askFor` (§11.6 item 1) |

**Open** (recommended answers; the design is written on them, and each place resting on one is marked
**provisional: the owner's answer pending**, so a no changes only those places):

| # | the question | recommended | the places marked | a no changes |
| ---: | --- | --- | --- | --- |
| 3 | **What counts as a good kept view frame**: the AV1 view has no per-frame check, so a kept one can be checked only for its stored bytes being unchanged | keep a view frame whose decode did not fail, guarded by an XXH3 of its stored bytes | N1 (§11.3); the choice (§11.5); §11.6 item 4; tests 4 and 10 | only exact frames are kept in this release, so the view (every number in §11.2) is refetched as today; digests of the view's decoded frames at ingest come first (§11.7), an ingest and fixture change |
| 4 | **Decoded frames in this release**, if CACHE-WRITE-CELLS shows them keeping up on a desktop | no: coded only in this release; decoded frames later, on the phone's measured write rate | D5 (§11.4); CACHE-WRITE-CELLS' rule (§11.7) | D5 joins this release's build on desktops: the decoded writer stays and is turned on there, with its ~90 MiB constant and 37× the flash; a second builder session or one more day |
| 5 | **No eviction from the device's store either** | yes: a full store keeps a new series in memory for that tab; nothing kept is evicted | N7 (§11.3); §11.6 item 5 and `cache.js`; test 6; the day's size; §11.7 *Eviction* | the least recently opened series no tab holds is evicted on a quota refusal, under a Web Lock per series; test 6 becomes "evict the oldest, never a held one" (*mutants*: the newest; the lock ignored); ~+30 lines, and the day no longer fits one session (M3) |

### 11.12 · Where it holds

Fixtures and limits: no row was run for this section. Phone numbers are one Android phone, Chrome 157, one series
(`dbts_b1-q8-g8`), one evening, software AV1 decode (`cache-options.md` §3). Store numbers are §9's and CACHE-CELLS'
(one 4-vCPU cloud container, no GPU, synthetic 16-bit frames fed, not decoded; Chromium 153 and 158, Firefox 159; no
WebKit, no Safari). The phones' write rates are the CDD's promises, not measurements; their read rates are unknown.
Session and link numbers are the delivery run's (three DBT volumes, one cloud host, a userspace relay, none a radio).
Every **derived** figure is arithmetic on these; every **theory** line is untested until §11.6's cells run. Not
measured anywhere: the cache's open before the dial (§11.6 item 3), the copy at dispatch, and any phone's OPFS rate.

### 11.13 · Review (CACHE-DESIGN-1130-REVIEW, 2026-12-01)

A blind review by a session that wrote none of §11 (row CACHE-DESIGN-1130-REVIEW,
`claude/work-ledger:docs/queue-2026-11-30.md`), against the row's brief, the release's standing rules and Amendment 1
(the owner's answers of 11-30, given after §11 was pushed at 17:36). Code read at `claude/eval-release` `1fdb51eb`, the
commit §11 names. Nothing built or run; every finding below is read from code or from this file.

**Verdict: three blockers.** The direction holds: coded bytes kept where the wire is decided, in both views, replacing
the view's decoded cache rather than sitting beside it. But as written the cache keeps nothing of the AV1 view, misses
two of the downloader's three ways to the wire, and drops decoded frames by a theory this file's own measurements
contradict, against the owner's answer.

**B1. The AV1 view is never kept.** An optimal-quality series carries `lossy` and `exactSeries` *instead of* frame
digests (`docs/FIXTURES.md` §Frame digests; `lab/av1/tools/ingest_coded.py` writes `digests` only when not `--lossy`),
so `decoder.js` `checked` answers `exact: "unchecked"` for every view frame. §11.6 writes only on `exact: true`, keeps
"only with digests", and test 4 bars `unchecked`: the cache would hold the exact frames alone, while every number that
justifies it (§11.2) is the view's (`dbts_b1-q8-g8`). Today's decoded cache has the same gap (`view-worker.js` opens it
only with `opts.digests`), so D1's row in §11.4 overstates it too. **Fix**: a keep rule for an unchecked series. The
simplest is to keep a view frame whose decode did not fail, its coded bytes' own XXH3 written beside them and checked
on every read, so a kept view frame is as trusted as its first arrival (the view is never labelled exact; the
*Lossless* mark stays the exact frame's, checked by its digest). Digests for the view's decoded frames, written at
ingest, are the alternative; that is an ingest and fixture change, not this release's (owner question 1). Test 4 becomes:
`false` and a failed decode are not kept; `unchecked` is kept, and a flipped stored byte is a miss.

**B2. Two ways to the wire are not covered, and the reopen's first window goes to the wire.** The downloader takes a
frame to the wire in three places: `serveWant` (the want), `askFor` (the `ask` command) and `addToFill`, whose run
rides the dial's URL (`connect`, `nextRun`). §11.5 and §11.6 route only `serveWant` and `again()` through the cache.
* `ask` carries **the exact frame** (`controller.js` `showExact` → `exactClient.requestFrame`, its own downloader with
  the exact series' digests) and **the page view's misses outside fill mode** (`controller.js` `show`,
  `client.requestFrame`). So path 6 stays open, and N9 (both views) holds in fill mode only. No test covers either.
* The opening run: §11.6 "lets the first want go to the wire until the listing is in", while test 9 and N1 say a
  reopen asks the wire nothing. Both cannot hold. The rule should be pre-stated and timed: the opening run is built
  after the cache's manifest is read (one small file; its cost is **not measured**), and N2's first-open cells decide
  it. If it costs the first picture beyond noise, the opening window rides the dial, and N1 says so as its second
  exception.
* A cache read is asynchronous. Until its bytes are queued, the frame needs a record that is not `wire`-unsent, or the
  next `serveWant` (which asks every frame of `order` with no record) asks it of the wire too. That would double the
  frame, not replace the fetch. And `orphaned` fails an inter frame whose predecessor has no record. §11.6 names no
  such state.
* Path 4: a frame is written only on `done`, so one lost with its decoder is not yet kept. `again()` must re-dispatch
  the copy made at dispatch, not "a kept frame". For G > 1 a fresh decoder still cannot take a mid-group frame (no
  `d.next`; `orphaned`), as today, so path 4 closes at G = 1 or from the group's keyframe only. Say so.

**Fix**: name all four entries (`serveWant`, `askFor`, the opening run, `again()` with the dispatch copy) and the
record state during a read. Add tests: a second press of the same exact frame asks nothing; a page-view miss
(`requestFrame`) of a kept frame asks nothing; a want repeated while a read is in flight asks nothing (*mutant*: no
read state); the reopen's opening run asks nothing (*mutant*: the run built before the manifest).

**B3. Amendment 1 is not reflected, and R8 is contradicted by this file's own measurements.**
* §11.11's two questions are answered: re-decoding from local coded bytes is allowed for the cache, and the exact
  frame is cached too (Amendment 1, quoted there). Record them, so CACHE-BUILD-MINIMAL does not wait on them.
* "Decoded frames are measured as an arm, not dropped by theory" (Amendment 1; row CACHE-WRITE-CELLS). §11.2 calls R8
  "decisive", and §11.10 says storage "falls behind". The numbers against that:
  * OPFS-ASYNC measured **493 / 480 MB/s** at S2 / S3 on Chromium (§9's W row; one 4-vCPU cloud container, synthetic
    frames) and 704 / 813 on Firefox (§11.9). That host's decoded fill writes **125 MB/s** (§8.3 W, cache-io-thread),
    so decoded frames keep up there about 4× (**derived**).
  * The phone's ~358 MB/s is set against CDD *floors* ("at least"), not a rate any phone was measured at; the
    owner's phones are "decent" (PHONE-ROUND-2-READY's brief), and their sustained write is **unknown**.
  * The source §11.2 cites says "the fill is not slowed … frames wait in memory until written" (`cache-options.md`
    §3). §11.2's "×2.4" applies to the series written through to flash, not to the window's fill, which stays
    decode-bound; say which fill.
  So on a desktop the decoded arm may fit; on a phone it is open. **Fix**: R8 restated per device with these labels.
  Then, before CACHE-WRITE-CELLS runs, a rule for its result: coded (D4) is the base under any outcome, since D5 adds
  to it and removes nothing. D5 enters this release's build only if the owner says so (question 2), because it is a
  trade-off: a second writer, the ~90 MiB constant, 37× the flash, against no re-decode on revisit. And
  CACHE-BUILD-MINIMAL removes the decoded writers only after CACHE-WRITE-CELLS has run on them.
* "No eviction from the cache" (Amendment 1, 20:35), with a persistent store's residue **assumed** removed (standing
  rules). §11.6 evicts the least recently opened series no tab holds, with a Web Lock per series and test 6. **Fix**:
  in this release, a quota refusal moves that series to memory, nothing is evicted, and the Web Locks and test 6 go
  (owner question 3). That also makes §11.6's day shorter.

**Majors** (fixed in the same loop, no new row):

* **M1. The status file's heartbeats are not real.** `claude/work-ledger:docs/queue/CACHE-DESIGN-1130.md` on `claude/work-ledger`: the
  commit at 17:32:36 wrote `heartbeat: 17:58`, and the one at 17:36:59 wrote `18:25` with `state: done`: 26 and 48
  minutes ahead of the commits that carry them. `started: 17:27` matches its claim (17:26:42). `by:` changed between
  the claim (`f9e01c30`) and the heartbeat (`BMukuXH5`). The §Resume of `coordination.md` says 17:02 for the same
  start. The fix corrects the file in place (heartbeat 17:37 by the commit, the wrong value named).
* **M2. N3 "never later" is derived without the read.** A revisit adds an OPFS read, 0.53 ms a frame at S1 on
  Chromium and 4.6 ms on Firefox (**measured**, synthetic). A mid-group revisit re-decodes from the keyframe, as
  today's refetch does. "Never later" holds wherever the wire's round trip exceeds the read, which is every link in
  the delivery run (**theory**); label it so.
* **M3. The day's size** (§11.6) is ~1 000 lines out and ~250 in, plus lab and gate rework, nine mutated tests and
  timed cells on three volumes × two links. That fits one day only without the eviction (B3) and with a named rig.
  Name one that interleaves two builds: `claude/page-runs:docs/reviews/page-runs.md`'s arms, Williams-ordered by
  `lab/order.mjs`, on `claude/page-runs`, where CACHE-CELLS timed its four builds. Or say why not, so the
  builder does not choose alone.

**Minors.** The "~0.1 ms" copy is **theory** (a memory-copy rate assumed), not derived. In memory, a frame past the
256 MiB bound is not kept and is fetched again: say it in N1's exceptions. That bound holds ~550 `dbts_b1` view
frames (**derived**), so one series fits. §11.3 and §11.5 landed in one commit (`35e39006`), so "criteria before the
choice" is shown by the text's order, not by history. N8 and N9 come from the owner and the release's order, not from D4.

**What holds.** Every refetch path in §11.1 is real at `1fdb51eb` (`ack` deletes the record; the decoder hands the
wire buffer back to the ring on `done`; `want()` stops at the window without a view cache). The removal count
(77 + 80 + 142 + 332 + 38 = 669 lines) matches the files. The premise change, from the view worker to the downloader,
is argued and sound: the downloader alone holds the coded bytes and decides the wire, in both views. §11.2's
arithmetic checks: 17.04 MB a frame, 852 MB the series, 37×, ~358 and ~10 MB/s, 35 of 50 frames twice, 3.7 s at
50 Mbit/s. The labels are present on every number but the copy (above). The view decision moves nothing (§11.8).

**The owner's questions** (each with its context):

1. **What counts as a good kept view frame.** The AV1 view has no per-frame check today, so nothing can confirm a
   kept view frame except that its stored bytes are unchanged. *Recommended*: keep view frames on a decode that did
   not fail, guarded by an XXH3 of their stored bytes. A kept frame is then exactly as trusted as when it first
   arrived, and *Lossless* stays the exact frame's alone. Ingesting decoded digests for the view comes after this release.
2. **Decoded frames in this release, if CACHE-WRITE-CELLS shows them keeping up on a desktop.** Coded bytes work on every
   device. Decoded frames would save a re-decode on revisit (about 135 ms a slice on the phone, **measured**), at
   the cost of a second writer, ~90 MiB of browser memory (**measured**, cloud) and 37× the flash written. Phones are
   unmeasured. *Recommended*: coded only in this release; decoded frames later, on the phone's measured write rate.
3. **"No eviction" for the device's store too.** *Recommended*: yes in this release. A full store keeps a new series in
   memory for that tab, and nothing already kept is evicted. A store that fills is cleared by us, or by the browser's
   own eviction, which the standing rule already assumes.

**How each closed** (row CACHE-DESIGN-1130-FIX, 2026-12-01, by a session that wrote none of §11.1–§11.13; docs only,
nothing built or run; code read at `claude/eval-release` `1fdb51eb`, still its tip). Each corrected claim says so in
place. Written on the review's recommended answers, each place resting on one marked **provisional: the owner's
answer pending** and listed in §11.11, so a no changes those places only.

* **B1**: closed. A frame is kept when its decode did not fail, `true` or `unchecked`, guarded by its stored bytes'
  XXH3 (N1, N4, §11.5, §11.6 item 4; question 3, provisional). A series is kept with or without digests; its identity
  is its metadata's XXH3, and a view re-ingested with the same metadata is a stated limit (§11.6 item 5, §11.7).
  Test 4 rewritten with both mutants; D1's row corrected.
* **B2**: closed. §11.6 item 1 names the four ways to the wire (`serveWant`, `addToFill` for the `fill` command and
  `cfg.fill`, `askFor` for the exact frame and the page view's misses, `again()`), item 2 the `reading` record, item 3
  the opening run's rule (the open awaited by `start` and `dial`; the first-open cells decide; the fallback is N1's
  counted exception), item 4 the dispatch copy and the G > 1 limit. Tests 9–12 added, each with its mutant; §11.8
  says N9 now holds in both modes.
* **B3**: closed. §11.11 records questions 1 and 2 as answered, quoted. R8 is restated per device with §9's 493 / 480
  MB/s, §8.3's 125 MB/s and the CDD figures as floors; "decisive" withdrawn in place. §11.7 holds the rule for
  CACHE-WRITE-CELLS' result (D4 the base; D5 in this release only on question 4; the decoded writers removed only after the
  cells). No eviction and no Web Locks in this release; test 6 rewritten (question 5, provisional).
* **M1**: not edited here. This row's push permission on `claude/work-ledger` covers its own status file only. By its
  commits, `docs/queue/CACHE-DESIGN-1130.md` should read `heartbeat: 2026-11-30 17:37 UTC` (commit `6708710ed`,
  17:36:59), not 18:25; the 17:32:36 commit (`5954a562d`) wrote 17:58. Its claim (`d9761899e`) was at 17:26:42, not
  the 17:02 in `coordination.md` §Resume. Left for the coordinator.
* **M2**: closed. §11.5 step 4 counts the read and labels "never later" as theory; D4's N3 cell follows.
* **M3**: closed. The rig is named (§11.6 *Timed cells*); the day re-sized to ~110 lines of code and ~300 of tests
  in, ~1 000 out, in about 9–10 hours, with the removal split to a second PR if CACHE-WRITE-CELLS is not done.
* **Minors**: the copy's time is **theory** (§11.6 item 4); the memory bound is N1's exception; the bound holds ~580
  `dbts_b1` view frames (256 MiB ÷ 0.464 MB, **derived**; the review's ~550 is low); §11.3 says the criteria came first in
  the text's order only, and where N8 and N9 come from.

### 11.14 · Re-review (CACHE-DESIGN-1130-FIX-REVIEW, 2026-12-01)

A blind review of the fix (`9f3f3cb4..124b7128`) by a session that wrote none of §11 nor of §11.13, against §11.13
as it states each finding, the owner's answers (none to questions 3–5 by 13:11 UTC) and the code at
`claude/eval-release` `1fdb51eb`, still its tip. Nothing built or run; every finding is read from code or this file.
The fix's diff stays inside §11 and `docs/lines/client.md`; its six commits carry no trailer.

**Verdict: no blocker.** B1 and B3 are closed; B2 is closed in the mechanism, and two of its tests name mutants
they cannot kill. M2 and M3 are closed; M1 is still open, by permission, not by the design. Four majors below are
each a clause or a test of §11.6, none a change of the design's shape: **CACHE-BUILD-MINIMAL takes them as part of
§11.6's brief.**

| finding | closed? | read against |
| --- | --- | --- |
| B1 the AV1 view never kept | **yes**: kept on `true` or `unchecked`, its stored bytes' XXH3 checked on read (provisional, question 3); test 4 has both mutants; D1's row corrected | `decoder.js` `checked` (no digest: `unchecked`); `done` already carries `index` and `gen`, `exact` is one field more |
| B2 the ways to the wire | **yes in the mechanism**: every `wire` record is made by `record()` in `addToFill`, `serveWant`, `askFor`, or set by `again()`, and §11.6 item 1 covers all four; item 2's claims about `serveWant`, `unsent`, `runEnd`, `arrived` and `orphaned` each hold; item 4's G > 1 limit holds (`decoderFor`, `orphaned`). **Not in its tests**: C1 | `downloader.js` 199–339, 484–496 |
| B3 Amendment 1, R8, eviction | **yes**: §11.11 records questions 1–2; R8 per device with its labels; §11.7's rule written before CACHE-WRITE-CELLS (no status file yet); no eviction, no Web Locks, test 6 rewritten | §9, §8.3 |
| M1 the status file's heartbeat | **no**: `docs/queue/CACHE-DESIGN-1130.md` still reads `heartbeat: 2026-11-30 18:25 UTC`; neither the fix nor this row may push it. The values are in §11.13 *How each closed*; the next coordinator writes them | `claude/work-ledger` `058bb6a9` |
| M2, M3, minors | **yes** (one stale figure, m3) | |

**Majors** (each with the correction the build takes):

* **C1. Two tests name mutants they cannot kill.** *Test 12*: with `start` awaiting the open before `addToFill` and
  `setWant`, `wanted` is empty when an unawaiting `dial` runs `nextRun`, so the dial carries no opening run and test
  12 passes on its mutant. The mutant that breaks "a reopen asks nothing" is §11.13's own: *`start` fills the want
  before the open*. `dial`'s await serves the first open's latency instead (its opening run is built only if `start`
  has filled `wanted`), so it needs a test of its own: *an empty store's first dial carries the want's opening run;
  mutant: `dial` does not await the open*. *Test 2*: path 2 runs through `setWant` → `serveWant`, which marks the
  kept keyframe `reading` before `addToFill` sees it, so *`addToFill` ignores the cache* survives. Its mutant is
  *`serveWant` ignores the cache* (test 1's); the `fill` command and `cfg.fill` (the page view's fill mode, N9) need a
  test of their own: *a `fill` of a kept frame asks nothing; mutant: `addToFill` ignores the cache*. Fifteen tests.
* **C2. A kept head waits behind the fill.** §11.6 item 1 gives `askFor`'s reads `ask` priority and says nothing of
  `serveWant`'s. Today the frames `serveWant` asks (the head and up to `askDepth`) go to `queue.ask`, which `pump`
  serves first. A read at `fill` priority queues behind every frame already waiting for a decoder; in a decode-bound
  fill (the phone's is, decode floor 0.89–0.91 of the fill, **measured**, §11.2) frames wait there throughout, so a
  revisit would be later than today's refetch, against N3, and no cell bars it (the revisit is reported, not
  barred). **Correction**: a read `serveWant` makes takes the priority the wire would
  have given it (`ask` for the frames it would have asked, else `fill`); test 1 checks the kept head dispatches ahead
  of queued fill frames (*mutant*: every read at `fill`).
* **C3. The two-PR fallback collides on the name `cache`.** The new option `cache: { key, identity }` reaches
  `cfg.cache`, which `spawn` forwards to every decoder (`downloader.js` 507), where `init` opens the old *decoders*
  writer for any series with digests (`decoder.js`: `m.cache && digests`) and keeps each exact decoded frame in
  `kept` until a `write` nobody sends. `view-worker.js` 100 sets its own `cache:` too. The Files table removes those
  lines in the first PR while the fallback keeps "the decoded writers … behind `?writer=`", so the builder would
  choose alone. **Correction**: the first PR removes all three writers whatever CACHE-WRITE-CELLS' state. Nothing is
  lost: the cells measure decoded writes on their own rig (`claude/cache-arms`, or `1fdb51eb`, where every writer
  still is), and a removed file stays in history (Amendment 1). This is simpler than the fallback, and nothing sits
  beside the new cache. (If the owner keeps the fallback, the new option takes another name.)
* **C4. Provisional marks are missing where the design rests on questions 3 and 5.** Marked in place: N1, N7, §11.5,
  §11.6 items 4 and 5 (eviction), test 6, D5, §11.7. Not marked: tests 4 and 10, item 5's "kept whether or not it
  carries frame digests" and test 13's "every view frame painted from kept bytes" (question 3); the Files row of
  `cache.js` "No eviction, no Web Locks" and §11.10's "Nothing is evicted" (question 5). §11.11's table, from which a
  no would be applied, lists tests 4, 10 and 6 and `cache.js`, but not item 5's first sentence, test 13 or §11.10.
  **Correction**: a no to question 3 also changes those three places; a no to question 5, §11.10's sentence.

**Minors.** m1: R7 ("held frames stay readable with no link") does not hold on this release's design: `want`, `ask` and
`fill` each await `live()` before the cache is consulted, and a failed dial fails the frames (`command`); label R7
*not in this release*, or check the cache before `live()`. m2: the copy rides the record, which `ack` deletes; `ack` (decoder
→ page → downloader) and `done` (decoder → downloader) travel different channels with no order between them
(**theory**), so the copy is safer in its own map by index, cleared on `cancel`. m3: R5's cell still reads "~250
in"; §11.6 now says ~110 of code and ~300 of tests. m4: §11.9 keeps a stray "Web" from the Web Locks it dropped.
m5: N1's "across tabs" holds for visits, not for two tabs open together: a listing read at open does not see the
other tab's later writes, so they are asked once more (an exception to count). m6: `releaseWireBuffer` takes any
buffer under its cap (`WireBuffers.release`), so a cache buffer may go back to the ring: no check to add. m7: name
test 13's fixture: today's `--tabs` runs `grey.sbnd` (HTJ2K, digests), which never keeps an `unchecked` frame; the
view's half needs an optimal-quality series and its pair (`demo-check.mjs`'s). m8: §11.13 numbers the owner's
questions 1–3, §11.11 3–5, `coordination.md` (8)(a)–(c): the same three questions.

**Buildable in a day by one Opus session**: yes, tightly, with C3's one PR (it removes the fallback's branch). The
risk is the lab's `--tabs` rework, sized inside "2 h" with the removal. **Replaces rather than doubles**: yes; paths
1, 2, 4, 5 and 6 close in the one rule, path 3 stays WINDOW-REFETCH-DIAGNOSIS's (no status file yet), and with C3
no second cache remains.

### 11.15 · Built (CACHE-BUILD-MINIMAL, 2026-12-01)

Built on `claude/cache-design-1130` from `claude/eval-release` `709c3096` by row CACHE-BUILD-MINIMAL, with §11.14's
C1–C4 and the owner's answers of Amendment 2 (coded frames only in this release; view frames kept on a decode that did not
fail, their stored bytes' XXH3 checked on read; no eviction). Labels as §11.

**What it is.** `client/transport/cache.js` (new): `openCache({ key, identity })` → `has`, `read`, `write`; OPFS
`coded/<key>/`, a `manifest` holding the identity's XXH3, a file a frame (the coded bytes, then their XXH3-64), memory
where OPFS refuses (256 MiB), a quota refusal sending that write and the later ones to memory, nothing deleted.
`client/transport/downloader.js`: the `reading` state; `serveWant`, `addToFill`, `askFor` and `again()` read a kept
frame instead of asking it; the copy at dispatch lives in a map by index cleared on `cancel` (§11.14 m2), kept on
`done` with `exact` `true` or `unchecked`; the open is awaited by `start` before its want and by `dial`. The viewer
names the cache by the series' WebTransport URL, its identity the metadata's frame count, `digests` or `lossy`, and
`sourceFingerprint`; `?opts={"cache":false}` turns it off for a lab. Removed (C3, one PR): `client/view/cache.js`,
`store-worker.js`, `frame-file.js`, their tests, the decoders' writer, the store's and controller's cache branches,
the consumer's `written` path and the `?writer=` lever; they are in history at `709c3096`. Code: +257 −998 lines in the
client and its lab (tests included, `git diff --shortstat`).

**Where it departs from §11.6, each for a reason.**

* **Writes wait for quiet.** A kept copy is written to disk only once the downloader has nothing owed, queued or
  decoding, one write at a time; until then its pending copy serves a want (a test, mutated). Added because the first
  build, writing at each `done`, slowed the first open's fill on the page view by ×1.46 (**measured**, below). A
  write behind holds at most the series' coded bytes in memory, as §11.5 item 3 allowed. A reader who keeps the
  downloader busy defers the writes; a tab closed before quiet keeps none of them (**theory**, not measured).
* **A kept head's priority** (C2): the frames among the want's first `askDepth` are read at `ask`, the rest at
  `fill`; test 1 checks the kept head dispatched ahead of queued fill frames.
* **R7 is not in this release** (§11.14 m1): `want`, `ask` and `fill` await the session before the cache is consulted.

**Tests**, each mutated and seen to fail (the mutant named in each test's doc comment): `cache.test.mjs` 5–8 (4
mutants); `downloader.test.mjs` 1–4, 9–12, C1's two and the write-after-quiet test (12 mutants); test 13,
`check.mjs --tabs` in both views on the contract's `grey.sbnd` (a first tab, a second beside it, a reopen with every
frame from the cache and none off the wire, a reopen after one kept byte is flipped taking that frame alone off the
wire), its mutant (writes dropped) failing by name. *Limits*: test 13 runs an HTJ2K series with digests, so the AV1
view's `unchecked` frames are kept only in the node tests 4 and 10 (no optimal-quality series in this container,
§11.14 m7); two tabs open together each list what was written before they opened (m5).

**Timed** (`lab/cache-build/first-open.sh`, rows in `lab/cache-build/rows/`): the parent (`709c3096`, a worktree)
against this build, a first open with an empty store, and this build's reopen (`--tabs`' third tab); 200 frames of the
contract's 160 × 160 16-bit HTJ2K frame (38 331 coded bytes each, 7.7 MB the series), loopback, the dev host, headless
Chrome for Testing 158 with SwiftShader, one 4-vCPU container, three arms rotated each round, page and worker views.
Fill and first picture, the build's over the parent's per round (**measured**):

| rows | build | view | fill, median (range) | first picture, median (range) |
| --- | --- | --- | --- | --- |
| `aa-parent-1201.tsv` | the parent against itself (A/A) | page | ×0.95 (0.89–1.04) | ×1.03 (0.75–1.19) |
| | | worker | ×1.09 (0.86–1.22) | ×1.14 (0.88–1.32) |
| `chromium-1201.tsv` (6 rounds, by medians) | writes at each `done` | page | ×1.46 (ranges disjoint) | ×0.94 |
| | | worker | ×1.15 | ×1.00 |
| `serial-vs-parent-1201.tsv` | one write at a time | page | ×1.09 (1.03–1.13, every round slower) | — |
| | | worker | ×1.04 (0.80–1.26) | — |
| `quiet-vs-parent-1201.tsv` | **as built**: writes after quiet | page | ×1.06 (0.94–1.21) | ×1.00 (0.92–1.26) |
| | | worker | ×0.98 (0.90–1.22) | ×0.94 (0.76–1.10) |
| | its reopen | page | ×1.04 (0.85–1.24) | ×1.07 (1.02–1.36) |
| | | worker | ×0.91 (0.83–1.04) | ×0.87 (0.73–1.09) |

So, as built: **no difference shown** on first picture or fill beyond the A/A pair's own spread (8 rounds; the page
fill's ×1.06 sits inside the A/A's 0.89–1.04 per-round range only in part, 5 of 8 rounds above 1.04); §11.6 item 3's
rule does not call for the fallback (the open before the dial moved the first picture by no more than the A/A pair).
The reopen gains nothing here, as expected where the wire is a loopback and the fill decode-bound (**theory**). The
host saturates: three decoders, the downloader, the page and SwiftShader on 4 vCPUs, every cell CPU-bound; nothing
here speaks for a link-bound cell or a phone.

**Owed, not run here** (no DBT volume, clip or relay in this container): §11.6's cells on `dbts_a1`, `dbts_b1` and
`dbts_c1` at CLEAN and LTE (first open, a jump past the window), the gain cells (a two-frame rock and a read down and
back at W = 15 on LTE, a reopen's bytes on the wire, the exact frame pressed twice), Firefox, and any phone. They are
the review's and the demo path's end-to-end run's to run; a slowdown there blocks as here.

### 11.16 · The scroll's backlog (SCROLL-BACKLOG, 2026-12-03)

**What the phone showed** (measured, `claude/device-round-3` `090cbdd90`, cell G-scroll, 12 pairs, `dbts_b1`, every frame in the
cache, 25 slices a second): at G = 1 the painting stops about 0.75 s in and the last frame comes 0.4 to 0.9 s after the reader
stops; at G = 8 it moves in hops. The row's brief named a likely cause, not tested: every kept frame of a want was read at
once and queued, and a frame the reader had passed stayed queued.

**The change** (`client/transport/downloader.js`, `serveKept`). At G = 1 the cache is read no further ahead than the decoders
take (`decoders × perDecoder` frames beyond those decoding), as each one frees. A frame read from the cache for a want and not
yet with a decoder leaves the queue once it is outside the want's next frames; its coded bytes stay in the cache, and it stays
owed if the want still holds it. The queue follows the latest want's order, its first D_min at ask priority. Untouched: a frame
from the wire (its bytes are nowhere else, so it is never dropped and never asked twice), a frame asked by itself, and in
groups a frame whose group a decoder has begun or whose group's later frame is wanted (dropping it would leave that one
without its predecessor). At G > 1 the reads stay unbounded: the bound slowed the fill there (below).

**Tested** (`client/transport/downloader.test.mjs`, S1 to S5 and S7 to S9, each mutated, every mutant failing a test): a
frame the reader left is not decoded; the queue in the want's order; the reads bounded; a begun group decoded to its end and
nothing failing; a keyframe kept for its group's wanted frame; a frame still wanted decoded in its turn; an asked frame kept;
a wire frame kept; a read landing after the reader left not decoded.

**Timed on a node stand-in** (`claude/work-ledger:docs/queue/SCROLL-BACKLOG/`, `scroll.mjs`, rows and `read.txt`): the real
view controller and each arm's real downloader; three decoders taking a fixed time a frame, one at a time; a wire of one
frame per 100 ms after a 30 ms round trip; the store and the cache as built; 50 frames at `dbts_b1`'s size, so a 15-frame
memory window. The parent `b390ad038` against this change and the change again (the A/A), interleaved, 3 pairs a cell; scrolls
over every frame forward then back at 5, 9.4 and 25 slices a second, each from a quiet downloader; then a jump. The stand-in
is deterministic: the A/A pair agrees within 3 ms. Medians, ms, parent → this (**measured on the stand-in**, not a device):

| cell | first picture | fill | 25/s: last step to its picture, forward / back | 25/s: longest wait | decodes in the 25/s scroll |
| --- | --- | --- | --- | --- | --- |
| G 1, 21 decodes/s, cache | 147 → 146 | 721 → 719 | 137 → 138 / 135 → 137 | 630 → 632 | 35 → 35 |
| G 1, 10 decodes/s, cache | 303 → 303 | 1505 → 1506 | **2003 → 763 / 2004 → 762** | **3264 → 2021** | 35 → 30 |
| G 1, 10 decodes/s, first open | 432 → 433 | 1937 → 1936 | **2005 → 763 / 2003 → 762** | **3264 → 2022** | 35 → 30 |
| G 8, 21 decodes/s, cache | 146 → 147 | 1149 → 1150 | 114 → 112 / 0 → 0 | 321 → 316 | 34 → 34 |
| G 8, 10 decodes/s, cache | 303 → 303 | 2405 → 2404 | **1683 → 1364 / 1182 → 863** | **2362 → 2043** | 34 → 34 |
| G 8, 10 decodes/s, first open | 432 → 434 | 3340 → 3339 | **1684 → 1363 / 1182 → 862** | **2363 → 2043** | 34 → 34 |

Every other value (the 5 and 9.4 a second scrolls, frames painted, the jump) is the same in both arms within 3 ms; the
whole read is `read.txt`. So: **no slowdown in any cell; a gain only where the decoders are slower than the scroll.** With the
bound at every G, the G = 8 fill was 13 % slower (1148 → 1295 ms at 21 decodes/s, 2405 → 2708 at 10) and the 25/s forward
scroll's last picture 112 → 225 ms, a decoder's chain waiting on reads; hence the bound at G = 1 only.

**What this does not settle.** At 21 decodes a second, the rate the brief gives for the phone, the stand-in shows **no
backlog at all**: both arms decode exactly the 35 frames the window misses, and nothing is decoded after the reader passed
it. The phone's stall is matched only at about 10 decodes a second, so its view decodes slower during a 25/s scroll than
the brief's 21 (*derived*, not measured; paint and upload sharing the phone are the likely reason, untested). Whether the
change moves the phone is DEVICE-ROUND-RELEASE's G-scroll cell's to say. Limits: a stand-in, not a browser; decode times
fixed and equal; no OPFS read time; no paint cost; one fixture shape (50 frames, a 15-frame window); a "first open" whose
later scrolls already read from the cache, since frames are kept as they decode.

**Reviewed: one blocker, fixed** (SCROLL-BACKLOG-REVIEW and SCROLL-BACKLOG-FIX, PR 478 §Review and §Fix). At G = 1 the read
bound counted frames the wire still owed, so a store holding part of the window left the decoders idle until the wire's frames
landed: with frames 8–49 of 50 kept and the reader at 0, the fill was 7 to 22 % slower than the parent's (*measured* on the
stand-in, the review's `scroll-half.mjs`). The fix: only a frame kept or already in hand counts against the bound, so kept
frames fill the decoders while the head is on the wire (test S10, which fails on the unfixed change). Timed against the
parent `b390ad038` with an A/A, interleaved, 7 pairs a cell (5 for the other stores), medians, ms (*measured* on the stand-in):

| store kept, decode a frame, G | first picture: parent → fixed | fill: parent → fixed |
| --- | --- | --- |
| 8–49, 143 ms, G 1 | 434 → 434 | 977 → 979 |
| 8–49, 300 ms, G 1 | 905 → 905 | 1506 → 1507 |
| 8–49, 400 ms, G 1 | 1205 → 1205 | 2005 → 2006 |
| 8–49, 400 ms, G 8 | 534 → 534 | 3336 → 3339 |
| 25–49 / 5–14 / 13–36, 143 ms, G 1 | 276 / 578 / 277 → 276 / 578 / 279 | 1677 / 722 / 1478 → 1678 / 722 / 1481 |

Every cell a tie, the A/A within 3 ms. What the fix gives back: the unfixed change's sooner first picture in the 8–49 cell
(432 → 276 ms at 143 ms a decode) came from decoders left idle for the head; it now waits behind kept frames already with a
decoder, as in the parent. The scroll cells of the table above, re-timed on the fix: `claude/work-ledger:docs/queue/SCROLL-BACKLOG-FIX/read.txt`.

**Corrected 2026-12-22: the bound stopped the fill short** (page, protocol and rows:
`claude/work-ledger:docs/queue/FILL-STOPS-SHORT/page.md`, raw rows `lab/waste-decode/rows-fill.jsonl` and
`rows-fill-fix.jsonl`). The bound counted, as owed, a frame the want held that was decoded and not yet acknowledged by the
page. A want led by such frames (the reader scrolling back over frames just decoded) spent its `decoders × perDecoder` turns
on them, left its kept rest out, and the frames were then dropped from the order as held; once the decoders were idle nothing
read the rest, and the acks that followed wake nothing. The window stayed short until the reader moved again. Fixed: a frame
awaiting its ack takes no turn (`serveKept`'s `owed`); test S1b fails without it. *Measured* on the product's viewer, headless
Chromium, SwiftShader, software decode, loopback, one 4-core container, `dbts_b1` exact HTJ2K (50 frames, window 15; open,
20 forward, `End`, 20 back), the window as the view worker counts it 5 s and 30 s after the last key: before the fix 9 to 11
of 15 in 6 of 6 rounds, then interleaved with the fix 11 of 15 in 5 of 6 rounds; the fix 15 of 15 at 5 s in 6 of 6.
Behaviour, not time; one fixture, one session shape; not run on a phone, a GPU, another browser or a real link.

### 11.17 · The kept pass on need (2026-12-22)

**The waste** (*measured*, `claude/work-ledger:docs/queue/WASTE-CLIENT/page.md` R9): `serveKept` ran from every `pump`
and `serveWant`, about 1 800 times a 600-frame session, each a filter of the whole decode order: 810 776 calls of its
`owed` test cold, where the cache held nothing of the want.

**The change** (`client/transport/downloader.js`). A pass runs after a want change, and after that only while a frame of
the want is kept and unread or a frame read for a want is still owed (`keptForWant`); a cache write of a frame the want
holds sets it again. The queues now stay in the want's order as frames land (`enqueue`), which the pass used to restore
on every event, and the pass sorts each queue by the frame's place in the want rather than ranking only the next frames
the decoders take. What decodes first is the same: the decoders take only from the front, and the front holds the want's
earliest queued frames either way (theory). §11.16's rule is kept: the want's next frames read in its order, at most as
many as the decoders take.

**Tested** (`client/transport/downloader.test.mjs`, S11 to S14): a cold fill of 200 frames looks at each once (the parent
looks 120 200 times); frames landing out of order and a reversed want decode in the want's order; a reopen with a jump
reads in the same order as the parent; a frame read for the want leaves the queue when wire frames take its place, and is
read again. Each failed on a mutant (the parent; a landed frame pushed at the queue's end; no pass on a want change; a
frame read for a want not counted). The line that sets the flag on a cache write of a wanted frame has no test: it covers
a decode's end racing its acknowledgement, which the stand-ins cannot order.

**Measured** (protocol pushed before the run: `claude/work-ledger:docs/queue/KEPT-PASS-ON-NEED/page.md`, `d2d507d79`;
rows, driver and `read.txt` beside it). Parent `55da266aa` against the change `3b981d989`, interleaved in a seeded order,
2026-12-22 16:52–17:03 UTC. Counts: the client waste count's harness unchanged (`lab/waste-client/` at `claude/waste-client`
`8a5abc31b`), 5 rounds each; medians (range):

| visit | `owed` calls: parent → change | `serveKept` share of the downloader's busy samples | downloader busy samples |
| --- | --- | --- | --- |
| cold | 810 776 → **600** | 16.6 % (10.3–18.5) → **0 %** | 3 220 → 2 670 |
| reopen | 808 216 → 808 216 | 22.2 % → 22.7 % | 1 413 → 1 406 |

Frames on the wire, decodes (600) and cache reads (1 200 reopen) equal in both arms. First picture and fill, the viewer's
own status line with no probe, 7 pairs (`time.mjs`), medians, ms: cold 151 → 135 and 1 287 → 1 213; reopen 163 → 180 and
977 → 1 003. The pre-registered slowdown (above 10 % in median with the change slower in 5 pairs or more) is not met: the
reopen's first picture is 10.4 % above in median but slower in 4 of 7 pairs, inside both arms' ranges (125–198 ms).

**Verdict, with its scope.** Cold, the pass is gone: one look a want. A reopen is unchanged, as predicted: every frame of
its want is kept until read, so the pass still runs on each event and filters the whole order, 22.7 % of the
downloader's busy samples. Bounding that needs the set of the want's kept, unread frames kept beside the order (option
(b)), owed. Limits: one series shape (600 frames, 512 × 512 12-bit lossless HTJ2K, CT-like, a 512-frame window), the
loopback, a 4-core cloud container, headless Chromium, the default preset; counts and shares between arms on one
machine, never a phone's time.

### 11.18 · The reopen's pass bounded to the decoders' take (2026-12-22)

**The change** (`client/transport/downloader.js`, `serveKept`; option (a) of §11.17's owed bound). The pass no longer
filters the want's whole decode order: it walks `order`, the want's frames not in hand, now kept in the want's order (a
frame leaving the queue is put back at its place, not at the end), and stops once it holds as many frames as the
decoders take; the frames in hand that the want names are merged in by their place. Which frames are read and in what
order is unchanged (theory: the first `take` of a union are among the first `take` of each part, `order` being sorted).

**Tested** (`client/transport/downloader.test.mjs`, S15): a reopen of 200 kept frames looks 1 795 times with one decoder
(the parent 120 200), decoded in order; S1–S14 unchanged. Mutants each failing a test: the parent (S15); a frame put back
at the end of `order` (S8); no merge of the frames in hand (test 1, the kept head before queued fill frames); no stop at
the take (S15).

**Measured** (protocol pushed before the run: `claude/work-ledger:docs/queue/KEEP-SET-BESIDE-ORDER/page.md`,
`2fbf32930`; rows and `read.txt` beside it). Parent `170fe89bb` against the change `7bee3ca59`, §11.17's harness and
driver unchanged, interleaved in its seeded order, 2026-12-22. Medians (range), 5 rounds:

| visit | `owed` calls: parent → change | `serveKept` share of the downloader's busy samples |
| --- | --- | --- |
| cold | 600 → 600 | 0 % → 0.1 % |
| reopen | 808 216 → **115 495** (103 853–135 816) | 22.4 % (21.1–22.9) → **15.4 %** (14.2–16.0) |

Frames on the wire, decodes (600), cache reads (1 200 reopen) and `serveKept` calls (1 798 reopen) equal in both arms.
First picture and fill, 7 pairs, medians, ms: cold 170 → 174 and 1 325 → 1 297; reopen 182 → 194 and 1 152 → 1 133;
the pre-registered slowdown (above 10 % with the change slower in 5 pairs or more) is met by no cell.

**Verdict, with its scope.** The looks fell by 86 %, the share by about a third, short of the 5 % the protocol set:
option (a) is not enough by its own rule. Its prediction of the looks (at most 5 % of the parent's, about 20 a pass) is
refuted too: 14.3 %, about 64 a pass, because the merge of the frames in hand calls `owed` on every record the want
names, decoded ones included (the diagnostic's diff). A diagnostic variant, not pre-registered and not interleaved (the in-hand
frames picked by state before any look; 2 rounds; rows beside the counted ones), looks 10 444 times, 6 a pass, and
still shows 14.4 %: the looks are no longer the cost, so a set of the kept, unread frames beside the order (option (b))
would not remove what is left. What is left is `serveKept`'s own self time (81 samples of 265 in the median reopen
round) and what it starts, unattributed between the scans over every record and both queues that each pass makes and
the cache reads it begins; locating it is owed. Limits as §11.17: one series shape (600 frames, 512 × 512 12-bit
lossless HTJ2K, CT-like), the loopback, a 4-core cloud container, headless Chromium, the default preset; counts and
shares between arms on one machine, never a phone's time.

### 11.19 · What is left of the reopen's pass, located (2026-12-22)

**Located** (*measured*, one reopen of §11.17's harness on §11.18's pass, the downloader's raw profile split by line and
callee: `claude/work-ledger:docs/queue/KEEP-SET-BESIDE-ORDER-FIX/finding.md`). Of `serveKept`'s 223 inclusive samples
(14.5 % of the downloader's busy 1 539), 103 are the cache reads it starts (`fromCache`; 95 of them on the first line of
`cache.read` that awaits OPFS, `getFileHandle`), 120 its own work, of which the merge's walk over every record is the
largest line (36 self, plus most of `owed`'s 21). The reads are the read's cost wherever it is started, so the 5 % §11.18
set for the whole pass cannot be met by any change to the pass; the pass's own part, `serveKept` less the reads under it,
is the quantity judged below.

**Tried** (option (a) of the brief): the merge, and `keptForWant`'s scan, walk the queues and a set of the reads in
flight instead of every record. Tested at `c2b5899b1` (a reopen of 200 kept frames with no acknowledgement: 61 097 looks on §11.18's
pass, under 2 000 with the bound; the bound's two terms each killed by a test of a read or a lost decode for a want the
reader left); every mutant of it failed a test.

**Measured** (protocol pushed before the run: `claude/work-ledger:docs/queue/KEEP-SET-BESIDE-ORDER-FIX/page.md`,
`808802da3`; rows, profiles and `read.txt` beside it). §11.18's pass `d7fcae08b` against the bound `c2b5899b1`,
interleaved in the seeded order, 5 count and 7 time rounds an arm. Reopen medians (range):

| | §11.18's pass | the bound |
| --- | --- | --- |
| `owed` calls | 128 415 (124 253–162 781) | 20 504 (20 475–20 514) |
| `serveKept`, share of busy samples | 17.0 % (15.4–17.5) | 13.2 % (12.3–14.7) |
| its own part | 9.1 % (8.8–9.4) | 5.8 % (4.8–6.1) |
| the reads it starts | 7.9 % (6.0–8.5) | 7.5 % (7.0–8.9) |

Wire frames, decodes (600), cache reads (1 200) and `serveKept` calls (1 798) equal; cold unchanged (`owed` 600, share
below 0.2 %). First picture and fill a tie by the protocol's rule (cold fill 1.0997× the parent's, slower in 5 of 7, just
under its 10 %; the cold visit runs no pass worth a sample, so *theory* reads it as the container's spread).

**Verdict, with its scope.** The bound cuts the looks by 84 % but the pass's own part by a third, short of the half the
protocol asked: **not adopted**, §11.18's pass kept. What is left of the own part has no single home (the change's
profile: the sort, the merge, the queues' rebuild and `keptForWant`, each a few samples of a pass run 1 798 times), and
neither §11.18's cut nor this one moved first picture or fill. Nothing further is cut in the pass: its whole cost, about
65 ms of samples over a 1.5 s reopen fill, never showed in the reader's wait (*measured* tie, twice). The test the
review owed for the kept, unread frames' term of `keptForWant` (S16: frames read for the want, pushed out by frames from
the wire, still read in their turn) is in. Limits as §11.17.

### 11.20 · A full store frees the least recently opened other series (2027-01-02)

**Found** (read, `claude/work-ledger:docs/queue/RESEND-FINAL-EVALUATION/page.md` §2): the store never freed a series,
so once earlier series filled the origin's quota every later series ran in `MEMORY_BYTES` of memory, and a pass back over
a several-GB one was asked of the wire again, most of it. This reverses N7 and the recommended answer to §11.11 question 5
(no eviction) on a branch off `claude/ordered-list-only`; nothing is merged without the owner.

**The change** (`client/transport/cache.js`; option (1) of the row's plan, no new setting). Each open puts the series'
directory name last in `recent`, a file beside `coded/`. A write refused as full removes the other series whose name
is earliest in `recent`, a directory missing from it first (one kept before `recent` existed), and retries; each further
refusal frees the next, one series at a time; with no other series left, or a removal refused, the rest of the visit
goes to memory as before. The open's own writes, the series' `manifest` and `recent`, free and retry the same way, through
one helper. The series being read is never removed. *(Corrected 2027-01-02, review B1: it read "A write refused as full"
for a frame's write only; the open's writes were not freed, so on a full store a new series ran in memory with nothing
freed, and a refused `recent` left the series just opened out of it, to be freed first.)*

**The order's source.** `recent` is kept rather than each manifest's `getFile().lastModified`, which would need no list:
the File System Standard (fs.spec.whatwg.org, Living Standard, last updated 21 December 2026, read 2027-01-02) sets a
file entry's modification timestamp only where `getFileHandle()` creates it, "Set child’s modification timestamp to the
current time.", and its `createWritable()` close sets only "stream’s [[file]]’s binary data to stream’s [[buffer]]";
`getFile()` then gives "f’s lastModified to entry’s modification timestamp". A rewritten manifest's time is therefore
its creation's by the standard, whatever an engine does (not checked in a browser). Option (2), the same from
`navigator.storage.estimate()` before the open, was not built: (1) can tell the order, which the plan asked first.

**Tested** (`client/transport/cache.test.mjs`, node, the OPFS stand-in only; the stand-in now refuses a non-empty
directory's removal without `recursive`, as OPFS does). Two series written, the first reopened, the store then full: the
third series stays on disk with both its frames, the second (least recently opened) is gone, the first keeps its frames.
Test 6 now fills the store with the series being read alone: memory after, none of its frames deleted. Mutants each
failing a test: no removal; removal by the order of creation; `recent` not reordered on open; the directory removed
without `recursive`; the series being read among those freed (test 6).
Added with the correction, each failing on `2ab444294` or on its mutant: a store left exactly full by one series frees it
for a new series' manifest and keeps the new one on disk (mutant: the manifest's write not freeing); an open whose
`recent` is refused frees the oldest other series and still goes last, so the next full write frees the older series,
not the one opened just before (mutant: the `recent` write not freeing); a directory `recent` does not name is freed
before the named ones (mutant: sorted last); one write that needs two series freed frees both and lands (mutant: one
series freed a write). The first two fail on `2ab444294`; the last two state behaviour it already had.

**Limits** (*theory*, nothing run in a browser): a series open in **another tab** can be freed: its later writes fail
as not-found and its frames are asked of the wire again; §11.7's Web Lock per series is what closes that, not built.
Two tabs opening at once can lose one's place in `recent` (read, then rewritten), which then counts it oldest. Whether
a browser refuses to remove a directory another tab is writing in is not checked; refused, this store goes to memory.
