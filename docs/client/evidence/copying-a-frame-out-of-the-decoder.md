# What does taking a decoded frame out of the browser's AV1 decoder cost, and what is the cheapest exact way?

**Question** (queue row FRAME-COPY, 2026-12-04): what it costs, in time and in memory, to take a decoded frame out of WebCodecs'
`VideoDecoder`, and the cheapest exact way to do it. Two measurements were made apart, each for its own end: the time
(`docs/decode/README.md` §Merge-free protocol: a kept copy buffer R faster in every DBT cell, then retired by its rule on a split
set), and the memory (`claude/frame-ring:docs/client/evidence/frame-slots.md` §7: the copy buffer, 24.4 MiB a decode, is most of
what still grows in a cine). This file puts them together on the release's own page.

*Written 2026-12-04 by the session that ran FRAME-COPY. §1–§2 were pushed before any timed run, §2.1 before its own.*

## 1 · Every copy a pixel goes through, on paper

From the code at `c299b0c32` (`claude/release-2026-12-04`): `client/decode/av1-webcodecs.js` `readFrame`, `client/decode/av1-frame.js`
`begin`/`place`, `client/decode/decoder.js`, `client/paint/paint-worker.js` `upload`. Sizes for `dbts_b1`'s view (2560 × 3328, 10-bit,
4:0:0 coded with `mono_chrome`, unsplit, unsigned, offset 0), *derived* from those dimensions.

| # | copy | bytes a decode | who needs it | could it go |
| --- | --- | --: | --- | --- |
| 0 | the decoder's own picture, a `VideoFrame` until `close()` | 17.04 MB luma + 8.52 MB chroma, in the media pool | the browser | no: the browser's; pooled and reused (frame-slots §7.1: `media` +50 MiB and flat) |
| 1 | `copyTo` into a **fresh** `ArrayBuffer` of `allocationSize()` | **25.56 MB** (24.4 MiB) written; allocated anew | the luma, by the pack | the **allocation** can go (one buffer kept a decoder); the **chroma's 8.52 MB** cannot: no format holds luma alone and `layout` must name every plane (source below) |
| 2 | the chroma check (`neutral`) | 8.52 MB read | a stream without `mono_chrome` only | already skipped on a `mono_chrome` stream, which every view is |
| 3 | the **pack** (`place`): luma read, minus the offset, into a **fresh** frame buffer, the range taken | 17.04 MB read, 17.04 MB written | the frame must outlive the next `copyTo`, and the default window needs its min and max | the write cannot go while the frame is a buffer of its own; on an unsplit unsigned plane with no offset it is a **native copy a row plus a range pass** |
| 4 | the frame to the view worker | 0 (transferred) | — | — |
| 5 | `texSubImage2D` of the frame into an `R16UI` texture | 17.04 MB, on a paint only | the GPU | no |
| 6 | the frame's XXH3 | 0 on a view (views carry no digests) | — | — |

Source for row 1 (WebCodecs, W3C Working Draft, `VideoFrame.copyTo()` and *Compute Layout and Allocation Size*, quoted as
`docs/client/evidence/reading-grey-from-the-browser-decoder.md` and `docs/decode/README.md` quote them): "If layout is not
undefined and its length does not equal numPlanes, throw a TypeError"; "If destination.byteLength is less than combinedLayout's
allocationSize, return a promise rejected with a TypeError."

**So, a decode today** (*derived*): 42.6 MB allocated (the copy buffer 25.56, the frame 17.04), of which 25.56 MB is garbage at
once; 59.6 MB written by copies 1 and 3. **With one copy buffer kept a decoder**: 17.04 MB allocated (the frame alone), the same
bytes written, and 25.56 MB held for good by each decoder (three decoders: 76.7 MB).

**What the pack costs, and whether WASM SIMD can pay** (*exploratory*, node 22 on this host, `lab/viewer/frame-copy-pack.mjs`, 15
runs, medians, one 2560 × 3328 Uint16 plane; not the browser): `place` 28 ms; a native copy (`slice`) 8 ms; a JS range pass alone
13 ms; native copy plus range 17 ms; allocating and first touching 25.6 MB 8 ms. So the pack as a native copy plus a range pass
saves about 11 ms of 28. A WASM SIMD pack could at most also shorten the range pass (theory: `i16x8.min_u`/`max_u` at memory speed,
a few ms), and needs `copyTo` into WASM memory and the frame copied out of it: **its saving is a subset of the native pack's
region**, so it is built only if the native pack's own gain is resolved (§2's rule). Not built in this row.

**Not an arm: `copyTo` straight into the frame's buffer.** The luma at offset 0 with its stride the width is the frame already
(copy 3 would be the range pass alone). But the destination must also hold the chroma, so each held frame would carry 8.52 MB it
never uses (+50 % of the store), unless shrunk after: `ArrayBuffer.prototype.transfer(17 039 360)` took 2–10 ms in node 22
(*exploratory*), so whether V8 shrinks in place is not shown. A candidate for later, named here so it is not lost.

## 2 · Protocol, pre-registered (2026-12-04, before any timed run)

* **Arms**, every one the product's page at this branch's tip, the lab's `opts`:
  * **A**: today, `{}`.
  * **A′**: the same, a second time a round: the A/A.
  * **B**: one copy buffer kept a decoder, `{"copyBuffer":"kept"}`. A picture borrows it and `av1.js` gives it back once the
    frame is packed; a read while it is lent allocates a fresh one, so it is never written while a picture views it.
  * **C**: B and the native pack, `{"copyBuffer":"kept","pack":"native"}`.
* **Cells**: `dbts_b1-q8-g1` (50 × 2560 × 3328, 10-bit), `dbts_a1-q8-g1-cut` (the cut view of `dbts_a1`), `usb_cine-q8-g8` (an
  ultrasound clip, 8-bit, groups of 8), each made by `scripts/demo-series.sh` and served by `scripts/demo-pair.sh` on loopback.
* **Rig**: `lab/viewer/frame-copy.mjs`, a fresh headless Chromium (Playwright's) a load. Each load: the fill; the decodes' mean
  from `?metrics=1` once the panel has caught up (two polls after the fill, nothing decoding); then a cine of `CINE_S` s with a
  memory dump of every process by allocator, and the renderer's PSS, every 3 s. Round 0 adds one load a cell and arm under `?post`
  that posts the SHA-256 of every frame held at the fill's end.
* **Order**: per round, each set, the four arms rotated by the round and reversed in odd rounds.
* **Pass M (memory)**: 3 rounds, 90 s cine. Read per load: the renderer's peak PSS in the cine; the peak of
  `partition_alloc/partitions/array_buffer`; the cine's growth of both over the fill's end.
* **Pass T (time)**: 8 rounds, no cine. Read per load: the fill (ms, the status line) and the decodes' mean (ms a frame).
* **Effect**: per round, arm ÷ A paired within the round; the median over rounds, with the rounds' range. No interval is claimed
  from 3 or 8 rounds.
* **Exact**: in every cell the four arms' digests of the frames held at the fill's end must be the same, frame by frame, or the
  run is void. (The unit tests, mutated, cover the rest: `client/decode/av1.test.mjs`.)
* **A/A**: A′ ÷ A's median decode within 0.95–1.05 in every cell, or the time verdict in that cell is *not resolved*.
* **Decision**:
  * **B becomes the default** if in every cell its median peak PSS is not above A's by more than 25.6 MB × 3 decoders (the buffers
    it keeps, 77 MB) and, on `dbts_b1`, its cine's `array_buffer` growth is at most half of A's; and its median decode ÷ A and fill
    ÷ A are ≤ 1.03 in every cell where the A/A resolves.
  * **C becomes the default over B** if C ÷ B's median decode is ≤ 0.97 on both DBT cells and ≤ 1.03 on the clip, its fill ÷ B ≤
    1.03 everywhere.
  * **A WASM SIMD pack is worth building** only if C ÷ B is resolved and ≤ 0.97 (a pack that matters at all).
  * **The fixed slots are worth another look** if B's `array_buffer` growth in the cine on `dbts_b1` is under 64 MiB
    (frame-slots §7.4's condition: the decode then allocates nothing per frame but the frame).
* **Host**: say where it saturates if measured; claim nothing for phones. The phone's cell is §4's command.

### 2.1 A follow-up, pre-registered 2026-12-04 16:35 UTC, after pass M and before its run

Pass M showed what §2's rule did not foresee: under C the renderer's `malloc` grows through `dbts_b1`'s cine (§3.2). To
separate its causes:

* **Arms**: A, B, C and **D**, the native pack alone with a fresh copy buffer a decode, `{"pack":"native"}`.
* **Cell**: `dbts_b1-q8-g1` alone (the one whose cine decodes again: 900+ decodes in 90 s); 3 rounds, 90 s cine; the rig now
  also samples 5 s after the cine and after a forced collection in the page and every worker (`--expose-gc`).
* **Reading**: if C's `malloc` falls back to A's after the collection, its growth is garbage a collector reaches late, not a
  leak; if D's `malloc` peak stays within 64 MiB of A's while D's decode is C's, the growth belongs to the kept buffer with a
  fast pack, and D is the candidate; if D grows as C does, the growth follows the pack's speed.
* **Decision**: a candidate becomes the recommended default only with its PSS peak in the cine within 64 MiB of A's on
  `dbts_b1` and its decode ÷ A ≤ 0.97 (pass T's cells for B and C; this pass's own for D, with A′ absent: *provisional*).

## 3 · Results

`python3 lab/viewer/frame-copy-summary.py lab/viewer/rows/frame-copy-time.jsonl lab/viewer/rows/frame-copy-memory.jsonl` prints
every number below. Chromium 158.0.8127.88 headless (Playwright 1.63.0), software decode, every frame on `av1-webcodecs`.

**Exact.** In every cell the four arms' digests of the frames held at the fill's end are the same, frame by frame: 15, 56 and 64
frames a cell (`dbts_b1`, `dbts_a1` cut, `usb_cine`), in each pass. No load failed.

### 3.1 Pass T: a frame's time and the fill (*measured*, 8 rounds, no cine)

Medians over rounds; each ratio paired within its round, the median and the rounds' range.

| cell | A decode ms | A′ ÷ A | B ÷ A | C ÷ A | C ÷ B | A fill ms | B fill ÷ A | C fill ÷ B |
| --- | --: | --: | --: | --: | --: | --: | --: | --: |
| `dbts_b1-q8-g1` | 258 | 1.014 [0.879–1.100] | 0.910 [0.825–1.092] | **0.452** [0.422–0.607] | **0.498** [0.400–0.594] | 1432 | 0.910 [0.810–1.067] | 0.540 [0.431–0.626] |
| `dbts_a1-q8-g1-cut` | 66 | 0.963 [0.909–1.131] | 0.896 [0.792–1.016] | **0.440** [0.411–0.540] | **0.496** [0.475–0.586] | 1340 | 0.910 [0.781–1.024] | 0.557 [0.509–0.624] |
| `usb_cine-q8-g8` | 12 | 1.160 [0.929–1.273] | 0.962 [0.857–1.091] | 0.558 [0.500–0.727] | 0.583 [0.545–0.667] | 266 | 1.000 [0.888–1.087] | 0.820 [0.743–1.069] |

* **The native pack halves a frame's time** on both DBT cells: 258 → 122 ms a frame on `dbts_b1`, 66 → 30 on `dbts_a1`'s cut, and
  the fill with it (1432 → 711 ms). Lower in every one of 8 rounds in every cell.
* **The kept buffer alone** is about 9–10 % faster on the DBT cells in the median, within the rounds' spread.
* **The A/A resolves on both DBT cells** (1.014, 0.963) and **not on the clip** (1.160): there the time verdict is *not resolved*,
  though C was below A in every round. Its frames are 12 ms; the page's own costs dominate.
* **Why so much more than node's 11 ms** (*theory*, not established here): `place` runs once a frame in each of three decoder
  workers, so each worker calls it about 17 times in a fill, mostly before V8 has optimised it; node's bench (§1) called it 15
  times in one isolate and timed the optimised loop. frame-slots §7.3 saw the same function cycle through on-stack replacement and
  deoptimisation. A native copy has no such warm-up; the range loop that remains is the simplest loop V8 compiles.
* **The host did not saturate**: 24 % of the 4 CPUs busy on average, the busiest second 85 % (`vmstat`, `frame-copy-vmstat-time.txt`).

### 3.2 Pass M: memory through a 90 s cine (*measured*, 3 rounds)

Renderer, MiB, medians over rounds (ratios paired a round). The peak is the cine's; the growth is the peak less the fill's end.

| cell | arm | PSS peak | `array_buffer` peak | `malloc` at the PSS peak | decodes by the cine's end |
| --- | --- | --: | --: | --: | --: |
| `dbts_b1-q8-g1` | A | 738 | 563 | 164–180 | 903–931 |
| | A′ | 762 (1.019) | 577 | 168–178 | 918–927 |
| | B | 792 (1.064 [0.988–1.090]) | 498 (0.891) | 284–305 | 927–930 |
| | C | **1004 (1.270 [1.252–1.386])** | 504 (0.895) | **440–543** | 900–934 |
| `dbts_a1-q8-g1-cut` | A | 575 | 420 | 73–75 | 56 |
| | B | **432 (0.744 [0.739–0.754])** | 271 (0.642) | 76–77 | 56 |
| | C | 430 (0.746) | 269 (0.640) | 76–77 | 56 |
| `usb_cine-q8-g8` | A | 208 | 44 | — | 64 |
| | B | 185 (0.890) | 21 (0.477) | — | 64 |
| | C | 181 (0.870) | 22 (0.500) | — | 64 |

* **Where the whole series fits the window** (`dbts_a1`'s cut, 56 frames; the clip, 64), the cine decodes nothing again, and the
  kept buffer lowers the renderer's peak by a quarter on `dbts_a1` (575 → 432 MiB) and by a tenth on the clip: the fill's copy
  buffers, garbage not yet collected, are gone.
* **Where it does not** (`dbts_b1`: 15 frames of 50 held, about 900 decodes in 90 s), the kept buffer lowers `array_buffer` by
  about a tenth but raises `malloc` (to about 300 MiB, then back down, collected), so its PSS peak is A's within the rounds'
  spread (1.064). **C's `malloc` grows through the whole cine**, 162 → 543 MiB in one load, at the same number of decodes:
  C's PSS peak is 1.27 × A's, +266 MiB. Which object holds that `malloc` is not established (*theory*: native memory that a
  JavaScript object owns until it is collected, such as each `EncodedVideoChunk`'s copy of its bytes; A's 42 MB of array
  buffers a decode makes the collector run often, C's 17 MB less often). §2.1's follow-up tests whether a collection reclaims it.
* **By §2's rule as written: B does not become the default** (its `array_buffer` growth on `dbts_b1` is 0.929 of A's, not at
  most half), though it passes the PSS and time lines. **C passes its time lines over B** (decode 0.50 on both DBT cells, 0.58 on
  the clip) but the rule was written with B as the base; C's memory on `dbts_b1` is a regression the rule did not foresee, so
  nothing is made the default on this pass (§2.1).
* **The host saturated in this pass**: 94 seconds of 3 499 at ≥ 95 % of the 4 CPUs busy (`frame-copy-vmstat-memory.txt`), the
  mean 32 %; nothing here is claimed for a busier host.

### 3.3 The follow-up (§2.1): the collector, and the native pack alone (*measured*, 3 rounds, `dbts_b1`)

| arm | decode ms (÷ A) | fill ms (÷ A) | PSS peak (÷ A) | `malloc` peak | PSS after a collection | `malloc` after it |
| --- | --: | --: | --: | --: | --: | --: |
| A, today | 243 | 1313 | 736 | 180 | 440 | 146 |
| B, kept buffer | 225 (0.915) | 1218 (0.909) | 735 (0.974) | 284 | 513 | 146 |
| C, kept buffer and native pack | 121 (0.498) | 710 (0.549) | **1004 (1.364)** | **562** | 521 | 146 |
| **D, native pack alone** | **136 (0.578 [0.560–0.589])** | **806 (0.614)** | **782 (1.018 [1.013–1.187])** | **180** | 448 | 146 |

* **C's growth is garbage the collector reaches late, not a leak**: its `malloc` climbs about 4 MiB a second through every cine
  (160 → 562 MiB) and falls to A's 146 MiB after a forced collection in every load. B's rises to about 260 MiB once, then is
  collected unforced. A's and D's stay at 150–180 MiB.
* **So it follows the kept buffer, not the pack's speed**: D, within 0.08 of A's time of C (0.578 against 0.498), keeps A's `malloc` and A's PSS peak
  in the median (+46 MiB, within §2.1's 64; *corrected 2026-12-05 by the review*: not in every round, 1.187 × A, about +137 MiB, in one). *Theory* for why: the fresh 25.6 MB buffer a decode is what makes the collector run often in A
  and D; take it away and native memory that JavaScript objects own piles up between collections.
* **The kept buffers themselves stay held**: B and C keep about 70 MiB more than A after the collection, the three decoders'
  buffers (76.7 MB, *derived* §1).
* **Exact**: the four arms' digests of the 15 held frames the same. **The host saturated at times**: 62 s of 1 263 at ≥ 95 %
  busy, the mean 60 %, more than pass T's; D's and C's ratios hold in each of the three rounds.

### 3.4 Verdict, with its scope

On one 4-core host, headless Chromium 158, software decode, three sets (`dbts_b1`, `dbts_a1`'s cut, one ultrasound clip):

* **Make the native pack the default (D)**: an unsplit unsigned plane with no offset placed by a native copy a row, then its
  range. It halves a DBT frame's time out of the decoder (`dbts_b1` 243 → 136 ms, fill 1313 → 806 ms) and changes no sample
  and no memory measured. *Provisional* by §2.1's own line (this pass had no A′; pass T's A/A resolved on both DBT cells).
* **Do not keep one copy buffer a decoder (B)**: by §2's rule it fails (its `array_buffer` growth on `dbts_b1` is 0.93 of A's,
  not half), and §3.3 shows why it cannot pay where frames are decoded again: it moves garbage where the collector reaches it
  late, and beside the fast pack that costs +270 MiB in 90 s. Where the whole series fits, it does lower the peak (−25 % on
  `dbts_a1`'s cut); that alone does not outweigh it.
* **A WASM SIMD pack**: §2's line (C ÷ B ≤ 0.97) is met, so it is *worth building* by the rule; applying it on D as its base is a
  reading after the fact (the line was pre-registered on C and B; *labelled 2026-12-05 by the review*). Not built here. What it could still take is D's range pass, not measured in the browser.
* **The fixed slots**: not worth another look on this evidence (B's `array_buffer` growth 156 MiB, over §2's 64): with the copy
  bounded, the collector's lateness moves to `malloc`, which no slot bounds.
* **Why the browser gains so much more than node** is *theory* (§3.1): `place` runs mostly before V8 has optimised it in each of
  three workers.

### 3.5 The native pack made the default: the A/A and A/D (pre-registered 2026-12-05 by the session making it, before its run; results below)

The pack runs in `begin()`, which both routes share (`client/decode/av1.js`), so the default changes the dav1d-WASM route as well;
§3.1 to §3.3 timed WebCodecs only. At `claude/frame-copy` `15e8b0819`, D is the default and `{"pack":"loop"}` is today's A.

* **Arms**: **A** `{"pack":"loop"}`, **A′** the same a second time (the A/A), **D** `{}` (the new default).
* **Cells and passes**, §2's rig, its order rule and its exact rule (the held frames' digests the same in every arm):
  * **T**: `dbts_b1-q8-g1`, `dbts_a1-q8-g1-cut`, `usb_cine-q8-g8`, 8 rounds, no cine.
  * **M**: the same cells, 3 rounds, 90 s cine (PSS peak, `malloc` and `array_buffer` peaks, after a forced collection).
  * **W**, the dav1d route: `dbts_b1-q8-g1` under `refuseWebCodecs` (every frame on `av1-dav1d`), arms A, A′ and D with it, 8
    rounds, no cine.
* **Adopted** when no regression: in every cell where the A/A resolves (A′ ÷ A within 0.95–1.05), D ÷ A's median decode and fill
  ≤ 1.03; in every cell of M, D's median PSS peak within 64 MiB of A's (§2.1's line); every digest the same. A cell whose A/A does
  not resolve is *not resolved* there, not a regression. Otherwise the switch stays off and this section says why.
* **Host**: `vmstat` every second beside each pass; seconds at ≥ 95 % busy stated, nothing claimed past them.

**Results, 2026-12-05** (*measured*; rows `lab/viewer/rows/frame-pack-default-{time,dav1d,memory}.jsonl`, printed by
`python3 lab/viewer/frame-copy-summary.py` on each; the rows' `tree` is `df0dbcf1e` or `20d1a1c09`, whose client code is
`15e8b0819`'s). Medians over rounds; ratios paired within a round, the median and the rounds' range.

| pass · cell | A decode ms | A′ ÷ A | D ÷ A decode | A fill ms | D ÷ A fill |
| --- | --: | --: | --: | --: | --: |
| T · `dbts_b1-q8-g1` | 251 | 0.973 [0.933–1.178] | **0.555** [0.502–0.627] | 1396 | 0.587 [0.521–0.666] |
| T · `dbts_a1-q8-g1-cut` | 64 | 0.969 [0.892–1.103] | **0.477** [0.420–0.534] | 1281 | 0.502 [0.446–0.573] |
| T · `usb_cine-q8-g8` | 12 | 1.038 [0.733–1.091] | **0.564** [0.467–0.643] | 279 | 0.774 [0.597–1.056] |
| W · `dbts_b1-q8-g1`, dav1d | 272 | 1.017 [0.944–1.184] | **0.521** [0.486–0.617] | 1473 | 0.546 [0.503–0.675] |

| pass M · cell | A PSS peak MiB | A′ ÷ A | D PSS peak MiB (D − A) | D ÷ A | `malloc` peak A / D | PSS after a collection A / D |
| --- | --: | --: | --: | --: | --: | --: |
| `dbts_b1-q8-g1` | 748 | 1.007 [0.857–1.038] | 779 (+31) | 1.013 [0.858–1.060] | 180 / 180 | 438 / 446 |
| `dbts_a1-q8-g1-cut` | 577 | 0.983 [0.881–1.007] | 471 (−106) | 0.827 [0.808–0.902] | 74 / 73 | 361 / 360 |
| `usb_cine-q8-g8` | 207 | 1.000 [1.000–1.005] | 204 (−3) | 0.986 [0.981–0.995] | 62 / 62 | 155 / 151 |

* **The A/A resolves in every cell of T and W**, the clip included this time (1.038; §3.1's 1.160 did not).
* **D halves a DBT frame's time on both routes**: `dbts_b1` 251 → 138 ms a frame on WebCodecs, 272 → 141 ms on dav1d-WASM;
  `dbts_a1`'s cut 64 → 31 ms; the clip 12 → 7 ms. D's decode is lower than A's in every round of every cell, its fill in every round but one of the clip's (1.056; *corrected 2026-12-05 by the review*), and in time it repeats §3.3 (0.578).
* **No memory regression**: D's PSS peak is within §2.1's 64 MiB of A's in the median of every cell (the worst round +44 MiB on
  `dbts_b1`); `malloc` and the PSS after a collection are A's. On `dbts_a1`'s cut D is lower (−106 MiB): a faster fill leaves
  fewer copy buffers uncollected at the peak (*theory*).
* **Re-run by the review, 2026-12-05** (*measured*, blind, at `aab3de931`, the series made again here by `scripts/demo-series.sh`;
  rows `lab/viewer/rows/frame-pack-default-rerun.jsonl`, 4 rounds, the arms' order rotated): D ÷ A decode 0.551 [0.484–0.570] on
  `dbts_b1-q8-g1` (A 243 ms), 0.610 [0.583–0.750] on `usb_cine-q8-g8`; A′ ÷ A 0.988 and 0.958; D lower in every round, decode and
  fill; the held frames' digests the same in the three arms and the same as pass T's. The host at ≥ 95 % busy 5 of 126 s.
* **Exact**: the held frames' digests the same in all three arms, every cell (15, 56 and 64 frames a cell, in each pass).
  No load failed. Every pass-W load ran on `av1-dav1d`, every T and M load on `av1-webcodecs`.
* **The host saturated at times**: 30 s of 352 at ≥ 95 % of the 4 CPUs busy in T (mean 29 %), 10 of 116 in W (38 %), 333 of
  3 098 in M (37 %); D's ratios hold in every round, so no claim rests on the busy seconds alone.
* **Verdict**: **adopted**, no regression in time, memory or exactness, on both routes. D is the default at `15e8b0819`;
  `{"pack":"loop"}` keeps today's pack for a measurement. *Scope*: one 4-core cloud host, headless Chromium 158, software decode,
  loopback, three sets (no breast clip, no colour, no phone, no Firefox or WebKit); the phone's cell is §4's command, its
  arms now `'A@{"pack":"loop"}' A2@{"pack":"loop"} D`.

## 4 · The phone's cell, ready (not run here)

*Retired 2026-12-09*: both switches, B's (`copyBuffer`) and A's (`pack: "loop"`), are removed from the client; the cell
below runs only at `1eb506963`, the last tree that holds them.

What decides it on a phone: D's decode ÷ A and its footprint against A's, and whether C's `malloc` climbs there too. A cloud
host cannot say of a phone: its memory bandwidth (copies 1 and 3 are memory-bound, *theory*), when its collector reaches
24.4 MiB of garbage a decode, whether its decoders have the free cores this host had, and its private footprint under pressure.
The same rig drives the phone's Chrome over CDP, a tab a load (no fresh browser, no PSS: the dumps' footprint and `array_buffer`):

```bash
scripts/demo-series.sh /tmp/series dbts_b1 dbts_a1 usb_cine && cargo build --release -p series-server
python3 lab/phone/devtools.py --adb adb --package <the browser under test> forward && adb reverse tcp:8765 tcp:8765 && adb reverse tcp:8790 tcp:8790   # Chrome open, USB debugging on
CDP=http://127.0.0.1:9222 DIAL=<the laptop's Wi-Fi address> NODE_PATH=$(npm root -g) node lab/viewer/frame-copy.mjs /tmp/series 3 90 \
  dbts_b1-q8-g1,dbts_a1-q8-g1-cut,usb_cine-q8-g8 'A@{"pack":"loop"}' 'A2@{"pack":"loop"}' D 'C@{"copyBuffer":"kept"}' \
  >> lab/viewer/rows/frame-copy-phone.jsonl
python3 lab/viewer/frame-copy-summary.py lab/viewer/rows/frame-copy-phone.jsonl   # a phone has no PSS: its footprint stands in
```

## 5 · Fixtures and limits

* **Sets**: `dbts_b1` (50 slices, 2560 × 3328, 10-bit; its view at Q 8, G 1), `dbts_a1` (its depth-cut view at Q 8, G 1),
  `usb_cine` (an ultrasound clip, 8-bit, its view at Q 8, G 8; not a breast clip). All made here by `scripts/demo-series.sh` from
  the project's public sets, served on loopback by `scripts/demo-pair.sh`. No breast ultrasound clip, no `dbts_c1`, no colour.
* **Host**: one 4-core x86_64 container (Xeon 2.30 GHz), 15 GiB; Playwright's headless Chromium 158.0.8127.88, SwiftShader,
  software decode, a fresh browser a load. Not run: Firefox, WebKit, a hardware GPU, a phone (§4), a real link.
* **Rounds**: 8 for time, 3 for memory; medians and the rounds' range, no interval. The digests cover the frames held at the
  fill's end (15, 56 and 64), not every frame decoded in a cine; the unit tests, mutated, cover the copy and the pack on every
  shape they name.
* **Memory** is what each allocator reports and the renderer's PSS on this host; a phone's collector and footprint are §4's.

## 6 · In plain words

When the browser decodes an AV1 frame, the picture stays inside the browser. To show it, the page asks for a copy (`copyTo`),
and the browser always hands over three planes, the grey picture and two colour planes that a grey image does not use. The page
then copies the grey plane once more into the frame it keeps, taking the darkest and brightest values on the way. For a
`dbts_b1` slice that is 25.6 MB copied out, 17 MB copied again, and a fresh 25.6 MB buffer thrown away every decode.

Two changes were tried, alone and together, against today, on the product's own page (*measured*). The second copy, done as
one built-in copy a row plus a separate pass for the darkest and brightest values, **halves a DBT frame's time**: 243 → 136 ms a
frame and 1.3 → 0.8 s for the fill on `dbts_b1`, the same samples in every frame checked, and the same memory. Keeping one copy
buffer a decoder instead of a fresh one each time looked free on paper but was not: the browser then cleans up less often,
and other memory piles up between clean-ups, up to +270 MiB in a 90 s cine when combined with the fast copy, all of it
returned once the browser cleans up. So the recommendation is the faster second copy alone, as the default, still to be
checked on a phone with one command (§4). The colour planes cannot be skipped: no browser lets the page ask for the grey plane
alone.
