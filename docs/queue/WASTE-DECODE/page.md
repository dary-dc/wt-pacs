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
