# What does a reading session's decode and paint do beyond the least it needs?

Area DECODE of `docs/queue-measure-2026-12-22.md` §The waste brief: `client/decode`, `client/paint`, frame memory. Written
2026-12-22 by the session that runs it; this page, theory and predictions, is pushed before the first counted run.

## The decision

Which resources of the decode and paint path a reading session spends more than 1.2 times its floor on, and for each,
whether the excess is needed (why, from the code) or waste (its fix, what it gives, its risk).

| outcome | leads to |
| --- | --- |
| counted ÷ floor ≤ 1.2 | nothing: the row's table says so |
| over 1.2, the code says it is needed | the reason named at the function, nothing built |
| over 1.2, waste with a clear fix and no trade-off | a fix row and its review appended to the queue file (at most three) |
| over 1.2, waste whose fix trades against something (a jump's wait, memory) | named with the trade-off; no fix row without a measurement that decides it |

## Floor (theory, from the code at `822bfd511`, `claude/release-v0`)

A session over an exact HTJ2K series of N frames of S sample bytes, budget B frames (`controller.js` `memoryWindow`:
256 MiB ÷ S), of which every frame is shown at least once, with one window (no window change):

| resource | floor | why the floor |
| --- | --- | --- |
| decodes | distinct frames held, plus re-decodes of frames let go over the budget and shown again | one decode makes a frame; only eviction forces another |
| coded bytes copied into a decoder's heap | 1 a decode | WASM reads only its own memory |
| samples copied out of the decoder's heap | 1 a decode | the frame must outlive the decoder's next frame |
| samples copied for the XXH3 check | 0 (a read in place) | the check reads; it need not write |
| samples between decoder and view worker | 0 copies | a transferred `ArrayBuffer` |
| frame uploads to the GPU (`texSubImage2D` of S bytes) | 1 a switch (a paint of a frame other than the last painted) | the GPU must hold the frame it windows |
| texture allocations (`texStorage2D`) | 3 once (frame, picture, table), again only when the frame's size or format changes | the size is the series' |
| window tables built (65 536 entries above 8 bits) and uploaded | 1 a window and format | the table is a function of the window, the photometric, the rescale, the frame's bits, sign, components and depth cut, not of the frame's samples (`voi.js` `windowTable`) |
| window passes | 1 a switch or window change | the picture texture is the windowed frame |
| decoders alive and their heaps once nothing is owed | 0 | a decoder with no frame owed decodes nothing |
| decoded frame memory held | min(N, B) × S | the store's budget |

## What the code does (read, before counting)

* `client/decode/htj2k.js` `decodeWith`: coded bytes `.set` into OpenJPH's heap (1); `getRange` in the WASM pack (no JS
  range pass in this build: the string is in `openjph.wasm`); samples `.set` out of the heap into a fresh `ArrayBuffer` (1).
* `client/decode/decoder.js` `checked` → `xxh3.js` `update`: the samples `.set` into xxh3's own heap in 16 KiB chunks (1 more
  copy of S).
* `client/paint/paint-worker.js` `upload`: on every switch, `deleteTexture` and `texStorage2D` of the frame's and the
  picture's textures; `windowPass`: on every switch, `windowTable` builds the table again and `deleteTexture` +
  `texStorage2D` + `texSubImage2D` of the table, though `paint`'s key `cached.table` is unchanged.
* `client/transport/downloader.js`: `min(3, hardwareConcurrency)` decoders started at the dial and kept to the session's end.
* Cited, not redone: the AV1 view's copies, `docs/client/evidence/copying-a-frame-out-of-the-decoder.md` §1 (at `c299b0c32`).

## Predictions (theory), and what refutes each

| # | resource | predicted counted ÷ floor | refuted if |
| --- | --- | --- | --- |
| P1 | decodes, `dbts_a1` (fits the budget) | 1.0 | over 1.2 |
| P2 | decodes, `dbts_b1` (50 frames, budget 15) | 1.0 to the frames held and re-held after eviction (each eviction shown again costs one) | a decode no eviction explains |
| P3 | sample copies a decode | 2 ÷ 1 (out of OpenJPH, into xxh3) | anything but 2 |
| P4 | coded copies a decode | 1 | anything but 1 |
| P5 | frame uploads | 1 a switch | over 1.2 |
| P6 | table builds and uploads | switches ÷ 1, tens | 1 |
| P7 | texture allocations | 3 a switch ÷ 3 | anything but 3 a switch |
| P8 | decoders alive after the fill, their heaps | 3 each holding at least S + the coded frame; floor 0 | fewer than 3 |
| P9 | decoded frame memory held at the end | min(N, B) × S (1.0) | over 1.2 |

## Method

The product's viewer page, unmodified, in headless Chromium against `series-server` and `server/dev-server.py` on loopback, as
`client/viewer/check.mjs` serves it, driven over the Chrome DevTools Protocol. Before any script of a target runs, every
target (the page, the view worker, the downloader, each decoder) gets a counter script (`Target.setAutoAttach`,
`waitForDebuggerOnStart`): `TypedArray.prototype.set` of 4 KiB or more, by source and destination (a WASM memory or not);
`ArrayBuffer`s of 64 KiB or more made; WebGL2 `texStorage2D`, `texSubImage2D`, `createTexture`, `deleteTexture`,
`drawArrays` with sizes; messages in and out by `kind`; workers made and ended; each WASM memory's size. At the end, after a
forced collection, the `ArrayBuffer` bytes each target holds (`Runtime.queryObjects`).

**The session**: open; first picture; scroll 20 slices forward at 25 a second (`ArrowDown`, 40 ms apart, `lab/viewer/trace.js`'s
rate); jump to the last slice (`End`); wait for the fill to end (progress `have = total`, or 60 s); scroll 20 back
(`ArrowUp`); 5 s idle; counters read; stop (the page closed).

**Fixtures**: `dbts_a1` (56 × 1142 × 1785, 12-bit; S = 4.08 MB, all 56 fit the budget) and `dbts_b1` (50 × 2560 × 3328, 10-bit;
S = 17.04 MB, budget 15), each its exact HTJ2K series by the DICOM ingest (`docs/FIXTURES.md`); the AV1 view pair of
`scripts/demo-series.sh` where this container builds it. Three rounds a fixture, fixtures interleaved in a seeded order.
Counts, not time: no time from this container is quoted. Limits: SwiftShader, no GPU; software decode; one 4-core container;
loopback; a window of 1024 × 768 at DPR 1.

**Counter check**: one run with `upload` made to call `texSubImage2D` twice must count twice the frame uploads; reverted after.

## Results (counted, 2026-12-22)

Rows: `claude/waste-decode:lab/waste-decode/rows.jsonl` (three rounds a fixture, seed 20261222, every round with its first
picture), recomputed by `python3 lab/waste-decode/summary.py lab/waste-decode/rows.jsonl`; a second set with each decode's
index, `rows-indexed.jsonl` (seed 20261223), for which frames were decoded twice. The counter check
(`rows-mutation.jsonl`): a doubled `texSubImage2D` counted 84 uploads for 42 shown, a doubled copy out of the heap 2 S a
decode. **Misses**: in the indexed set, 7 of its first 14 runs read the browser's own first tab instead of the one the
session drove (no first picture seen; left out and named by `summary.py`); fixed in the harness, and four cells run again
(`r4`, `r5`), every one with its first picture; G 8 has two rounds there.
Nothing in `rows.jsonl` missed. Median (range) over the rounds; S = a frame's sample bytes; a *switch* is a paint of a frame
other than the last one painted.

| resource | floor | `dbts_a1` (N 56, B 56) | `dbts_b1` (N 50, B 15) | AV1 view G 1 / G 8 + exact | counted ÷ floor | needed or waste |
| --- | --- | --: | --: | --: | --: | --- |
| decodes | frames held + evicted frames shown again | 56 | 57 (51–58); indexed set 58 (57–62); a lower bound (§Corrected) | 56 / 56 | 1.0 / 1.14–1.24 / 1.0 | needed (below) |
| coded bytes into a decoder's heap, a decode | 1 × coded | 1 | 1 | — (WebCodecs) | 1.0 | needed |
| samples out of the decoder's heap, a decode | 1 S | 1 S | 1 S | — | 1.0 | needed |
| samples copied for the XXH3 check, a decode | 0 | 1 S | 1 S | 0 (views carry no digests) | — (floor 0) | **waste**, fix structural |
| buffers made a decode (AV1 view) | 1 S | — | — | 2.5 S | 2.5 | cited: `copying-a-frame-out-of-the-decoder.md` §1, decided there |
| frame uploads to the GPU | 1 a switch | 41 (39–42) for 41 | 34 (24–34) for 34 | 42 for 42 | 1.0 | needed |
| texture allocations (`createTexture` + `texStorage2D`) | 3 a session | 123 (117–126) | 102 (72–102) | 126 | 34–42 | **waste**: fix row |
| window tables built (65 536 entries) and uploaded (64 KiB) | 1 a session | 41 (39–42) | 34 (24–34) | 42 | 34–42 | **waste**: fix row |
| window passes | 1 a switch | 41 | 34 | 42 | 1.0 | needed |
| decoders alive once nothing is owed, their WASM heaps | 0 | 3, 38.7 MB | 3, 95.2 MB | 4, 4.3 MB (the exact series' decoder, never used) | — (floor 0) | **waste with a trade-off**: fix row with its run |
| decoded frame memory held (view worker's `ArrayBuffer` bytes ÷ min(N, B)·S) | 1.0 | 1.0 | 1.0 | 1.0 | 1.0 | needed |

**Decodes** (`rows-indexed.jsonl`, `dbts_b1`, three rounds): every frame decoded once, and 7, 8 or 12 frames (of 19–30)
twice: decoded ahead while the reader scrolled forward to slice 16–20, let go over the budget when the reader jumped to 49,
decoded again when the reader came back to 29 and the fill's window reached below it. Only slice 29 of them was shown again;
the rest were the window ahead of the reader, as the first time. One round of six crosses 1.2 (62 ÷ 50 = 1.24). Their coded
bytes came from the downloader's cache, not the wire. Of the decodes, 21–23
were of frames the session never showed (`dbts_a1`: 14–15): the fill's window ahead, the design's rule
(`docs/client/design.md` §Rules, the fill to the window). Needed by the budget and the fill as designed.

**The check's copy** (`client/decode/decoder.js` `hash` → `xxh3.js` `update`): the samples are copied into xxh3's own heap,
16 KiB at a time, after OpenJPH has copied them out of its own: two writes of S where one is needed. The fix is a decoder
build that hashes in OpenJPH's heap before the copy out (xxh3 compiled into the OpenJPH build, or the pack's range pass taking
the hash), a structural change to the decoders' build (`CLAUDE.md`: proposed before built). No fix row; proposed for the owner.
Its size (theory, not measured): one memory pass of S beside a decode that writes S at least twice.

**The table and the textures** (`client/paint/paint-worker.js` `upload`, `windowPass`): on every switch `upload` deletes and
re-allocates the frame's and the picture's textures at the same size, and `paint` runs `windowPass`, which builds the window
table again (`voi.js` `windowTable`: 65 536 evaluations of the VOI function for any frame above 8 bits) and deletes,
re-allocates and uploads the table's texture, though its key (`cached.table`) has not changed. The table depends on the
frame's bits, sign, components and depth cut and on the display, never on its samples. *Exploratory*, node 22 on this host,
not the product's time: one `windowTable` of a 12-bit frame took 0.75 ms (median of 15 × 20, range 0.68–1.16), on the view
worker that paints. Fix row PAINT-REUSE-FIX.

**Idle decoders** (`client/transport/downloader.js`: `min(3, hardwareConcurrency)` started at the dial, kept to the end; the
exact series' downloader starts its one decoder at the dial too). Once the fill has ended nothing is owed, yet each OpenJPH
heap keeps its high-water mark (WASM memory does not shrink): 12.9 MB a decoder on `dbts_a1`, 31.7 MB on `dbts_b1`. The
trade: a decoder ended must start again on the next want (fetch from the HTTP cache, compile, instantiate). The pool's
resizing was measured for pace before (`docs/ARCHITECTURE.md` §The decoders, *Follow the queue, measured*: not adopted); the
memory held after the fill was not counted there. Fix row IDLE-DECODERS-FIX, built as a setting and decided by its run.

**Outside this area, for WASTE-CLIENT**: the downloader copies each coded frame twice in JS (`js<-js` = 2.0 × the coded bytes
on every fixture) and once more into a WASM heap on every cache write or read (its XXH3); counted here, not explained here.

**Fixtures and limits**: `dbts_a1` (56 × 1142 × 1785, 12-bit) and `dbts_b1` (50 × 2560 × 3328, 10-bit), exact HTJ2K by
`from_dicom.py --codec htj2k`; `dbts_a1`'s AV1 views at Q 8, G 1 and G 8, depth-cut, by `scripts/demo-series.sh`, served with
the exact series as `scripts/demo-pair.sh` serves them. One session shape (open, 20 forward, jump to the end, the fill, 20
back, 5 s idle); no window change, no exact ask, no cine, no colour, no ultrasound. Headless Chromium (Playwright's 1243
build), SwiftShader, software decode, 4-core container, loopback, 1024 × 768 at DPR 1. Counts only. Not run: a phone, a GPU,
Firefox, WebKit, a real link. The session's wait after the fill for the last slice shown is 10 s on `dbts_b1` (it waits for
slice B − 1, not N − 1): idle time only, no count changed by it.

**Corrected by its review (WASTE-DECODE-REVIEW, 2026-12-22;** `docs/queue/WASTE-DECODE-REVIEW/findings.md` M1, F1).
On `dbts_b1` the session's two waits read the last progress event, which still showed the window before the jump: the
fill after `End` was given the 10 s timeout, not its end, and `rows.jsonl` r2 none at all (51 decodes, 24 shown). At
the counters' read 4 of 6 `dbts_b1` runs had 11 (10) of the window's 15 held and no decode for 4.3–4.7 s, so their
decode counts are lower bounds and "once the fill has ended nothing is owed" does not hold for them; the run whose fill
completed decoded 62 (1.24). The verdicts stand (the decodes needed, the 95.2 MB unchanged: a WASM memory only grows).
Whether the fill stops short is FILL-STOPS-SHORT's question. *Answered 2026-12-22*: it did, in 11 of 12 sessions of today's code on `dbts_b1`, from the downloader's read bound; fixed and measured in `docs/queue/FILL-STOPS-SHORT/page.md`.
