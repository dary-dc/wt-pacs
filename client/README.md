# client

One worker owns the session, every frame's record and the queue; decoders hand pixels straight to
the consumer over a port the downloader hands out. The product's page, the viewer, runs it, and so does every lab
harness in a browser; the WASM transport and the clients in `lab/other-clients/` are the others.
Design and what it is for: [`docs/ARCHITECTURE.md`](../docs/ARCHITECTURE.md).

**[`transport/`](transport/)** — the page side, the download worker and the transports:

| file | |
| - | - |
| `consumer.js` | the page side: one waiter per asked frame, so `stats` needs no round trip |
| `downloader.js` | the worker: dial, per-frame records, the fill pushed one run at a time and re-issued after an ask, two-priority queue, dispatch |
| `downloader.test.mjs`, `consumer.test.mjs` | node: how many decoders a start makes; what `connect` refuses before a worker starts |
| `ts/`, `wasm/` | the TypeScript transports and the WASM transport's crate ([`docs/CLIENTS.md`](../docs/CLIENTS.md)) |

**[`decode/`](decode/)** — the decode worker, its codec modules and the decoders' WASM builds:

| file | |
| - | - |
| `decoder.js` | one decoder instance: loads the series' codec module and posts each frame it returns to the consumer |
| `htj2k.js` | an HTJ2K codestream behind the codec modules' interface, one OpenJPH decoder object reused; pixels into the frame's buffer, sign extension and range in one pass |
| `av1.js` | an AV1 payload behind the codec modules' interface, its decoder chosen per payload; loaded only for an AV1 series |
| `av1-payload.js` | the payload's header read, and every malformed case, and the lab's lossless forms, refused by name |
| `av1-dav1d.js`, `av1-webcodecs.js` | one stream unit through dav1d-WASM or through WebCodecs, as a picture |
| `av1-frame.js` | a grey picture checked against the header and placed in the contract, its offset undone |
| `av1-probe.js` | a 16×16 grey unit per depth WebCodecs may take, 8 and 10, and its checksum |
| `wasm-glue.js` | an Emscripten module from its classic glue in a module worker, for OpenJPH and dav1d alike; a build under `wasm/built/` with its manifest digests |
| `xxh3.js` | the frame check's XXH3-64, over the built xxHash |
| `frame-buffer.js` | a decoded frame's memory: an `ArrayBuffer` the decoder transfers, or under the lab's `pixels: "shared"` a `SharedArrayBuffer` |
| `htj2k.test.mjs`, `av1.test.mjs`, `wasm-glue.test.mjs`, `xxh3.test.mjs`, `decoder.test.mjs` | node: the range pass; the AV1 payload reader; a build refused unless the manifest pins it; the hash against a reference; a frame's buffer and transfer list under `pixels` |
| `wasm/` | `build/` builds the three decoders the page loads (OpenJPH from `openjph/`, dav1d, xxHash from `xxh3/`) into `built/`, checked against `build/manifest.sha256`, with every licence in `built/THIRD_PARTY_NOTICES`; `dav1d/` the lab's dav1d-WASM tooling and its exactness check; `fetch_openjph.sh` fetches OpenJPH's npm build and `fetch_xxh3.sh` hash-wasm's XXH3, `xxh3.test.mjs`'s reference, into `vendor/` |

The rest: [`viewer/`](viewer/) the product's page (§The viewer), [`view/`](view/) what holds and paints its frames
(§The viewer, *Where the frames are*), [`contract/`](contract/) the transport's clauses and the rigs,
[`paint/`](paint/README.md) the painter. The lab's pages are in [`lab/harness/`](../lab/harness/),
and [`telemetry/`](telemetry/) the telemetry recorder, off unless its bundle is loaded instead of the product's.

**An AV1 series.** `opts.decoder.codec` names the series' codec: `"htj2k"` (or absent) is today's
path untouched, `"av1"` loads `av1.js` and, at the decoder's start, both decoders it may need — dav1d-WASM
from `decode/wasm/built/dav1d/` (`glue`, `wasm`, `dir` as for OpenJPH; its notices in
`decode/wasm/built/THIRD_PARTY_NOTICES`) or WebCodecs; anything else makes `connect` reject
with `unknown codec "…"` before a worker starts. Every entry is a payload of
[`docs/av1/payload-format.md`](../docs/av1/payload-format.md): a 16-byte header that says the source's
bits, the coded depth (8 or 10), signed and offset, then one grey unit. The payload comes out in the same
`{pixels, width, bits, signed, range}` as an HTJ2K frame; a malformed one fails with `undecodable: av1 payload: …`
naming what is wrong, before or after decoding, and never as pixels. Lossless AV1 — a split, the colour transform, a
12-bit stream, three planes — is the lab's (`lab/av1/tools/lossless.py`): its payload fails by name (`… lossless AV1,
decoded in the lab only`), and a series of codec `"av1"` without `lossy` is refused by `viewer/pair.js` before anything
is fetched.

**Which decoder, per payload.** WebCodecs when `VideoDecoder` exists and the probe for the payload's depth —
grey 8 or 10-bit — returned its samples, once per worker; dav1d-WASM otherwise, and for a payload WebCodecs fails on. An optimal-quality series (`decoder.optimal`) takes WebCodecs first
at any depth and dav1d only after WebCodecs refused the frame; over 10 bits the first refusal holds for the worker
([`docs/av1/payload-format.md`](../docs/av1/payload-format.md) §Decoder choice, per payload). WebCodecs' module is imported when the decoder starts, beside the dial,
and probes the layout an optimal-quality series names (`g` and its depth); dav1d's module, glue and WASM are fetched
then only on a refusal there (no `VideoDecoder`, a failed probe, the lab's lever) or for a series that names none,
else on a payload's refusal: −253 to −263 ms to the first picture where WebCodecs takes the series, no cost where it
refuses ([`dav1d-fetched-on-need.md`](../docs/client/evidence/dav1d-fetched-on-need.md) §2026-12-22, one cloud host).
Each module is initialised on first use, and an import that fails is tried again on the next payload. Before, the first payload waited for all of
it: **−1.0 serial round trips to the first exact frame through WebCodecs and −3.0 through dav1d on
100–300 ms links, cold, every paired round** (10.02 → 8.98 and 11.93 → 8.96; HTJ2K 7.99); warm,
nothing moves. On a link under 20 ms a ≤ 10-bit series pays for the fallback's 238 KB arriving
beside its first frame (+26 ms at 10 ms, +67 on loopback), dav1d wins from 10 ms (the probe above, fetching dav1d only
after WebCodecs refuses `g{depth}`, is that depth hint:
[`docs/client/evidence/av1-cold-open-depth-hint.md`](../docs/client/evidence/av1-cold-open-depth-hint.md)). A page that knows
the series is AV1 can `preload` the seven AV1 modules, the glue and the WASM, as `lab/page-open/codec.html`
does: AV1 then reaches HTJ2K's 8.0. [`lab/page-open/README.md`](../lab/page-open/README.md)
§Cold round trips by codec. A WebCodecs frame is taken only for the unit it
was sent with, so one flushed late from an earlier unit is never taken for the unit in hand. The
dispatch rig checks the writer's golden payloads (`client/contract/av1/payloads/`, plain and optimized,
seven shapes each) through both decoders, every refusal by its message, the choice, the fallback and
a late frame; `av1.test.mjs` the same reader in node.

**An AV1 series in groups.** `opts.groupLength: G` (absent = 1) with `opts.frameCount` says a
keyframe sits at every multiple of G and the frames between decode only after it. A group is the
payload: an ask for any frame asks its whole group from the keyframe, a fill asks whole groups, and a
group's frames go to one decoder in index order. A frame that fails fails the rest of its group,
each by name. Each unit reaches the decoder as a payload of one frame. [`docs/av1/adr-unit.md`](../docs/av1/adr-unit.md) §3, *Built*; the dispatch rig
checks an 8-bit grey G = 8 set (`client/contract/av1/g8x20`) frame by frame.
A ≤ 10-bit series in groups decodes through WebCodecs, not flushed inside a group
([`docs/decode/README.md`](../docs/decode/README.md) §WebCodecs without a flush).

**A scalable AV1 series is refused.** A unit with spatial layers fails by name through dav1d-WASM (`a unit with 2
spatial layers`), its base never shown as the frame; no ingest writes one. The walk that decoded the top was removed on
2026-12-22, the preview the base once made on 2026-12-01. WebCodecs still returns the top it is fed.
[`docs/av1/adr-unit.md`](../docs/av1/adr-unit.md) §6; the dispatch rig checks `client/contract/av1/scalable/l2g1`.

**Optimal quality, exact on request** (2026-11-09; the product's approach and its status:
[`docs/ARCHITECTURE.md`](../docs/ARCHITECTURE.md) §The product). A series whose metadata carries `"codec": "av1"`,
`"lossy": {"q", "g", "depth"}` and `"exactSeries": "<id>"` is shown at **optimal quality** — its AV1 frames, meant to be
visually lossless and not yet confirmed by readers — as any series is: fill, steps, cine. Its **exact series** is the HTJ2K series of the same source,
served beside the view by the same server (*changed 2026-12-25*: on its own server before). `viewer/pair.js` reads its
metadata at `/series/<id>/metadata` (`server/dev-server.py --exact-metadata …`; its transport file, `--exact-transport`,
only `?delivery=exact` reads), and refuses by name an
exact series that is not HTJ2K, is not of the same source (another frame count, width, height, `bitsStored` or
`signed`, or a `sourceFingerprint` missing from either or not the same, [`docs/av1/payload-format.md`](../docs/av1/payload-format.md) §Source fingerprint), is read otherwise (another `photometric`,
`rescale` or `perFrame`), or has no XXH3-64 digest for each frame, since a frame without one could
then not be called lossless: a digest proves a frame is its own series', not that the series is this one's source.
The pair is fetched and checked while the optimal-quality series dials, and its frames are painted as they come, since
the view claims nothing exact; the **lossless** button waits for the check, and a refused pair is said by name on the
status line, the view left as it is and no button offered (*changed 2026-12-04*: nothing was painted before the check,
and before 2026-11-24 nothing dialled; [`docs/client/evidence/pair-check-place.md`](../docs/client/evidence/pair-check-place.md)).
`scripts/demo-series.sh` leaves out, by name, a view whose pair the page would refuse and a bundle whose own metadata
names another series than the file beside it (`scripts/pair-check.mjs`, the page's `checkPair`). Its
frames are entries `N..` of the view's own session (the dial's `?exact=` names the exact file; one decoder of their own,
no fill, *changed 2026-12-25*: a second downloader before). The
**lossless** button, or `l`, asks the controller for the current slice exact, and **a slice asked exact has one
picture from then on, the exact one** (*changed 2026-12-03*, queue 2026-11-30 Amendment 13: the exact frame was held
beside the store until the reader stepped off the slice or pressed the button again). Frame *i* of the exact series is
asked as entry `N + i` (its coded bytes kept in the downloader's cache like any frame's) and, once its digest matched,
held in the slice's place in the frame store, in the same memory window, its decoded view frame let go. From then on
the slice's view is never painted, whatever the movement (a step, a fast scroll, cine, a window or level change): the
view series is not asked for it, a view frame of it that arrives anyway (a group's) is not kept, and coming near it
again decodes its exact frame ahead like any neighbour, from the device's cache, from the wire only where the cache
does not hold it. Not ready yet is any slice not ready: the last picture stays. Between the press and the first exact
picture the view stays under *fetching lossless…*; leaving does not cancel the ask, so the slice is exact on return. A
failed check or a refused ask shows the view, the red label and the button again. The button shows only where a press
would do something: on the view and on a failed slice. The exact frames have one decoder, so exact slices
not held are asked one at a time, **the slice under the hand first**, else the nearest; a press goes out at once,
beside that one ask (*changed 2026-12-04*: a far pressed slice's ask, its wire time included, held the hand's back; an ask
cannot be withdrawn, so one the reader has passed still does)
([`docs/client/evidence/a-slice-asked-exact.md`](../docs/client/evidence/a-slice-asked-exact.md):
what that costs at a reading pace and in a fast scroll). **A slice asked exact whose exact frame
is lost with the exact connection** (the downloader's re-dials failed) is never shown as its view: it is a slice not
ready, the last picture stays, the label says *Not ready · lossless asked again when connected* and the status line the
loss. It is asked again a second after each loss while it is under the hand or in the want's decoded part, and when the
reader comes near it again; each ask dials the exact server anew, so the first after the connection is back brings it
(*changed 2026-12-04*: its view came back, red, until the reader pressed; *changed 2026-12-05*, queue 2026-11-30 Amendment 21:
a press during an outage waits the same, where a first ask's loss was asked once more, then failed). Its view stays painted
until the exact frame comes. A refused ask and a failed check show the view, red, and the button. An optimal-quality frame has no digest (the ingest writes none for it,
`ingest/coded-frames/lossy_test.py`), so its `exact` is `"unchecked"`: nothing checks it against the encoder's
reconstruction or the source (*corrected 2026-11-11, DEMO-UX, NAMES-FIND item 2*: this said its `exact` meant its decode
matched the encoder's reconstruction; no such digest exists).

* **The label** (top right, always shown on an optimal-quality series) says what is painted, decided in one place,
  `Controller.quality`, and written by `viewer/screen.js` `labelOf`, its colour beside its words: *AV1 view*
  in green, neutral, claiming no quality (*corrected 2026-12-01*: it read *Optimal quality*; the owner's
  answer to `visually-lossless` 2, queue 2026-11-30 Amendment 1); *AV1 view · fetching lossless…* while asked; *✓ Lossless* in blue only on the `shown` that
  follows the exact frame's paint, and only when that frame's `exact` is `true`; *Lossless check failed · AV1 view shown* in red, the
  optimal-quality frame kept and the reason on the status line, when it is `false`, `unchecked` or the ask failed; the button then asks again;
  *Not ready · lossless asked again when connected* in grey over the last picture, no button, while a slice asked exact waits
  for its lost exact frame; *AV1 view · no lossless copy to come* in grey, no button, once the pair is refused.
  No button goes back to the view. A page that does not open says why over the picture, `NOT SHOWN — <reason>`
  (`screen.js` `refusalMark`), a series the host does not serve by its name; the status line keeps the URL.
* **Routes**: WebCodecs first for a depth cut; dav1d-WASM only after WebCodecs refused the frame or its probe failed, the
  route in each frame's `info.route` and the refusal in `info.refusal` (§Which decoder, per payload). A 12-bit stored form
  is lossless AV1, refused by name before either decoder (an optimal-quality series is ≤ 10 bits by the owner's rule; the
  WebCodecs try over 10 bits was removed on 2026-12-01, last at `014822c5e`; dav1d's 12-bit route on 2026-12-22). The demo shows
  no stored form (the owner, 2026-11-11: a lab option); the fallback keeps its browser check through the lab's
  `refuseWebCodecs` (`?opts={"refuseWebCodecs":true}`, `demo-check.mjs --refuse-webcodecs`), which refuses WebCodecs on a
  ≤ 10-bit series by name.
* **The copy out of the decoder**: an unsigned plane with no offset is placed by a native copy a row, then its
  range, on both routes; each decode copies into a fresh buffer ([`copying-a-frame-out-of-the-decoder.md`](../docs/client/evidence/copying-a-frame-out-of-the-decoder.md)).
* **Groups.** `lossy.g` reaches the downloader as `groupLength` (§An AV1 series in groups): a jump mid-group decodes
  from the group's keyframe on one decoder, and the whole group lands in the store, so a scroll through it asks and
  decodes nothing more.
* **`?overlay=1`**, off by default: the painted frame's route and, on dav1d, why WebCodecs refused it, wire bytes
  and decode time, and the series' Q, G and depth, with *depth cut of D* for the cut form.
* **A depth cut** (`lossy.bitsStored`, a D > 10 series' 10-bit form) decodes as any 10-bit series and is painted from
  its codes through a table of their full-depth values, no shift pass; `pair.js` refuses one of D ≤ 10, not at 10 bits
  or not of the series' `bitsStored` ([`docs/av1/payload-format.md`](../docs/av1/payload-format.md) §Depth cut).
* **Held by** `viewer/pair.test.mjs` (pairing and each refusal), `view/controller.test.mjs` (the exact frame painted
  and nothing else changed; the label never *Lossless* before the check, for a frame the reader left, or before its
  paint; a scroll after a jump at G = 1, 8, 16 asks nothing), `transport/downloader.test.mjs` (a jump at G = 1, 8, 16
  asks the whole group and decodes it from the keyframe, in order, on one decoder) and `server/dev-server.test.py`;
  21 of 22 mutants fail them; the one alive drops the label's own check that the frame is `exact`, which the
  exact-frame slot already enforces by admitting no other frame. The route rule: `decode/av1.test.mjs` (§optimal, 7 of 7
  mutants killed), `decode/depth-cut.browser.mjs` (Chromium's refusal of the stored form) and the overlay's data in
  `view/controller.test.mjs`.
* **End to end** (DEMO-E2E, 2026-11-10; *corrected in place*: this said it was not yet run). `viewer/demo-check.mjs`
  serves a pair from `scripts/demo-series.sh` by README §Demo's commands and drives the page in headless Chromium
  (Chrome for Testing 153, SwiftShader, loopback, one 4-core x86-64 cloud host): fill, every frame stepped in order,
  `End`, `l` and `l`; then `?fill=0`, 13 steps and `End`; then the exact series' last digest made wrong. It passed
  on all 20 optimal-quality series of the demo set (`dbts_a1`, `dbts_b1`, `dbts_c1`; Q 8 and 24; G 1, 8, 16; the two
  stored forms). Every cut and 10-bit frame painted through WebCodecs; both stored forms through dav1d, every frame
  with WebCodecs' refusal named (*marked as type `key` but wasn't a key frame*); the label *Optimal quality* →
  *fetching lossless…* → *Lossless* → *Optimal quality* every time, and *Lossless check failed*, never *Lossless*,
  on the wrong digest; on demand, whole groups asked and nothing else (24 frames on `dbts_a1` at G 8 and 16); no
  console error. From navigation, Q 8 G 8, one run each: the first picture at 473, 762 and 474 ms and the last frame
  of the fill at 1.8, 5.1 and 2.3 s on `dbts_a1`, `dbts_b1` and `dbts_c1`; the exact frame painted 83, 239 and 113 ms
  after `l`. Wire bytes are the bundle's (4532 KB over `dbts_a1`'s 56 frames at Q 8 G 8). `dbts_b1`'s steps take
  ~130 ms each with every frame held: SwiftShader painting 2560 × 3328, not a GPU's number. Its four mutants each
  fail it: the label without the digest, 10-bit units to dav1d, groups dropped (the fill never completes), the demo
  script's metadata missing. Not run: a GPU, hardware decode, a phone, a real link, Firefox. The web image
  (`deploy/nginx`) does not serve the exact series' two paths.
* **End to end from a fresh clone** (DEMO-E2E-2, 2026-11-10). README §Demo followed word for word from a fresh
  clone of `claude/core-next-fixes` on one 4-core x86-64 cloud host (the decoders' docker rebuild refused by Docker Hub,
  429, and not needed: the page's decoders are committed; meson 1.9.1 from pip): `demo-series.sh` wrote the 23 series in 736 s,
  bytes equal to the byte to [`payload-format.md`](../docs/av1/payload-format.md)'s tables; `demo-check.mjs`, in a
  copy that also kept each label write and paint time, passed on all 20 optimal-quality series in headless Chromium
  141 (the README's `playwright@1.56.1`; the first run had 153), SwiftShader, loopback. Routes as the first run; the
  stored forms' refusal on 141 reads *A key frame is required after configure() or flush()*, every frame. *Lossless*
  was written in the same millisecond as the exact frame's paint, never before; a wrong digest never read
  *Lossless*. No console error. One run each, from navigation, filled pass, Q 8 G 8: first picture 322, 548 and
  307 ms (first run 473, 762, 474), every slice received by 1.7, 4.6 and 2.0 s (1.8, 5.1, 2.3), the exact frame 54,
  164 and 65 ms after `l` (83, 239, 113); two containers, two Chromiums, so the difference is not a finding. On
  demand, `End` — mid-group at G 8 and 16 on all three volumes — painted in 170–305 ms on `dbts_a1` and `dbts_c1` at
  G 8 and 16 (35–44 ms at G 1), 463 and 1096 ms on `dbts_b1` (2560 × 3328 on SwiftShader). One fault found and fixed:
  with a certificate ending within a day, the static host renewed it after the series servers had loaded the old
  one, and the fill never came; README §Demo and `demo-check.mjs` now renew it first. Per series, one run each,
  ms from navigation; *every slice* is the last frame received in the filled pass; *jump*, `End` under `?fill=0`;
  *Lossless*, from `l` to the label, filled / on demand:

  | series | route | frame 1 KB | first picture | every slice | KB, all | step, median | jump | Lossless |
  | --- | --- | --: | --: | --: | --: | --: | --: | --: |
  | `dbts_a1-q8-g1-cut` | av1-webcodecs | 82 | 345 | 1556 | 4548 | 10 | 35 | 61 / 59 |
  | `dbts_a1-q8-g8-cut` | av1-webcodecs | 82 | 322 | 1678 | 4532 | 8 | 305 | 54 / 57 |
  | `dbts_a1-q8-g16-cut` | av1-webcodecs | 82 | 269 | 1540 | 4533 | 11 | 276 | 62 / 68 |
  | `dbts_a1-q24-g1-cut` | av1-webcodecs | 6 | 263 | 1175 | 423 | 10 | 42 | 65 / 64 |
  | `dbts_a1-q24-g8-cut` | av1-webcodecs | 6 | 314 | 1213 | 206 | 9 | 170 | 56 / 62 |
  | `dbts_a1-q24-g16-cut` | av1-webcodecs | 6 | 286 | 1158 | 196 | 7 | 179 | 59 / 60 |
  | `dbts_a1-q8-g16-stored` | av1-dav1d | 89 | 381 | 2107 | 4911 | 9 | 596 | 55 / 55 |
  | `dbts_b1-q8-g1` | av1-webcodecs | 457 | 610 | 4613 | 22928 | 126 | 201 | 167 / 202 |
  | `dbts_b1-q8-g8` | av1-webcodecs | 457 | 548 | 4642 | 22663 | 117 | 463 | 164 / 212 |
  | `dbts_b1-q8-g16` | av1-webcodecs | 457 | 553 | 4783 | 22649 | 115 | 1096 | 179 / 197 |
  | `dbts_b1-q24-g1` | av1-webcodecs | 48 | 518 | 4002 | 2581 | 114 | 158 | 154 / 153 |
  | `dbts_b1-q24-g8` | av1-webcodecs | 48 | 504 | 3765 | 1635 | 115 | 210 | 165 / 198 |
  | `dbts_b1-q24-g16` | av1-webcodecs | 48 | 474 | 3697 | 1588 | 118 | 234 | 176 / 175 |
  | `dbts_c1-q8-g1-cut` | av1-webcodecs | 94 | 286 | 2092 | 6198 | 11 | 44 | 65 / 65 |
  | `dbts_c1-q8-g8-cut` | av1-webcodecs | 94 | 307 | 1984 | 6092 | 10 | 236 | 65 / 61 |
  | `dbts_c1-q8-g16-cut` | av1-webcodecs | 94 | 306 | 2146 | 6085 | 9 | 175 | 53 / 64 |
  | `dbts_c1-q24-g1-cut` | av1-webcodecs | 8 | 276 | 1725 | 556 | 10 | 29 | 73 / 49 |
  | `dbts_c1-q24-g8-cut` | av1-webcodecs | 8 | 267 | 1570 | 266 | 9 | 127 | 50 / 54 |
  | `dbts_c1-q24-g16-cut` | av1-webcodecs | 8 | 319 | 1685 | 252 | 9 | 120 | 62 / 51 |
  | `dbts_c1-q8-g16-stored` | av1-dav1d | 100 | 367 | 2610 | 6533 | 9 | 465 | 64 / 48 |

  Not run: a GPU, hardware decode, a phone, a real link, Chrome itself rather than Chromium.

**Deliveries** (2026-12-02, FIT-SWITCH; the owner's three candidates, `claude/work-ledger:docs/queue-2026-11-30.md` Amendment 3). One URL
setting, `?delivery=`, picks what a page served an AV1 view shows first; every one ends on the same exact frames,
each checked by its digest:

| `delivery` | first | then | served from |
| --- | --- | --- | --- |
| `view` (default) | the AV1 view | the exact frame on request (above) | the served series |
| `exact` | the exact series' frames, whole | — | `/series/<exactSeries>/metadata` |
| `level` | each frame's **resolution preview** | each frame whole, painted in its place | `/series/<exactSeries>-level/metadata` |

*The resolution preview.* An HTJ2K codestream holds its frame at every level of its wavelet transform: level *L* is the
frame with each side halved *L* times, rounded up, and today's codestreams (resolution first) carry it in a prefix
(27.3 % of the contract's grey frame at level 1, *measured* by `decode/level.test.mjs`; 26.9–27.3 % of a `dbts_b1`
frame, *measured*, `claude/delivery:lab/delivery/README.md`). A **level series** beside the exact series carries
each frame twice over: entry *i* < F is frame *i*'s smallest prefix that decodes at *L* to what its whole codestream
decodes to there, entry F + *i* the rest; its metadata is the exact series' with `resolutionPreview: { level }`
(`scripts/level-series.mjs`, which `scripts/demo-series.sh` runs with *L* = 1 beside each exact series). The page asks
the prefixes first, then the rests; the downloader joins a rest to its prefix (kept for the session) before the
decode; the decoder decodes an entry below F at *L* (`decodeLevel`, the product's OpenJPH build) and the rest whole,
checked by the frame digest; the controller keys its store by entry and paints a frame's whole over its level
picture, which it lets go before the whole is stored (a level picture its decoder delivers after its whole is acked and never stored, so it evicts nothing: FIT-SWITCH-FIX-2). A level picture is exact against the codestream at *L* (the 5/3 low band, which
`decode/level.test.mjs` checks against a witness sharing no code with OpenJPH), not the frame resampled, and no digest
checks it in the page: its mark says *resolution preview · level L*. Window and level act on its samples at full depth.

*Where it applies.* The level is used where the frame shrinks onto the canvas, in device pixels, by 2^*L* or more,
so the painter only scales down (`viewer/pair.js` `levelOn`; never stretched: Amendment 3). Elsewhere the page shows
the exact series and says why on its status line. With *L* = 1, a `dbts_b1` frame (2560 × 3328) on a phone held
upright (1080 × 2100) uses it (shrink 2.37, *derived*); `dbts_a1` (1142 × 1785) and `dbts_c1` (976 × 2513) on the same
phone do not (1.06 and 1.20).

*What it costs.* A rest is joined to its prefix by a copy in the downloader; the prefixes stay in its memory for the
session (about 27 % of the series' coded bytes), so a rest asked again still finds its own. A frame whose whole frame
was let go is asked again prefix first. `level` and `exact` fetch the delivered series' metadata after the view's, one
more round trip before the dial.

*With the cache* (2026-12-02, FIT-SWITCH-FIX). The downloader's cache keys a series by its transport URL, so a level
series has a directory of its own, and it keeps entries as it keeps any frame, once its decode did not fail: entry *i*, the prefix (no digest checks it);
entry F + *i*, the whole codestream after the join, its digest checked. A revisit reads both and asks nothing; a
prefix read from the cache is kept for the session as one from the wire, so a rest the wire still owes joins it. Each
prefix is on disk twice, alone and inside its whole: about 27 % more than the exact series' coded bytes (*derived*
from the prefix share above). A preset with a keep part (wider, whole series; §The viewer, *Data usage*) under a level series is refused by name: its keep part, which stores
frames ahead coded and undecoded, is not built for a series of two parts; where the level does not apply, the exact
series runs under it as any series does.

*Deliveries, timed* (2026-12-02, *measured*; rows `claude/work-ledger:docs/queue/FIT-SWITCH/time-rows.jsonl`, by
`lab/resolution-preview/time.mjs`). `view` (Q 8 G 8, depth cut on `dbts_a1` and `dbts_c1`) against `level`, six rounds
ABBA a (volume, link), each load a fresh context on a 1080 × 2100 canvas at DPR 1, behind `lab/scripts/link_impair.py`
with CLEAN (1 ms one way, 90 Mbit/s) and LTE (19 ms, 50 Mbit/s, 0.1 % loss, no blackouts); both from navigation,
medians, the paired ratio level ÷ view with its range. On `dbts_a1` and `dbts_c1` the frame shrinks by under 2 onto that
canvas, so `level` delivered the exact series, as designed. Fill is the memory window's frames (256 MiB: `dbts_b1` 15 or
16 of 50), each delivery's own: view frames for `view`, exact wholes for the others, so a fill ratio compares two fills, not
frame for frame (on `dbts_b1`, 16 view frames against 15 wholes).

| link | volume | delivered | first picture, view → level | fill, view → level |
| --- | --- | --- | --- | --- |
| CLEAN | `dbts_a1` | exact | 341 → 377 ms, ×1.10 [0.93–1.25] | 1.48 → 6.30 s, ×4.26 |
| CLEAN | `dbts_b1` | level 1 | 469 → 279 ms, ×0.59 [0.46–0.77] | 1.95 → 3.08 s, ×1.58 |
| CLEAN | `dbts_c1` | exact | 349 → 339 ms, ×1.04 [0.89–1.19] | 1.39 → 5.32 s, ×3.84 |
| LTE | `dbts_a1` | exact | 885 → 1232 ms, ×1.39 [1.32–1.58] | 2.28 → 43.3 s, ×18.3 |
| LTE | `dbts_b1` | level 1 | 1185 → 1074 ms, ×0.92 [0.86–0.96] | 2.83 → 15.0 s, ×5.18 |
| LTE | `dbts_c1` | exact | 892 → 1174 ms, ×1.32 [1.28–1.48] | 2.16 → 36.9 s, ×17.0 |

Read plainly: where the level applies (`dbts_b1` on a phone) the resolution preview's first picture comes sooner than
the view's (one level picture is ~0.58 MB against a G 8 view group), and its fill, which ends on exact frames, takes
×1.6 (CLEAN) to ×5 (LTE) the view's, which ends on view frames. The exact series' LTE fills reach ~12 Mbit/s of the
50 offered: loss and a 38 ms round trip on one QUIC stream, or the Python relay; not separated here, so nothing is
claimed of LTE goodput. One host (4 cores, SwiftShader, no GPU), Chromium headless, three DBT volumes, no phone, no real
link. The default path's own cost (the whole-frame decode now `decodeLevel(0)`): branch ÷ parent ×0.990 [IQR
0.954–1.003], `dbts_b1`, 10 frames × 12 decodes a side, node, interleaved (`lab/resolution-preview/decode-bench.mjs`), a tie.

*Timed again on the merged tree* (2026-12-02, FIT-SWITCH-FIX, *measured*; rows, harness and summary
`claude/work-ledger:docs/queue/FIT-SWITCH-FIX/`). After `claude/eval-release` `8233112a7` was merged in (the one view,
the cache, window v0). The default delivery, `view` on `dbts_b1` Q 8 G 8, the parent's page (A, and A2 for the noise
floor) against this branch's (B), 24 rounds in a rotating order, each load a fresh context on 1080 × 2100 over loopback,
paired ratios to A, medians [IQR]: fill from navigation B ÷ A ×0.931 [0.851–1.018] against A2 ÷ A ×0.961
[0.904–1.073]; first view frame ×0.968 [0.903–1.019] against ×0.974 [0.914–1.032]: a tie, no slowdown. `level` against
`view` on `dbts_b1`, six rounds ABBA a link, as the table above: first picture ×0.55 [0.52–0.59] on CLEAN (571 → 305 ms)
and ×0.86 [0.84–0.87] on LTE (1476 → 1265 ms); fill ×1.38 on CLEAN and ×2.54 [1.99–6.16] on LTE, whose spread is the
relay's (the view's own LTE fills ran 3.2 to 8.2 s). The level pictures' quality is the table's above: the decoder build
and the codestreams did not change. Same host and limits.

*How it looks* (*measured*, `lab/resolution-preview/quality.py`: the level picture and the whole frame each placed by
the painter's bilinear sampling, compared per frame, medians [min–max]): `dbts_b1` on 1080 × 2100, PSNR 46.1 dB
[45.8–46.5], SSIM 0.990, MS-SSIM 0.999, the noise rule's e_N ÷ σ 2.67 [2.33–2.84]; on a 1920 × 1080 canvas `dbts_b1`
46.1 dB, 0.991, 2.35 and `dbts_c1` 46.4 dB, 0.994, 1.68. e_N ÷ σ is above the rule's bar of 1.00–1.03, so by the noise
rule the level picture is not the frame as the painter shows it; part of that is the reference's own aliasing (a
bilinear draw at ×2.4–3.1 reduction, no mipmaps, skips samples; *theory*, not separated). It is a preview, labelled so.

*Limits.* One level a series (*L* = 1 by default): a canvas that would take level 2 is shown level 1, scaled down.
The deploy image serves no level series yet (`dev-server.py --level-metadata --level-transport` does). In on-demand
mode (`?preset=on-demand`) a step asks the frame's level picture, then its whole (corrected 2026-12-02, FIT-SWITCH-FIX: this
said the level picture only, true of the page view's ask path, now removed). A level picture's coordinates under the cursor are the level's.
The level is decided once, at boot, from the canvas's size: a phone turned after the page opened keeps that choice.

**Optimal quality, for a newcomer** (*proposed*, 2026-11-11, on `claude/demo-fixes-0`). What a reader of the demo
path must be able to explain, essentials first. One frame's path, from the page's request to the label, for both
series of a pair, with no URL flags (*corrected 2026-12-02*: written for the page view, `?view=page`, then the default;
the frames are now held and painted in the view worker, and the path below is otherwise the same):

```text
 server/dev-server.py :8765  ── /  /series/metadata  /wt/dev-transport.json            (the optimal-quality series)
                              ── /series/<exactSeries>/metadata  /wt/<exactSeries>/dev-transport.json  (its exact series)
        │
 viewer/head.js            fetches the metadata and transport file, preloads the codec's code
 viewer/viewer.js          pair.js: pairOf + checkPair while the first dials; the lossless button waits for it
        │                                            │
        ▼ optimal-quality series (AV1)               ▼ exact series (HTJ2K), dialled once the first is connected
 transport/consumer.js     DownloaderClient          DownloaderClient: no fill, one decoder
 transport/downloader.js   worker: fill every frame;  asks frame i only on `l`
                           a group asked whole from its keyframe
        │  WebTransport       series-server :4433    series-server :4434
        ▼
 decode/decoder.js         decoder workers (≤ 3)     one decoder worker
   decode/av1.js             WebCodecs first;          decode/htj2k.js
                             dav1d-WASM after a refusal
   decode/xxh3.js            no digests: `unchecked`   XXH3-64 against the exact series' digest: `exact` true or false
        │  pixels straight to the consumer's port, in an ArrayBuffer transferred
        ▼                                            ▼
 view/controller.js        take → FrameStore (by index)   showExact: held beside the store, never in it
                           repaint: the store's frame, or the exact frame once checked
                           quality(i, f): optimal | asking | lossless | failed
        │
 paint/paint-worker.js (WebGL, a module of the view worker), paint/voi.js: the window table; a depth cut's code c windowed at c · 2^(D−10)
        │
 viewer.js showQuality     the label top right; the mark top left; `?overlay=1`: route, KB, decode ms, Q, G, depth
 viewer.js poll            `?telemetry=1`: window, cache, mean wire, decode by kind and paint ms, the link's counters; the report
 viewer/strip.js           `?strip=1`: a line of a cell a frame, ready, on this device, on the way, not asked; once a displayed frame
```

1. **One view for every reader, the exact frame on request.** An optimal-quality series is a series of its own
   (AV1 at a fixed Q and G, meant to be visually lossless, not yet confirmed by readers), served beside its exact series (the HTJ2K series of the same source)
   by a second server. The client pairs them; the server and the wire are unchanged. `viewer/pair.js` refuses, by
   name, a pair whose exact series is not HTJ2K, not of the same source (frames, size, `bitsStored`, `signed`,
   `framesSha256`) or has no XXH3-64 digests. Held by `viewer/pair.test.mjs`.
2. **The fill brings the whole series.** On open, the optimal-quality series' downloader is started with every frame
   as its fill, so scrolling paints from memory and asks nothing. Held by `view/controller.test.mjs` (*a held frame is
   painted without a word to the downloader*).
3. **Groups.** G frames share one keyframe; a frame inside a group decodes only after the frames before it, on one
   decoder. A jump asks its whole group (`downloader.js` `wholeGroups`), decodes it from the keyframe, and lands it
   whole, so a scroll through it asks nothing more. Held by `transport/downloader.test.mjs`
   (`aJumpMidGroupDecodesFromItsKeyframe`, G 1, 8, 16) and `view/controller.test.mjs` (*a scroll through a group after
   a jump into it asks nothing*).
4. **The route: WebCodecs first, dav1d-WASM only after a refusal.** `decode/av1.js` `decodeFrame`: a payload goes to
   WebCodecs once its depth's probe passed, else to dav1d, the refusal named in `info.refusal`, which the overlay shows; a
   deeper one (the stored form) is lossless AV1, refused by name before either. Held by `decode/av1.test.mjs` (the route
   cases), `decode/decoder.test.mjs` (the refusal reaches the consumer) and `decode/depth-cut.browser.mjs` (a 12-bit
   unit refused by name).
5. **The depth cut, for D > 10 only.** WebCodecs decodes AV1 up to 10 bits, so a 12-bit series' view is coded from its
   10-bit codes; the painter windows code c at its full-depth value c · 2^(D−10) through one table, no shift pass.
   D ≤ 10 is coded at its own depth: `pairOf` refuses a cut that is not 10 bits from a `bitsStored` over 10. Held by
   `paint/voi.test.mjs` (*a depth cut's table is shift-then-window on every code*), `view/controller.test.mjs` (*a
   depth cut's frame reaches the painter windowed at full depth*; *… the exact frame without*) and
   `viewer/pair.test.mjs`.
6. **Lossless is fetched, checked, then painted.** `l` or the button calls `Controller.showExact`: frame *i* is asked
   of the exact series, decoded, and its XXH3-64 compared with the exact series' metadata in the decoder worker
   (`decode/decoder.js` `checked`); only a match is painted, in place of the optimal-quality frame, until the reader
   steps off or presses `l` again. Held by `view/controller.test.mjs` (*the exact request paints the exact series'
   frame in place, and nothing else*).
7. **The label is decided in one place.** `Controller.quality(i, f)`: *Lossless* only for the exact series' frame,
   checked `true`, on the `shown` that follows its paint; *fetching lossless…* while asked; *Lossless check failed*
   (red, the optimal-quality frame kept, the reason on the status line) on a mismatch, no digest or a refusal; `l` asks again;
   *Not ready · lossless asked again when connected* while a lost ask (`lost`, as below) waits, asked again 1 s later while
   near (*changed 2026-12-05*: lost again after one re-ask, it was failed). Held by `view/controller.test.mjs` (*the label never says lossless before the checksum
   passes*; *a failed exact request can be asked again on the same frame*; the five *exact ask* tests of #378) and, in
   Chromium, `viewer/demo-check.mjs` (a wrong digest never reads *Lossless*).
8. **No mark beside an optimal-quality frame; the label is green.** Its metadata carries no digests, since there is no
   source to check an optimal-quality frame against; the label says what it is, so only *NOT EXACT* is marked beside it
   (`viewer/screen.test.mjs`). The status line's *no digest* count is the same fact.

One level down, where a point needs it: a frame whose digest does not match is decoded once more on another path
before it is called not exact (`decoder.js` `checked`; [`docs/adr/exactness-in-production.md`](../docs/adr/exactness-in-production.md)
§2); a WebCodecs failure inside a group is not recovered by dav1d ([`docs/lines/codecs.md`](../docs/lines/codecs.md#optimal-quality)
§State now).

**What could not be explained simply**, candidates for simplification (OPT-SIMPLIFY) and naming (NAMES-FIND):

* `requestExactFrame` asks one frame of *any* series: the optimal-quality series' on-demand steps call it too
  (`Controller.show`), so *exact* names both "asked, not filled" and "the exact series". Since renamed (NAMES-1):
  `requestFrame`, the wire's `request_frame`.
* *Lossy* in the code (`meta.lossy`, `showLossy`, `view.lossy()`) beside *Optimal quality* on the
  screen; the glossary retired *lossy series* as a name. Since renamed (NAMES-1): `showOptimal`, `view.optimal()`;
  the metadata key `lossy` stays, a format.
* The sentence above that *a lossy frame's own `exact` means its decode matched the encoder's reconstruction*
  describes a case the demo never shows: an optimal-quality series has no digests, so its frames are `unchecked`. Since
  corrected in place (DEMO-UX).
* Two indicators of quality on one screen, the label (top right) and the mark (top left), which disagree in words on
  every optimal-quality frame (*Optimal quality* beside *unchecked*); since resolved: FIX-1 dropped the mark beside a
  label, DEMO-UX made the label green.
* Two views, two want paths and two fill orders: under `page` the controller asks misses and the fill is every
  frame in index order; under `worker` the store sends misses and the first want, nearest first, replaces the fill.
* `viewer/viewer.js` held the check's, the lab's and the trace's code beside the product's (`check`, `deadline`,
  `mutate`, `lab.settle`, `trace`, `ledger`); since resolved: CLEAN-PRODUCT moved it to `lab/viewer/hooks.js`, the
  page hooks, which the page reaches only through the lab gate.
* The failed label reads *Lossless check failed · optimal quality shown* on screen, *Lossless check failed* in README
  §Demo.
* The stored form's dav1d route: each decoder worker tries WebCodecs once, on its first frame over 10 bits, before
  it remembers the refusal; that first frame's decode time includes the attempt (not measured), and the overlay
  shows the same refusal on every frame after it.

`DownloaderClient.connect(url, certHash, opts)` passes on only the keys `consumer.js` lists in `PRODUCT_KEYS` and
`LAB_KEYS`, each with its unit, and refuses any other by name (`docs/design/api-v0.md` §5). `opts.want` is the first want's
indices, sent in `start` so it does not wait for a round trip through the page. `lab/fill-at-start/` (removed; at `e0dd6d4fb`) prices it.
`DownloaderClient.join({ port, … })` takes a downloader the page already started and dialled (`View.dial`) and posts it nothing.

**Only the dial needs the URL.** `url` and `certHash` may each be a promise: the worker, the
decoders and the transport import start at once and the dial waits alone. The opening fill rides
the session URL as `?ask=fill:A-B` and is never asked for on the control stream, as is a re-dial's
remainder; the server always reads it (its `--opening-ask false` was removed on 2026-12-25; the client's `openingAsk: false`,
which asked it on the control stream, on 2026-12-01, last at `014822c5e`). `lab/page-open/README.md` §The first byte on a
fill prices both: the opening ask is **−1.13 round trips** to the first frame of a fill, 41 ms at a
40 ms link and 178 ms at 160; the promise is worth nothing measurable on that box.

**How many decoders.** `opts.decoders` defaults to `min(3, navigator.hardwareConcurrency || 3)`:
a third decoder helps on four cores and not on two ([`docs/ARCHITECTURE.md`](../docs/ARCHITECTURE.md)
§Resources); `downloader.test.mjs` pins it at two cores and eight. The warm-up frame `opts.warmup` was
removed on 2026-10-03 — it moved only per-frame waits, not the page's clock; the code is at tag
`archive/downloader-opts-2026-10-03` and its numbers in `docs/decode/README.md` §Warming the decoders.

**What a decoder worker costs.** 5.9 MB resident each, 5.7 MB of it the worker's own JS+WASM heap,
measured as the slope in the decoder count with the instrument calibrated against 32 MB of ballast
per worker — and 6.1 MB through this whole path, session included, with the page keeping every
frame ([`docs/decode/README.md`](../docs/decode/README.md) §What a decoder worker costs,
resident). The one decoder object `htj2k.js` reuses accounts for 0.81 MB of that and does not
grow with the series; each worker compiling its own module accounts for 0.3 MB. So neither is a
lever worth pulling, and a page where three of these cost tens of MB each is not paying for them.

**The wire buffer is a ring, not a frame's own.** `connect` sizes it —
`decoders × perDecoder + 2`, the frames that can be between the wire and a decoder, a size 2, 8 and 16
were measured against and nothing beat (the `opts.wireBuffers` override was removed on 2026-12-01) — and the session
hands frames out of it. `decoder.js` transfers `bytes`, the frame's view of its buffer,
back in its `done` or `failed` reply and this worker returns the buffer with `session.releaseWireBuffer`, after the cache's copy is taken,
so a fill's peak is the pool rather than the series: **−19.2 MB [−20.9…−16.0] of renderer peak on
an 87-frame 16-bit fill, 8 of 8 rounds**, −10.8 on the colour set, against a constant 3.1 MB the
pool retains and no movement in the fill's clock
([`docs/decode/README.md`](../docs/decode/README.md) §The wire buffer ring). A transport
connected without `wireBuffers` never retains, which is one buffer per frame — what a consumer that
hands nothing back gets anyway. An undecoded frame (`decode: false`) is transferred to the page and
never comes back, as before.

**A downloader serves one request for its life**, driven by `want` (the view) or `requestFrame` (the exact frame);
nothing cancels it. A refused *wanted* frame has no waiter, so it reaches the
consumer through `opts.onError({ frameIndex, reason, lost })` — a refused *asked* frame still
rejects its own promise, and a refusal in a run spares a frame an ask carries. [`ARCHITECTURE.md`](../docs/ARCHITECTURE.md) §The consumer.

**What a frame reports.** Beside the decoded `byteCount`, every frame message the decoder and the
downloader post carries `wireBytes` — the codestream length the frame's envelope declared, which is
what actually crossed the link. A consumer reporting traffic quotes that one: on a compressed frame
the decoded plane is several times larger, so `byteCount` would overstate the link by that factor.
It reaches the page as `frame.info.wireBytes`, the way `byteCount` does, on the decoded path and on
the undecoded one alike; nothing was renamed to make room for it.

**A frame that did not arrive whole is a failure, not a frame.** Two checks, both inside the worker
graph, so the page never sees a bad frame. On the wire, a uni stream that ends before the length its
own envelope declares names the frame it lost and refuses it
([`docs/CLIENTS.md`](../docs/CLIENTS.md) §A truncated frame is a failure). In the decoder, a
decoded buffer that is empty or shorter than the codestream's header declares is thrown, because one
decoder object is reused and an undecodable frame otherwise comes back carrying the **previous**
frame's pixels under the new index ([`docs/decode/README.md`](../docs/decode/README.md) §A frame
that did not decode). Either way the consumer gets `onError({ frameIndex, reason, lost })` for
a fill frame or a rejected promise for an asked one, so a fill that lost a frame cannot report
itself complete. A session that **dies** mid-fill is the third way to lose a frame: the transport
names every index the fill still owed, and — corrected 2026-09-22 — this worker resumes on that
list rather than failing the run, ~~and fails it only once the re-dials have run out~~ and never fails it for the
re-dials (*changed 2026-12-26*, §A session that dies is resumed). Neither check sees a codestream the server truncated *before* framing it; the
harness's per-frame `.sha256` is what sees that.

**A frame says whether it is exact.** Given the series' digests — `opts.digests`, the metadata's
`digests.frames` when its `algorithm` is `xxh3-64` ([`docs/FIXTURES.md`](../docs/FIXTURES.md) §Frame digests) —
each decoder worker hashes every frame it decodes before handing it on, and the frame carries
`info.exact`: `true` when its XXH3-64 matches, `"unchecked"` when the series or the frame has no digest.
A mismatch is decoded once more on another route (`info.route`: `htj2k` in a decoder object of its own,
`av1-webcodecs` ⇄ `av1-dav1d`; inside a group there is none) and is `true`
only if that matches, with `info.mismatchOn` naming the route that missed; otherwise `false`, its
`info.reason` naming both decodes. A frame is never asked again for it: the same bytes would come back.
A frame the downloader could not deliver (a refusal, a decoder that threw, a decoder lost `ATTEMPTS` times) or the
controller refused (a depth cut's frame at another depth) is **withheld** for the session: the store keeps it out of
every later want, a step onto it asks nothing, and in its place the canvas is cleared, never the previous slice's
picture (`view/controller.test.mjs`; RESULTS-BRIEF §8.1). A lost ask (~~the session gone and its re-dials failed, or~~ a
command's own re-dial after a closure failed, *corrected 2026-12-26*: an owed ask now outlasts the re-dials; the downloader's `failed` message marked `lost`) is asked once more first: the view wants it again;
lost a second time, it is withheld. The browser side of a withheld frame
(the painters' null frame, the page's `withheld` handler) has no browser test yet. The words for it on screen are
the `frame-integrity` decision page's; until then the status line names the failure and the mark and label are blank.
`stats().exact` counts frames per route as `{ true, false, unchecked }`. The hasher is xxHash's XXH3 with SIMD128
(`decode/xxh3.js`, built by `decode/wasm/build`), held to hash-wasm's digests by `decode/xxh3.test.mjs`; a
worker given digests that cannot load it fails its start. What it costs
and why it is on: [`docs/adr/exactness-in-production.md`](../docs/adr/exactness-in-production.md).

**A session that dies is resumed.** A path that goes away takes no byte with it that the records do
not already hold, so the worker treats a death as a resumption rather than a failure. Every
platform trigger — `online`/`offline` and `navigator.connection` `change` in the worker,
`visibilitychange`, `pageshow`, `freeze` and `resume` forwarded by `consumer.js` — re-reads one
clock: the last byte the transport delivered. **No byte for `stallMs` while frames are owed** and the
session is re-dialled, the wait doubling after each re-dial it caused, and exactly what the records
still owe is issued on the new one — the fill's remainder as a run and any outstanding ask again, with
nothing that arrived re-fetched and nothing re-decoded. A resume is the same request, so the page's waiters and records stay valid and the only thing it is
told is when each resume happened, as `telemetry()`'s `resumedAt` (`null`, with `arrivals`, once the client has closed). `survival: false` turns it off; an object overrides
`{ stallMs: 3000, redialMs: 1000, tries: 6, dialMs: 5000 }`, where the re-dials start `redialMs` apart until a frame arrives and go on
while anything is owed, refused or accepted and silent alike; a first dial the server did not answer goes on the same way until it opens, each failure told to the page as `unopened`; `tries` bounds only a refused series' first dial and an idle re-dial (*changed 2026-12-27*: every first dial; [`docs/transport/evidence/admission.md`](../docs/transport/evidence/admission.md) §2026-12-27) (*changed 2026-12-26*:
~~`tries` counts the re-dials since a frame last arrived, so sessions that are accepted and never deliver end in the owed frames
named~~, which lost a fill at a Wi-Fi gone silent, [`docs/ARCHITECTURE.md`](../docs/ARCHITECTURE.md) §Re-dial and re-issue). A dial whose `ready` has not settled by
`dialMs` is closed and counts as a failed try, the first dial included. Given `transportFile`, the transport file's
absolute URL (the viewer's), every dial after the first reads it again and dials the URL and hash it names, so an open
page follows a server restarted on a new certificate ([`docs/ARCHITECTURE.md`](../docs/ARCHITECTURE.md) §An open page
follows a server restart). Until 2026-09-24 a quiet fill started a probe ask
instead, which livelocked on a slow link. An ask keeps no timer in the consumer: the downloader
settles it, and the transports time a frame from the last byte, not from the ask.

**No client timer fails an ask whose bytes are still coming** (2026-10-07). The timers
that can end a frame are the stall above, `dialMs`, and each transport's 15 s per-ask waiter — no byte
on the session for 15 s, restarted by every byte (the consumer's close deadline and WebCodecs' 2 s flush
act on bytes already in hand). The waiter was the one that could fail an open session's ask outright:
once three silences had doubled `stallMs` past 15 s, it fired first and the ask failed with re-dials
left. **It is now silence like the stall's**: both WebTransport clients reject it as `FrameTimeoutError`
and the downloader resumes the ask on a new session, ~~failing it only when `tries` runs out~~ never failing it for the
re-dials (*changed 2026-12-26*; `downloader.test.mjs`; the contract clause names it; each mutation caught). Measured by the ask-deadline
measurement on the lossy-link total-time harness ([`lab/av1/delivery/total-time`](../lab/av1/delivery/total-time/README.md),
queue row ASKDEADLINE): the 10-bit
volume as HTJ2K, 4 frames filled then 8 asked one at a time, 20 Mbit and `lte-good` clean, 2 % and 5 %
loss, 1×, this downloader against the one before it and against `stallMs` 15 s, 10 rounds interleaved,
155 of 180 visits kept, **2 160/2 160 frames exact and 0 asks failed in every variant, before as after**. On
the clean links and iid loss nothing fires — no silence over 1 s, no resume, fill ×0.98–1.03 and ask
medians within 70 ms. On `lte-good`'s bursts the silences are real and the session lives through them:
up to 9.3 s with today's stall, 12.4 s with 15 s; 3 s re-dials 2–12 times a cell, and the ask tail (p95
12.8–13.8 s at 5 %) is the same either way. **A 15 s stall is not adopted**: it re-dials less but its
tail is longer (p95 19.5 s, max 54 s; Chromium itself drops two of those sessions at 6.6 s of silence),
within a spread where one burst is ten seconds. The fix changes nothing measured here; it removes the
one path by which a timer failed an ask the transport might still deliver.
[`docs/ARCHITECTURE.md`](../docs/ARCHITECTURE.md) has the states, the
reasons and what a cut costs today against built.

**No session is recycled.** The swap before WebKit's stall went with its byte trigger `recycleAtBytes` on 2026-12-25
and with its last arm, `networkChange: "recycle"`, on 2026-12-26: a network change now dials as a resume does
(`docs/transport/evidence/redial-after-a-drop.md` §6, `docs/ARCHITECTURE.md` §Recycling before the stall).

**A frame is transferred, not shared** — the default since 2026-12-03; `pixels: "shared"` is the lab's old arm.
Each decoder writes a frame into an `ArrayBuffer` and transfers it to the consumer, which holds
the only reference; the page stays cross-origin isolated either way. It exists to be measured
([`docs/client/evidence/transferred-buffer-per-frame.md`](../docs/client/evidence/transferred-buffer-per-frame.md)).

**Every decision is held by a test** (2026-10-07). A sweep of 76 mutants over
`downloader.js` and `consumer.js` — each branch, guard and threshold broken in turn, the node tests
and both browser rigs run against it — left 32 alive. Each of the 21 that were decisions no test
reached now has one that fails on its mutant (`dispatch-rig.ts` unless named; the recycle's two left with it, 2026-12-25 and 2026-12-26):

| decision | test | its mutant |
| --- | --- | --- |
| a frame to the least busy decoder | `aFrameGoesToTheLeastBusyDecoder` | the first decoder with room |
| a fill skips frames already recorded | `aFillOfFramesInHandAsksOnlyTheRest` | re-records them |
| a lost decoder fails the start only when none is left | `aDecoderLostBeforeTheDialDoesNotFailTheStart` | `lose()` reports every loss |
| a failed ask on a closed session resumes it | `anAskAloneOnAClosedSessionIsReasked` | the ask fails |
| silence condemns a session owing only an ask | `aSilentSessionOwingAnAskIsRedialled` | only a fill counts |
| ~~spent re-dials fail the owed asks too~~ owed frames and an owed ask outlast failing dials, `redialMs` apart (*changed 2026-12-26*) | `whatAFillOwesOutlastsFailingDials`, `anOwedAskOutlastsFailingDials`, `aSessionThatNeverDeliversIsRedialledUntilOneDoes` | the failure after `tries` restored, within a resume and across them; no wait between dials |
| ~~spent re-dials are given back~~ (*removed 2026-12-26*: no re-dial is spent while anything is owed) | ~~`theRedialsAreGivenBackOnceSpent`~~ | |
| an option passed as `undefined` keeps its default | `anUndefinedOptionKeepsItsDefault` | survival switched off |
| only a dial that never settles is retried at start | `aRefusedFirstDialFailsAtOnce` | a refusal is retried |
| a command waits for a resumption under way | `aCommandDuringAResumeDialsNoSessionOfItsOwn` | dials beside it |
| a second ask for one frame is refused | `aSecondAskForTheSameFrameIsRefused` | it replaces the first's waiter |
| `telemetry()`'s `resumedAt` | `aDeadSessionIsResumedNotReported` (`downloader.test.mjs`) | never recorded |
| `groupLength` a whole number ≥ 1; a page not cross-origin isolated starts | `consumer.test.mjs` | not checked; refused |

Four were dead code and are gone: `promote()`'s guard on a frame already asked and its `pump()` (a
frame waits in a queue only while no decoder can take it, and moving it frees none), the record's
generation (a cancel clears every record, so none outlives its request) and the consumer's
`decodeEnd` fallback for `lastChunkMs` (`lastByte` is set on every frame). Seven are left alive, each
for a reason: the `check` message and the visibility filter only matter when a frozen page's timers
fire late, which headless Chromium does not do; `close()` removing the page listeners and the two
`??=` on the closed reason change nothing observable; the wire buffer's release only moves memory
(the stand-in decoder returns no buffer, and the ring allocates when empty); and recycling's guard
against a resumption that finished first was a race the fake cannot order (gone with the recycle, 2026-12-26).

Its self-check (`lab/harness/index.html`) checks each decoded frame of the `decode_c512` series
against the fixture's `.sha256`; `lab/harness/cell.html` runs a lab cell over any series:

```bash
./server/scripts/gen_dev_cert.sh
cargo run --release -p series-server -- --port 4433 --series <series>.sbnd
python3 server/dev-server.py --port 8765
# then open http://127.0.0.1:8765/lab/harness/ in a cross-origin-isolated context
```

**Cross-origin isolation is the lab's**: its `wait` clock blocks on a `SharedArrayBuffer`, and its `pixels: "shared"`
makes frames of them (refused on a page not isolated). The product's pixels are an `ArrayBuffer` the decoder transfers,
and it runs without isolation ([`isolation-need.md`](../docs/client/evidence/isolation-need.md)). `dev-server.py` and `deploy/nginx` both send the headers.

**The transport is a seam.** `config.transport` is a module URL exporting `TransportSession`,
defaulting to `client/transport/ts/dist/session.js`. A third implementation plugs in there without
the downloader knowing ([`CLIENTS.md`](../docs/CLIENTS.md) §The seam) — and it is
how the contract suite drives the downloader: `client/contract/run_browser.sh downloader` (and
`downloader-wasm`, through the WASM client), run by the gate.
`config.decoderWorker` is the same seam for the decoder: `client/contract/run_browser.sh dispatch`
points it at a stalling stand-in to force the contention its ordering and dispatch-bound tests need.
`opts.port` is the downloader itself, a `Worker` its caller makes and hands over (`View.dial` in the viewer):
`lab/page-open/first-byte.html`'s boot rungs make it from a bundle or a blob (its relative URLs then resolve
nothing, so the page names `transport` and `decoderWorker`).

**Mutate it after any change to `decoder.js`.** Perturb one decoded sample and every `sha` line must
read `MISMATCH`; drop every fifth frame and the fill must report fewer than it asked for. Both were
run; a decode path whose ground-truth check does not fire is worth nothing.

## The viewer

`viewer/index.html` and `viewer/viewer.js`, served at `/` by `server/dev-server.py` and by the web image. How to run
it on a series: the root [`README.md`](../README.md) §The viewer on a DICOM series.

* **Opening.** The head's one script, `viewer/head.js` (the policy allows no inline script), fetches
  `/series/metadata` and preloads the codec's modules and WASM, and the hasher when the series
  has digests. The page preloads the TS client, `"ts"`, which a
  `/wt/dev-transport.json` without `client` means; the script fetches that file beside the metadata, and preloads the WASM
  client's files when it names `"wasm"`, any other name refused by name ([`docs/CLIENTS.md`](../docs/CLIENTS.md) §Choosing the client). The module dials at once, with the whole series as the opening fill, while the
  painter starts in parallel. The decoder manifest (`decode/wasm-glue.js`, one fetch a page), which the downloader's `start`
  carries and the dial follows, is preloaded by `index.html`, so it lands beside the first modules, not after
  `viewer.js` runs (a round trip off a direct open whose code is not cached, *measured* 2026-12-06:
  [`docs/client/evidence/manifest-preload.md`](../docs/client/evidence/manifest-preload.md)); an optimal-quality series'
  pair is fetched and checked while the session dials (*built 2026-11-24*, DIAL-BEFORE-PAIR; before it the dial waited
  for the pair's two fetches and then the manifest, one round trip each). On an HTTP/1.1 host, six requests at a time,
  `head.js` is the 18th: a preload placed before it moves it, and the metadata after it, a round trip later, so a new
  preload goes after it (*measured* 2026-12-11, VIEW-DK-BUILD-FIX-2: `view/presets.js` before it cost the first picture
  x1.056, +74 ms, on the relay's LTE form; after it, a tie; `lab/view-dk/opening/`).
* **The notice.** A browser not built on Chromium sees one line on top of the list and of the viewer: on a computer, that
  the viewer is made for Chrome, Edge and other Chromium browsers; on an iPhone or iPad, where every browser is WebKit,
  only that this device's browsers are not fully supported yet. An app's own web view, whose engine the app chooses, gets none: on iOS
  its agent has no `Safari/` (*measured*, the lab's iOS shell in the simulator's iOS 18.6 and 26.2; `lab/viewer-shell/channels/runs/`),
  and Android's WebView names Chrome. Its button hides it for good in that browser. On the viewer
  its height comes off the picture's top before the view is sized (`viewer/screen.js` `noticeOn`; the engine by
  `viewer/telemetry.js` `browserOf`, which takes an iPad asking for a computer's pages, a Mac with a touch screen, for iOS).
* **Data usage.** A setting on the series list, *data usage*, beside its other options, chooses one of four presets in
  order of data used: *on demand* (only the frame looked at), *nearby* (the default: the frames around the reader that
  fit in memory), *wider* (also ten seconds of the link further on, kept coded on the device) and *whole series* (every
  frame kept coded). It is chosen before a series opens, so nothing reloads, and an open viewer's preset never changes
  (moved off the viewer's bar 2026-12-18). The choice is kept by the browser, and every series opened after it runs
  under it; a host of one series has no list, so there the setting is `?preset=` alone. `?preset=<name>` overrides
  the kept choice; a link with `?fill=` or `?window=` is refused by name (*corrected 2026-12-22*: until then `?fill=0` and
  `?window=v0` were the lab scripts' aliases of on demand and wider, and a link without the alias's value opened the
  default). A choice saved under the names before 2026-12-16,
  *window* and *read-ahead*, opens the default. The view worker sees only the preset's two
  numbers, frames decoded and ms of the link kept ahead (`view/presets.js`; [`docs/client/evidence/ask-model.md`](../docs/client/evidence/ask-model.md) §14;
  *built 2026-12-11*, VIEW-DK-BUILD; `view/presets.test.mjs` holds each preset's asks to the release's under its old switch).
* **Several series.** `?series=<id>` opens one of the series a host serves by **series id**: the head fetches
  `/series/<id>/metadata` and `/wt/<id>/dev-transport.json` in place of the host's one series, so a page without
  `?series=` opens as before (*built 2026-12-03*, SEVERAL-SERIES). An id other
  than letters, digits, `_` and `-` is refused by name before anything is fetched; an id the host does not serve is
  refused with the path that answered 404. A host serves several with one `series-server --root`:
  `scripts/series-root.sh` lays each `<id>.sbnd` under it and writes each id's metadata and transport file, the latter
  naming that series' own session URL, which also keys its cache, so two series of one host keep their frames apart.
  An AV1 view's exact and level series are ids of the same host, so the pair needs no second server. Such a host opens
  on their list: its `/` without `?series=` shows one row a study, named by its exact series with its modality, frames
  and size, and a link for each way the host opens it, in words: each AV1 view of it (by its groups where there are
  several), the exact series and the resolution preview through `?delivery=` (§Deliveries); a level series is never a
  row, and any other id (a lone series, a view whose exact series is not served or would be refused as its pair) is a row
  of its own, its id the link (`viewer/list.html`, `/series/index.json`; *built 2026-12-03*, LIST-ONE-ROW). On a narrow
  screen a row is a block, its links buttons 40 px or more to touch, a long id wrapped within the screen. Above the rows, three checkboxes turn on `?strip=1`, `?telemetry=1` and
  `?overlay=1` (below) without typing them, the telemetry box only where the host keeps reports (`GET /visit-report` 204, asked as the
  rows are drawn): each link then carries what is on, the list's own address too, and so does
  the viewer's link back (`viewer/screen.js` `withExtras`). Once its rows are drawn, the list fetches the
  viewer's code and the decoders its series name at low priority, so that a first visit's click finds them in the HTTP
  cache ([`docs/client/evidence/list-preload.md`](../docs/client/evidence/list-preload.md)). The viewer
  under `?series=` shows a link back to the list; a host of one series opens it at `/`
  and shows none (Amendment 7 of `claude/work-ledger:docs/queue-2026-11-30.md`, *built 2026-12-03*,
  SEVERAL-SERIES-FIX). `server/dev-server.py --series-dir` and the web image (`EVERY_SERIES`,
  [`deploy/README.md`](../deploy/README.md) §Several series) serve them alike; `viewer/series-check.mjs`, run by the
  gate, opens two series of one host and one of another.
* **A dialling link.** Where the host's certificate is trusted (no hash in its transport file), the list's link to an AV1
  view carries the six fields the dial needs (`viewer/dial-link.js`): the page dials its own host before the metadata
  and the transport file land, and refuses the series by name if, once they land, the file's `wt_url` is not the URL
  it dialled or the metadata is not what the link said; any other link opens as above ([`docs/client/evidence/open-dial-first.md`](../docs/client/evidence/open-dial-first.md)).
* **Frames.** Decoded frames are kept in memory by index. Behind them the downloader keeps each frame's coded bytes
  once its decode did not fail, copied from the bytes its decoder hands back, so no copy is on the wait for the picture (`transport/cache.js`, *built 2026-12-01*,
  [`docs/client/evidence/cache-plan.md`](../docs/client/evidence/cache-plan.md) §11): a file a frame in OPFS, their
  XXH3-64 after them, memory where OPFS refuses; a frame it keeps is read and decoded again, never asked of the wire
  again, in this tab or a later one, and a kept copy that fails its XXH3 is dropped and asked once. Its key is the
  series' WebTransport URL, its identity the metadata's frame count, digests or `lossy`, and source fingerprint; a lab
  turns it off with `?opts={"cache":false}`. Past 256 MiB of decoded frames (counted in the
  series' frames, `view/controller.js`) the frame farthest from the current one leaves memory and is wanted again on
  return, from the cache; the fill asks only that window, nearest first, and a step asks only the frames entering it (*built 2026-11-23*; [`docs/client/evidence/what-a-view-asks-for.md`](../docs/client/evidence/what-a-view-asks-for.md) *M, the budget*). *Corrected 2026-11-22*, before that build: this said "past 256 MiB the frames on disk farthest from the current one leave memory" while `view/store.js`'s `FrameStore` took a `budget` no caller gave, so no frame left memory then. A step to a frame not yet here wants it ahead of the fill. With `?preset=on-demand`
  there is no fill, and each step wants its frame alone; a frame a replaced want had asked is kept when it comes
  (*corrected 2026-12-02*: until the one view, the page view asked each step's frame, the newest ask alone kept).
* **Where the frames are.** In the view worker (`view/view-worker.js`), the one view since 2026-12-02
  ([`docs/lines/client.md`](../docs/lines/client.md) §One view; a `?view=` link opens it, *corrected 2026-12-22*: refused by name until then). There
  `view/controller.js` holds the current frame and paints over `view/store.js`'s frames with the paint worker's code as
  a module; it tells the store its want and the store sends the downloader the misses. The decoders post to it, and
  the page (`view/view.js`) sends intents and hears `shown`, `progress` and `failed`, never a frame
  ([`docs/client/evidence/frame-store-owner.md`](../docs/client/evidence/frame-store-owner.md) §3, *Built*). The page
  starts the downloader and dials while the view worker boots, which it does before the metadata arrives; the cine
  runs on the view worker's own timer. The view's own decoded cache (`view/cache.js` and its three `?writer=`s) was
  removed 2026-12-01 for the downloader's; it is in history at `claude/eval-release` `709c3096`.
* **Exactness.** A frame whose `exact` is not `true` is marked on screen and counted, never shown as exact. A
  mismatched frame (`false`) is blocked, never painted, on every delivery: the slice clears, marked *NOT EXACT —
  <reason>, not shown*, and is not asked again in the session (`view/controller.js` `take`; decided 2026-11-14, built
  2026-12-05, [`docs/client/design.md`](../docs/client/design.md) §Rules). A lossy
  series adds its quality label and the lossless button (§Optimal quality, exact on request); the label then stands
  for an unchecked frame's mark, and only *NOT EXACT* is marked beside it.
* **The slice slider** (`viewer/slider.js`), upright along the canvas's right edge: a finger steps or jumps through
  the slices by its position (the choice and its sources: `claude/slice-touch:docs/reviews/slice-touch.md`). Moving it
  pauses cine; every slice shown otherwise moves it; a focused slider answers the stepping keys itself, so the page
  skips them. *Corrected 2026-12-03*: this said one finger on the picture stays window/level; it scrolls now (*Touch*).
* **Touch on the picture** (`viewer/touch.js`; touch only, a mouse and a pen drag as before), as RadiAnt's ("Drag
  one finger over image | Tool chosen in the toolbar (browsing series by default)"; Amendment 14 of
  `claude/work-ledger:docs/queue-2026-11-30.md`). Its rules:
  * **One finger scrolls the slices by the distance it moves**, never by where it is: 8 CSS px a slice for every
    series, Android's touch slop, the smallest move the platform takes for a scroll; down is the next slice, as
    Cornerstone3D's `StackScrollTool`. It stops at the first and last slice and never wraps; moving back turns at
    once. A finger landing pauses cine.
  * **Every slice on the way is shown in turn**, at most one a screen refresh (`requestAnimationFrame`), so the gesture
    itself never passes a slice and the picture may trail the hand. Lifting the finger ends the gesture: the slices the
    hand covered are still shown, then it stops, with no fling past them; a stroke begun before they are all shown adds
    to where the hand reached. Any other input that moves the slice meanwhile (the slider, a key, the wheel, cine)
    wins: the trail stops there. A cancelled touch stops where it stands.
  * **Two fingers pinch to zoom and drag to pan**, the picture's point under their midpoint staying under it. A second
    finger landing stops the first one's scroll where it stands; after a pinch, the finger left does nothing until
    every finger is up. A third finger is ignored.
  * **The finger button** (`#finger`, in the bar, its icon what a finger does now, shown only where `navigator.maxTouchPoints` is above 0) turns one
    finger into window and level (across window, down level, as a mouse drag) and back; it names what one finger
    does now. No three-finger gesture: several Android phones take one for a screenshot (not checked against an
    official source).
  * Decoding, the window, the store and what a fast scroll paints are as for any other step.
  Sources, the distance's reason and what a hand must check: [`docs/client/evidence/finger-scroll.md`](../docs/client/evidence/finger-scroll.md).
* **Full screen** (`viewer/fullscreen.js`; *built 2026-12-04*, FULL-SCREEN). The bar's four-corner control and the `f` key
  put the whole page in the browser's full screen (`requestFullscreen` on the document's element, `navigationUI:
  "hide"`) and take it out, only on the reader's press; the control follows the browser's state, so Escape, the back
  gesture or an iPad's swipe leave as it does, and in full screen Escape leaves without the reset. Hidden where
  `document.fullscreenEnabled` is false (Safari on an iPhone). Entering and leaving is a resize: the current frame is
  painted again at the new size and nothing is asked. The page is laid out with `viewport-fit=cover`: the overlays,
  the slider and the bar are moved in by `env(safe-area-inset-*)` and the picture kept inside the safe area, all 0 on a
  desktop. Sources, what an iPhone would take and what a hand must check:
  [`docs/client/evidence/full-screen.md`](../docs/client/evidence/full-screen.md).
* **A touch screen's page** (*built 2026-12-04*, option A of `claude/phone-screen:docs/design/phone-screen.md`). Chosen once at load where the
  primary pointer is coarse (`matchMedia("(pointer: coarse)")`, `body.tap`); a desktop, and a laptop with a touch screen, keep the bar below.
  * **The picture takes the screen** inside the safe area and never changes size because a control comes or goes.
  * **The bar is a translucent panel over the picture's bottom**, hidden at first, clear of the slider: the status line folded to one row,
    then the controls, each at least 40 px to touch: icons, the way back to the list first, *lossless* alone a word (no icon says it). **A tap on the picture shows it, the next hides it**, and it goes 5 s after it came or
    was last touched (`viewer/screen.js` `panelOn`). A **tap** (`viewer/touch.js`) is one finger, no second one while it was down, that
    never strayed 8 CSS px from where it landed (the largest distance, not the one at the lift), stepped no slice and lifted within
    400 ms; a scroll, down and back, a sideways swipe, a push past an end, a hold and a pinch are not, and leave the panel as it is. A tap
    in slice mode pauses cine, as any finger landing; in window mode it may nudge window and level by under 8 px. A tap presses
    nothing in the panel it brings up: the canvas cancels its `touchend`, so no click lands on the control now under the finger.
  * **Always over the picture**: the slice's number top left, `48 / 96`, marked `· …` while the slice under the hand is not yet the one
    painted; *NOT EXACT*, *no digest* and the level mark under it, `?telemetry=1` under them; the quality label top right; the slider. `?overlay=1`
    is bottom left, unseen while the panel is shown.
  * **No gesture zooms the page**: `touch-action: none` on the page, not the canvas alone; taps still press.
  * **The strip's line** (`?strip=1`) is fixed along the bottom edge, 8 px, its counts above it on as many 20 px lines as they wrap to
    (two at 320 px; spelled out, two up to 412 px): the picture ends over both, panel or not, and the panel lies above them
    (`--counts`, their height, set by `viewer.js`, so a second line covers neither); **the report's question** sits at a fixed
    place above where the panel shows, and waits unseen while the panel is shown, which can be taller.
  * Not built: the first visit's hint, "tap the picture for its controls"; a label over the picture while one finger moves window
    and level (the finger button, in the panel, says it).
* **The status line.** It shows the frame, the client, frames received, exact, not exact and *no digest*, the frames per route, the
  codec, the renderer (marked software when it is), the fill's time, and the last error by name. A tap
  (touch only; a mouse click does nothing) on it or on the quality label unfolds it whole, wrapped; the next folds it
  (`viewer/screen.js` `unfoldOnTap`). On a screen 600 CSS px wide or less the folded bar wraps: the status line a row of its own above the
  controls, which wrap below as they fit, and the picture, the strip's line, the slider and the report's question end where the bar starts
  (`--bar`, its height, set by `viewer.js` while folded; unfolded, the bar lies over the picture as before). A series with an exact one
  keeps the *lossless* button's place while the button is hidden (`body.paired`, set as the page starts, from the series' own
  metadata, whatever the pair's check later says), so neither passing a slice asked lossless nor the check settling moves the picture. Wider, the bar is one line as before. On a touch screen the bar is the panel above instead.
* **`?telemetry=1`**, off by default: telemetry for this visit, its live panel top left, its lines wrapped short of the slider (on a
  desktop the box is the same as unwrapped, the lines being shorter than the screen), and its report sent to the host with no
  question ([`docs/adr/telemetry-in-production.md`](../docs/adr/telemetry-in-production.md) §8: without the address a person's
  *Send* sends it, kept, and shows no panel); the bar's *telemetry* box only once the host answers that it keeps reports, and
  where it keeps none the panel alone, nothing sent after its answer (`viewer/telemetry-check.mjs`). Polled once a second while on (`view.telemetry()`, to the controller
  in the view worker). The window: how many frames lie decoded in a row ahead of the reader, in the reading direction,
  and how many behind (under *wider* the frames kept coded ahead are not in it: they are the cache's); the mean
  wire, decode (by kind: the view's frame, a level picture, an exact frame, each only once decoded) and paint times, a frame's wire time from its ask or from any frame's last byte,
  the later (stamped `wireMs` by the downloader); the network: the frames' coded bytes in over the last second (the
  downloader's `arrivals`, no envelope) as Mbit/s, *idle* when none came, and all of them so far as MB; and, where the
  browser keeps WebTransport counters (`getStats`: Firefox;
  Chromium 158 has none, so the panel leaves them out), the smoothed round trip and the packets lost **of those
  the client sent** (its asks and acknowledgements): the frames travel the other way, and their loss is the server's
  to count, which no wire message asks. The Network Information API's `rtt` is not shown: it read 100 ms on
  loopback, an estimate of no particular link. The panel's `title` holds the cache's two counts: the
  frames the downloader's cache took this visit (the consumer's `cached`) and those the controller got from it. The
  report also carries when every slice was first viewable and first exact, which the panel does not show (the owner,
  2026-12-04: no time that depends on how the reader moves is shown).
* **`?strip=1`**, off by default (its module not even loaded): the window live, a line at most 8 px tall between the picture and the bar (the
  picture gives it its room, so it covers none), a cell a frame (where more frames than two device pixels each, frames grouped evenly, a cell showing the state most of
  its frames are in, a tie the less ready), each in the readiest state true of it: **ready to show** (decoded, in the
  view's store, so it paints without a decode), **on this device** (the downloader's cache keeps its coded bytes),
  **on the way** (in the store's last want and not yet here), **not asked for**. Colour and height both say it,
  readier taller (2, 4, 6 and 8 px), so it reads without colour and in a screen shared at low quality; a white mark
  edged in black is the reader's place. The four counts, each frame counted once, sit in the bar, on a touch screen just above
  the line and always seen with it, in short words (*memory*, *cache*, *coming*, *not asked*); a pointer over the line or the counts shows them in full, and a tap on
  either unfolds the bar and spells them out, wrapped within the screen, the line moved above the unfolded bar. The states are the client's own:
  `controller.strip()` in the view worker reads the store, its owed misses (`store.owed`) and the consumer's `kept`,
  which the downloader tells at the open (what an earlier visit left), on each write (as the store took it) and on
  each drop. The page asks once a displayed frame (`requestAnimationFrame`), the next ask after the last answer, and
  redraws only on a change. Not counted as kept: a frame whose write to disk failed after the memory store too was
  full (it never shows kept, but the strip cannot see it leave); a frame withheld after a failed decode shows *not asked for*. The exact series of a pair is not on it. Works with
  `?preset=wider` and every `?delivery=` (a level series' level picture and whole are their frame's). Timed:
  `lab/window-strip/time.mjs` ([`docs/lines/client.md`](../docs/lines/client.md), *The window strip*).
* **Lab parameters.** `?opts=`, `?wt=`/`?hash=`, `?metadata=`, `?post=`, and `?origin=` let a lab harness drive the
  same page; `?opts=` may hand it other frame digests, never none (the frame check stays on). They load from `lab/viewer/levers.js`, which only the dev host serves: on the web image a link carrying
  any of them is refused, by name on the status line, before the page fetches, imports or dials anything.
  `viewer/crafted.mjs`, run by the gate, opens each on a host shaped like the image and fails if one is fetched or
  dialled, and on a host serving `lab/` shows `?wt=` and `?metadata=` honoured; it fails too if a transport file
  naming an unknown client is not refused by name with no WASM code fetched and nothing dialled. `?trace=sawtooth` steps the page
  on the lab's trace (`lab/viewer/trace.js`). `?post=` (with `?origin=`, and `?settle=` and `?after=`, refused without it) gives the
  page the total-time harness's protocol as two hooks, `started()` and `finished(result)`, which it calls only when
  present; the page watches for the fill's end only for that hook or `?check=`. `?check=` (with `?deadline=` and
  `?mutate=`) is a lab parameter too: the viewer check's modules, `lab/viewer/check-page.js` and `check-view.js`,
  load through `lab/viewer/hooks.js`, and the view worker imports the latter by the URL its `lab` setting names.
  `?check=cine` adds a 1.5 s cine to the check; `?cine=` is the lab's (N seconds after the fill, `lab/viewer/levers.js`).
  `?held=N` holds a memory window of N frames in place of the 256 MiB one, so a small window can be seen on any device (2026-12-24).
  `?series=`, `?fill=`, `?overlay=`, `?telemetry=` and `?client=` (`ts`, `wasm` or `ws`, the WebSocket; [`docs/CLIENTS.md`](../docs/CLIENTS.md)
  §Choosing the client) are the page's own.
* **Its policy.** The page and every script it loads carry a Content-Security-Policy ([`deploy/README.md`](../deploy/README.md)
  §What must be preserved exactly): scripts from the page's origin alone, connections to it and the transport.

**Its check**, `viewer/check.mjs`, takes a bundle (or `--url`, a host already running, whose `lab/` requests it answers
from the checkout, in Chromium alone, since no image serves `lab/`). It serves the bundle, opens
the page with `?check=1` in headless Chromium, or in a stock Firefox (`--engine firefox`, `FIREFOX_PATH`), and the
page itself runs the protocol after the fill: an ask of a delivered frame, then an ask of the last. With `--preset on-demand` it first steps the page itself: to the middle frame, the last and the middle again
at once, then to the last twice. `--preset NAME` opens it with `?preset=NAME`; with
`--tabs` (Chromium) it opens the page in one profile four times: a first tab, a second beside it, a reopen, and a
reopen after a byte of the middle frame's kept coded bytes is flipped. `--client wasm` names the WASM client in the transport file it serves; with `--url`, the one the host's file names.
With `--url … --restart CMD` it instead opens `?preset=on-demand`, runs CMD (which
restarts the host's server and prints its `transport=` line) after frame 0 is exact, and fails unless the next step
arrives exact with no error within 20 s (docs/ARCHITECTURE.md §An open page follows a server restart). It passes no lab parameter, so it runs the same against the web image: the result is
read off the page in Chromium and off Firefox's stdout (`devtools.console.stdout.content`). It fails:

* a fill that did not complete, or a frame lost or refused; on demand, a frame the page asked;
* any frame not exact;
* on demand, where it steps to the middle frame twice and then the last, at once, steps that did not keep both frames
  or sent other than one `want` for each;
* a decoder other than `--decoder`;
* a status line not naming `--client`, or that client's files not preloaded; from the static host's log, its files
  not fetched or, on a TS page, the WASM client's fetched (every page fetches TS's: the HTML preloads it);
* an HTJ2K page whose requests include AV1 code, from the static host's log;
* an AV1 page whose frames were not decoded as AV1;
* the first, middle and last frame's readback at zoom 1 differing from the painter's CPU reference by any byte, or the
  last's again under another window, or that one uploading the frame again;
* a step to a held frame that paints other than once or sends the downloader anything; a window change likewise, or
  one that uploads the frame;
* any pixel, `SharedArrayBuffer` or port reaching the page, or any message from the downloader;
* with `--tabs`, a first tab that reads a frame from an empty cache; any tab not complete and exact; a reopen that
  takes any frame off the wire or holds one not read from the cache; after the corruption, any frame but that one off
  the wire, or any readback off;
* with `--leave`, the server at one place an address: a reader's page left for another page, or its tab closed, and a
  page 1 s later, in a fresh profile, not filled within 15 s (docs/transport/evidence/admission.md §2026-12-22);
* with `--pair`, the same series in the other codec painting a different readback;
* with `--cine`, a cine that did not move;
* with `--phones`, on a touch screen at seven sizes (320, 360, 390, 412 and 430 CSS px wide, and two landscapes), the strip
  off and on: the panel a tap shows, a control in it off the screen, under 40 px to touch or over the slider, `frame N of M`
  cut, the picture's box changing as the panel shows and hides, the strip's line or the counts under the panel, a scroll or a
  pinch showing or hiding it; the lossless button changing the picture's height or seen while hidden, with the series link and
  `paired`; and full screen not entered and left by `f`, Escape and the browser's own way, or the slice changed by it;
* with `--strip`, also on a Pixel 7's screen, the strip's line moving from its place along the bottom edge as the panel
  shows or the counts unfold.

Headless Firefox has no WebGL: on a host without a display, run the check under `xvfb-run` with a software GL
(Mesa's llvmpipe), and it runs Firefox windowed. The run here used conda-forge's `firefox-157.0.1-hee9eb32_0` and
`mesalib-26.2.3-he59ec28_0` (SHA-256 `e94b9a63c490809eb615d0c18d1ae4e7d60a6f7756c7ec7b2a6b6a2032a26b53`), with
`LD_LIBRARY_PATH`, `__EGL_VENDOR_LIBRARY_DIRS` and `LIBGL_DRIVERS_PATH` pointing into that environment. The gate runs `viewer/run_check.sh`: a three-frame HTJ2K series of
the contract's frame, in Chromium, on each client once filled with `--cine` and once with `--preset on-demand`, under each view. It names as skipped the cross-codec arm and Firefox, which need the DICOM ingest's
bundles and a GL display. What it measured: `docs/ARCHITECTURE.md` §The viewer.
