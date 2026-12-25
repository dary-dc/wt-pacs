# Every copy of a frame from the socket to the screen: what each costs, which can go

Question: the route wanted keeps our page whole and makes only the transport native ([`../README.md`](../README.md)).
The copies of the **coded** frame past our QUIC were counted (`link-share-or-pass.md` on `claude/link-share-or-pass`: Android's shared memory 1 + D, the port 3–4 + D, the page's own WebTransport 3 + D; D the
write into the decoder's WebAssembly memory), and then the arm that copies least cost the most processor on an emulator
(`link-total-cost.md` on `claude/link-total-cost`). So a count is not a price. This page lists
every copy from the socket to the texture, prices each against a plain copy of the same bytes on one runner, says what
taking D away needs, and tries the removals that need no new engine.

Protocol written 2026-12-25 by the row that runs it, from the brief the app-routes session gave it (the decision and the
plan are the brief's; the arms, the thresholds and the predictions are this row's). Pushed before the first counted
run; its commit is named in §Results. *Source* means read at a named tag and quoted at a line; *derived*, computed from
sources or code; *theory*, reasoned and not read or run; *measured*, from the run named.

## The decision

| Outcome | Leads to |
| --- | --- |
| a copy can go, and its going shows: its price a coded GiB delivered is at least 5 % of the decode's on the same runner, or it is on the wait for a frame painted at once | its removal is queued, by its gain |
| none shows | the hunt is closed at the least count reached, demonstrated; the time is looked for in the hand-overs |

5 % because decoding is about two thirds of every link's processor at decode on (`link-total-cost.md` §Predictions
against the results, P2), so a copy under 5 % of the decode is under about 3 % of the session's work: inside the two
runners' disagreement there (`wt` 12.95 and 10.96 s a GiB). A copy of decoded pixels is weighed by decoded bytes per
coded byte (3.37 on `dbts_a1`, *derived* below).

## 1 · The path, every copy (*source* and *derived*)

Code at `aa62b4f8d` (`claude/app-docs-gather`); engines at Chromium `162.0.8239.0` (ANGLE `b96aa213` from its `DEPS`),
WebKit `WebKit-7626.1.17.10.8`, OpenJPH `0.33.0` (the build's pin, `client/decode/wasm/build/pins.sh:11`). Bytes for
`dbts_a1` (56 frames, 1142 × 1785, 12 of 16 bits, `docs/FIXTURES.md`): coded 1 210 936 B a frame on average (67 812 443 B
a fill, `link-total-cost.md` §Results), decoded 1142 × 1785 × 2 = 4 076 940 B; ratio 3.37 (*derived*).

| # | step | where | bytes | who makes it | removable |
| --- | --- | --- | --- | --- | --- |
| 1 | kernel to the QUIC stack's user memory | the engine's QUIC (Chromium's `quic_framer.cc:1571`), WebKit's Network.framework (not read), or ours (quinn) | coded + overhead | the system | no |
| 2 | decryption | into a separate buffer in quiche (`quic_framer.cc:1571`); quinn decrypts in place (*theory*, not read here) | coded | the QUIC stack | engine only |
| 3 | reassembly | quiche `memcpy` into the stream's blocks (`quic_stream_sequencer_buffer.cc:242`) | coded | the QUIC stack | engine only |
| 4 | the link to the page | the page's own WebTransport: 1 into the pipe + 1 into script on Android, 2–3 on iOS (`link-share-or-pass.md` §1); our shared memory: QUIC's read straight into its place, 0 more (`docs/native/evidence/shared-memory-one-copy.md` on `claude/link-ring-lean`, §The copies of a frame); the port 1–2 more (`link-share-or-pass.md` §2.1) | coded | engine, or the app | by us: the shared memory is the floor |
| 5 | into our wire buffer | `client/transport/ts/frame-session.ts:389`, a BYOB read: the engine writes into our buffer (this is #4's "into script", not one more) | coded | the engine for us | no: the engine's last copy lands here |
| 6 | the cache's own copy, a frame not yet kept | `client/transport/downloader.js:230` `rec.bytes.slice()` | coded, once a frame | us | by us: the store could take the wire buffer and give it back once written (*theory*) |
| 7 | a level series' join of prefix and rest | `downloader.js:289` and `:306-307` | coded, a level series only | us | not on `dbts_a1`; out of scope |
| 8 | to the decoder's worker | `downloader.js:231-233`, the wire buffer transferred | 0 | — | — |
| 9 | **D**, into the decoder's memory | `client/decode/htj2k.js:57` `dec.getEncodedBuffer(bytes.length).set(bytes)` | coded | us | only with an engine that lets WebAssembly read memory not its own (§3) |
| 10 | the decoder's own pass over its input | OpenJPH `bb_read_chunk` copies each code-block's bytes into its allocator's buffers: `bbp->file->read(cur_coded_list->buf + coded_cb_header::prefix_buf_size, bytes)` (`src/core/codestream/ojph_bitbuffer_read.h:142-143`), `mem_infile::read` being `memcpy(ptr, cur_ptr, bytes_to_read)` (`src/core/others/ojph_file.cpp:351`) | coded, nearly all of it | OpenJPH | by OpenJPH only: the block decoder reads padding before and after each block (`prefix_buf_size`, `suffix_buf_size`, `:139-140`) |
| 11 | the decode and the pack into 16-bit samples | `client/decode/wasm/openjph/htj2k_decoder.cpp:126-131`, the range taken in the same pass | decoded, written | the decoder | no: this is the decode |
| 12 | **out of WebAssembly** | `htj2k.js:71-72` `frameBuffer(out.length)`, `new Uint8Array(pixels).set(out)`, a fresh buffer a frame | decoded | us | by us when the frame is painted at once and not kept (§4) |
| 13 | the frame check's hash | `client/decode/decoder.js:27` → `client/decode/xxh3.js:23` `new Uint8Array(x.memory.buffer, at, CHUNK).set(part)`, 16 KiB at a time into the hash's own memory | decoded, copied in 16 KiB pieces | us | by us: the hash linked into the decoder's build reads the pixels where they are (*theory*; a build change) |
| 14 | the range pass | `htj2k.js:79`: our build has `getRange`, so `finish` does not run | 0 | — | — |
| 15 | to the view worker or the page | `decoder.js:67`, the pixels transferred | 0 | — | — |
| 16 | into the GPU's transfer memory | Blink: no conversion unless `UNPACK_FLIP_Y` or premultiply (`webgl_rendering_context_base.cc:6225-6247`; our paint sets neither, `client/paint/paint-worker.js`); then `CopyRectToBuffer(... buffer->as_byte_span() ...)` into the shared transfer buffer, rows at a time (`gles2_implementation.cc:3801`) | decoded | the engine | engine only |
| 17 | in the GPU process | `glTexSubImage2DRobustANGLEFn(... pixels)` from the transfer buffer (`gles2_cmd_decoder_passthrough_doers.cc:3417-3418`); ANGLE on Vulkan copies into a staging buffer, `loadFunctionInfo.loadFunction(... source, ... stagingPointer ...)` (`vk_helpers.cpp:9194`), or straight to the image on the host when no conversion is needed and the pitches match (`:9169-9179`) | decoded | the engine | engine only |
| 18 | to the texture | the GPU's copy from staging to image (*theory*; the driver) | decoded | the driver | no |

**WebKit's upload** (*source*): `TexSubImage2D0(... std::span<const uint8_t> pixels)`
(`Source/WebKit/GPUProcess/graphics/RemoteGraphicsContextGL.messages.in:211`) is encoded into the stream's shared
buffer when it fits (`trySendStream`, `Source/WebKit/Platform/IPC/StreamClientConnection.h:333-345`), else sent out of
the stream as an ordinary message (`:213-214`): one copy out of the web process at least, then ANGLE's on Metal (not
read). So rows 16–18 hold on iOS with an IPC copy in place of the transfer buffer.

**Counts past our QUIC on `dbts_a1`** (*derived*, rows 4–18, decode and engine passes apart): coded — the link's
(0 on shared memory, 3 on the page's own WebTransport, Android), the cache's (#6, once a frame), D, OpenJPH's (#10);
decoded — the copy out (#12), the hash's (#13), the upload's two on the processor (#16, #17).

## 2 · The bench (pre-registered)

`lab/copies-socket-to-screen/`, in a dedicated worker of a fresh headless Chromium, cross-origin isolated (5 µs timer).
Every frame of the series in a seeded order a round; on each frame, every arm once, in a seeded order of its own; the
decode between the coded arms and the decoded ones. The product's code where it is the arm: its build of OpenJPH
loaded by its glue with its digests, its `frameBuffer`, its `hasher`; the upload is the paint's call
(`texSubImage2D(..., RED_INTEGER, UNSIGNED_SHORT, ...)` into an `R16UI` texture of `texStorage2D`), then `gl.finish()`.

| arm | bytes | what it is |
| --- | --- | --- |
| `copy-coded` | coded | `Uint8Array.set` into a buffer kept: **the plain copy**, coded side |
| `slice-coded` | coded | `slice()`: row 6, allocation included |
| `D` | coded | row 9 as written |
| `decode` | coded | D, `readHeader`, `decode`: rows 9–11 |
| `copy-kept` | decoded | `set` of the decoder's pixels into a buffer kept: **the plain copy**, decoded side |
| `copy-out` | decoded | row 12 as written: a fresh frame buffer and the copy |
| `hash` | decoded | row 13: the product's hash of a frame |
| `hash-copies` | decoded | row 13's 16 KiB copies alone, no hashing |
| `clone` | decoded | `structuredClone` of a frame: what a transfer saves (row 15) |
| `upload` | decoded | rows 16–18 from the frame's own buffer, `finish` included |
| `upload-wasm` | decoded | the same from a view of the decoder's memory: the removal of row 12 for a frame painted at once |
| `finish-only` | — | `gl.finish()` alone, to take out of the uploads |

**Exactness**, out of the timing: every frame's copy hashed against the series' digest; the copy against the decoder's
pixels; in round 0, each upload read back and compared with the frame. **Mutants**, each must fail the run's summary:
`upload-offset` (the view of the decoder's memory two bytes late), `copy-shifted` (the copy two bytes early). *Setup run 51849803788 at `a798d2190`, before any counted run*: the first
form, `copy-short` (the copy two bytes short), was **not caught** on `dbts_a1`: the frame's last sample is 0, as the
fresh buffer's is, so the digest still matched (56 of 56); `upload-offset` was caught (56 of 56 read-backs wrong). The
mutant was changed to `copy-shifted`; no arm, threshold or prediction changed.

**Probes** (behaviour): a BYOB read into a view of WebAssembly memory, and a transfer of that memory.

**Price**: milliseconds over the arm's bytes, as seconds a GiB; each round's median over frames, then the median of
rounds with their range. Each arm's ratio to its side's plain copy.

### Fixtures and limits, stated before the run

GitHub's `ubuntu-24.04` runner, Chromium of Playwright 1.56.1 headless, WebGL on SwiftShader (the processor does the
GPU's work: rows 17–18 cost there what a GPU would do on its own, so the upload's price is an upper bound for the
processor's share). `dbts_a1` as `scripts/demo-series.sh` makes it, 5 rounds of 56 frames. A runner's time is a ratio
between arms interleaved on it, never a phone's. The copies run on data just written by the decode, warm in the cache
for whichever arm comes first: the seeded order spreads it.

### Predictions (*theory*, this row's, before the run)

* **P1**: `D` and `slice-coded` within 1.5 × `copy-coded`; `copy-out` 1.5–3 × `copy-kept` (a fresh buffer is zeroed and
  faulted in).
* **P2**: `hash-copies` within 1.5 × `copy-kept`, and under a third of `hash`.
* **P3**: `clone` within 2 × `copy-out`.
* **P4**: `upload-wasm` within 10 % of `upload`: where the bytes lie does not change the engine's path.
* **P5**: every copy under 5 % of the decode's price a coded GiB, the decoded ones weighed by 3.37: **none shows** (the
  decision's second row), but the copy out and the hash together may reach it.
* Refuted by: any arm outside its band on the median, or P5's sum over 5 %.

## 3 · Zero copies past our QUIC: what D needs

*Sources fetched 2026-12-25 UTC.* WebAssembly reads only its own memories, and a memory is made by the engine:
`new WebAssembly.Memory(descriptor)` takes `initial`, `maximum`, `shared` and no buffer (the JS API's constructor, as the
memory-control proposal quotes it, `proposals/memory-control/mappable.md`, `WebAssembly/memory-control` at `62fac131de7e`).

| way | standing | engines | would it take D away |
| --- | --- | --- | --- |
| Multiple memories | "Phase 5 - The Feature is Standardized", in Wasm 3.0 (`WebAssembly/proposals` `finished-proposals.md` at `d53053c70666`) | Chrome 120, Firefox 125, Safari none (`WebAssembly/website` `features.json` at `3d28b947a988`) | no: a second memory is still one the engine made; the bytes from the link are a JavaScript buffer, not a memory |
| Memory control (`maplength`, `memory.map`, `virtual` mode) | "Phase 1 - Feature Proposal (CG)" (`WebAssembly/proposals` `README.md`); its motivation names this case: "getting data from Web APIs into WebAssembly memory often requires copying through an intermediate buffer, instead of writing data into memory directly", WebTransport cited (`Overview.md`) | none | yes, if a link's bytes could be mapped into the decoder's memory; it says "Sub-proposals are expected to change, merge, and/or disappear before moving to phase 2" |
| A `WebAssembly.Memory` over a given buffer | none: the constructor takes none; the proposal notes "Multiple ArrayBuffers cannot alias the same backing store unless a SharedArrayBuffer is being used" (`Overview.md`) | none | yes, the same |
| A shared memory (`shared: true`) the link writes into | standard; needs cross-origin isolation | both | **no for the app's shared memory**: Android's `SharedArrayBuffer` is made by the app's library, not by the engine as a memory; **no for the page's WebTransport**: a BYOB read cannot take a view of WebAssembly memory (§Results, probes) |
| Decoding outside the page (the app's native decoder) | ours to build | — | D goes and the coded copies with it, but the **decoded** pixels then cross the link: 3.37 × the bytes of every coded copy saved (*derived*), and a second decoder to keep, against the route's one decoder |

## 4 · Removals that need no new engine

* **The lean ring at one copy**: done by LINK-RING-LEAN, not repeated (`shared-memory-one-copy.md`, run 51828059484 at
  `a23144f35`: 56 of 56 frames exact, every check; one copy after our QUIC, D).
* **Decoding straight from the view**: our decoder reads its input from its own memory (row 9 to 10); no build of
  ours can point it at a JavaScript buffer (§3). The bench's probe shows whether the engine lets the link write into
  that memory instead.
* **The upload straight from the decoder's memory** (`upload-wasm`), exact by read-back. What a kept frame loses: our
  store keeps decoded frames, within its budget, for scrolling back (`client/view/store.js` `FrameStore`), and the decoder's memory is overwritten
  by the next decode, so a kept frame still needs row 12. The saving applies only to a frame painted at once and never
  kept, and only if the paint ran in the decoder's worker (today it runs in the view worker or the page, row 15).
