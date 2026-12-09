# Where the client keeps frames: the cache's options

**The question:** where should the client keep frames across a session and across visits, on a phone over lossy
wireless? **Theory only**, written 2026-11-14 from the specs and the engines' sources listed in §Sources; nothing here
is built or timed for this question but §7 (2026-12-06), measured on a cloud host. Every number marked *measured* is quoted from the file it links, with that file's
fixtures; everything else is *theory* or arithmetic on those numbers.

The cache chosen 2026-10-10 is OPFS with decoded samples and no re-decoding. Its facts are already sourced in
[`../../adr/frame-path.md`](../../adr/frame-path.md) §4 *OPFS, from the specs and the engines' sources* (sync access
handles in dedicated workers, the exclusive lock, `AllowSharedBufferSource`, each engine's write path, quota and
eviction, WebKit's deletion of script-written storage), §6 *Memory on phones*, §Proposed: the client cache in OPFS
(built, then measured on a 4-vCPU container) and §The cache I/O in the view worker (the sync handle against
`createWritable`, measured on Chromium and Firefox). They are cited here, not repeated. This file adds the
alternatives, which no record had compared.

## 1 · The options

* **OPFS, a sync access handle in a dedicated worker** — the design as built: one packed file per series, written
  and read from the frame's `SharedArrayBuffer`.
* **OPFS, the async `createWritable`** — the same store from any context, by stream.
* **IndexedDB** — records in object stores, transactions.
* **Cache Storage** — `Request` → `Response` pairs, the service-worker cache.
* **Storage Buckets** — not a store but a partition: named buckets, each with its own IndexedDB, Cache Storage and
  OPFS, quota, expiry and persistence.
* **Memory only** — the baseline: frames in RAM for the session, nothing across visits.
* **The File System Access API's user-picked directory** — named only to say where it applies (§2.6).

## 2 · Each option, from its sources

### 2.1 Storing decoded samples held in a `SharedArrayBuffer`

The decoders write each frame into a `SharedArrayBuffer`. Whether a store takes that memory as it is decides whether
a frame costs a copy in script before the store's own copies.

* **OPFS sync handle: no copy in script** — `read()` and `write()` take `AllowSharedBufferSource` (frame-path §4).
* **OPFS `createWritable`: a copy in script, then the engine's** — the chunk is `BufferSource` and every engine
  refuses a shared view (frame-path §The cache I/O, *What the sources say* (a)).
* **IndexedDB: refused for storage; a copy in script, then serialization's copy.** HTML's serializer throws when a
  shared buffer is serialized for storage, which `put()` does, and an `ArrayBuffer` is copied into the record
  ("Let |dataCopy| be ? CreateByteDataBlock(|size|)", html `source` 10717). Chromium, Gecko and WebKit each implement
  the refusal. In Chromium the bytes then go through Snappy where that feature is on and, above 64 KiB, into a blob
  file; in Gecko, above 1 MiB, into a file beside the SQLite database; in WebKit the record is a SQLite column
  (whether a large value leaves the row was not traced).
* **Cache Storage: a copy in script, then the body's copy.** A `Response` body is `BodyInit`, whose buffer member is
  `BufferSource`; Web IDL refuses a shared view there with a `TypeError`, and Fetch copies the bytes it is given.
* **Storage Buckets:** whatever the store inside the bucket does.
* **Memory only: no copy** — the frame stays where the decoder wrote it.

### 2.2 Writing off the view's thread

* **OPFS sync handle:** dedicated workers only, `[Exposed=DedicatedWorker]` (fs `index.bs` 430–431, frame-path §4);
  shipped in Chrome for Android 109, Firefox 111, Safari 15.2 (browser-compat-data, §Sources).
* **OPFS async, IndexedDB, Cache Storage:** `[Exposed=(Window,Worker)]`, so any worker. Their results come back as
  tasks on the caller's event loop, so a write competes with the paint's tasks in the worker that issues it.
  Frame-path §The cache I/O *What this rules out* found that WebKit posts every async OPFS call a worker makes to
  the page's main thread; whether WebKit's IndexedDB or Cache Storage in a worker do the same was **not traced**.
* **Storage Buckets:** `[Exposed=(Window,Worker)]`; `persist()` on a bucket is `[Exposed=Window]`.

### 2.3 Read to paint

The paint uploads from any `ArrayBufferView`, shared or not (frame-path §4, WebGL2's `[AllowShared]`), so a store that
hands back an `ArrayBuffer` costs no copy to paint; it costs one only where a frame must go back into shared memory
(to be posted to another agent without a transfer).

* **OPFS sync handle:** one synchronous `read()` into a buffer the worker chose, shared or not, then the XXH3 re-check
  (*measured*, frame-path §Proposed: the client cache in OPFS, its reopen against a fetch: 22.3 ms a 3328×4096 frame,
  read + re-check, warm page cache, Chromium on the container; a cold read and a phone are not measured).
* **OPFS async:** `getFile()`, then `slice().arrayBuffer()`: a new buffer, an IPC and, in Gecko, a pump on the main
  thread (frame-path §The cache I/O (c)). *Measured* there, Chromium on the container: a miss 83.4 ms at 3328×4096
  against 40.1 ms for the sync handle.
* **IndexedDB:** `get()` in a read-only transaction; the value is deserialized into a new `ArrayBuffer`, after the
  engine reads its blob or file. One request, one task, one copy at least; **not measured** here.
* **Cache Storage:** `match()`, then `response.arrayBuffer()`: two promises, a new buffer; **not measured**.
* **Memory only:** none; the frame is in hand.

### 2.4 Quota, eviction granularity and `persist()`

* **One quota for all three stores.** IndexedDB and Cache Storage are storage endpoints of the same bucket
  (storage `storage.bs` 170–190), and OPFS is that bucket's file system (fs, *bucket file system*). Frame-path §4's
  limits (Chromium 60 % of disk per origin, WebKit 60 % in a browser and 15 % in a web view, Gecko 10 % below its
  10 GB cap) and its eviction rule (whole buckets, least recently used first, never single entries) apply to each
  alike. **No store gives more room than OPFS.** Chromium's quota code has no Android branch: the same ratios apply
  on a phone (`storage/browser/quota/quota_settings.cc`, read whole). Firefox for Android's quota was not traced
  (frame-path §Sources, 2026-10-22).
* **A Firefox private window has no OPFS** (`dom.fs.privateBrowsing.enabled` is `false`, §Sources): there the
  client runs memory only; whether IndexedDB keeps a private window's data on disk was not traced.
* **`persist()`** is the page's call (`[Exposed=Window]`) and covers the bucket, whichever store holds the frames.
* **Storage Buckets** is the one option that changes the unit: a bucket per series could be evicted by the browser
  alone, and carry its own `quota` and `expires`. It ships in Chromium 122 only; Firefox and Safari have none
  (browser-compat-data). Its draft leaves eviction undefined for each store inside a bucket ("Issue: [[IndexedDB-3]]
  needs to define how deletion occurs when data is evicted by quota", and the same for OPFS and Cache Storage). The
  store as built already evicts by series itself, least recently opened first, when a `truncate` is refused
  (frame-path §Proposed: the client cache in OPFS, *measured* on Chromium and Firefox): buckets would add nothing an
  engine without them can use.

### 2.5 Durability and torn writes

* **IndexedDB:** a transaction is atomic ("either all of the changes must be written, or … the implementation must
  not write any of the changes"), with a durability hint whose note recommends `"relaxed"` for caches and warns that
  flushing "can take significant time and consume battery life on portable devices".
* **Cache Storage:** a `put()` is one batch, rolled back on an exception.
* **OPFS:** no atomicity; a torn or flipped frame is caught by the XXH3 re-check on read and asked again
  (frame-path §5; *measured*, the tab killed mid-write: caught 4 of 4, every frame exact).
* So IndexedDB's and Cache Storage's atomicity buys nothing the product does not already have: the re-check stays
  for every store, because a disk can return wrong bytes under any of them (frame-path §5).

### 2.6 Several tabs, and locks

* **OPFS sync handle:** one writer per file, an exclusive lock (frame-path §4); the build lets a second tab on the
  same series run without the cache (frame-path §Proposed, *Built*).
* **IndexedDB:** read/write transactions on the same object store run one at a time, in creation order (IndexedDB
  §Transaction scheduling, `index.bs` 1148), so two tabs can share one series' records with no lock of ours.
* **Cache Storage:** no lock; the last `put()` of a key wins.
* **Web Locks** (`navigator.locks`, `[Exposed=(Window,Worker)]`, Chrome 69, Firefox 96, Safari 15.4) can coordinate
  any of them across tabs; the build does not need it.

### 2.7 The user-picked directory

`showDirectoryPicker()` is on `Window` only, needs transient activation, and ships in Chromium (desktop 86, Android
132) and in neither Firefox nor Safari (browser-compat-data). It is a folder the user owns, outside the origin's
quota and eviction. **It applies** where a reader wants a cache they manage themselves on a desktop Chromium
workstation; it is not a phone default (a prompt, no Safari) and is not weighed further.

## 3 · Decoded samples against coded bytes, on a phone

The phone run reopens this trade-off. Its numbers (*measured*, `claude/fill-split:docs/phone-rows/README.md`
§What bounds a fill, one phone, Chrome 157, one series, one evening): `dbts_b1-q8-g8`, 50 frames, 23 208 296 coded
bytes; a frame's decode 133–135 ms, software AV1 (the client asks WebCodecs for `prefer-software`,
`client/decode/av1-webcodecs.js`), three decoders at once, about 21 frames a second; the fill decode-bound, the decode
floor 0.89–0.91 of the fill.

Per frame of that series (2560 × 3328, 16 bits; arithmetic):

| | on flash | a reopen | the write the fill must keep up with |
| --- | --- | --- | --- |
| **decoded samples** | 17.0 MB (852 MB the series) | read 17.0 MB + XXH3, no decode | 21 frames/s × 17.0 MB ≈ **358 MB/s** at the phone's decode rate |
| **coded bytes** (the optimal-quality view) | ~0.46 MB (23.2 MB the series; the view is 0.07–0.22 of the exact series' bytes, [`../../lines/codecs.md`](../../lines/codecs.md)) | a decode: ~135 ms a frame, ~45 ms a frame across three decoders, ~2.4 s the series | ~10 MB/s |

**What theory predicts** (nothing here is measured on a phone):

* **A reopen.** Decoded beats coded only where one worker reads and checks a 17 MB frame in under ~45 ms: ≳ 0.4 GB/s
  read + XXH3 together. On the container the same path took 22.3 ms for 27.3 MB, warm (frame-path, *measured*); a
  phone's cold flash read and its XXH3 rate are unmeasured, so the sign of the difference on a phone is **not known**.
* **The fill.** Writing decoded samples at the decode rate asks ~358 MB/s of the phone's flash for the whole fill.
  If the flash writes slower, the fill is not slowed (the write is behind the paint, frame-path §6) but frames wait in
  memory until written, since a frame leaves the memory window only once on disk (frame-path §Proposed, *Write*): the
  window's 256 MiB holds 15 frames of this size (frame-path §Proposed, the window's budget). The phone's sustained
  write rate is not sourced here.
* **Flash and quota.** Each series first opened writes 852 MB decoded against 23 MB coded, 37 times more. At 60 % of
  disk (Chromium, WebKit in a browser) a 128 GB phone holds ~90 such series decoded, ~3 300 coded. Flash wear per
  byte written is not sourced here.
* **Coded bytes break the owner's rule** (no re-decoding, 2026-10-10) on every reopen; the phone run alone does not
  lift it. If a phone reads slower than ~0.4 GB/s, the rule and the reopen time pull apart, and that is the owner's.

## 4 · The options, side by side

| | SAB, copies in script | off the view's thread | read to paint | quota, eviction | durability | several tabs | engines |
| --- | --- | --- | --- | --- | --- | --- | --- |
| **OPFS, sync handle** (built) | none | sync, a dedicated worker | one sync read + re-check (*measured*, container) | the origin's; evicted whole; by series by us | none; re-check catches | one writer a file | all three; Chrome Android 109 |
| OPFS, `createWritable` | one, then the engine's | async, any worker; WebKit via the page's thread | a new buffer, ~2× the sync read (*measured*, container) | the same | swap at close | one writable a file | Safari 26 |
| IndexedDB | one, then serialization's (+ Snappy, blob file) | async, any worker | a new buffer, async (*not measured*) | the same | atomic transactions | ordered by the engine | all three |
| Cache Storage | one, then the body's | async, any worker | two promises, a new buffer (*not measured*) | the same | a batch, rolled back | last write wins | all three |
| Storage Buckets | the store's | the store's | the store's | per bucket: quota, expiry, persist | the store's | the store's | Chromium only |
| Memory only | none | — | none | the tab's memory; nothing across visits | lost with the tab | per tab | all |
| User-picked directory | the API's | the API's | the API's | the user's folder | the API's | the API's | Chromium only, a prompt |

## 5 · What would decide it

1. **The phone's cold read + XXH3 of a 17 MB frame from OPFS**, on Chrome for Android, against ~45 ms (the measured
   decode across three decoders). Under it, decoded samples win on reopen as well as by rule; over it, the reopen
   trade-off goes to the owner.
2. **The phone's sustained write rate** while three decoders run, against ~358 MB/s, with memory read through the
   fill: whether the memory window holds under the write's backlog.
3. **IndexedDB's write and read of a 17 MB frame**, in a worker, on the same phone — only if (1) or (2) fail for OPFS,
   since IndexedDB shares OPFS's quota and eviction and adds copies (§2.1).

## 6 · Recommendation (a leaning, not a decision)

**OPFS stays, as built: a sync access handle in a dedicated worker, decoded samples, one packed file per series.**
It is the only option that writes a frame from shared memory with no copy in script, synchronously in a worker; every
other store shares its quota and eviction and adds a copy at least; their atomicity is redundant beside the re-check.
Storage Buckets is Chromium-only and the store already evicts by series; the user-picked directory applies to a
desktop Chromium workstation only. By the owner's decision of 2026-11-14 (survey first; if OPFS comes out best, its
design continues), the design continues. The leaning on decoded against coded holds until §5 (1) is measured on a
phone.

**Fixtures and their limits.** No timing was taken for this file. The *measured* numbers it quotes come from: one
phone, Chrome 157, one series (`dbts_b1-q8-g8`), one evening, software AV1 decode; and a 4-vCPU cloud container
without a GPU, Chromium and Firefox, warm page cache, synthetic 16-bit series. WebKit is read from source only, as
are all the IndexedDB and Cache Storage paths. No breast ultrasound cine exists among the fixtures.

## 7 · The cold read of a decoded frame, on a cloud host (2026-12-06)

*Measured and theory, labelled. Protocol and run 2026-12-06 by one session, the protocol written before the armed run,
not pre-registered by another session.* The question: does reading a decoded `dbts_b1` frame back from the store,
when it is not in memory, beat decoding it again? Until now only a warm read was known (§3's 22.3 ms for 27.3 MB).

### 7.1 · Where a miss can be forced (sources)

* **The page has no lever.** The File System standard (Living Standard, 19 October 2026) gives a file handle
  `Promise<File> getFile();` and a sync handle with `read`, `write`, `truncate`, `getSize`, `flush`, `close`, whose only
  option is `[EnforceRange] unsigned long long at;`: no cache, direct or advice option anywhere in the API.
* **Nor does Chromium under it.** OPFS files are plain files opened by `base::File`; on POSIX its open flags become
  `open_flags |= O_RDWR;`, `O_WRONLY`, `O_CREAT | O_TRUNC`, `O_APPEND`, `O_NOFOLLOW`, then
  `int descriptor = HANDLE_EINTR(open(path.value().c_str(), open_flags, mode));` (`base/files/file_posix.cc`), and no
  `FLAG_` in `base/files/file.h` maps to `O_DIRECT`. Every OPFS read goes through the OS page cache.
* **The project's own lever is below the browser**: [`../../adr/disk-access.md`](../../adr/disk-access.md)'s cold cells,
  "each arm's file is a fresh copy written with `O_DIRECT`, so nothing of it is cached". Here it is applied to the
  store's files between the browser's two processes (`lab/opfs-cache/cold-read/direct.py`): a fresh inode written and
  read with `O_DIRECT`, renamed over the frame's file; `mincore(2)` counts its pages before the read. No page cache is
  evicted. It needs a shell over the browser profile, so it runs on a host we own, not on an unrooted phone (§7.5).

Fetched 2026-12-06, quoted verbatim, markup stripped: the File System standard's rendered page (sha256 `0bf200adc73a`);
chromium/src at `b796ea3c6876`, `base/files/file_posix.cc` :610–661 (`a93ffbb6f89e`) and `base/files/file.h` :60–90
(`e4681d26bcba`); the Android 16 CDD page, §8.2 and §2.2.7.4 (`8253fb0b809b`).

### 7.2 · The cell

* **Store**: the product's, `client/transport/cache.js` (`createWritable` a file a frame, its XXH3-64 after the bytes;
  a read is `getFile().arrayBuffer()` plus the check), written in one Chromium process, read in a new one on the same
  profile ([`lab/devices/coldread.js`](../../../lab/devices/coldread.js), driver `lab/opfs-cache/cold-read/run.mjs`).
* **Frames**: 48 a round of `dbts_b1`'s decoded size, 2560 × 3328 × 2 = 17 039 360 B (+ 8 B digest, 4 161 pages), the
  same for its view and its exact series; pseudo-random contents (a read and an XXH3 do not depend on contents: theory).
* **Arms**, by frame, rotated each round: **D1**, **D2** the disk-cold copy; **P1**, **P2** the file as written, in the
  page cache, read first in the new process (*process-cold*). D1/D2 and P1/P2 are the A/A twins; each frame is then
  read twice more, **a** and **b** in alternating order, a third A/A. 8 rounds, a fresh profile each.
* **Host**: one cloud container, 4 vCPU Xeon at 2.10 GHz, 15.7 GiB, ext4 on a virtual block device; headless
  Chromium 158.0.8127.88. **Where it saturates**: reads at once from the page cache give 0.78 GB/s for one, 1.14 for
  two, 1.15 for four (median of rounds): two readers saturate it; every cell here is one reader. The virtual disk reads
  a fresh 17 MiB file with `O_DIRECT` at 0.63–1.5 GB/s (`dd`, 9 reads, a repeat no faster): what backs it is not
  known, so **D is cold for this machine, not for a flash chip**.
* **Mutant**: 10 ms held inside every first read moved the first read +10.9 ms and the later ones not (3 rounds × 20,
  `mutant-summary.txt`): killed. Every D file had 0 of 4 161 pages resident before its read, every P file all of them.

### 7.3 · Results (*measured*, [`cold-read-2026-12-06/`](cold-read-2026-12-06/))

| a 17 039 360 B frame, read + XXH3 | ms, median of rounds' medians (range over 8 rounds) |
| --- | --- |
| D1 · D2, first read from the disk | 25.8 (24.7–31.5) · 25.9 (25.2–27.7) |
| P1 · P2, first read in the new process, page cache | 23.2 (20.8–25.8) · 22.4 (19.8–24.6) |
| a · b, read again | 22.6 (20.1–24.1) · 22.0 (20.8–23.3) |
| D − P, a round | **+3.4 (1.1–5.8)**, 8 of 8 rounds positive |
| A/A: D1 − D2 · P1 − P2 · a − b | 0.4 (−2.9–6.0) · 0.9 (−0.9–3.1) · 0.1 (−0.7–1.3) |

384 of 384 reads came back whole and checked. Read: on this host a new process costs nothing (P against a, b: +0.2 ms,
also in the 8 × 50 run without the D arm, `process-only-summary.txt`), and the disk adds about 3 ms (positive every
round, within the D twins' widest A/A round): the ~22 ms floor is the browser's own path (blob, copy to the page,
XXH3 of 17 MB), at ~0.75 GB/s, and the disk's 12–28 ms `dd` read is mostly hidden behind it (*derived*, not traced).

### 7.4 · Against the re-decode, and what moves

| on this kind of host (4-core cloud) | a frame | cold read (D) is |
| --- | --- | --- |
| the view, WebCodecs, `dbts_b1` Q 8 G 1 (*measured*, [`../../av1/groups.md`](../../av1/groups.md) §Decode in order, another run) | 97.1 ms mean | **3.7× faster** |
| the view, dav1d-WASM, the same | 135.0 ms | 5.2× faster |
| the exact frame, the product's HTJ2K unit (*measured*, [`../../decode/mobile/device-model.md`](../../decode/mobile/device-model.md) R) | 57.1 ms | 2.2× faster |

A decoded store pays only where its writes keep up with the decoders, its reads beat the re-decode, and it can hold
37× the bytes. So **the second condition holds cold on the cloud host**, with the limit above: a disk whose
backing is unknown; the decode figures are other runs, not interleaved with this one. Where a store reads slower, the
break-even, taking the disk read as added to the ~23 ms floor (*derived*, the worst case; here it overlapped): the view
wins on read at ≥ 17.04 MB / (97.1 − 23) ms ≈ **230 MB/s**, the exact frame at ≥ 17.04 / (57.1 − 23) ≈ **500 MB/s**.

**Phones, theory.** Android 16's CDD, §8.2, for every handheld: "[8.2/H-0-3] MUST ensure a sequential read performance
of at least 15 MB/s"; for media performance class V: "[8.2/H-1-1] MUST ensure a sequential write performance of at
least 150 MB/s." and "[8.2/H-1-3] MUST ensure a sequential read performance of at least 250 MB/s." (each "Measured by
reading a 256MB file using 10MB write buffer", for the read). A class V phone reads 17 MB in ≤ 68 ms past its own
floor (unmeasured), against 133–135 ms a view decode there: a read could win a revisit. But **the first condition still fails**:
the class's write floor, 150 MB/s, and the measured phone's 127 MB/s are both under the ~358 MB/s its decoders make
(*derived*, §3), so most frames are never kept.

**Verdict, scope: one cloud host, one engine, one frame size.** Coded only stays the store's shape on every device:
the phone fails on writing, not reading; the desktop's case is now cold-measured and costs 37× the bytes and a second
writer, the owner's call. Nothing here speaks for a laptop's or a phone's own flash.

### 7.5 · The phone's P1, the protocol (*local*, the phone; not run)

An unrooted phone gives no shell over Chrome's profile, so the `O_DIRECT` lever is outside the browser there; the
read is split into the browser's floor and the flash's rate, both measured on the phone, interleaved by round:

1. The kit's host (`lab/devices/README.md` §The cold read), `adb reverse`, `/?t=TOKEN` once.
2. Each round r of 6: open `/lab/devices/coldread.html?phase=write&key=c$r&frames=48`; `adb shell am force-stop
   com.android.chrome`; then, in the order the round's parity gives, (i) open `…?phase=read&key=c$r&round=$r` (first
   read against a and b, the A/A; 1 and 3 reads at once) and (ii) the flash, in `/data/local/tmp`, two fresh 17 MB
   files (the A/A) each `dd … oflag=direct` then `dd … iflag=direct`; a `dd` that refuses `direct` is recorded so.
3. **Read**: the phone's floor is P against a, b; its cold read is that floor + 17.04 MB / the flash's rate (*derived*),
   against the 133–135 ms view decode and 40.4 ms HTJ2K measured on the phone. A first read over the later ones by more
   than the a − b spread says part came from flash; equal says the page cache held it.
4. It cannot change §7.4's verdict while the phone's writes fall behind; it is for the record and for a phone that writes faster.

## 8 · Is a store of decoded frames worth more work? (2026-12-07, theory and a pre-registered protocol)

*Theory, derived and sourced, labelled; nothing built, nothing run. Written 2026-12-07 by the session that will run
none of it. Outside sources fetched 2026-12-07 and quoted verbatim from their pages (Drew et al. 2013 through a fetch tool only, its site refusing a plain download); none is committed.* The question (the owner, 2026-12-06): could keeping decoded frames on the device save the client's
decoding and its threads and lower latency, enough to deserve a build? §3–§7 answered a narrower one: whether its
writes keep up with a whole-series fill. Since then the view fills a window, not the series, and REVISIT-COST timed
what a reader waits for past it. This section re-asks with both.

### 8.1 · What it would save, and when

* **Never on a first fill** (*theory*): every frame shown the first time is decoded anyway; a store can only spare a
  *second* decode of the same frame.
* **A second decode happens in two cases only.** (a) **A revisit past the memory window** in one visit: the view holds
  256 MiB of decoded frames, 15–16 of `dbts_b1`'s 50 (*derived*, `claude/revisit-cost:docs/client/evidence/revisit-cost.md` §1); a frame let
  go is read from the coded cache and decoded again. (b) **A reopened series**, in a later visit: its window is decoded
  again from the coded cache.
* **How often (a) happens.** Often, by the reading sources, but not counted. DBT readers, eye-tracked (11 readers, 8
  cases): "The overall impression is of many more sawtooth plots as the observer moves back and forth through the
  stack multiple times." and "On average, radiologists scrolled through 3.8 image slices during a single fixation while
  reading DBT." (Aizenman et al., J Med Imaging 4(4) 045501, 2017, §3.1.4, §3.1.2); CT readers (24 radiologists, lung
  nodules): "Drillers restrict eye movements to a small region of the lung while quickly scrolling through depth." and
  "a scanner might scan down through the lung and then back up rather than being restricted to a single pass" (Drew et
  al., J Vis 13(10):3, 2013, abstract and §Scanners and drillers). Neither counts reversals or a slice's dwell, so how
  many revisits pass the window is **not known**: on `dbts_b1` any pass back over more than 15 slices does (*derived*).
  Fast passes are the common case, which is where the coded cache already holds (next item).
* **What one revisit costs today**, from the coded cache (*measured*, cloud, `claude/revisit-cost:docs/client/evidence/revisit-cost.md` §2 (at `2e57336ce`),
  `dbts_b1`, 4-vCPU host): one step back past the window waits 269–302 ms at G = 1 and on a G = 8 keyframe, 1 036 ms
  mid-group at G = 8; the cache's read is 1.4–3.8 % of it, the rest decode. A fast scroll back (49 steps, 100 ms each)
  stalls 0 s a pass at G = 1 and 0.3 s at G = 8 (its A/A 0.3 s), against 8.4–10.3 s from the wire: **the coded cache
  already removes nearly all of a fast scroll's wait** on that host. What remains is the lone step back past the window,
  and most of all the step into the middle of a group.
* **What a decoded store would make of it** (*derived*): a read and its XXH3 instead of the decodes. On the cloud host
  ~26 ms cold (§7.3) against one decode of 97 ms, or up to eight at G = 8. On a phone, the read is unmeasured: at the
  class-V floor of 250 MB/s a 17.04 MB frame is ~68 ms past the browser's own floor (~22 ms on the cloud host; the
  phone's unmeasured, taken equal: *assumption*), ~90 ms, against 133–135 ms a decode (*measured*, §3):

| a revisit on the phone (*derived*, read at 250 MB/s + 22 ms) | coded cache today | decoded store | saved |
| --- | --- | --- | --- |
| one step back, G = 1 or a keyframe | 1 decode, ~134 ms alone; ~240–275 ms beside the refill's decodes | ~90 ms | **~44 ms** with the reader's decode given the cores first; ~150–185 ms as the refill runs today |
| one step back, G = 8, group position 4 | 5 decodes, ~670 ms | ~90 ms | ~580 ms |
| one step back, G = 8, position 7 | 8 decodes, ~1.07 s | ~90 ms | ~982 ms |
| a reopen's first picture | 1 decode, ~134 ms | ~90 ms | ~44 ms |
| a reopen's window, 16 frames | three decoders, ~0.76 s | one reader, 272 MB, ~1.44 s | **−0.68 s** (slower) |

  *Corrected 2026-12-07, before any run, twice.* The first row read "~44 ms" alone. Its first correction read "a frame's own
  decode from the cache at 227–339 ms against 123–130 bare, queued behind the refill (×1.7–2.6, cloud); scaled to the
  phone's 134 ms that is ~235–350 ms, so ~145–260 ms saved in today's order (*derived*), ~44 ms only once the reader's
  slice is decoded first": the wrong mechanism and, for its upper end, the wrong cell. `claude/revisit-cost:docs/client/evidence/revisit-cost.md`
  §2's parts (read · queue · decode · paint) from the cache read "7 · 0 · 243 · 31" (G = 1, K), "7 · 0 · 227 · 34" (G = 1, M)
  and "11 · 1 · 252 · 30" (G = 8, K), against the wire's decodes 123, 127 and 123, on a host it calls "CPU-bound" during
  a refill. The frame is not queued: its own decode runs ×1.79–2.05 slower while the refill's decodes share the three
  cores (*derived*; the page's own word on why is "*Likely, not shown*: no row records how many decodes ran at once").
  On the phone's 134 ms that is ~240–275 ms, so ~150–185 ms saved as the refill runs today (*derived*; the host's
  contention carried to an 8-core phone is an *assumption*). Without a store, the reader's decode given the cores first,
  the refill's held until it is out, removes it (§8.4); a store then saves ~44 ms. The ×2.6 (339 ms) was G = 8, M, the
  frame fifth in its group behind 644 ms queued for the four frames before it, which it needs and no order removes.
  Rows 2 and 3 take uncontended decodes, so today's wait there is larger. The second row read position 3; position 4 is the one §8.6 times. The last row read ~1.1 s
  (272 MB at 250 MB/s), leaving out the per-read floor: 16 × 90 ms serial is ~1.44 s (*derived*). The last row is the throughput side of §3's rule: three decoders make ~21 frames a second (358 MB/s decoded), one
  read stream at the class-V floor ~15. A decoded store wins on one frame's latency, and loses a whole window's refill
  unless the phone reads above ~358 MB/s (*derived*). The step in the middle of a group is the one large saving, and it
  exists only because the view codes groups of 8.
* **Threads and energy.** A read spares a decoder for one frame (one core for ~134 ms on the phone, *measured*
  decode) and the burst REVISIT-COST saw when a refill hands three decoders at once to three cores. Energy, *sourced*
  and not on a phone: "hardware video decoders reduce the energy consumption to less than 9% compared to software
  decoders" (Kränzler et al., arXiv:2402.09001, 2024, abstract; a desktop for software, an ARM board for hardware);
  "Software decoders win only in 2–6% cases depending on resolution" (Kazantsev and Vatolin, arXiv:2110.06529, 2021,
  §V, 285 Android devices, by battery per hour). The read's side: "For random and sequential reads, the eMMC power
  varies from 40 mW for 4 KB IOs to 180 mW for 1 MB IOs" and "Software storage stack consumes up to 200 times more
  energy when compared to storage hardware" (Li et al., FAST 2014, §5.1 and abstract; a tablet's eMMC, not UFS). So a
  17 MB read at 250 MB/s is ~12 mJ of the chip (*derived*, 180 mW × 68 ms) plus a stack that can cost far more; a
  software decode's energy on the phone is unmeasured. **Theory: the sign of the energy difference is not known**;
  hardware decode is the sourced large lever, an order of magnitude, and it needs no store.
* **The steady state** (the owner, 2026-12-06): once the whole series is in the coded cache, the link is idle and every
  decode is a revisit's. Each pass back over `dbts_b1` past the window decodes the frames it does not hold: ~35 at G = 1
  (15 frames in 256 MiB) and ~34 at G = 8 (16, the two-group floor; a group entered is decoded once, from its keyframe,
  and its frames all kept): ~4.6–4.7 s of a core at 134 ms a frame on the phone, against as many reads whose browser
  floor is ~0.75–0.77 s of CPU (*derived*, the cloud host's ~22 ms a read taken for the phone's: *assumption*;
  *corrected 2026-12-07*, it read "past a 16-frame window decodes ~34 frames, at either G"). Over a reading session of many passes that is the store's second case, CPU and heat rather
  than latency; a window that holds the series (63 frames in 1 GiB) makes both zero, with no flash written (*theory*).
  The phone that froze up to 1.4 s once warm (`claude/view-feel:docs/phone-rows/view-feel.md` §5, heat likely, not shown) is the reason to count it.

### 8.2 · What it costs

* **Bytes**: the store would hold the AV1 view only; the exact frame is never written to it. A decoded frame is the same
  size whatever coded it, 2560 × 3328 × 2 = 17.04 MB on `dbts_b1` (the client keeps samples over 8 bits in two bytes,
  `client/decode/av1-webcodecs.js` `readFrame`; both DBT forms are over 8 bits): 852 MB a series. So the ratio is the
  view's decoded against the view's coded: 852 against 23.2 MB at Q 8, **37×**; against 12.5 MB at the noise rule's
  Q 11 (`claude/noise-q-preview:docs/av1/noise-point.md` §S1; this branch's file has no §S1), **68×**. (A store of
  exact frames would be 852 against 107.4 MB, 7.9×, [`../../av1/snr-preview.md`](../../av1/snr-preview.md); out of
  scope.) The store sits beside the coded cache, not in its place: with Chromium's 60 % of disk a 128 GB phone holds
  ~88 series decoded with their coded view, ~3 300 views coded at Q 8, ~6 100 at Q 11 (*derived*, the view alone). No eviction from the store (Amendment 2 (c)), so the 37× fills it 37×
  sooner; CACHE-INV-QUOTA's question either way.
* **The write rate.** The measured phone wrote 17 MB files at 127 MB/s, 7.5 frames a second (*measured*, cell S,
  `claude/work-ledger:docs/queue/CACHE-INV-DECODED.md`). §3 compared it with a whole-series fill's 358 MB/s and found most frames never
  kept. **Under the window that comparison no longer applies** (*theory*, `../design.md` §Rules: "the fill stops at the
  window, so nothing it asks is let go on arrival"): a fill decodes 16 frames, which the window holds anyway; writing
  them takes ~2.1 s against a ~0.76 s decode (*derived*), behind, but nothing is lost, because a frame is let go only
  when the reader moves away from it. The rate that matters is the reader's: a frame must be written before it is let
  go, so the store keeps up while the reader brings in under ~7.5 new slices a second (*derived*). A fast scroll at 10
  a second (REVISIT-COST's) outruns it; frames let go unwritten fall back to the coded cache, no worse than today.
* **Flash wear.** "Modern chips, storing 2–4 logical bits per cell, can only endure 1–3K P/E cycles" and "B = 1.46
  MiB/s is the maximum average bandwidth level that does not shorten device lifetime" (Zhang et al., MobiSys 2019, §2,
  §5; a 2015 phone, 88 TiB over two years). That is ~132 GB a day (*derived*: 1.46 MiB/s × 86 400 s; it read ~126 GB, corrected 2026-12-07); a full pass of
  `dbts_b1` writes 852 MB decoded, so a reader would need ~155 such series a day to reach it (*derived*). Wear is not the binding cost; it is
  37× the coded store's, and an origin may use "up to 60% of the total disk space" (web.dev, *Storage for the web*,
  2024), the quota above.
* **Code**: a second writer of a different kind (the view's decoded frames, in the view worker, beside the downloader's
  coded one), a second read path in the store, its check, and its quota and refusal handling: the store's rule "the
  cache is the downloader's" (`../design.md`) would have two owners.

### 8.3 · Variants not yet weighed

| variant | what it changes | *theory* |
| --- | --- | --- |
| **V1** write after the fill, when the link and decoders are idle | writes off the fill's path | the window holds 16 frames; the other 34 were never decoded (nothing to write) or were let go. Writing them means decoding them again from the coded cache: ~34 decodes of CPU and energy spent now on a revisit that may not come. Only the window's 16 are free to write, and the window already holds them |
| **V2** only the frames behind the reader | writes what a revisit wants | under the window this *is* the whole store: a frame needs writing only before it is let go, and frames are let go behind the reader (farthest first). So V2 is the natural form; its rate is the reader's (§8.2) |
| **V3** only on devices whose store keeps up | no slow-flash cost | no readable key tells a fast store from a slow one (`phone-decode-route.md` S1–S3); the device would measure itself, a live rule. Under V2 the measured phone keeps up at a reading pace already, so the switch buys little |

### 8.4 · Against what buys the same

| alternative | removes | costs | *theory* |
| --- | --- | --- | --- |
| **a bigger memory window** | every revisit within a visit, (a) above | memory, which kills a tab when exceeded ("which limit … is not" known, [`what-a-view-asks-for.md`](what-a-view-asks-for.md)) | `navigator.deviceMemory × 128 MiB` (the budget proposed there, not built) gives 1 GiB on an 8 GB phone, 63 frames: `dbts_b1` whole. A class-V phone "MUST have at least 8 GB of physical memory" ([`../../decode/mobile/device-model.md`](../../decode/mobile/device-model.md) S2). No flash written; a reopen unchanged |
| **G = 1 for DBT** | the mid-group penalty, the one large saving of §8.1 | the view's bytes at G = 1 against G = 8 ([`../../av1/groups.md`](../../av1/groups.md)) | every revisit becomes one decode, ~134 ms; a decoded store would then save ~44 ms a step |
| **the reader's decode given the cores first**, the refill's held until it is out | the contention REVISIT-COST found at G = 1 and on a keyframe (queue 0–1 ms, the frame's own decode 227–252 ms from the cache against 123–127 from the wire), ~150–185 ms a step on the phone (§8.1); it shortens the mid-group step, whose earlier frames it still needs, and does not remove it | none in bytes; a change to when the refill's decodes start | *theory*, not built (REVISIT-COST item 6). *Corrected 2026-12-07*: it read "the reader's slice decoded first in a refill", removing "the queueing REVISIT-COST found (a frame's own decode 227–339 ms from the cache against 123–130)" |
| **hardware decode** (DBT-HW-TRY) | the decode itself, if faster; its CPU and energy | a 4:2:0 coding, level 5 phones only ([`../../decode/hardware.md`](../../decode/hardware.md) §20) | per-frame latency in hardware unknown; declared rate ×1.3 to ×14 (D, §20) |
| **the coded cache, as built** | the wire on every revisit and reopen | 23 MB a series | the baseline every row above is measured against |

### 8.5 · Verdict (*theory*, provisional until §8.6 runs)

**Not worth a build now.** Its one large saving, a step back into the middle of a group of 8 past the window (~0.4–1 s
a step on the phone, *derived*), is the group length's cost, and two alternatives remove it with no flash written: a
window that holds the series where memory allows, and G = 1. Elsewhere it saves ~44 ms a step or a reopen's first
picture once the reader's decode has the cores first, ~150–185 ms a step as the refill runs today (*derived*, the phone
at its class's read floor, the cloud host's contention assumed on it), under REVISIT-COST's A/A-sized differences
(*corrected 2026-12-07*: it read "three alternatives remove it", the third "the reader's slice first in a refill", and
"~145–260 ms in today's order"; that extra wait is the refill's decodes sharing the cores, not a queue, §8.1), and it refills a reopened window slower than three decoders do. What changes from §7: the write
rate is no longer the reason (under the window the reader's pace sets it, and the measured phone keeps up at a reading
pace); the reasons are that the large saving belongs to the group length and the memory window, and that it would make
the store two owners'. **What would make it worth a build**: §8.6's cell 2 showing, on the phone, that after the
cheaper alternatives the step back still waits over ~100 ms beyond its A/A (the line where a response stops feeling
instant, Amendment 1), and the decoded arm removing it.

### 8.6 · The cells that would decide it (pre-registered 2026-12-07, before any build or run)

Written by a session that builds nothing; the build is an arm in `lab/`, never the product, and its run a separate
session.

* **Fixtures**: `dbts_b1-q8-g8` and `dbts_b1-q8-g1` with the exact series (`scripts/demo-series.sh`), 50 frames of
  2560 × 3328, the one large DBT volume; say so in every result. No ultrasound clip (its frames are under 1 MB
  decoded, so its revisits are decodes of small frames: *theory*, out of scope).
* **Arms**, interleaved by round, order rotated (ABBA): **C** the tip (coded cache); **C′** the tip again (A/A);
  **D** C plus a lab store of decoded frames, V2 (a frame written by `createWritable` while held, before it is let
  go; read with its XXH3 before the coded cache on a want); **M** the tip with the window's budget at 1 GiB (the
  budget is a test lever, `what-a-view-asks-for.md`). D and M are each compared with C; C′ − C bounds noise.
* **Movements**, REVISIT-COST's (`claude/revisit-cost:lab/revisit-cost/run.mjs`), one fresh profile a visit: open at slice 0, walk to 49,
  then (1) **one step back** past the window to a keyframe and to group position 4 (G = 8), the wait to paint;
  (2) **a reading-pace pass back** (a step once the last is painted plus 150 ms), total stalled time;
  (3) **a fast scroll back** (49 steps, 100 ms each), stalled time a pass; (4) **a reopen** in a new browser process
  at slice 25: first picture and window fill; (5) **the fill** from an empty store: first picture and window fill.
* **Counted**: the waits; D's frames let go unwritten, bytes written, the writer's busy share; the tab's resident
  memory at the end of each movement (M); on the phone, the charge counter over each visit where `dumpsys battery`
  gives one (`dumpsys battery`'s charge counter where the phone reports it; not checked on the S23), reported, not in the rule.
* **Rounds**: 12 a host; a round counted only if its C′ − C is within the bound of every cell (0.10, as HELD-WRITES).
* **Hosts**: the 4-vCPU cloud host first (CPU-bound during a refill: say so), headless Chromium; then the phone
  (*local*: the owner's Galaxy S23, Chrome for Android, the kit's host over `adb reverse`; `lab/devices/README.md`),
  the same script, one visit per fresh Chrome.
* **The rule, written now.** D deserves a product row only if, on the **phone**: (i) movement 1 or 2 waits more than
  100 ms beyond C′ − C under **both** C and M; (ii) D cuts that wait below 100 ms; (iii) D's fill (5) and reopen (4)
  are within the bound of C; (iv) D lets go no frame unwritten in movement 2. If M alone meets (ii) within the
  phone's memory (no tab killed in 12 rounds), the window's budget is the row instead, and D is not built. The cloud
  host's run checks the arm and the script; it decides nothing.
* **What it cannot say**: one phone, one link (the kit's host over USB), one DBT volume, Chromium only; nothing for
  Firefox, Safari, a slower flash or a phone under 8 GB.

**Amended 2026-12-07, before any build or run**, with the owner's points of 2026-12-06 and the review's two majors.
Each item replaces or adds to the bullet it names; everything else above stands.

* **Scope (replaces D's "a lab store of decoded frames")**: D stores the AV1 view's frames only. An exact frame shown
  after a *Lossless* press is held as today and never written to the store; its bytes are not counted in D's.
* **Movement 6, the steady state (added)**: after movement 5, with all 50 view frames in the coded cache and the link
  idle, 10 minutes of reading, the same script for every arm: passes back and forth over the whole series at the
  reading pace of movement 2, a fast pass (movement 3's) every second minute. Counted per arm: decodes done and store
  reads (the client's telemetry), the renderer's and the GPU process's CPU time (`/proc/<pid>/stat` fields 14 and 15
  before and after, as [`../../phone-rows/next-round.md`](../../phone-rows/next-round.md) reads them; the host's own
  processes on the cloud host), and on the phone the charge and heat columns below. Waits are reported as in
  movements 2 and 3.
* **Charge and heat (replaces the charge counter's bullet; it read "Energy and heat", corrected 2026-12-07)**: read between visits, never during one, by `adb shell
  dumpsys battery` (its `charge counter` and `temperature`) and `adb shell dumpsys thermalservice` (the thermal status
  and the HAL's temperatures). Android's API: `BATTERY_PROPERTY_CHARGE_COUNTER` "Battery capacity in
  microampere-hours, as an integer.", `BATTERY_PROPERTY_CURRENT_NOW` "Positive values indicate net current entering
  the battery from a charge source, negative values indicate net current discharging from the battery.", `EXTRA_TEMPERATURE`
  "integer containing the current battery temperature.", `THERMAL_STATUS_SEVERE` "Severe throttling where UX is
  largely impacted." (developer.android.com, `BatteryManager` and `PowerManager`, fetched 2026-12-07). The counter is
  charge, not energy: `voltage` is read beside it, and energy is *derived* as the charge used times the visit's mean
  voltage. Units, AOSP `hardware/interfaces/health/aidl/.../HealthInfo.aidl` (main, fetched 2026-12-07): "Instantaneous
  battery capacity in µA-h", "Instantaneous battery voltage in millivolts (mV).", "Instantaneous battery temperature in
  tenths of degrees Celsius"; `frameworks/base/.../BatteryService.java` prints them as `Charge counter:`, `voltage:` and
  `temperature:` (the S23's Android build is not checked against main: the dry run reads its output). So ±1 °C below is
  ±10 in `temperature`'s units. The counter's step on the S23 is unknown, and ten minutes may move it by only tens of
  mAh (*theory*): the dry run records the smallest step it sees, and a difference under two steps is reported *below
  the counter's step*. The counter is the battery's net, so a phone charging over USB reads nothing of the page's
  energy: the charge column is taken only on battery, the cable out and `adb` wireless ("Android 11 (API level 30) and higher support deploying and debugging
  your app wirelessly", developer.android.com/tools/adb); whether `adb reverse` serves the page over a wireless `adb`
  is *not checked*, and the dry run checks it. If it cannot be taken on battery, the column is reported *not taken*,
  never taken on the charger. Each arm starts its visit at the same battery temperature (±1 °C, waiting idle until
  it is), and the order is rotated, because heat carries from one visit to the next.
* **The reopen's readers (added to movements 3 and 4)**: D runs in three forms, interleaved with C and C′: **D1** one
  read at a time in the view worker (as written above); **D3** three reads at once, one per decoder's slot; **DW** a
  dedicated reader worker, three reads in flight, so the read's copy and XXH3 leave the view worker. Elsewhere one
  frame is read at a time, so D is D1. *Prediction (theory)*: the browser's floor (~22 ms a read on the cloud host) is
  CPU, so three readers on free cores divide it; the flash's share divides only if the phone reads in parallel above
  its single-stream rate, unmeasured. A reopen's 16 frames: D1 ~1.44 s; D3 and DW between ~0.48 s (floor-bound,
  16/3 × 90 ms) and ~1.09 s (272 MB at the class's 250 MB/s floor), against three decoders' ~0.76 s; they beat the
  decoders only if the phone reads above ~358 MB/s in all (*derived*, §8.1). On the cloud host two readers saturate the
  page cache (§7.2), so there D3 and DW are predicted equal and decide nothing.
* **The steady state's prediction (theory, §8.1)**: M holds all 50 frames, so after its fill it does no decode and no
  read; C decodes ~34–35 frames a pass back and D reads them. If the phone keeps M's tab alive, **M wins every column of
  movement 6 on `dbts_b1`**, and D's case there rests on a series larger than the phone's budget, which no fixture here
  is: C and D at 256 MiB stand in for it (a series 3.3× the window), and the result says so.
* **The rule, added to (i)**: a wait that queueing or the refill's contention explains is read as the alternative's
  (the reader's decode given the cores first, §8.4), not the store's. The client's telemetry splits each counted wait
  into the time queued before the frame's decode and the decode itself, and records the decodes in flight while it runs
  (not recorded today: the arm adds it before any run). (i) is judged on the wait less the queued time and less the
  decode's excess over the median decode, in the same visit and arm, of a frame of the same kind (keyframe or not)
  decoded with no other in flight; a visit with no such decode is reported, not judged. *Corrected 2026-12-07, before
  any run*: it read "a wait the queueing explains is read as the reader's-slice-first alternative's" and "(i) is judged
  on the wait less the queued time", which left the contention §8.1 names (queue 0–1 ms, decode ×1.8–2.0) credited to
  the store. (ii)–(iv) stand. Movement 6 adds no condition to the rule: its
  CPU, charge and heat columns are reported (energy derived from charge and voltage), and they become a rule only in a later pre-registration if they show D
  ahead of C beyond their A/A on the phone.

### 8.7 · The cloud run (2026-12-07 and 12-08, DECODED-STORE-ARMS; *measured*, it checks the arms and decides nothing)

**What ran.** The arms of §8.6 as amended, built as lab edits the harness serves in place of four client files
(`lab/decoded-store/`, nothing under `client/`), on the tip `claude/release-v0` `77ee2a51e`. Before the run: the arm's
six tests pass on the tip's `FrameStore`, and its seven mutants all fail them (`mut.sh`, re-run 12-08). Commands:
`lab/decoded-store/README.md`.

**Fixtures and limits.** `dbts_b1-q8-g1` and `-q8-g8` (`scripts/demo-series.sh`), 50 frames of 2560 × 3328, the one
large DBT volume; no ultrasound. The 4-vCPU cloud host (Intel Xeon 2.30 GHz), headless Chromium, software decode, the
browser on cores 0–2 and the `LTE` relay on core 3. The host is CPU-bound during a refill. Its store reads hit a warm
page cache (§7.3: about 3 ms off a cold read here), so D's reads are faster here than a phone's flash would give.
One host, three rounds: nothing here is a verdict; rule (i)–(iv) is judged on the phone only.

**Deviations from §8.6**, each recorded before the summary was read: 3 rounds, not 12; `STEADY_S=120`, not 600
(movement 6 is 2 minutes, 14–15 passes); round 0 ran 12-07, rounds 1–2 on 12-08 on a fresh host, the same tip and
fixtures; round 0's DW at G = 1 is lost to a harness fault (its reader worker, a worker's worker, was not routed by
Playwright; fixed at `2c2f75129` by serving it from the tree, and DW ran in every later visit); the 12-07 run was
stopped mid-round 1 at the owner's word, so its rows after round 0 are dropped and rounds 1–2 rerun whole.

**Rounds kept by the A/A (0.10).** Rounds 0 and 1 at both G. Round 2 fails on movement 1 alone: at G = 1 the step to
16 is C 164 ms against C′ 131; at G = 8 the step to 20 is C 597 against C′ 535. The table gives the medians of all
three rounds (`summary.mjs`); the kept rounds alone move no row's order.

*Corrected 2026-12-09 (DECODED-STORE-ARMS-REVIEW)*: `summary.mjs` judges the A/A on movements 1–5's raw waits only, and
counts a pair both under 50 ms as within; §8.6 reads "every cell". On every timed cell, movement 6's stalled time and
the (i) waits included, only G = 8's round 0 holds: movement 6's stalled time differs between C and C′ by 11–69 % at
G = 1 in rounds 0–1 and at G = 8 in rounds 1–2 (C 163 against C′ 276 ms the widest). Which cells the A/A judges, and the
50 ms floor, is owed as a dated amendment to §8.6 before any phone row.

| cell (ms unless named; median of rounds 0–2) | G | C | C′ | M | D1 | D3 | DW |
| --- | --- | --- | --- | --- | --- | --- | --- |
| (5) fill: first picture | 1 | 1385 | 1441 | 1381 | 1403 | 1376 | 1440 |
| (5) fill: the window full | 1 | 2428 | 2435 | 16114 | 2494 | 2461 | 2418 |
| (4) reopen: first picture | 1 | 1430 | 1418 | 1350 | 773 | 769 | 1317 |
| (4) reopen: the window full | 1 | 2119 | 2107 | 3757 | 1473 | 1178 | 1623 |
| (1) one step back to 16, rule (i)'s wait | 1 | 160 | 152 | 22 | 55 | 71 | 63 |
| (3) fast scroll back, stalled | 1 | 0 | 0 | 0 | 1936 | 1204 | 0 |
| (6) decodes / store reads | 1 | 505 / 0 | 505 / 0 | 0 / 0 | 0 / 505 | 0 / 505 | 0 / 540 |
| (6) renderer CPU s | 1 | 71 | 73 | 11 | 23 | 23 | 23 |
| (6) stalled | 1 | 180 | 276 | 0 | 2209 | 622 | 69 |
| renderer resident MiB, end of (6) | 1 | 668 | 659 | 1204 | 616 | 630 | 604 |
| (5) fill: the window full | 8 | 2572 | 2563 | 15361 | 2522 | 2554 | 2621 |
| (4) reopen: first picture | 8 | 1533 | 1547 | 1725 | 763 | 768 | 1349 |
| (4) reopen: the window full | 8 | 2131 | 2174 | 3458 | 1347 | 1165 | 1666 |
| (1) one step back to 16 (key), rule (i)'s wait | 8 | 148 | 151 | 23 | 48 | 70 | 68 |
| (1) one step back to 20 (group position 4), raw / rule (i) | 8 | 590 / 168 | 535 / 161 | 20 / 20 | 54 / 54 | 68 / 68 | 69 / 69 |
| (3) fast scroll back, stalled | 8 | 0 | 0 | 0 | 1751 | 578 | 0 |
| (6) decodes / store reads | 8 | 528 / 0 | 528 / 0 | 0 / 0 | 0 / 526 | 0 / 492 | 0 / 492 |
| (6) renderer CPU s | 8 | 76 | 76 | 12 | 23 | 21 | 22 |
| (6) stalled | 8 | 555 | 481 | 0 | 2053 | 679 | 67 |
| renderer resident MiB, end of (6) | 8 | 956 | 912 | 1419 | 861 | 842 | 858 |

Movement 2 (the reading-pace pass back) stalled 0 ms in every arm and both G. D let go no frame unwritten, wrote
852 MB a visit (the 50 view frames), and its writer was busy 4–5 % of the visit. The GPU process's CPU is 87–91 s in
every arm of movement 6. Raw rows: `lab/decoded-store/rows/cloud-2026-12-07.jsonl` (its first 12 rows, round 0) and
`cloud-2026-12-07-b.jsonl` (rounds 1–2), their logs, and `cloud-2026-12-07-summary.txt`.

**What it shows about the arms (scope: this host, this volume, three rounds).** The arms work: every arm ran every
movement in both G after the routing fix, the A/A held in two rounds of three, and the counters the rule needs (the
wait less its queue and decode excess, decodes in flight, frames let go unwritten) are recorded. As §8.6 predicted,
M does no decode or read in movement 6 and costs a fill six times longer and 460–540 MiB more renderer memory here (the series
whole at 1 GiB); D1 and D3 cut a reopen's first picture by about half (DW by 8–12 %) (reads of a warm page cache, the cloud's best case)
and the steady state's renderer CPU by about two thirds; one reader at a time (D1) stalls a fast scroll back by 1.8–1.9 s
where C stalls none, D3 by 0.6–1.2 s, and DW not at all. The rule is not applied: it is the phone's.

**Rerun 2026-12-09 (DECODED-STORE-ARMS-REVIEW, blind; *measured*).** One round (3), both G, `STEADY_S=120`, on the same
tip and fixtures but another 4-vCPU host (Xeon 2.10 GHz) with the harness at `e739b8880` (D's counts read around movement 2,
rule (iv)). G = 8's M, C′ and C ran in a second process, so their order is not the rotation's. The A/A keeps neither G
(G = 1: the reopen's fill C 2269 against C′ 2019 ms; G = 8: the step to 16, 172 against 229). Every arm's ranking of
§8.7 holds: a reopen's first picture C 1522–1671 ms, D1 and D3 753–824, DW 1318–1346, M 1449–1712; one step back to 16,
rule (i)'s wait, C 136–172, M 23–30, D 48–84; a fast scroll back stalls C, M and DW 0, D3 1.0–1.1 s, D1 2.5–2.8 s;
movement 6's renderer CPU C 70–88 s, D 20–23, M 11; M's fill 15.2–16.2 s against C's 2.4–2.7. New here: D1 at G = 8
stalled movement 2 by 659 ms and movement 6 by 14.1 s, in a visit the relay marked VOID (its packets late; `summary.mjs`
counts VOID visits, and round 0's G = 8 D1 was one too). D let go no frame unwritten in movement 2 or the visit, wrote
852 MB a visit, its writer busy 5–6 %. Rows `lab/decoded-store/rows/cloud-2026-12-09-review.jsonl`, summary beside it.

**The phone.** `lab/decoded-store/README.md` §The phone holds the commands and the time: as registered, about 28 h of
the phone; movements 1–5 alone about 3.6 h. Which part a sitting carries is the run card's choice, by a dated
amendment to §8.6 before any phone row; the adb paths have run nowhere.

## Sources

Fetched 2026-11-14 at the commits below; nothing fetched is committed. Quotes are verbatim, markup stripped.

| source | commit | sha256 (first 12) |
| --- | --- | --- |
| w3c/IndexedDB `index.bs` | `f9f83f196f85` | `98ca68a462e3` |
| w3c/ServiceWorker `index.bs` | `57dfd24943fe` | `36d1f2c746fa` |
| whatwg/fetch `fetch.bs` | `2696300d95bb` | `478609e29799` |
| whatwg/html `source` | `0793d3d8544e` | `7fde2f1fad51` |
| whatwg/webidl `index.bs` | `54a5f2de6a34` | `509e0a51d566` |
| whatwg/fs `index.bs` | `d76d3455d5af` | `e99666c5d561` |
| whatwg/storage `storage.bs` | `115691c51583` | `2617969b9b9f` |
| WICG/storage-buckets `index.bs` (a CG draft) | `d87656ba1b29` | `9556669d8f2b` |
| WICG/file-system-access `index.bs` | `93119927fa7a` | `f242d11c7fe7` |
| w3c/web-locks `index.bs` | `6dfe272f7b89` | `9aa2b5e625a7` |
| mdn/browser-compat-data | `69fcf3608174` | — |
| chromium/chromium, mozilla-firefox/firefox, WebKit/WebKit | `b124f80df73f`, `c72617c01649`, `782d2a977efb` | — |

| claim | source | quoted |
| --- | --- | --- |
| a shared buffer is not stored | html `source` 10682–10684, 11025–11026 | "If the current settings object's cross-origin isolated capability is false, then throw a "DataCloneError" DOMException." · "If forStorage is true and serialized.[[AgentCluster]] is not null, then throw a "DataCloneError" DOMException." |
| IndexedDB serializes for storage | IndexedDB `index.bs` 5620 | "Let \|serialized\| be ? StructuredSerializeForStorage(\|value\|)." |
| Chromium refuses it | `third_party/blink/renderer/bindings/core/v8/serialization/v8_script_value_serializer.cc` 1008–1011 | "A SharedArrayBuffer can not be serialized for storage." |
| WebKit refuses it | `Source/WebCore/bindings/js/SerializedScriptValue.cpp` 1139–1141 | "return m_forStorage == SerializationForStorage::No && (isCrossOriginIsolatedContext(…" |
| Chromium: Snappy, then a blob above 64 KiB | `third_party/blink/renderer/modules/indexeddb/idb_value_wrapping.h` 61–62, 71–72; `third_party/blink/public/mojom/indexeddb/indexeddb.mojom` 30; `idb_value_wrapping.cc` 157–159 | "Values that are still "large" after compression are converted into a Blob" · "const int32 kIDBWrapThreshold = 65536;" · "if (backend_uses_sqlite_) { return false;" (no compression on its SQLite backend) |
| Gecko: a file above 1 MiB | `dom/indexedDB/ActorsParent.cpp` 19156–19158; `dom/indexedDB/IndexedDatabaseManager.cpp` 117 | "snappy::MaxCompressedLength(…) > IndexedDatabaseManager::DataThreshold();" · "const int32_t kDefaultDataThresholdBytes = 1024 * 1024;  // 1MB" |
| WebKit: the value is a SQLite column | `Source/WebCore/Modules/indexeddb/server/SQLiteIDBBackingStore.cpp` 79 | "key TEXT COLLATE IDBKEY NOT NULL ON CONFLICT FAIL, value NOT NULL ON CONFLICT FAIL" |
| atomic transactions | IndexedDB `index.bs` 1072–1076 | "The implementation must atomically write any changes … either all of the changes must be written, or if an error occurs, such as a disk write error, the implementation must not write any of the changes" |
| the durability hint | IndexedDB `index.bs` 940–942 | "flushing buffers can take significant time and consume battery life on portable devices." · "Web applications are encouraged to use "relaxed" for ephemeral data such as caches" |
| writers on one store run in turn | IndexedDB `index.bs` 1148 | "the transaction that was created first is the transaction which gets access to the object store first, and it is the only transaction which has access to the object store until the transaction is finished." |
| a body's buffer is `BufferSource`, copied | fetch `fetch.bs` 8188, 8190, 8256–8257 | "typedef (Blob or BufferSource or FormData or URLSearchParams or USVString) XMLHttpRequestBodyInit;" · "Set source to a copy of the bytes held by object." |
| `BufferSource` refuses a shared view | webidl `index.bs` 9237–9240, 15105 | "If the conversion is not to an IDL type associated with the [AllowShared] extended attribute, and IsSharedArrayBuffer(V.[[ViewedArrayBuffer]]) is true, then throw a TypeError." |
| Cache Storage in workers; a put is rolled back | ServiceWorker `index.bs` 1992–1993, 2008–2009, 4149 | "[SecureContext, Exposed=(Window,Worker)] interface Cache {" · "the implementation does undo (roll back) any changes made to the cache storage during the batch operation job." |
| one bucket holds IndexedDB and Cache Storage | storage `storage.bs` 170–186 | "The registered storage endpoints are a set of storage endpoints" … ""caches"" … ""indexedDB"" |
| buckets: exposure, contents, eviction undefined | storage-buckets `index.bs` 58–60, 262–279, 223 | "[Exposed=(Window,Worker), SecureContext] interface StorageBucketManager {" · "[Exposed=Window] Promise<boolean> persist();" · "Promise<FileSystemDirectoryHandle> getDirectory();" · "Issue: [[IndexedDB-3]] needs to define how deletion occurs when data is evicted by quota." |
| buckets ship in Chromium only | browser-compat-data `api/StorageBucketManager.json` 10–25 | "chrome": { "version_added": "122" } · "firefox": { "version_added": false … } · "safari": { "version_added": false } |
| the sync handle on Android and iOS | browser-compat-data `api/FileSystemSyncAccessHandle.json` 11–27 | "chrome_android": { "version_added": "109" } · "firefox": { "version_added": "111" } · "safari": { "version_added": "15.2" } |
| the picker: Window, activation, Chromium | file-system-access `index.bs` 146–149, 330–334; browser-compat-data `api/Window.json` 7217–7218 | "If \|global\| is not a Window, then throw a "SecurityError" DOMException." · "If \|global\| does not have transient activation, then throw" · "chrome_android": { "version_added": "132" } |
| Web Locks in workers | web-locks `index.bs` 357; browser-compat-data `api/LockManager.json` | "[SecureContext, Exposed=(Window,Worker)]" · Chrome 69, Firefox 96, Safari 15.4 |
| OPFS off in Firefox private windows | `modules/libpref/init/StaticPrefList.yaml` 5600–5602 | "name: dom.fs.privateBrowsing.enabled … value: false" |

**Not traced:** what Chromium's and Gecko's IndexedDB `"default"` durability does at the OS; whether WebKit's
IndexedDB or Cache Storage in a worker pass through the page's main thread; WebKit's handling of a large IndexedDB
value; each engine's Cache Storage disk path; Firefox for Android's quota; a phone's flash read, write and wear rates.
