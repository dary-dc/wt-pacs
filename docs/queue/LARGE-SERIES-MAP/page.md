# Series of several GB: the map

Row LARGE-SERIES-MAP, 2027-01-02. *Reading, specifications and arithmetic*: no build. Code read at `claude/release-v0`
`c03da8432a`; `claude/ordered-list-only` `eb9e5198e4` read where it differs (the list). Labels: **source** (quoted),
**code** (read at the line), **derived** (arithmetic from the two), **measured** (cited run, or the one run below),
**theory** (a prediction nothing here checks). "Coded" is the bytes that cross the network; "decoded" is beside it.
The one run: `wantOrder` timed under Node 22.24 in a 4-core cloud container, 3 calls a cell after one warm-up — a
function's cost on that host, not a reader's wait on a phone. Corrected in place 01-02 from
`docs/queue/LARGE-SERIES-MAP-REVIEW/findings.md` (B1, m1–m5): each changed claim is marked *corrected 01-02* with what it said.

## 1. The target: what reaches 1–10 GB

| source (quoted, verbatim) | what it gives |
| --- | --- |
| AAPM abstract 77-22647 (a physicist's DBT implementation talk, undated): "Slice Size: 2457 rows x 1996 columns x 12 bits" / "55 slices for a 5cm breast" / "405 Mbytes/view!!" | DBT, one view, packed 12-bit |
| Radiol Clin North Am 2014;52(3):499–518 (PMC4128330): "an average combination DBT/DM study produces approximately 1 GB of data"; "If the DBT images are stored with a 4:1 reversible (lossless) compression … the total size of the dataset decreases to approximately 250 MB"; "approximately 50, 1-mm reconstructed images per stack from each of four DBT projections" | DBT, a study of four views |
| A DBT maker's DICOM conformance statement (2021): "Number of Frames (0028,0008) … Note: Reconstructed slabs = Reconstructed slices / 3"; created image "Bits Allocated (0028,0100) 16", "Bits Stored (0028,0101) 10"; detector "Rows … 2048 or 4096", "Columns … 1664 or 3328" | one multi-frame object a view; the detector, not the slice |
| Korean J Radiol 2020;21(1):15–24 (automated breast ultrasound): "The storage capacity per patient is about 1 GB"; "up to 448 axial slices are acquired"; "Images are obtained in three to five views per breast" | ABUS; matrix and depth not found |
| Front Radiol 2024;4:1463236 (PMC11440199, photon-counting CT): "would generate 2,500 slices with a thickness of 0.2 mm"; for a 2 m scan "a stack of ten thousand slices"; "A matrix of 1,024 × 1,024 is recommended for all reconstructions"; "The sheer volume of data exceeds the processing capabilities of current evaluation stations." | thin CT |
| DICOM 2013 Conference, enhanced multi-frame MR talk (dicomstandard.org): "10.000 to 64.000 images 128^2 in a scan for functional MRI"; "Communication 64K takes ≥ 3 hours" | fMRI, many small frames |
| J Pathol Inform 2018;9:37 (PMC6236926): "Assuming lossy compressed data storage (e.g., 1–3 GB per slide)"; "The number of frames (tiles) is somewhat arbitrarily limited to 4 gigabytes." | whole-slide; tile size not stated |

What this says (derived): **no single DBT series here reaches 1 GB coded.** A view is 55 × 2457×1996 × 2 B ≈ 540 MB
decoded, ≈ 135 MB at the source's 4:1; the lab's largest, `dbts_b1` (50 × 2560×3328, 852 MB decoded), is 107 MB coded.
A DBT *study* of four to eight views is 0.5–1.1 GB coded. The several-GB series are thin CT and functional MR, and
whole-slide; DBT is the large-frame axis at a few hundred MB. Four shapes to design for (derived; coded ratio 3:1
lossless for CT and MR is an **assumption** the fixtures row should replace by a measured one):

| shape | frames × decoded frame | decoded | coded | at 1 / 4 / 10 GB coded |
| --- | --- | --- | --- | --- |
| **T, thin CT** | 2,500–10,000 × 1024² × 2 B (2 MiB) | 5.2–21 GB | 1.7–7 GB | 1,500 / 6,000 / 15,000 frames of ~0.7 MB |
| **F, many small** (fMRI, a long cine) | 64,000 × 128² × 2 B (32 KiB) | 2.1 GB | ~0.7 GB | 90k / 370k / 920k frames of ~11 KB (past 64k only by a longer scan: theory) |
| **D, DBT and large 2D** | 50–90 × 3328×2560 × 2 B (17 MB) | 0.85–1.5 GB | 0.1–0.5 GB | a study, not a series, at 1 GB; 4 and 10 GB only as a higher-resolution future (theory) |
| **L, very large frames** (whole-slide, stitched) | 100–200 × 40–100 MB coded | — | 1–10 GB | 10–250 frames; not a stack, a pan and zoom: a different view (§3) |

Ultrasound: ABUS about 1 GB a patient over 6–10 views, so ~0.1–0.2 GB a view (derived); long clinical cine: no source found.

## 2. Every part, in the order the bytes travel

Term | grows with | line | first size where it breaks (B) or a reader notices (N) | label.

**Ingest**
* The site's ingest keeps every codestream until one write: `ingest/from-parser/src/main.rs:163-164` (`write_bundle(…, &frames)`). RSS ≥ the coded series: **B** at a series larger than the host's RAM (4 GB on a 4 GB host). code, derived.
* The lab's DICOM path reads every object whole and decodes the series into one list: `ingest/from-dicom/dicom_series.py:48,107`; `astype(np.int32)` at `:99` doubles it. **B** at 1 GB coded on a 16 GB host for T (5 GB decoded, ×2 as int32). code, derived. Lab tool, not the product.
* One encoder process a frame: `ingest/coded-frames/ingest.py:145-148`. Shape F at 10 GB is ~900k spawns: **N**, hours (derived, at 5–20 ms a spawn, not measured).
* The per-frame working set of the site's ingest, ~14–16 B a sample (`from-parser/src/main.rs:265,270`, `htj2k.rs:51,73`): a 100 MB frame, ~1.5 GB a job, 6 GB at 4 jobs. **B** for L on a small host. derived.
* The receiver: metadata of all groups in RAM, capped `ingest/receiver/src/package.rs:17` `1 << 30`: **B** past 1 GiB of group metadata (F with ~5 KB a group and 200k single-frame instances). An addition rewrites the whole series, `receiver/src/merge.rs:112-118`: O(size) an addition, 3× the series on disk. code, derived.
* The carrier refuses a member over 8 GiB, `carrier/sender/src/package.rs:15` `(8 << 30) - 1` (the tar header): **B at 10 GB**, every shape. code.

**The bundle and its index**
* A frame's length is capped: `common/frame-envelope/src/lib.rs:8` `MAX_FRAME_LEN = 64 * 1024 * 1024`, checked at write (`check_frame_len`, `common/series-bundle/src/format.rs:73-78`, called at `writer.rs:27`) after every frame is coded. **B** for L: any frame over 67,108,860 B. The same cap on the client, `client/transport/ts/wire.ts:31`. code.
* Index 12 B a frame on disk (u64 offset, u32 length), u32 frame count (`format.rs:19,42,53`): 200k frames 2.4 MB. No limit reached by any shape. code, derived.
* `writer.rs:112` `f.len() as u32` runs before that check, so a frame past 4 GiB would wrap and could pass it; no shape reaches 4 GiB a frame (*corrected 01-02*: said the 64 MiB cap hides it). code.

**The server** (what `docs/adr/disk-access.md` measured is cited, not redone)
* Opening a series reads the prefix and keeps the index, 16 B a frame (`server/src/media/frame_store.rs:29,46-48`): 15 MB at F's 920k frames. No break. It is re-read when the last session on the series ends (`series_tree.rs:95-98`). code, derived.
* Reads: whole frame into one buffer (`read_path.rs:75-81`), read-ahead `FILL_WINDOW` 4 MiB (`read_path.rs:28`). Measured at several GB: an 8 GB series of 32,000 × 250 kB (`frames_250k_deep`) misses 0.7–1.1 % of a fill's reads with the 4 MiB window; a 4 GB series on a 954 MB host still ~1 % in a fill, 76–92 % for spread asks at ~1 ms each; 80 × 250 kB to 20 × 16 MB frames cost a flat 2.3–2.6 µs/kB (`docs/adr/disk-access.md` §11). So the server's disk is not the first wall at 1–10 GB for T and F (measured). Nothing measured past 16 MB frames or at 10 GB.
* The buffer pool is capped by count, not bytes: `server/src/media/frame_pool.rs:10` `POOL_CAP: usize = 64`, each grown to the largest frame. **N** for D and L: 64 × 17 MB = 1.1 GB, 64 × 64 MiB = 4 GiB held at rest. code, derived.
* Many readers of different series: one fd and one index each; page cache shared. What limits sessions a host (~10 GB of buffers at a thousand 4.8 MB fills) is *derived* in disk-access.md, not measured.

**The messages**
* The series metadata is one HTTP JSON (`client/viewer/head.js:15`), with a 16-hex digest a frame (~19 B) and per-frame display fields (~40–60 B, `docs/adr/viewer-metadata.md:52`): F at 920k frames ≈ 17 MB digests + 37–55 MB fields. **N**: seconds of download and parse before the first picture, at 10 GB of F (derived). Copies: the view worker gets the metadata (`view.js:54`), each decoder the digests only (`viewer.js:332`, `downloader.js:787`), so the display fields are held twice and the digests about five times (code), ~160–200 MB at F's 920k (derived) (*corrected 01-02*: said the whole ×5).
* The list page fetches every series' whole metadata: `client/viewer/list.js:108`. **N**: a list holding one F series at 4 GB carries ~25 MB before it draws (derived).
* Control messages capped at 64 KiB (`common/fod/src/lib.rs:29`). On release-v0 a client message is ≤ 56 B. **On `claude/ordered-list-only`** a list is its want as ranges (`downloader.js:426,440`), JSON of ~14–16 B a range at five- and six-digit indices. A reader with no direction yet gets the still order, the two sides in turn, **every frame its own range**: a first step is "against" (`controller.js:111,288-290`), so every jump by the slider asks it. With a direction the one-behind-per-three-ahead order splits the want into ~w/2 ranges. The default preset wants the whole window (`presets.js:6` `decode: Infinity`, `controller.js:324`), 256 MiB / decoded frame: 8,192 for F's 32 KiB frames. The `want` message (`docs/queue/LARGE-SERIES-MAP-REVIEW/list-size.mjs`, the product's `wantOrder` and `ranges`; derived):

  | n (F at) | window | still | with a direction |
  | --- | --- | --- | --- |
  | 90,000 (1 GB) | 4,000 | 56,009 B | 28,037 B |
  | 90,000 (1 GB) | 8,192 | **114,697 B** | 57,381 B |
  | 370,000 (4 GB) | 4,000 | 64,007 B | 32,039 B |
  | 370,000 (4 GB) | 8,192 | **131,079 B** | **65,575 B** |

  So the list passes 64 KiB at a window of ~4,100–4,700 frames still, ≈ 8,000 with a direction. **B (theory)** on the list for shape F from 1 GB, on its first jump away from frame 0 (the opening at frame 0 is one range and passes): the server refuses the message (`server/src/transport/wire.rs:39` `check_fod_len`); so for any series with decoded frames under ~64 KiB and more than ~4,100 frames (*corrected 01-02*: said w ≈ 8,000, on a directed scroll only). The list's `!list.includes(i)` over `wanted` (`downloader.js:421`) is O(w²) a list: 67 M steps at w = 8,192 (derived).

**The transport**
* Nothing fills a whole series: the presets that did were removed 12-31 (`client/view/presets.js:4-7`); the want stops at the memory window (`client/view/controller.js:80-84`). So fill length is set by the window, not the series: at 50 Mbit/s a 256 MiB window of T (128 frames, ~90 MB coded) is ~15 s; a whole 10 GB series would be 27 min at 50 Mbit/s, 67 min at 20, 4.5 min at 300 (derived, if ever asked).
* A frame is one stream, whole; a drop restarts the frame from byte 0 (`docs/transport/design.md:226-229`) and re-issues from the lowest frame not landed (`downloader.js:635-653`). **N** for L: a 64 MiB frame at 20 Mbit/s is 27 s, all lost on a drop (derived). No browser's WebTransport migrates (`docs/transport/design.md:189-193`): a network change or sleep is a cold re-dial.
* 15 s of silence fails a frame (`client/transport/ts/frame-session.ts:9`); a stall 3 s doubling (`downloader.js:31`). Silence, not length: no break by size (code).
* Client wire ring of 8 buffers (`downloader.js:869`): 8 × 64 MiB = 512 MiB at L (derived).

**The page**
* **The want order is O(n²) once a direction is set**: `client/view/controller.js:52-55` (`ahead.shift()`, `behind.shift()` in a loop over every group), run on every step (`:295,323`) and every cine tick. **Measured** (the run above, g 1, frame n/2): 10k frames 5.9 ms, 50k 173 ms, 100k 390 ms, 200k 4,173 ms a call; with no direction 4.7, 15.6, 25.4, 49.4 ms. **B** for T at 10 GB (15k frames: ~10 ms, noticed at cine, theory) and for F at 1 GB (90k: ~0.3 s a step on this host, a phone several times slower, theory). Same code on `claude/ordered-list-only`. **Fix row appended** (§5).
* **A decoded frame over 256 MiB gets a window of 0**: `controller.js:81` `Math.floor(VIEW_MEMORY / decodedBytes(meta))`, `:160` `Math.min(decode, budget)`, `decodedCount` `:61` → at g = 1 the opening want is empty; nothing is ever asked or shown (with groups `:62` keeps at least two; L is g = 1) (*corrected 01-02*: g not named). **B** for L (a 12000² 16-bit frame is 288 MB decoded). code. **Fix row appended** (§5).
* No frame size in the metadata makes the window `Infinity` (`controller.js:83`): the whole series is wanted. **B (theory)** at any large series with a metadata gap; `Math.min(...wanted)` (`downloader.js:412,508`) spreads the want as arguments, a RangeError past ~100k (derived, engine-dependent).
* Memory: 256 MiB of decoded frames (`docs/client/design.md:52`); the tab ~430 MiB plus the window (`:184-185`, measured). Bounded by the window, not the series: no break by series size (code). The metadata copies above are the one term that grows with n.
* The native client's window holds every decoded frame: `client/native/src/window.rs:664` `vec![None; count]`. **B** at a series over the device's memory (code; not the page).

**The device's store**
* One OPFS file a frame, `coded/<series>/<index>` (`client/transport/cache.js:1,74-77`): F at 10 GB is ~900k files in one directory. Opening lists it before the first want (`cache.js:114`, `downloader.js:825-834`); an identity change removes them one by one (`cache.js:109`). **N**: seconds to minutes at 10^5–10^6 files (theory; OPFS listing speed not measured).
* No eviction (`cache.js:13` "Nothing is evicted"), no `navigator.storage.estimate()` or `persist()` anywhere in `client/` (code). Quotas (source, MDN "Storage quotas and eviction criteria"): Chromium "an origin can store up to 60% of the total disk size"; Firefox best-effort "whichever is the smaller of: 10% of the total disk size … Or 10 GiB"; Safari "each origin can store up to around 60% of total disk" for browser apps, "around 15%" for apps that embed web content, and "If an origin has no user interaction … in the last seven days of browser use, its data created from script will be deleted." On a 128 GB phone in an app shell: ~19 GB, a few large series (derived). In Firefox on a 64 GB disk: 6.4 GB, less than one 10 GB series.
* When it fills mid-fill: `QuotaExceededError` turns the disk off for the session (`cache.js:81-82`) and later frames stay in memory up to `MEMORY_BYTES` 256 MiB (`cache.js:5`), then are not kept: a return re-asks the network (code). No break, but a store that cannot hold one series changes what a return costs (§3).
* Writes wait for a quiet moment (`cache.js:61-64`, `downloader.js:669-670`): bounded 11–107 MB in ask-model.md (measured); a cine that never goes quiet holds every frame it passed until it stops (theory). **N** at shape F in cine.

**Decoding**
* Decode deadline 10 s, two attempts (`downloader.js:31,33`). "The mammogram and the projections" decode in 88 ms a frame at 1×, 355 ms at 4× throttle in the cloud (`docs/decode/README.md:1478`, measured; the source does not split them). Scaled by pixels to a 300 MB decoded L frame (derived): from the mammogram (3328 × 4096, 27 MB decoded, `docs/FIXTURES.md:274`) ~1.0 s at 1×, ~3.9 s at 4×, under the deadline; from the projections (1914 × 2572, 9.8 MB, `:273`) ~2.7 s and ~11 s, over it (*corrected 01-02*: gave only the second, without naming the frame) → **B (theory)** on a slow phone for L only if it decodes as the projections do: the frame fails by name after two decoders are replaced. §4 item 8's run decides.
* The wasm heap grows, never shrinks, default maximum 2 GB (`client/decode/wasm/build/inside.sh:48`, no `MAXIMUM_MEMORY`); ~2× coded + decoded a decoder: ~450 MB for a 64 MiB / 300 MB frame, × 3 decoders (derived). Safari on iPhone: "a 'soft' limit of around 1.5GB" a web content process (WebKit bug 277848, a maintainer's comment). **B (theory)** for L on iPhone.

**The slider and the other views**
* Slider and cine share `show` and the want order above (the break). No MPR, no thumbnails in `client/` (code).
* Paint: one R16UI and one RGBA8 texture at full size (`client/paint/paint-worker.js:98,114,120`); a side over `MAX_TEXTURE_SIZE` is refused by name (`:209,260-263`). MDN: "notably iOS devices limit the canvas size to only 4,096 x 4,096 pixels". **B** for L (any side over the device's texture size); D at 3328 passes (code, source).

**Telemetry**
* The visit report is capped, 2,048 steps, 16 KB (`client/viewer/telemetry.js:4-6`). Server rows are off by default (`server/telemetry/src/rows.rs:17`); when on, 56 B a frame served and an exact report read whole (`report.rs:16,394`). Time fields u32 µs saturate at 71.6 min (`tap.rs:416`): a long session's telemetry, not the product. No break by size for the reader (code).

## 3. What changes in kind

1. **The series no longer fits any fill.** Every fill is the window's; the whole series is never asked (code). What the reader asks first decides everything: a jump far from the window waits a round trip plus its frames, always, and the store only shortens a *return*. Prefetch of anything the reader has not reached is a choice the product no longer makes.
2. **The store cannot hold one series** on Firefox (10 GiB cap) and in an embedded WebKit app at ~15 % of disk (source). A return past what the store kept costs the network again; a second large series evicts nothing and gets nothing (`cache.js:13`): the first large series fills the origin for good.
3. **A frame becomes the unit that fails.** At L a frame is 27 s of a 20 Mbit/s link, restarted whole on a drop, decoded for seconds, past the canvas on iOS, past the wire cap. Below ~16 MB none of this shows (measured to 16 MB on the server, §2).
4. **Per-step work that was O(n) becomes the clock** at F: the want order (measured), the list's `includes`, the metadata copies. At 10^5 frames the page's bookkeeping, not the link, sets the step's wait.
5. **Whole-slide is a different view**, tiles at several resolutions panned in two dimensions: the slider's order does not apply. Out of scope until the owner says it is a target.

## 4. Ten items worth checking, in order

| # | item | prediction | the run that settles it |
| --- | --- | --- | --- |
| 1 | want order at n = 15k, 90k, 370k with a direction, on the viewer | step wait ~10 ms, ~0.3 s, ~14 s on a cloud host (370k: 4.2 s × (370/200)², derived; *corrected 01-02*: said ~5 s) (measured as a function; theory in the page) | scroll and cine on F and T series, step-to-paint time, before and after the fix row |
| 2 | a frame over 256 MiB decoded | nothing shown | open an L series of 12000² frames; after the fix, one frame |
| 3 | a frame over 64 MiB coded | refused at write | ingest a 70 MB frame; the plan decides the cap |
| 4 | site ingest at 4 and 10 GB | RSS ≥ coded size; killed at host RAM | `from-parser` on T at 4 GB in the container, peak RSS |
| 5 | the store at 10^5 frames | open waits seconds on the listing | F at 1 GB: reload after a full scroll, time to first picture |
| 6 | a store that fills mid-series | later frames re-asked on return | a stand-in `root` for `cache.js` that refuses past N bytes (its test lever), scroll past N, return |
| 7 | metadata at 10^5–10^6 frames | seconds of parse; fields ×2, digests ×5 in memory | F at 4 GB: first picture time, JS heap |
| 8 | decode of L frames | 1–4 s from the mammogram, 3–11 s from the projections (theory); fails by name only past 10 s | one 300 MB decoded frame at 1× and 4× |
| 9 | the ordered list's 64 KiB cap | refused list on F's first jump from 1 GB (still, window past ~4,100–4,700); with a direction past ~8k | F at 1 GB on `claude/ordered-list-only`: a jump to mid-series, then a directed scroll |
| 10 | a drop mid-frame at L | the frame restarts; seconds lost a drop | an L series at 20 Mbit/s, a re-dial during a frame |

Items 4 and the carrier's 8 GiB are settled by reading (code) and need a run only for the time.

## 5. Actions

* **Fix row, appended:** LARGE-SERIES-VIEW-FIX and its review — the want order linear in the groups (indices for `shift()`), and a memory window of at least one frame. Clear and local, `client/view/controller.js` only.
* **Lines for LARGE-SERIES-PLAN** (structural, the owner's): the 64 MiB frame cap and a frame that crosses in parts (resume by offset); the site ingest that streams frames to the bundle; the carrier's 8 GiB member; the store's eviction, `persist()` and a quota read, and a file a frame at 10^5 frames; metadata sent whole and fetched whole by the list; the buffer pool by bytes; the decode deadline by frame size; the ordered list's size at small frames.
* Nothing to do: the server's disk path at 1–10 GB for T and F (measured in disk-access.md); the index widths; telemetry.

## Fixtures and limits

No fixture was run. Shapes come from the sources quoted; the 3:1 lossless ratio for T and F is an assumption. The
one measurement is a JavaScript function on a 4-core cloud container under Node, not the viewer, not a phone. OPFS
listing speed, a phone's decode of 300 MB frames and the wasm limit on iPhone are theory. No vendor is named.

## In plain words

The product was built and tested on series up to about a tenth of a gigabyte. Three things break outright when a
series is large: a single frame bigger than 64 MB cannot be stored at all; a frame whose picture is bigger than
256 MB is never asked for, so nothing appears; and a series with tens of thousands of frames makes every scroll step
recompute its order in time that grows with the square of the frame count — about four seconds a step at 200,000
frames on our test machine. The last two are small fixes to one file, queued today. The rest are slower and bigger:
the ingest holds a whole series in memory, the device's store never forgets a series and in some browsers cannot
hold one, and a very large frame is resent from its start after a network drop. The server's disk, already tested at
8 GB, is not the problem. DBT series themselves stay under half a gigabyte; the several-GB series are thin-slice CT,
functional MR and pathology slides.
