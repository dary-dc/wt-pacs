# AV1 — a second lossless codec beside HTJ2K

The goal: a study can be served as lossless AV1 as well as lossless HTJ2K, the codec chosen
per series, and **every frame on screen is bit-exact with the source**, whichever codec carried it.
This file owns AV1's work: what is decided, what is open and the measurement that decides each. The
work itself is queued in [`queue.md`](queue.md); licences are in [`licensing.md`](licensing.md). The AV1 payload — what one stored entry
carries, in its plain and optimized representations — is [`payload-format.md`](payload-format.md), adopted
2026-10-04 and built end to end at `20c3674`.
What each target series is, per the DICOM standard and vendors' conformance statements: [`series.md`](series.md).
The bit split against the literature, and the alternatives above 12 bits: [`split-prior-art.md`](split-prior-art.md).
Whether frames are coded in groups (inter) or alone, the decision and its reasons: [`frame-groups.md`](frame-groups.md).
Lossless coding published 2023–2026, and what of it a browser can decode exactly: [`lossless-literature.md`](lossless-literature.md).
What binds a lossy, "visually lossless" picture of a frame, and what its quality may be measured against: [`visually-lossless.md`](visually-lossless.md).
Which metrics may claim a lossy view visually lossless, at which windows, and what still needs readers: [`vl-metrics.md`](vl-metrics.md).
An adversarial audit of the lossy quality results the optimal-quality design rests on: [`audit-quality.md`](audit-quality.md).
The two audits' corrections, by study branch: [`corrections.md`](corrections.md); their three pre-registered protocols: [`audit-protocols.md`](audit-protocols.md).

**Every ultrasound number in this file is provisional (the provenance audit, queue row DATAGUARD, 2026-10-08).** `us_liver`'s header says it
was coded lossily at 12.4:1 before it was archived, the breast cine are MPEG-4 Part 2 clips, and the stills a PNG
export whose history nothing records ([`FIXTURES.md`](../FIXTURES.md) §Provenance). Their numbers stand as
measured; they enter no bytes, time or inter verdict, and a verdict below that names the ultrasound holds for the
other series only.

## What it is

AOMedia's video codec, read here for its lossless mode: part of the normative decode process, so every
conforming decoder takes it, at most 12 bits a sample and unsigned in one stream, and a key frame decodes alone.
Here it is lossless only, one frame a payload, in this project's own format. The specifications read:
[`../codecs/README.md`](../codecs/README.md) §Specifications.

### Where AV1 stands

* **Exact wherever it is used.** Every coding, decoder and engine path here is checked against the encoder's input:
  libaom 3.15.1 with alt-ref off, dav1d-WASM, and WebCodecs at 8 and 10 bits (it refuses 12) — §Exactness and the
  decoders.
* **Bytes: under HTJ2K once the samples are represented for AV1** — the two low bits apart over 8 bits, JPEG 2000's
  reversible colour transform on RGB: 0.902–0.987 of HTJ2K's bytes on every series at G = 1 (the AV1-alone bytes measurement, queue row LLSIZE), k = 2
  0.939–0.956 on DBT at scale and 0.760–0.797 on two 10-bit volumes (the DBT-at-scale measurement, queue row DBTSCALE). Coded whole, as it codes out of
  the box, it is larger on most series — §Bytes.
* **Decode: slower on every frame.** WebCodecs takes 1.59–4.12× HTJ2K's time a frame where every stream is ≤ 10 bits,
  dav1d-WASM 5.4–11.6× (the decode-time and per-depth split measurements, queue rows SPEED, SPLITTIME) — §Decode time and memory.
* **Total time: decided by the clock.** AV1 fills first wherever the wire is slower than its decoder (0.89–0.98 of
  HTJ2K on five of seven series in Chromium and Firefox) and HTJ2K wherever a slow CPU meets a fast link (Firefox
  1.33–2.53 at 4× on 50 Mbit). By the whole-round total-time measurement's rule (queue row TOTAL4) — AV1 only where it fills first in both engines on every cell —
  no series qualifies, and ingest keeps HTJ2K — §Total time.
* **Frame groups: G = 1.** Inter coding does not pay on DBT (15 volumes, best +1.51 % on one, every other
  larger at every G > 1); cine and ABUS have no sound data — §Frame groups, [`frame-groups.md`](frame-groups.md) §1.
* **Preview: measured, not adopted.** Whether a lossy picture may come first is the owner's ruling — §Preview.
  **Corrected 2026-12-23:** the owner ruled on 2026-11-09 — the view is the lossy optimal-quality picture, the exact
  HTJ2K frame on request (§The owner's decisions); only the scalable (SVC) carrier stays out.

**Focus (owner, 2026-10-03): AV1 alone**, not combined with HTJ2K — that is what the coming real-time stack is expected to
use, and where the learning is.
**Corrected 2026-12-23:** superseded by the owner's 2026-11-09 decision, which combines them: the AV1 optimal-quality
view plus the exact HTJ2K frame on request (§The owner's decisions).

### Content

**What the verdicts rest on.** The synthetic sets add independent noise to every frame
(`lab/scripts/gen_frame_pnm.py`), so an inter-frame gain measured on them is not a claim about any
modality. The public series fetch (queue row DATA) brings public, freely licensed series fetched at run time (checksummed, never
committed); a size verdict names its content. They are a CT stack, an MR stack, an RGB ultrasound
cine, a 12-bit fluoroscopy run, a 16-bit cone-beam volume and, from the tomosynthesis measurement (queue row CONTENT), two breast
tomosynthesis volumes (12- and 10-bit), all CC BY ([`FIXTURES.md`](../FIXTURES.md) §AV1 data); no
open angiography run was found, re-checked by the tomosynthesis measurement.
Which closed verdicts rest on lossy-sourced, off-target or thinly sampled data, and what would settle the critical
ones, is [`FIXTURES.md`](../FIXTURES.md) §Provenance, *Every closed verdict against its data*.

## How we use it

**Built beside HTJ2K, not served by default:** ingest keeps HTJ2K for every series (§Total time, *Every change of the round, in Chromium and Firefox*).
Asked for, ingest writes AV1 payloads ([`payload-format.md`](payload-format.md)), and the client decodes them
through WebCodecs or dav1d-WASM behind `decoder.js`'s contract (§Exactness and the decoders).

### Decided

* **Bit-exact or nothing**: a codec, depth or decoder path that does not round-trip exactly is not
  used for that series. Ground truth is the encoder's input, never a decoder under test (as for
  HTJ2K, [`decode/README.md`](../decode/README.md) §Ground truth).
* **The codec belongs to the series**, carried in its metadata; the envelope stays opaque.
* **AV1 frames are this project's own format**: DICOM defines no AV1 transfer syntax, and the store
  is not DICOM ([`licensing.md`](licensing.md) §DICOM).
* **Everything here is MIT-compatible open source** ([`licensing.md`](licensing.md)); no code from
  any other viewer or private project enters this repository.

### What already does not care about the codec

| layer | what it carries | codec-specific today |
| --- | --- | --- |
| wire (`common/frame-envelope`, [`WIRE.md`](../WIRE.md)) | `[4B display_index][opaque bytes]` | nothing |
| store ([`FIXTURES.md`](../FIXTURES.md) §SBND) | a frame table, a metadata JSON, opaque frames | nothing; `pack-series` names its inputs `NNN.htj2k` |
| server | bytes by index | nothing |
| decoder (`client/decode/decoder.js`) | codestream in, `{pixels, width, bits, signed, range}` out | **all of it** (OpenJPH) |

So an intra-only AV1 frame — one that decodes alone — needs a codec tag in the series metadata, an
ingest step and a second decoder behind the same output contract. Nothing above the decoder changes,
and that contract is what a viewer integrating the downloader consumes, so it changes nothing there
either.

## Bytes

*Measured (the lossless-bytes measurement, queue row SIZE, libaom 3.15.1, every coding exact; [`lab/av1`](../../lab/av1/README.md) §SIZE):*
**inter coding does not pay on any real series here** (*outside the target series, §Frame groups, Scope; corrected by the AV1-alone bytes measurement, queue row LLSIZE: on the ultrasound it
does once the colour is transformed, below*), and coded whole, AV1 does not beat HTJ2K —
*corrected by the high-depth split measurement (queue row DEPTH, §Samples over 12 bits): coded as two streams, the two low bits apart, it does on every series
over 10 bits, 0.918–0.997; and by the AV1-alone bytes measurement: on every series, below*. Bytes over
HTJ2K's at the slowest preset, intra → whole series: fluoroscopy (12-bit, 2 frames/s) 1.024 → 1.027,
MR (11-bit, 3.5 mm) 1.034 → 1.062, ultrasound cine (RGB 8) 1.117 → 1.534; at a practical preset
1.04–1.75. The smallest G that collects most of the gain is **G = 1**: there is no gain to collect
(fluoroscopy's best group, G = 2, is 0.04 % under intra). Lossless JPEG XL, for reference, is
0.83–0.93 of HTJ2K. CT and the cone-beam set need 13 bits — the high-depth split measurement. Bytes therefore give G > 1
no reason; the content measured is three series, none of them a contrast angiography run.
*Tomosynthesis since (the tomosynthesis measurement, queue row CONTENT, [`lab/av1`](../../lab/av1/README.md) §SIZE): inter still did
not pay on two volumes, libaom, alt-ref off, two presets.* Two reconstructed volumes, 1 mm slices — the content where neighbours share most: the best
group is 1.2 % larger than intra on the 12-bit volume and 0.6 % smaller on the 10-bit one (1.8 % at
cpu6), against the fifth `adr-unit.md` §4 asks. Coded whole, AV1 is 1.043 of HTJ2K on the 12-bit
volume and **0.977 on the 10-bit one — the first series where AV1 coded whole is smaller**; split
top11+low, 0.943 and 0.946. *Confirmed at scale (the DBT-at-scale measurement, queue row DBTSCALE, fifteen whole volumes, three systems, `allintra` 7):
coded whole (k = 0) 1.054–1.083 on every 12-bit volume and 0.776–0.975 on every 10-bit one; split k = 2,
0.939–0.956, and 0.760 and 0.797 on two 10-bit volumes (§The split per depth).* Still no contrast angiography run: none is open.
*Tomosynthesis projections since (the projections measurement, queue row TAXO, [`lab/av1`](../../lab/av1/README.md) §SIZE): inter
does not pay there either* (outside the target series, §Frame groups, Scope). The raw views of two vendors' systems, 9 and 15 a series, 14 bits
stored: on top11+low the best group is 0.3 % under intra on one and 0.2–0.8 % over it on the other.
Split top12+low they are 0.952 and 0.923 of HTJ2K (§Samples over 12 bits). No breast ultrasound cine, automated breast
ultrasound or angiography run is reachable (§Open questions).
*AV1 alone under HTJ2K on every series (the AV1-alone bytes measurement, [`lab/av1/bytes/represented`](../../lab/av1/bytes/represented/README.md)).*
At G = 1, libaom 3.15.1 at its slowest preset, the first 2–8 frames of all nine series, every coding
exact: **0.902–0.987 of HTJ2K's bytes** once the samples are represented for AV1 — the two low bits
apart at every depth over 8 (fluoroscopy 1.027 → 0.942, 12-bit tomosynthesis 1.040 → 0.941, MR
1.013 → 0.977, 10-bit tomosynthesis 0.977 → 0.942) and JPEG 2000's reversible colour transform on
RGB (ultrasound 1.117 → 0.962; *confirmed on sound data by the native colour stills measurement (queue row RGBNATIVE): on 48 natively stored colour
ultrasound stills RCT is 0.54–0.66 of GBR's bytes and 0.65–0.94 of HTJ2K's, decoding in 0.65–0.90 of GBR's time,
2.1–2.9× HTJ2K's at 1×*, [`lab/av1/bytes/colour-transform`](../../lab/av1/bytes/colour-transform/README.md)), plus `--tune-content=screen --sb-size=64` for 0–1 %. libaom's other
controls, SVT-AV1 and YCoCg-R do not beat that. Decode (dav1d-WASM, n = 15 interleaved): the colour
transform 0.89–0.95× the lossless-bytes measurement's coding, the split +1–5 % on large frames and +16–23 % on 512² MR and
10-bit tomosynthesis — still 5–10× HTJ2K (the decode-time measurement, queue row SPEED). **Inter pays on the colour-transformed
ultrasound** (outside the target series and lossy-sourced, §Frame groups, Scope; *provisional, per the provenance audit (queue row DATAGUARD): a source coded
lossily at 12.4:1, whose repeated blocks an inter coder finds*): one keyframe in 8 frames, 0.850 of HTJ2K (GBR inter 1.355), decoding 0.81–0.83× GBR
intra; on grey it does not (0.942–1.006 against intra's 0.902–0.987).
*The breast family (the breast-family measurement, queue row BREAST, [`lab/av1/bytes/breast`](../../lab/av1/bytes/breast/README.md)): inter did not pay on
four DBT volumes at G = 8 and 16, and the one cine where it pays is a lossy recording.* Four DBT slice series from three reconstruction systems, 24–32
slices in position order, k = 2 split, every frame exact: G = 8 and 16 are 0.963–1.054 of intra's bytes at cpu0 and
0.998–1.050 at `good` 6 — the one gain over 2 % (a 10-bit volume at cpu0, 0.963) is a loss at `good` 6 — against
intra's 0.942–0.945 of HTJ2K (*intra confirmed at scale by the DBT-at-scale measurement: k = 2 0.939–0.956 of HTJ2K on 13 of 15 whole
volumes, 0.760–0.797 on two*). A breast ultrasound cine in RGB gains under 2 %. A grey one (CC BY 4.0, MPEG-4 at 512²)
halves: G = 16 is 0.53 of intra, 0.47 of HTJ2K, decoding in 0.56 of intra's time in dav1d-WASM — but only 30–47 %
of its samples change between frames, which is the source's lossy inter coding repeating blocks; a scanner's own
cine is not open here (§Open questions), so whether inter pays on one is not measured. No ABUS volume is open.

*What is left to cut (the low-stream measurement, queue row ENCX, [`lab/av1/bytes/low-stream`](../../lab/av1/bytes/low-stream/README.md)).* On the AV1-alone codings'
frames, every coding exact (358/358 codings, 7 100/7 100 frames in Chromium): **HTJ2K gains only
0.9–1.6 % from the same split, and only with its low bits deflated** (0.984–0.991, at 1.02–1.69× its
decode), so the AV1-alone codings' gain is AV1's — on the same split AV1 is 0.916–0.997 of HTJ2K. The low bits are
near noise: **deflated (`DecompressionStream`) they cost what AV1 codes them in, ±0.5 points, and the
frame decodes in 0.64–0.83× of the AV1-alone coding's time** (0.63–0.76× at 4×, dav1d-WASM, n = 10 interleaved).
**Three low bits apart beat two on the four series whose noise σ is ≥ 17**, 0.5–3.9 % (cone-beam
0.987 → 0.948), decoding in 0.59–0.78× — the AV1-alone bytes measurement tried three only at libaom's defaults. With the top
through WebCodecs where it is ≤ 10 bits (k = 3 brings CT and the cone-beam set there) a frame decodes
in **0.34–0.56× of the AV1-alone coding's time, 2.1–3.4× HTJ2K's**. Inter coding finds nothing predictable in the
noise (the low stream inter is 0–3.6 % larger), and libaom's remaining tools nothing (palette, already
on, is worth 4.5–9.2 %; the rest ±1 %). What that does to total time is arithmetic until the AV1-alone total-time measurement (queue row TOTAL2). *Measured since (the plain-control total-time measurement, queue row TOTAL3, §Total time): the deflated low bits and k = 3 cut a grey fill by 3 % at 4× on 50 Mbit and by 0–1 % elsewhere; the deflate alone at k = 2 costs 0.4 %.*

**JPEG XL, JPEG 2000 Part 1 and AV2** on the same frames: [`../codecs/`](../codecs/README.md), one doc a codec.

## Decode speed

### Decode time and memory

**Decode time, measured (the decode-time measurement, queue row SPEED, [`decode/README.md`](../decode/README.md) §Decode time against
HTJ2K):** the product's worker, the same 18 frames of three real series, 16 interleaved rounds, Node
and Chromium 141, 1× and 4×, every frame exact. dav1d-WASM takes **5.4–9.7× OpenJPH's time** a frame
— 70 against 9.8 ms on 12-bit fluoroscopy in Chromium, 26 against 4.9 on MR, 48 against 7.9 on RGB
ultrasound — slower in all 224 paired rounds, and dav1d itself is ~90 % of it. WebCodecs, on the one
series it decodes exactly (8-bit), is 1.55× faster than dav1d-WASM and still 4.1–4.2× OpenJPH. So
neither AV1 path wins on decode, and with its bytes (§Bytes) AV1 at G = 1 wins on nothing on this content:
by [`adr-unit.md`](adr-unit.md) §4's rule it does not earn its place. Whether AV1 work continues is
the owner's call; the high-depth split measurement's content (queue row DEPTH; CT, cone-beam) is not yet measured. Container figures, not a
phone's. *The high-depth split since (§Samples over 12 bits):* split into two streams, AV1 is 0.3–8 % under HTJ2K's bytes on the four
series over 10 bits (CT 0.918) — the one place it wins, set against a decode the decode-time measurement puts at
5–10× (a split's two streams decode natively in the time of one; not timed in WASM). *The top10+low WebCodecs measurement (queue row SPLIT10) since
(§Samples over 12 bits):* timed in Chromium, top11+low through dav1d-WASM is 5.7–8.2× OpenJPH and top10+low through
WebCodecs 2.6–3.9×. *The WebKit and Firefox decode measurement (queue row XBROWSER) since:* in Firefox 157 and WebKitGTK 2.52 the
client's choice of WebCodecs fails every frame of every series that says `depth` ≤ 10 (Firefox
refuses monochrome AV1 and returns 4:4:4 as 8-bit `BGRX`; WebKitGTK's GStreamer decodes no AV1
here; *dated 2026-11-14:* those are the versions measured, and the engines' sources read since on 2026-11-07 name
the GStreamer failure fixed as WebKit bug 327481 and Firefox's 8-bit `BGRX` still open as bug 1969762:
[`../client/evidence/browser-av1-profile-support.md`](../client/evidence/browser-av1-profile-support.md); sources read on
2026-11-10 add that from Firefox 160 (bug 2071132) a frame returned as CPU planes reports `I420P10`/`I420P12`, not run:
[`../client/evidence/browser-decode-routes.md`](../client/evidence/browser-decode-routes.md)), with no fallback to dav1d-WASM (*since the unified AV1 branch (queue row UNIFY) there is one, and a per-layout probe; not re-run
in those engines*); dav1d-WASM and OpenJPH are exact in all three engines, at
4–10× apart as in Chromium ([`decode/README.md`](../decode/README.md) §AV1 in WebKit and Firefox).

*Cutting the decode (the decode-settings measurement, queue row DECSPEED, [`lab/av1/decode/settings`](../../lab/av1/decode/settings/README.md)): tiles
and threads cut a frame's latency, not a fill's.* A lossless frame's decode is 66–84 % entropy
decoding (a profile of dav1d-WASM), serial within a tile. No encoder setting cuts it by more than
10 %: presets, 64² superblocks, and every optional intra tool off, at +6–72 % bytes. dav1d's threads
do nothing without tiles. With 4 tile columns (+0.1–0.4 % bytes) and 3 threads, one frame decodes in
0.37–0.44 of its time: 29 against 76 ms on the fluoroscopy at 1×, 116 against 314 at 4×. That is
still 2.6–2.9× HTJ2K's. Through the fill at 50 Mbit, 12 rounds, 487 of 504 visits kept and all 24 528
frames exact, the gain goes away at 4×. Here 4× is three slowed cores for the whole browser, as a
phone has, which is stricter than the fill-decode measurement's (queue row FILL) quarter-core per thread. Seven variants ran: today's
3 decoders; 6 decoders; and the tiled frames on 1 decoder × 3 threads, 2 × 2, 3 × 2 and 3 × 3. They
end within −3 to +4 % of each other on the fluoroscopy and ultrasound, and the oversubscribed variants
are worst on the MR (+11–15 %). The cores are the clock, and threads only move the same work between
them. **The best combination is 1 decoder × 3 threads on 4-tile frames**: 1.83×, 1.81× and 2.39× HTJ2K's
fill at 4× (3.21, 3.60, 7.62 s against 1.75, 1.99, 3.18), against today's 1.82×, 1.86× and 2.32×.
At 1× it ends 20–40 ms sooner. What it buys is an ask's single frame at 0.37–0.44 of
the time; a fill's total stays where the decoder's CPU work puts it. Containers, not phones.

**Memory and first use (the memory and first-use measurement, queue row FOOTPRINT, [`lab/av1/decode/memory`](../../lab/av1/decode/memory/README.md)):** the
product's worker in headless Chromium 141, the largest frames here (14-bit projections, 4.92 M samples,
split two low bits apart; RGB ultrasound as the reversible colour transform), every frame exact
(13 440/13 440). **A dav1d-WASM worker costs 31.6 MB resident [31.2–32.2] on the projections against
24.6 [24.4–25.0] for HTJ2K's adopted wrapper (26.1 the package), and 7.6 against 7.1 on the
ultrasound** — the renderer's RSS slope over 1, 2 and 4 workers, 6 rounds. Its WebAssembly heap is
19.7 MB after one projection and 34.8 MB by the series' end (16.4 on the ultrasound; HTJ2K's 28.3 and
6.0), not a byte more over a second pass, and never returned: linear memory does not shrink. A
WebCodecs worker holds 5–10 MB settled but peaks at 58 (projections) and 32 MB (ultrasound) a worker
over 1 → 4 workers (88 and 76 over 1 → 2), outside its heap. **First use is HTJ2K's:** a fresh AV1 worker is ready in 28–39 ms at 1× and 84–93
at 4× (HTJ2K 30–41, 96–115), and init plus frame 0's excess over the next frames is 65–97 ms at 1×
and 200–280 at 4× against HTJ2K's 45–82 and 164–225 — 12 rounds, cold and twice cached; the cache
takes 5–11 ms off init at 1× and nothing off the frame. On a phone that is ~28 MB more for four workers on
the largest frames and a first frame about as late as HTJ2K's, both small beside the decode itself
(645 against 67 ms a projection at 1×). Desktop figures; a phone's memory is these bytes, its time is
not.

## Total time

### What decoding costs a fill

*[`lab/av1/delivery/fill`](../../lab/av1/delivery/fill/README.md), queue row FILL.*

*What G = 1 costs an ask (the decode-time measurement's times × the lossless-bytes measurement's bytes, queue rows SPEED and SIZE; arithmetic, not measured).* An ask is
one frame either way: AV1 adds 2–12 % of a frame's bytes and **20–260 ms of decoding** in Chromium
at 1×–4× (fluoroscopy 9.8 → 70 ms at 1×, 35 → 291 ms at 4×).

*What it costs a fill, measured (the fill-decode measurement, [`lab/av1/delivery/fill`](../../lab/av1/delivery/fill/README.md)).* Each
series whole through the downloader with today's three decoders, the real server behind the relay
(40 ms round trip), headless Chromium 141 at 1× and 4×; 40 rounds at 20 Mbit/s and 16 at 50,
Williams-ordered, `VOID` visits dropped (230 of 784), n = 12–30 a cell; **40 544 of 40 544 frames
exact**. Seconds from the fill's issue to the last frame's pixels on the page, medians (every cell's
range within 7 %), and in brackets the ms of decoding left after the last byte arrived:

| series | link | HTJ2K 1× | AV1 1× | HTJ2K 4× | AV1 4× |
| --- | --- | --: | --: | --: | --: |
| fluoroscopy, 18 × 768², 12-bit | 20 Mbit | 3.93 (10) | 4.07 (66) | 3.95 (34) | 4.28 (274) |
| | 50 Mbit | 1.72 (10) | 1.82 (72) | 1.75 (38) | **2.36 (604)** |
| MR, 58 × 512², 11 bits | 20 Mbit | 4.56 (5) | 4.72 (25) | 4.57 (16) | 4.79 (94) |
| | 50 Mbit | 1.97 (6) | 2.06 (24) | 1.99 (20) | **2.53 (503)** |
| ultrasound, 70 × 760×421, RGB 8 | 20 Mbit | 7.49 (9) | 8.38 (45) | 7.51 (32) | 8.52 (182) |
| | 50 Mbit | 3.15 (10) | 3.53 (44) | 3.17 (34) | **5.34 (1 854)** |

AV1 is slower in all 174 round-paired fills. **At 1× both codecs fill at the wire's pace**: AV1's
decoding ends 24–72 ms after its last byte, and what it costs is its extra bytes, +86 to +895 ms
(+4–12 %). **At 4× on the 50 Mbit link AV1 is the fill's clock on every series and HTJ2K on none**:
0.5–1.9 s of decoding after the last byte against HTJ2K's 20–38 ms, the fill +27 % (MR), +35 %
(fluoroscopy) and +68 % (ultrasound) over HTJ2K's; at 20 Mbit its decoders fall 94–274 ms behind.
That is the verdict the arithmetic gave, but its sizes were optimistic: it set the decoders' total
time against the wire's (0.2–1.4 s apart) as if every decode overlapped a frame still arriving.
WebCodecs on the ultrasound, its one exact series, keeps up — 3.60 s (116) at 4× and 50 Mbit, 8.45
(115) at 20; 3.52 (38) and 8.37 (36) at 1× — so there its fill is AV1's bytes alone. A container's
4 cores, the browser on 3 of them and the relay alone on the fourth; not a phone.

### Every exact form, five links

*[`lab/av1/delivery/total-time`](../../lab/av1/delivery/total-time/README.md), queue row TOTAL.*

The measure that decided against AV1 before, now with every form this queue made exact. Each variant
fills a whole series through the downloader against the real server behind the relay. The browser
is headless Chromium 141 at 1× and 4×, with three decoders. Links are fixed 5/20/50 Mbit/s and
the LTE trace and Wi-Fi steps of the phone-like link profiles ([`transport-conclusions.md`](../transport/transport-conclusions.md) §1, cloud queue PROF), without their competing flow and outage. 14 rounds ran in a
Williams order (more where `VOID` drops left a cell short), n = 10–16 a cell, and 135 of 2 257
visits were dropped. **70 022/70 022 frames were exact against the source**; the 2 520 preview
frames matched native dav1d. Each HTJ2K cell gives the median seconds to every frame on the page.
Each AV1 cell gives the median of round-paired ratios to HTJ2K, at 1× · 4×. In brackets, each
variant's bytes over HTJ2K's:

| series | variant | 5 Mbit | 20 Mbit | 50 Mbit | LTE | Wi-Fi |
| --- | --- | --- | --- | --- | --- | --- |
| fluoroscopy 18 × 768², 12-bit | HTJ2K, s | 15.2 · 15.2 | 3.93 · 3.97 | 1.73 · 1.76 | 3.43 · 3.42 | 5.85 · 5.59 |
| | AV1 intra, dav1d (1.024) | 1.03 · 1.04 | 1.04 · 1.10 | 1.07 · 1.74 | 1.04 · 1.22 | 1.04 · 1.08 |
| | top11+low, dav1d (0.946) | **0.95 · 0.97** | **0.97** · 1.03 | 1.00 · 1.74 | 0.98 · 1.17 | **0.96** · 1.01 |
| | top10+low, WebCodecs (0.999) | 1.00 · 1.01 | 1.01 · 1.03 | 1.02 · 1.10 | 1.01 · 1.03 | 1.00 · 1.02 |
| | preview, lossy, G = 8 (0.008) | 0.03 · 0.08 | 0.11 · 0.29 | 0.26 · 0.64 | 0.14 · 0.35 | 0.08 · 0.21 |
| tomosynthesis 29 × 614×1359, 12-bit | HTJ2K, s | 23.7 · 23.7 | 6.05 · 6.10 | 2.58 · 2.63 | 4.96 · 4.92 | 10.1 · 9.44 |
| | AV1 intra, dav1d (1.043) | 1.05 · 1.05 | 1.05 · 1.09 | 1.07 · 1.78 | 1.04 · 1.15 | 1.02 · 1.09 |
| | top11+low, dav1d (0.942) | **0.95 · 0.96** | **0.95** · 0.99 | 0.97 · 1.77 | 0.97 · 1.09 | **0.95** · 0.98 |
| | top10+low, WebCodecs (0.990) | 0.99 · 0.99 | 0.99 · 1.00 | 1.00 · 1.13 | 1.00 · 1.01 | 0.98 · 0.99 |
| tomosynthesis 24 × 678×1727, 10-bit | HTJ2K, s | 22.3 · 22.4 | 5.72 · 5.79 | 2.45 · 2.52 | 4.73 · 4.80 | 9.39 · 8.84 |
| | AV1 intra, dav1d (0.977) | 0.98 · 0.99 | 0.99 · 1.03 | 1.01 · 1.78 | 0.99 · 1.13 | 0.96 · 1.05 |
| | AV1 intra, WebCodecs (0.977) | 0.98 · 0.99 | 0.99 · 1.01 | 1.00 · 1.36 | 0.99 · 1.02 | 0.98 · 1.01 |
| | one group, dav1d (0.971) | **0.97 · 0.98** | 0.98 · 1.79 | 1.13 · 4.10 | 0.99 · 2.18 | 0.98 · 1.24 |
| ultrasound 70 × 760×421, RGB 8 | HTJ2K, s | 29.4 · 29.5 | 7.49 · 7.52 | 3.15 · 3.19 | 5.81 · 5.80 | 12.5 · 13.2 |
| | AV1 intra, dav1d (1.117) | 1.12 · 1.12 | 1.12 · 1.14 | 1.13 · 2.22 | 1.11 · 1.35 | 1.10 · 1.13 |
| | AV1 intra, WebCodecs (1.117) | 1.12 · 1.12 | 1.12 · 1.13 | 1.12 · 1.38 | 1.11 · 1.12 | 1.14 · 1.13 |

* **Where the link is the clock, bytes decide.** At 1× and on every link at 5 Mbit, each variant's
  total follows its bytes. On the 12-bit series top11+low is 0–5 % under HTJ2K. The 10-bit
  tomosynthesis coded whole is within 1 % of it or up to 4 % under. The ultrasound
  loses 10–14 % everywhere, which is its bytes.
* **Where the CPU is the clock, HTJ2K wins.** At 4× on 50 Mbit every intra dav1d-WASM variant
  takes 1.74–2.22× HTJ2K's time, and WebCodecs takes 1.10–1.38×. At 4× on LTE dav1d-WASM takes
  1.09–1.35×. A whole series as one group puts it on one decoder. That group needs 10.3–10.8 s at
  4× on every link of 20 Mbit or more, against HTJ2K's 2.5–8.8 s.
* **The first frame is HTJ2K's on every cell**, by 55–160 ms at 1× and by 290–470 ms at 4× through
  dav1d-WASM. Through WebCodecs the gap is 5–70 ms at 1× and 70–210 ms at 4×.
* **The preview makes the fluoroscopy playable in 0.45 s at 1× and 1.1–1.2 s at 4× on any link**,
  against 1.7–15 s for every exact frame. Its first picture arrives in 0.11–0.29 s. At 4× the
  preview's own decode through dav1d-WASM is its clock. This variant fills the preview only, and the
  exact frames would follow it by its 0.8 % of the bytes (the lossy-preview measurement, queue row PREVIEW).
* **Saturation.** At 4× on 50 Mbit, AV1's decode on the browser's three cores is the fill's clock;
  HTJ2K's is not on any cell. Nothing is claimed about a phone. The Wi-Fi cells spread ±20 %
  between rounds, because the trace's steps fall at a different point in each fill; the paired
  ratios still hold.

**Verdict per series.** On the 12-bit fluoroscopy and tomosynthesis, **top11+low wins at 1× on
every link (0.95–0.98)**, except a tie on the fluoroscopy at 50 Mbit. At 4× it wins on 5 Mbit
(0.96–0.97) and is within 3 % on 20 Mbit and Wi-Fi. HTJ2K wins at 4× on LTE and 50 Mbit. top10+low through WebCodecs never loses by more than 3 % short of 4× on 50 Mbit,
where it loses 10–13 %. On the 10-bit tomosynthesis, AV1 intra through WebCodecs ties or wins
everywhere but 4× on 50 Mbit (1.36). One group gains 1 % at 5 Mbit and loses up to 4.1× at 4×. **The RGB
ultrasound is HTJ2K's on every cell** (*provisional, per the provenance audit (queue row DATAGUARD): a lossy-sourced set*). So the measure that decided before now splits by the
clock: AV1's lossless forms win by their bytes wherever the wire is slower than the decoder. They
lose wherever a slow CPU meets a fast link, and WebCodecs halves that loss.

*Replicated (the claim's holder, 2026-10-04):* a second container ran the same harness from scratch
for 10 rounds on the scalable-payload decoder's 623 146 B dav1d-WASM build (queue row SVCDEC): 1 441 of 1 600 visits kept, n = 5–10 a cell,
**51 200/51 200 frames exact**. Every verdict above holds. Wherever the wire is the clock, the
round-paired ratios match the table within 0.03 (Wi-Fi within 0.07). Wherever the CPU is the clock,
AV1's loss was smaller here: at 4× on 50 Mbit, dav1d-WASM intra took 1.40–1.75× HTJ2K's time
(table: 1.74–2.22), top11+low 1.45–1.46× (1.74–1.77), WebCodecs 1.17× (1.36–1.38) and top10+low
1.02–1.05× (1.10–1.13). At 4× on LTE dav1d-WASM took 1.03–1.13× (1.13–1.35), and one group took
7.7–7.9 s (10.3–10.8). The preview was playable in 0.34–0.39 s at 1× and 0.83–0.86 s at 4×. So a
decode-bound cell moves by 15–25 % between two containers and builds, and those were not
interleaved; only the ranking is claimed, not the size of the loss.

### The AV1-alone codings, by total time

*[`lab/av1/delivery/total-time`](../../lab/av1/delivery/total-time/README.md), queue row TOTAL2.*

The same harness on the fixed links (5/20/50 Mbit/s, 40 ms), 1× and 4×, the variants interleaved, with
the AV1-alone bytes measurement's best coding of each series (queue row LLSIZE): the two low bits apart on grey (`--tune-content=screen
--sb-size=64`; top 10 bits on the 12-bit series, 8 on the 10-bit one, so every stream is ≤ 10 bits)
through dav1d-WASM and through WebCodecs; on the ultrasound JPEG 2000's reversible colour transform,
intra through both and in groups of 8 through WebCodecs. 12 rounds and top-ups where `VOID` drops
left a cell short: 932 of 1 022 visits kept, n = 10–15 a cell, **38 744/38 744 frames exact**. The
client undoes the transform as `rct` (`adr-unit.md` §2, the dispatch variant checks it). Cells as in the
table above, in brackets bytes over HTJ2K's on the whole series:

| series | variant | 5 Mbit | 20 Mbit | 50 Mbit |
| --- | --- | --- | --- | --- |
| fluoroscopy, 12-bit | HTJ2K, s | 15.2 · 15.2 | 3.93 · 3.96 | 1.73 · 1.75 |
| | top10+low2, dav1d (0.943) | 0.95 · 0.96 | 0.96 · 1.01 | 0.99 · 1.43 |
| | top10+low2, WebCodecs (0.943) | **0.95 · 0.95** | **0.95 · 0.97** | **0.97** · 1.02 |
| tomosynthesis, 12-bit | HTJ2K, s | 23.7 · 23.7 | 6.05 · 6.09 | 2.58 · 2.61 |
| | top10+low2, dav1d (0.942) | 0.94 · 0.95 | 0.95 · 0.99 | 0.97 · 1.48 |
| | top10+low2, WebCodecs (0.942) | **0.94 · 0.95** | **0.95 · 0.96** | **0.96 · 0.99** |
| tomosynthesis, 10-bit | HTJ2K, s | 22.3 · 22.4 | 5.71 · 5.76 | 2.44 · 2.49 |
| | top8+low2, dav1d (0.944) | 0.95 · 0.96 | 0.96 · 1.00 | 0.98 · 1.62 |
| | top8+low2, WebCodecs (0.944) | **0.95 · 0.95** | **0.95 · 0.96** | **0.96 · 0.99** |
| ultrasound, RGB 8 | HTJ2K, s | 29.4 · 29.5 | 7.49 · 7.51 | 3.15 · 3.17 |
| | RCT intra, dav1d (0.958) | 0.96 · 0.96 | 0.96 · 0.98 | 0.97 · 1.43 |
| | RCT intra, WebCodecs (0.958) | 0.96 · 0.96 | 0.96 · 0.97 | 0.97 · 1.06 |
| | RCT G = 8, WebCodecs (0.948) | **0.95 · 0.95** | **0.95 · 0.97** | **0.96** · 1.16 |

* **AV1 through WebCodecs fills first on 22 of 24 cells** (series × link × CPU). Its two losses are both at 4× on
  50 Mbit: the fluoroscopy at 1.02 (slower in 12/12 rounds) and the ultrasound at 1.06 (RCT intra)
  and 1.16 (G = 8, its group on one decoder). It ties there on both tomosynthesis volumes (0.99,
  slower in 2–3 of 10). Elsewhere it is 3–6 % under HTJ2K, which is its bytes.
* **Through dav1d-WASM the same frames lose wherever the CPU is the clock:** 1.43–1.62 at 4× on
  50 Mbit, 0.98–1.01 at 4× on 20 Mbit. It wins at 1× on every link and at 4× on 5 Mbit.
* **The ultrasound turns over** (*provisional, per the provenance audit (queue row DATAGUARD): a lossy-sourced set, on both sides of the turn*). The five-link total-time measurement (queue row TOTAL) found it HTJ2K's on every cell (1.11–1.14 at 1×). With
  the transform it is AV1's on every cell but 4× on 50 Mbit. Groups of 8 over all 70 frames are
  0.948 of HTJ2K's bytes, not the AV1-alone bytes measurement's 0.850 on its first 8, so they gain 1 % over intra and
  cost more than that at 4×.
* **First frame.** Through WebCodecs it is within −38 to +17 ms of HTJ2K's at 1× and 2–88 ms behind
  at 4×; through dav1d-WASM 37–104 ms behind at 1× and 210–409 ms at 4×.
* **Saturation** as in the five-link total-time measurement: at 4× on 50 Mbit the decode on three cores is the clock. Nothing
  is claimed about a phone or about the LTE and Wi-Fi profiles, which this measurement did not run.

**Verdict.** Against the five-link total-time measurement's ranking, where HTJ2K won every cell where the CPU was the clock and
every ultrasound cell, **the AV1-alone codings through WebCodecs fill first on every series and every
cell measured but two, both at 4× on 50 Mbit, where the better of them loses by 2–6 %**. The split now opens
WebCodecs on the 12-bit series (top10+low2 at 0.943, against the five-link total-time measurement's top10+low3 at 0.999), so
the bytes and the faster decoder no longer trade. dav1d-WASM keeps the same bytes and keeps losing
40–60 % to HTJ2K where a slow CPU meets a fast link. *Provisional on the ultrasound (per the provenance audit): on the three
sound series the verdict stands, with one loss at 4× on 50 Mbit (the fluoroscopy, 1.02).*

### The plain control and the low-stream changes, by total time

*[`lab/av1/delivery/total-time`](../../lab/av1/delivery/total-time/README.md), queue row TOTAL3.*

The same harness and links as the AV1-alone total-time measurement (queue row TOTAL2), four variants a series: HTJ2K; [`payload-format.md`](payload-format.md)'s
**plain** representation (the samples direct, RGB as G, B, R; WebCodecs where ≤ 10 bits, else
dav1d-WASM); its **optimized** one as adopted (the AV1-alone total-time measurement's top+low2 and RCT through WebCodecs); and
the optimized one with the low-stream measurement's changes (queue row ENCX), **x36** — the low bits packed and raw-deflated, inflated by
`DecompressionStream`, and k = 3 on the two series whose noise σ ≥ 17 (fluoroscopy, 12-bit
tomosynthesis; k = 2 on the 10-bit volume), the top through WebCodecs. x36 is decoded by a lab worker
merging through the product's `av1-frame.js`, not by the product. The ultrasound has no x36: the low-stream
changes are the grey split's. Plain is libaom cpu0, not the format's fastest preset within 2 % of it.
13 rounds Williams-ordered, 1 026 of 1 170 visits kept (144 `VOID`, more in the later rounds and spread
evenly over the variants), n = 5–13 a cell, **38 532/38 532 frames exact**. Every fill ÷ HTJ2K's, the
median of round-paired ratios, 1× · 4×; in brackets bytes over HTJ2K's on the whole series:

| series | variant | 5 Mbit | 20 Mbit | 50 Mbit |
| --- | --- | --- | --- | --- |
| fluoroscopy, 12-bit | HTJ2K, s | 15.2 · 15.2 | 3.93 · 3.96 | 1.73 · 1.75 |
| | plain, dav1d (1.024) | 1.03 · 1.04 | 1.04 · 1.09 | 1.06 · 1.61 |
| | optimized (0.943) | 0.95 · 0.95 | 0.95 · 0.97 | 0.97 · 1.02 |
| | x36, k = 3 (0.938) | **0.94 · 0.94** | **0.95 · 0.96** | **0.96 · 1.00** |
| tomosynthesis, 12-bit | HTJ2K, s | 23.7 · 23.7 | 6.05 · 6.09 | 2.58 · 2.62 |
| | plain, dav1d (1.043) | 1.05 · 1.05 | 1.05 · 1.08 | 1.06 · 1.65 |
| | optimized (0.942) | 0.94 · 0.95 | 0.95 · 0.96 | 0.96 · 1.01 |
| | x36, k = 3 (0.940) | **0.94 · 0.94** | **0.95 · 0.95** | **0.96 · 0.98** |
| tomosynthesis, 10-bit | HTJ2K, s | 22.3 · 22.4 | 5.71 · 5.77 | 2.44 · 2.50 |
| | plain, WebCodecs (0.977) | 0.98 · 0.99 | 0.99 · 1.01 | 1.00 · 1.19 |
| | optimized (0.944) | **0.95 · 0.95** | **0.95 · 0.96** | **0.96** · 1.00 |
| | x36, k = 2 (0.948) | 0.95 · 0.95 | 0.96 · 0.97 | 0.96 · **0.99** |
| ultrasound, RGB 8 | HTJ2K, s | 29.4 · 29.5 | 7.49 · 7.52 | 3.15 · 3.17 |
| | plain, WebCodecs (1.117) | 1.12 · 1.12 | 1.12 · 1.13 | 1.12 · 1.27 |
| | optimized (0.958) | **0.96 · 0.96** | **0.96 · 0.97** | **0.97** · 1.03 |

* **x36 over the optimized representation, round-paired:** on the two k = 3 series 0.990–0.997 where
  the wire is the clock (its bytes, 0.5 % and 0.2 % fewer; faster in 95 of 97 pairs) and **0.969–0.972 at
  4× on 50 Mbit**, where the decode is (faster in 20 of 23). On the 10-bit volume, the deflate alone:
  1.003–1.006, slower in 46 of 49 pairs, from 0.4 % more bytes, and 0.971 at 4× on 50 Mbit.
* **So the low-stream changes buy 3 % where a slow CPU meets a fast link and ±0.5 % elsewhere**: at 4× on
  50 Mbit they take the grey series from 1.00–1.02 of HTJ2K to 0.98–1.00 (the fluoroscopy a tie, slower in
  6 of 12), the one cell the AV1-alone total-time measurement left HTJ2K's; on every other cell x36 is 0.94–0.97 of HTJ2K, as the
  optimized representation is.
* **The plain control loses on every cell but the 10-bit volume's.** At 12 bits it goes through
  dav1d-WASM: 1.03–1.09, and 1.61–1.65 at 4× on 50 Mbit. On the ultrasound, through WebCodecs,
  1.12–1.13, its bytes, and 1.27 at 4× on 50 Mbit. The 10-bit volume is the one series where plain AV1's
  bytes are under HTJ2K's: 0.98–0.99 at 5 Mbit, a tie at 50 Mbit, 1.19 at 4× on 50 Mbit. Over the control
  the optimized representation is 0.61–0.84 of its fill at 4× on 50 Mbit and 0.86–0.96 elsewhere.
* **First frame.** x36 is 6–38 ms ahead of the optimized representation on the k = 3 series and 0–15 ms
  behind on the 10-bit volume. Plain is 90–170 ms behind HTJ2K at 1× and 340–420 ms at 4× through
  dav1d-WASM, 28–152 ms through WebCodecs.
* **Saturation** as in the AV1-alone total-time measurement: at 4× on 50 Mbit three slowed cores are the clock. Nothing is claimed
  about a phone, or about the LTE and Wi-Fi profiles, which this measurement did not run.

**Verdict.** Against HTJ2K, lossless AV1 as it codes out of the box fills 3–13 % slower wherever the wire
is the clock and 27–65 % slower where a slow CPU meets a fast link; only the 10-bit volume, whose plain
bytes are under HTJ2K's, ties or wins on the wire (and loses 19 % there). The
adopted representation turns that into 3–6 % faster on every cell but 4× on 50 Mbit (1.00–1.03). **The
low-stream changes add 3 % at 4× on 50 Mbit and almost nothing elsewhere**: on grey they close that last cell
to 0.98–1.00, and k = 3 is worth its 0.2–0.5 % of bytes; the deflate alone, at k = 2, costs 0.4 % of
bytes where the wire is the clock.

### The order frames are asked in

*[`lab/av1/delivery/total-time`](../../lab/av1/delivery/total-time/README.md), queue row ORDER.*

Does asking the frames a reader needs first shorten the time to them without costing the fill? The order is
the client's, never the server's ([`../adr/reject-server-ordering.md`](../adr/reject-server-ordering.md)):
`prio` asks the useful frames with `requestFrame`, most needed first, then posts the same whole-series
fill as `seq`. **Useful**, per content: on tomosynthesis the centre slice and two either side (the slice a
reader starts on is this measurement's premise, not a measured reading pattern); on a four-view screening
mammogram the MLO pair — IHE's mammography display test hangs all four current views at once, MLOs on the
left (IHE MESA, Image Display Mammo, test 4000), so the first full hanging needs all four and no order
shortens it; the MLO pair is the left half of that hanging. Both tomosynthesis volumes and two mammograms
(`ffdm_c`, `ffdm_a`, stored R CC, L CC, R MLO, L MLO), HTJ2K and the adopted optimized payload (k = 2,
WebCodecs), the links of the five-link total-time measurement (queue row TOTAL) at 1× and 4×; 13 rounds Williams-ordered, 1 191 of 1 248 visits kept, n =
10–13 a cell but one at 9, **19 032/19 032 frames exact**. Time to the last useful frame on the page, s,
seq → prio (the median of round-paired ratios), 1× · 4×; the HTJ2K variant — AV1's ratio is within 0.05 of it
but at 4× on 50 Mbit, below:

| series | 5 Mbit | 20 Mbit | 50 Mbit |
| --- | --- | --- | --- |
| tomosynthesis 12-bit, 29 slices | 14.1 → 4.2 (×0.30) · ×0.30 | 3.65 → 1.19 (×0.33) · ×0.33 | 1.61 → 0.63 (×0.39) · ×0.41 |
| tomosynthesis 10-bit, 24 slices | 14.0 → 4.8 (×0.34) · ×0.34 | 3.64 → 1.32 (×0.36) · ×0.37 | 1.61 → 0.69 (×0.43) · ×0.44 |
| mammogram, 4 × 1914×2294 | 12.5 → 5.8 (×0.47) · ×0.47 | 3.27 → 1.62 (×0.50) · ×0.51 | 1.48 → 0.84 (×0.57) · ×0.61 |
| mammogram, 4 × 2560×3328 | 18.8 → 11.0 (×0.58) · ×0.59 | 4.89 → 2.93 (×0.60) · ×0.62 | 2.15 → 1.38 (×0.64) · ×0.68 |

* **The useful frames arrive in 0.30–0.68 of the time**, in every pair of every cell. The centre slice
  alone: 12.9 s → 0.95 s on the 12-bit volume at 5 Mbit. The gain is the share of the series in front of
  them: on the wire, the middle five of 24–29 slices or the last two of four views come at about their
  share of the bytes. It shrinks as the link speeds up, where the round trip and the decode are a larger
  part of the time; AV1's ratio is the larger at 4× on 50 Mbit (0.51–0.77), where its decode is the clock.
* **The full fill costs a constant two round trips.** On tomosynthesis +72–113 ms in every pair (+0.4 % at
  5 Mbit, +1.5 % at 20, +4 % at 50, both codecs): the fill waits until the last ask is in, then runs as two
  contiguous runs, below and above the asked slices, with a round trip between. On the mammograms one run:
  HTJ2K +13–72 ms (+0.2–4.5 %). AV1's larger mammogram filled *faster* with `prio` at 4× (0.935–0.985 of
  seq, faster in 32 of 36 pairs) and at 1× 0.990–0.999; the smaller one within ±1 %. Why is not
  established here.
* **Saturation** as in the plain-control total-time measurement (queue row TOTAL3): at 4× on 50 Mbit three slowed cores are the clock. Nothing is claimed
  about a phone, the LTE and Wi-Fi profiles, or a reader's real first slice.

**Verdict.** Asking the useful frames first brings them on screen in 0.30–0.43 of the sequential fill's time
on tomosynthesis (0.51–0.52 for AV1 at 4× on 50 Mbit) and 0.47–0.77 on a mammogram's MLO pair, for two round trips on the whole fill, on HTJ2K and
AV1 alike. It needs no change to the product, the wire or the server: it is the client's ask order, which the
downloader already serves first. Nothing adopted; the two round trips are the only cost a viewer pays, and
the next step is the viewer's, which frames it asks for.

#### Whether readers need some frames first — the rule, stated before the estimate

*2026-10-10, queue row ORDERNEED. Committed alone, before any source on reading behaviour was read.*

Per target series type ([`series.md`](series.md): DBT slices, FFDM and synthesized 2D, breast ultrasound cine, ABUS),
a reordered fill asks a set U first. A reader's *first view* is the frame they first look at with intent. Let p be the
probability that it is in U, g the time it saves that reader (seq → prio, from the table above, at 20 Mbit and 1×),
and c the time it costs a reader whose first view is outside U. A reader who starts at frame 1 waits for U's frames
and the extra round trip before frame 1 arrives; c counts that delay at full weight. The expected gain is
E = p·g − (1 − p)·c, against T = the in-order fill's expected time to the first view.

* **Earns a measurement row** if, on at least one type, E ≥ 0.2 × T with p at the **lower** end of what the sources
  support.
* **Dropped** if E < 0.2 × T on every type at the lower end of p.
* A type whose p no source read here supports earns nothing by itself. It is listed with the reading that would give
  p.
* A type where E passes at the upper end of p and fails at the lower is **not conclusive**. The row it would earn is
  a measurement of where readers start, not of the fill.
* The verdict changes [`../ARCHITECTURE.md`](../ARCHITECTURE.md) §The first fill only if a type earns a row.

#### Whether readers need some frames first — the estimate

*The same day, after the rule above was pushed (`82f6760`). Theory only, nothing measured.*

**Read.** Each was fetched on 2026-10-10:

* IHE RAD Technical Framework Supplement *Digital Breast Tomosynthesis*, Rev. 1.3 Trial Implementation, 2016-09-09
  (sha256 `08ca8f214ff6…`).
* DICOM PS3.3 2026d §C.23 and §C.23.3 Hanging Protocol modules (`2a5e2656a677…`, `2e111690f6ba…`) and PS3.17
  annex V (`79bf5b84e45b…`).
* Three eye-tracking studies, read through a web-fetch tool, since PubMed Central refuses scripted fetches; the text
  is not pinned:
  * Drew et al., "Scanners and drillers", J Vision 13(10):3, 2013;
  * Aizenman et al., DBT against FFDM, J Med Imaging 4(4), 2017;
  * Wolfe et al., "What eye tracking can tell us about how radiologists use automated breast ultrasound", J Med
    Imaging 9(4):045502, 2022.

Drew et al.'s PDF host refused (502). No reading study of breast ultrasound cine was found.

**What they say about where a reader starts.**

* **DBT.** No source names a starting slice, and every source describes the whole stack being swept, more than once.
  * Aizenman et al. (§3.1.4): "many more sawtooth plots as the observer moves back and forth through the stack
    multiple times". Readers cross 3.8 slices per fixation (§3.1.2) through 54–78 slices.
  * Drew et al. (CT): 19 of 24 readers "drill" through the full depth one quadrant at a time; scanners start at the
    top and work down.
  * IHE's DBT profile asks for "instantaneous scrolling through slices" (§37.4.2.1.1) and frames the screening review
    as "when the user wants to start scrolling through the case" (open issue 6). It rejects split data sets because
    "all images are needed prior to starting the review (e.g., in order to evaluate asymmetries)" (closed issue 12),
    and its display is "simultaneous review of DBT and conventional 2D".
  * DICOM's Hanging Protocol gives a `STACK` image box for stepping, a sort direction (`INCREASING` or
    `DECREASING`) and no initial-frame attribute; only a reformat has an initial view direction (§C.23.3).
* **FFDM and synthesized 2D.** IHE's display test hangs all four current views at once (as above). None of the
  sources read describes a hanging that shows one pair alone first.
* **Breast ultrasound cine.** DICOM's playback model starts at frame 1 (Preferred Playback Sequencing: looping
  1, 2…n, sweeping, or stop, §C.23.3). No reading study was found.
* **ABUS.** Readers take "the left coronal field" first and move "through the depth of the coronal image from nipple
  to chest wall", then the transverse images; "observers tend to look through all of the images that are available"
  (Wolfe et al., §4.1, §5).
  *Inferred:* a coronal plane is a reformat across the whole volume, so its first view needs every frame.

**The estimate, at 20 Mbit and 1×,** from the table above (HTJ2K):

| type | U | g (seq → prio, for a reader starting in U) | c (for a reader starting at frame 1) | p needed for E ≥ 0.2 T | p the sources support | verdict |
| --- | --- | --- | --- | --- | --- | --- |
| DBT slices, 29 | centre ±2 | 3.65 → 1.19 s, 2.46 s | ≈ 1.1 s: five slices' wire time before slice 1, at ≈ 0.21 s a slice (3.65 s brings 17) | ≈ 0.4 | none for a centre start: the stack is swept from an end, repeatedly | **dropped** |
| FFDM / synthesized 2D, 4 views | the MLO pair | 3.27 → 1.62 s, for a reader who hangs the MLO pair alone | the four-view hanging: +13–72 ms; a CC-first pair: ≈ 1.6 s | ≈ 0.66 | ≈ 0: the first hanging is all four views | **dropped** |
| breast US cine | none fits | — | the whole delay of U | — | the first view is frame 1 by the playback model | **dropped** |
| ABUS | none fits | — | — | — | the coronal pass needs the whole volume | **dropped** |

At 5 and 50 Mbit g and c scale together with the link, so p needed stays near the same.

**Verdict: dropped on every type.** No source read supports a reader whose first view is a set inside the series.
Readers of a stack sweep it from an end, and readers of a mammogram hang every view. That is the in-order fill's
case, so the in-order fill is right.

What the sources do point at lies outside row ORDER's question. An exam's first hanging pairs the 2D views with the DBT
stacks (IHE: "simultaneous review"), so the order *across* series — four 2D frames before stacks of 50–80 slices each
— could matter more than any order within one. That is the viewer's ask order, and the rule above does not apply to
it. It is not estimated here. It would need the study's series and their bytes.

### Under loss and jitter

*[`lab/av1/delivery/total-time`](../../lab/av1/delivery/total-time/README.md), queue row LOSSLINK.*

The five-link total-time measurement's harness (queue row TOTAL) with the relay adding, on top of each link, **1, 2 or 5 % loss** each way (iid on
the fixed rates; on `lte-good` its bursts of 3.5 packets at that mean) or **±5 or ±20 ms of jitter** each
way, in sequence as one radio leg delivers — `link_impair.py` in userspace, as every measurement before; the
container has no `tc` (iproute2 is not installed). The 10-bit tomosynthesis volume, HTJ2K against the adopted
optimized payload (top + two low bits, through WebCodecs; 0.944 of HTJ2K's bytes). **Fill and ask apart**, in
one visit: frames 0–3 filled (2.3 MB), then frames 4–7 asked one at a time once the fill is on the page,
each timed from the ask to its pixels (a frame ≈ 570 kB). The server's controller is its default,
`cubic-restart`. 15 rounds Williams-ordered (13 on the loss cells), 1 201 of 1 344 visits kept (143
`VOID`, 67 of them on `lte-good`), n = 8–15 a cell and variant, **10 752/10 752 frames exact**. HTJ2K's
fill in s, AV1 ÷ HTJ2K (median of round-paired ratios), and an ask's p50 / p95 in ms, all 1× · 4×:

| link | impairment | HTJ2K fill, s | AV1 ÷ HTJ2K | ask, HTJ2K | ask, AV1 |
| --- | --- | --- | --- | --- | --- |
| 5 Mbit | none | 3.78 · 3.84 | 0.95 · 0.97 | 988/1001 · 1035/1076 | 966/979 · 1098/1161 |
| | 1 % | 5.82 · 5.60 | 1.07 · 0.94 | 1785/2214 · 1784/2407 | 1636/2183 · 1728/2206 |
| | 2 % | 8.18 · 8.69 | 0.98 · 0.96 | 2426/3035 · 2453/3284 | 2262/2892 · 2396/2991 |
| | 5 % | 14.1 · 14.3 | 0.92 · 0.89 | 3719/4233 · 3764/4421 | 3474/4211 · 3584/4148 |
| | ±20 ms | 3.83 · 3.89 | 0.95 · 0.97 | 1002/1019 · 1051/1092 | 981/1002 · 1106/1140 |
| 20 Mbit | none | 1.12 · 1.14 | 0.95 · 1.07 | 292/304 · 345/383 | 310/327 · 439/491 |
| | 1 % | 5.16 · 4.35 | 1.03 · 0.94 | 1584/2086 · 1581/2023 | 1481/1988 · 1545/2064 |
| | 2 % | 7.51 · 7.83 | 0.97 · 0.95 | 2214/2717 · 2237/2733 | 2098/2671 · 2068/2722 |
| | 5 % | 12.8 · 12.8 | 0.94 · 0.96 | 3309/4065 · 3381/4380 | 3217/3787 · 3284/3920 |
| | ±20 ms | 1.18 · 1.24 | 0.99 · 1.09 | 316/383 · 365/409 | 328/354 · 462/508 |
| 50 Mbit | none | 0.62 · 0.68 | 1.02 · 1.21 | 153/166 · 204/245 | 177/196 · 314/361 |
| | 1 % | 4.04 · 4.08 | 0.94 · 0.93 | 1527/1986 · 1508/1892 | 1366/1839 · 1412/1893 |
| | 2 % | 7.70 · 7.91 | 0.99 · 0.97 | 2146/2704 · 2230/2762 | 2084/2677 · 2091/2512 |
| | 5 % | 12.4 · 12.6 | 0.96 · 0.97 | 3311/3867 · 3318/4003 | 3108/3781 · 3124/3757 |
| | ±20 ms | 0.78 · 0.84 | 1.03 · 1.21 | 172/197 · 224/272 | 200/221 · 321/360 |
| `lte-good` | none | 1.14 · 1.20 | 0.98 · 1.09 | 274/416 · 312/435 | 289/430 · 400/557 |
| | 1 %, bursts | 1.42 · 1.71 | 0.98 · 0.99 | 1016/1572 · 991/1531 | 882/1621 · 1076/1512 |
| | 2 %, bursts | 4.49 · 6.14 | 0.97 · 0.91 | 1473/3454 · 1412/2878 | 1437/8522 · 1565/2520 |
| | 5 %, bursts | 10.9 · 11.7 | 0.73 · 1.07 | 3146/14093 · 3252/9320 | 2875/8293 · 3187/15458 |
| | ±20 ms | 1.24 · 1.42 | 0.99 · 1.07 | 310/443 · 315/461 | 332/429 · 412/547 |

±5 ms is ±20 ms's row less: within 20 ms of no jitter on every fixed-rate fill (0.1 s on `lte-good` at 4×) and 7 ms on every ask's median.

* **Under loss the transport is the clock, not the codec.** 1 % turns a 0.62 s fill at 50 Mbit into
  4.0 s and an ask's 153 ms into 1.5 s; 5 % into 12.4 s and 3.3 s, 20–22× — and the link's rate stops
  mattering: at 5 % the fill takes 14.1, 12.8 and 12.4 s at 5, 20 and 50 Mbit. That is Cubic halving on
  loss that is not congestion, the slope [`transport-conclusions.md`](../transport/transport-conclusions.md)
  §1 (the browser loss pricing, cloud queue CC1) and §5 (the ask's loss sensitivity, cloud queue ASKL) measured, here through the whole product with both codecs. *Measured since (the controller-under-loss measurement, queue row LOSSCC, [`transport-conclusions.md`](../transport/transport-conclusions.md) §1): BBR takes 0.04–0.76 of these fills, but costs +2–13 % on some clean and jitter cells; not adopted, the owner's call.*
* **AV1 is its bytes under loss, and its decode cost is hidden.** On the loss cells the optimized payload is
  0.89–0.99 of HTJ2K's fill on 20 of 24 cells and ahead on an ask's median at 1× by 36–271 ms on all 12
  (at 4× by 36–194 ms on the fixed rates, behind by 85–153 ms on bursty 1–2 %); the 4× decode penalty it pays
  where a slow CPU meets a fast clean link (1.07–1.26 at 20 and 50 Mbit, none and jitter) is gone under
  any loss (0.93–0.97). Two cells read over 1: 1 % at 1× on 5 and 20 Mbit, 1.07 and 1.03, slower in 7 of
  13 and 8 of 12 pairs — a tie in a spread where one loss event is a second; its 4× pairs read 0.94.
* **Bursty loss is a tail, not a median.** On `lte-good` the medians follow the fixed links' (fewer,
  longer loss events: 1 % costs a fill 0.3 s, not 2–4 s) but an ask's p95 reaches 8–15 s at 5 % on both
  codecs, and 8.5 s once at 2 %: a burst that takes a flight's tail waits out a probe timeout. Its 0.73 at 5 % (slower in 4 of
  11) is that tail, not the codec; at 4× it reads 1.07.
* **Jitter in sequence costs little**: ±20 ms adds 0.05–0.22 s to a fill and 3–36 ms to an ask's median; the
  codecs compare as with no jitter.
* **Saturation** as in the five-link total-time measurement: at 4× on 50 Mbit three slowed cores are the clock on the clean and
  jitter cells; under loss the wire is. Nothing is claimed about a phone or a radio's own loss process.

**Verdict.** On a lossy link HTJ2K against AV1 is decided by bytes: the adopted payload is 0.89–0.99 of
HTJ2K's fill on 20 of 24 loss cells (the other four within one loss event's spread, above) and its 4× decode penalty
disappears, so loss only widens AV1's lead. What 1–5 % loss costs — 1.5–20× on a fill and 1.8–22× on an
ask, the more the faster the link — is the controller's, the same for both codecs. *Proposed, not
built:* the loss cells again with `--congestion bbr`, which the server already takes (its gain under random loss in a browser: [`transport-conclusions.md`](../transport/transport-conclusions.md)
§1, *Priced in a browser, on a lossy link*) and which stays opt-in for its queue cost (transport-conclusions
§1); the harness would need only a server argument per variant.

### The split per depth

*[`lab/av1/delivery/split-rule`](../../lab/av1/delivery/split-rule/README.md), queue row SPLITTIME.*

The five-link total-time measurement's harness (queue row TOTAL) on cpu0 payloads of eleven real series at every variant k, HTJ2K in each cell; 13–16 bits on all
five links (12 rounds, n = 10–12 a cell but one, 204 160/204 160 frames exact), 9–12 bits on the fixed links (10
rounds, n = 8–10, 42 600/42 600). Round-paired ratios to HTJ2K's time to every frame, 1× · 4×; the best variant per
series on every cell:

| b | series | best variant | 5 Mbit | 20 Mbit | 50 Mbit | LTE | Wi-Fi |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 16 | mammogram | w10 (k6) | 1.02 · 1.03 | 1.06 · 1.09 | 1.13 · 1.16 | 1.08 · 1.11 | 1.04 · 1.06 |
| 15 | PET | w10 (k5) | 1.04 · 1.04 | 1.04 · 1.04 | 1.04 · 1.16 | 1.04 · 1.04 | 1.06 · 1.03 |
| 14 | projections, system 1 | k3 | 0.95 · 0.98 | 0.98 · 1.10 | 1.04 · 1.66 | 0.94 · 1.08 | 0.97 · 1.06 |
| 14 | projections, system 2 | k2 | 0.93 · 0.95 | 0.95 · 1.02 | 0.98 · 1.53 | 0.95 · 1.04 | 0.92 · 0.98 |
| 13 | CT | k3 = w10 | 0.93 · 0.93 | 0.93 · 0.94 | 0.94 · 0.95 | 0.95 · 0.96 | 0.97 · 0.93 |
| 13 | cone-beam | k3 = w10 | 0.95 · 0.95 | 0.95 · 0.96 | 0.96 · 0.97 | 0.96 · 0.98 | 0.96 · 0.91 |
| 12 | fluoroscopy | k3 | 0.94 · 0.95 | 0.95 · 0.97 | 0.96 · 1.01 | | |
| 12 | tomosynthesis 12-bit | k3 | 0.94 · 0.94 | 0.94 · 0.95 | 0.95 · 0.97 (*1.25–1.33 at scale*) | | |
| 11 | MR | k2 | 0.99 · 0.99 | 0.99 · 0.99 | 0.99 · 1.01 | | |
| 10 | tomosynthesis 10-bit | k2 | 0.95 · 0.95 | 0.95 · 0.96 | 0.96 · 0.99 (*1.32 at scale*) | | |
| 9 | MR, 9 bits | k0 | 0.93 · 0.95 | 0.94 · 0.95 | 0.98 · 1.01 | | |

**Verdict, the split per depth:** k = 0 at 9 bits, k = 2 at 10–12 and 14, k = 3 at 13, and HTJ2K at 15 and 16 bits and
wherever a slow CPU meets 20 Mbit or more at 14. At 12 bits k = 3 is ahead by ≤ 0.02, inside one rounding of
k = 2's, so the adopted k = 2 stays there. The 14-bit cells HTJ2K wins are the ones where dav1d-WASM's decode of the
12-bit top is the fill's clock (the mixed decode, queue row MIXDEC, not measured here, takes the low stream off it). Every
table, the decode and the bytes per preset: [`lab/av1/delivery/split-rule`](../../lab/av1/delivery/split-rule/README.md).

**At scale (the DBT-at-scale measurement, queue row DBTSCALE, [`lab/av1/bytes/dbt-at-scale`](../../lab/av1/bytes/dbt-at-scale/README.md)).** Fifteen whole, uncropped DBT
volumes, five exams from each of the three reconstruction systems, every source sound, 994 slices, every frame exact
in every variant. *Bytes, every slice, `allintra` 7:* **k = 2 is the smallest variant on all fifteen** — 0.948–0.956 of
HTJ2K at 12 bits (k = 3 0.950–0.958, k = 0 1.054–1.083) and 0.939–0.956 at 10 bits on three volumes, 0.760 and 0.797
on two others of the 10-bit system, where AV1 gains a fifth over HTJ2K at every k (why is not measured). At cpu0 (each volume's two middle slices) k = 3 is ahead at 12 bits by 0.3–0.8 %, as the per-depth split measurement found;
at the shipped preset it is not. *Decode, every 8th slice:* no variant is as fast as HTJ2K on any volume in any of 8
rounds — the fastest 2.9–3.7× HTJ2K's time a frame at 12 bits (k = 3), 2.0–2.6× at 10 bits. *Total time, one exam a
system, every 8th slice, 6 rounds:* k = 2 wins 3–4 % wherever the wire is the clock (5 and 20 Mbit/s at 1×), ties at
50 Mbit/s at 1×, and **loses 25–39 % at 4× on 50 Mbit/s** (k = 3 at 12 bits 1.25–1.33, k = 2 at 10 bits 1.32) — not
the per-depth split measurement's 0.97 and 0.99 there, whose two volumes were small and cropped. **Verdict:** the per-depth rule holds
on bytes at scale (k = 2 at 10–12 bits); the time verdict narrows to "AV1 wins where the wire is slower than its
decode", as the AV1-alone total-time measurement (queue row TOTAL2) found, and HTJ2K's at 4× on 50 Mbit/s. Container numbers, not a phone's.

**Mammograms at scale (the mammography-at-scale measurement, queue row FFDMSCALE, [`lab/av1/bytes/mammography-at-scale`](../../lab/av1/bytes/mammography-at-scale/README.md)).** Five four-view
exams per system of FFDM for presentation and of its 14-bit raw (FOR PROCESSING) companion on all three systems, and
of synthesized 2D (four of the second vendor's, all it holds, with `syn2d_c` the fifth), every source sound, 159
images, every one exact in every variant. *Bytes, `allintra` 7:* for presentation AV1's best variant is 0.945–0.992 of HTJ2K
on system C, 0.956–1.017 on A (k = 2 smallest on nine of these ten exams) and only **0.990–1.003 on B** (k = 3; k = 2
1.030–1.043), as the breast-family measurement's two exams of B had it (queue row BREAST); synthesized 2D k = 2 0.940–0.971; raw k = 2 or 3 0.935–0.975.
*Decode, one median exam a kind and system, 6 rounds:* no variant as fast as HTJ2K in any round — 3.1–3.7× at 12 bits,
1.7× at 10, and at 14 bits w10 1.9–3.9× against the 12-bit top's 6.9–8.3× through dav1d-WASM. *Total time, the same
exams, 4 rounds:* **HTJ2K is as fast or faster on every cell but 5 Mbit/s at 1×**, where AV1's best is 0.95–1.01;
elsewhere its best is 0.99–1.23 at 20 Mbit/s and 1.04–1.61 at 50 (a few large frames leave more decode after the last
byte than a volume's many slices: a reading, not measured). **Verdict:** HTJ2K for mammograms; where AV1 is used, k = 2 at 10 and 12 bits (k = 3
on system B's FFDM), and at 14 bits k = 2 at 1× and w10 at 4× on 20 Mbit/s and more. Container numbers, not a
phone's; the per-series rule is the whole-round total-time measurement's (queue row TOTAL4).

### Every change of the round, in Chromium and Firefox

*[`lab/av1/delivery/total-time`](../../lab/av1/delivery/total-time/README.md), queue row TOTAL4.*

The optimized payload as ingest now writes it (the adopted per-depth split rule's k by depth, queue row SPLITRULE, cpu0, every payload decoded and
matched before it is written) against the served HTJ2K, one series per class the split rule tells apart,
on the five links of the five-link total-time measurement (queue row TOTAL) at 1× and 4×, in Chromium 141 and Firefox 157.0.1, with the per-stream codec
string (queue row CODECSTR), the reworked decoder interface (queue row DECODE) and the cross-engine exactness study's 8-bit GBR read (queue row XENGINE) in the product. 16 rounds (the last
two on the cells short of n = 10): 3 746 visits, **90 949/90 949 delivered frames exact**, 1 930 kept.
Cells are AV1's total time over HTJ2K's, median of round-paired visits, 1× · 4×; **bold** is AV1 slower,
*italic* is n < 10 (n = 1–9; the rest 10–13), — none paired. In brackets bytes over HTJ2K's.

| series | engine | 5 Mbit | 20 Mbit | 50 Mbit | LTE | Wi-Fi |
| --- | --- | --- | --- | --- | --- | --- |
| MR, 9-bit (0.916) | HTJ2K, s, Chromium 1× | 2.31 | 0.70 | 0.47 | 0.68 | 0.83 |
| | Chromium | *0.94* · *0.95* | *0.95* · 0.96 | 0.98 · *1.00* | *0.97* · *0.97* | *0.97* · *0.99* |
| | Firefox | — · — | *0.94* · — | *0.92* · ***1.33*** | *0.94* · *0.96* | *0.93* · *0.94* |
| tomosynthesis, 10-bit (0.946) | HTJ2K, s, Chromium 1× | 14.94 | 3.87 | 1.70 | 3.39 | 5.85 |
| | Chromium | *0.95* · *0.95* | *0.96* · *0.98* | 0.97 · **1.01** | *0.97* · *0.99* | *0.94* · *0.95* |
| | Firefox | — · — | — · ***1.03*** | ***1.01*** · **1.76** | *0.98* · ***1.09*** | *0.96* · *0.93* |
| fluoroscopy, 12-bit (0.943) | HTJ2K, s, Chromium 1× | 15.18 | 3.93 | 1.72 | 3.42 | 5.58 |
| | Chromium | *0.95* · *0.95* | *0.95* · *0.98* | 0.97 · ***1.02*** | *0.96* · *0.98* | *0.89* · *0.97* |
| | Firefox | — · — | *0.96* · — | *0.99* · **1.52** | *0.96* · ***1.07*** | *0.96* · ***1.05*** |
| mammogram, 12-bit (0.962) | HTJ2K, s, Chromium 1× | 12.45 | 3.27 | 1.49 | 2.96 | 4.31 |
| | Chromium | *0.97* · — | ***1.00*** · ***1.10*** | ***1.05*** · **1.36** | ***1.02*** · ***1.16*** | *0.99* · ***1.08*** |
| | Firefox | — · — | — · ***1.39*** | **1.18** · **2.53** | ***1.07*** · ***1.58*** | *0.83* · ***1.64*** |
| CT, 13-bit signed (0.928) | HTJ2K, s, Chromium 1× | 16.20 | 4.17 | 1.82 | 3.61 | 6.18 |
| | Chromium | *0.93* · *0.93* | *0.93* · *0.94* | 0.94 · 0.96 | *0.94* · *0.95* | *0.94* · *0.92* |
| | Firefox | — · — | *0.94* · *0.95* | 0.95 · **1.63** | *0.95* · ***1.02*** | *0.94* · *0.95* |
| projections, 14-bit (0.923) | HTJ2K, s, Chromium 1× | 16.01 | 4.16 | 1.84 | 3.60 | 6.01 |
| | Chromium | — · *0.98* | *0.99* · ***1.15*** | **1.06** · **1.68** | ***1.00*** · ***1.21*** | *0.98* · ***1.00*** |
| | Firefox | — · — | *0.99* · ***1.17*** | **1.07** · **1.76** | *1.00* · ***1.21*** | *0.95* · ***1.11*** |
| ultrasound, RGB 8 (provisional) (0.958) | HTJ2K, s, Chromium 1× | 16.89 | 4.35 | 1.90 | 3.73 | 6.87 |
| | Chromium | *0.96* · *0.96* | *0.96* · *0.98* | 0.98 · **1.01** | *0.97* · *0.99* | *0.97* · *0.97* |
| | Firefox | — · — | *0.96* · *0.99* | 0.98 · **1.51** | *0.96* · ***1.04*** | *0.95* · ***1.02*** |

* **No series wins in both engines on every cell.** Firefox at 4× on 50 Mbit loses on every series,
  1.33–2.53, n = 8–13 and every pair slower; Chromium there loses 1–2 % on the tomosynthesis, fluoroscopy
  and ultrasound and 36–68 % on the mammogram and projections, wins on CT (0.96) and ties on MR (1.00).
* **The mammogram and the projections are HTJ2K's even at 1× on 50 Mbit** in both engines (1.05–1.18,
  n = 9–11, every pair slower in Chromium): the largest frames (4.4 and 2.6 M samples), the 14-bit top
  through dav1d-WASM.
* **Wherever the wire is the clock** (5 and 20 Mbit, LTE and Wi-Fi at 1×) AV1 is 0.89–0.98 on the other five
  series in both engines, about its bytes, and 0.83–1.07 on those two; these cells are n = 1–9, short of
  the brief's 10.
* **The first frame is HTJ2K's**: by 0–222 ms at 1× and 0–1 048 at 4× in Chromium, by 33–406 and
  92–1 446 ms in Firefox (median by series), the projections and the mammogram the largest.
* **Firefox's dial through the relay fails at 5 and 20 Mbit**: 49 of 60 and 125 of 394 visits never
  connected (the grey-as-4:2:0 measurement's finding, queue row GREY420; §Open questions), so its 5 and 20 Mbit cells are thin.
  *Since found to be the server's and fixed:* [`../transport/transport-conclusions.md`](../transport/transport-conclusions.md) §3 Firefox's dial on a slow link.
* **Saturation.** At 4× on 50 Mbit and LTE the decode on the browser's three cores is the fill's clock; a
  container is not a phone, and nothing past that is claimed. 46 % of visits were dropped as `VOID`,
  rising after the first rounds on a quiet rig: this container's timing, the same for both variants.
* The ultrasound is lossy-sourced (`us_liver`, DERIVED, ratio 12.4): its cells are provisional and enter
  no rule.

**The rule.** A series is served as AV1 only where it fills first in both engines on every
link and CPU; **no series qualifies, so ingest keeps HTJ2K for every series** and nothing in it changes.
Read per clock instead: AV1 is the faster fill on every series but the mammogram and the projections wherever
the wire is slower than the decoder, and HTJ2K wherever a slow CPU meets a fast link, Firefox's far more so
than Chromium's. A rule by link or by client would need the server to know them; that is a product call
(§Open questions).

### Where AV1 fills first, a model

*[`lab/av1/delivery/crossover`](../../lab/av1/delivery/crossover/README.md), queue row CROSSOVER.*

Theory from the numbers the DBT- and mammography-at-scale measurements took (queue rows DBTSCALE, FFDMSCALE); no new timing. A fill of N frames through the
downloader is a two-stage pipeline: the wire delivers a frame in b/R, P decoders take t each, so

  T = c + b/R + t + (N − 1) · max(b/R, t/P)

with c the ask's round trips, fitted per series on HTJ2K's 5 Mbit/s 1× cell alone. P = 3 for OpenJPH and dav1d-WASM
(three decoder workers on three cores); WebCodecs decodes outside the workers, so its P is the one parameter fitted on
AV1, on one cell (12-bit DBT, 4× on 50 Mbit/s): **1.9**. AV1's b and t are HTJ2K's times its measured bytes ratio
(k = 2, or k = 3 on system B's FFDM) and its measured decode ratio a frame, at 1× and 4×.

**Against the 48 cells measured** (eight series, three links, two CPU speeds, Chromium 141): predicted minus
measured median −0.002, **44/48 within 0.05**. The four misses are all at 4× on 50 Mbit/s, the host's saturation:
FFDM `a3` 1.47 against 1.68, `b2` 1.57 against 1.45, synthesized 2D `b3` 1.41 against 1.28, DBT `b2` 1.27 against
1.32. Where a few large frames meet a slow decoder the model is off by up to 0.21; nothing is claimed there.

**Crossover**, the link speed in Mbit/s below which AV1 fills first; Chromium with AV1's decode ±15 % (the spread of
k = 2's decode ratio across one kind's volumes); Firefox, where no AV1 stream of these is exact through WebCodecs and
dav1d-WASM decodes all (§Exactness and the decoders), with dav1d at 1.6, 1.9 and 2.2× WebCodecs' time — an assumption
from the WebKit and Firefox decode measurement's ranges (queue row XBROWSER), not a measurement on these series:

| series | Chromium 1× | Chromium 4× | Firefox 1× | Firefox 4× |
| --- | --- | --- | --- | --- |
| DBT 12-bit (`dbts_a5`) | 45 [37–56] | 11 [9–14] | 25 / 20 / 17 | 6 / 5 / 4 |
| DBT 10-bit (`dbts_b2`) | 56 [45–73] | 14 [11–19] | 28 / 23 / 19 | 7 / 6 / 5 |
| DBT 12-bit (`dbts_c5`) | 50 [42–63] | 13 [11–17] | 28 / 23 / 19 | 7 / 6 / 5 |
| FFDM 12-bit (`ffdms_a3`) | 7 [6–8] | 2 [1–2] | 4 / 3 / 3 | never |
| FFDM 12-bit (`ffdms_b2`, k = 3) | 4 [3–5] | 1 [never–1] | 2 / 2 / 1 | never |
| FFDM 12-bit (`ffdms_c1`) | 4 [3–5] | never | 2 / 2 / 2 | never |
| synthesized 2D 12-bit (`syn2ds_a3`) | 15 [12–19] | 4 [3–5] | 8 / 7 / 6 | 2 / 2 / 1 |
| synthesized 2D 10-bit (`syn2ds_b3`) | 36 [27–54] | 10 [7–16] | 15 / 12 / 10 | 4 / 3 / 2 |

* **Where the wire is the clock AV1's gain is its bytes, less one frame's extra decode at the end**: at most 4.9 %
  on these series (5 Mbit/s, 1×), 2.7–2.9 % on DBT and the 10-bit synthesized 2D at 16.7 Mbit/s (the LTE trace's
  mean), and on a slow CPU at 16.7–20 Mbit/s it already loses. FFDM never gains more than 0.4 %.
* **A few large frames cross early**: four images leave the last one's decode (3.4–3.8× HTJ2K's) after the last byte,
  so FFDM crosses at 4–7 Mbit/s at 1× and below 2 at 4×; DBT's 9–10 sampled slices cross at 45–56 and 11–14.
* **The two 10-bit volumes AV1 codes a fifth smaller** (`dbts_b4`, `dbts_b5`, 0.760 and 0.797; predicted only, never
  timed whole): AV1 first below 140–151 Mbit/s at 1× and 37–38 at 4×, gaining 17–22 % at 16.7 Mbit/s at 1× and 14–19 %
  at 4×.
* **Checked against the whole-round total-time measurement's Firefox cells** (queue row TOTAL4; other series, n = 1–13, qualitatively): it predicts Firefox loses on
  tomosynthesis at 4× on 20 Mbit/s and on the mammogram at 1× on 50 Mbit/s, as measured (1.03, 1.18); its Wi-Fi win
  on the mammogram (0.83, n < 10) it does not predict.

**What it predicts for a rule.** A per-link choice gains under 5 % on every series of the ≈0.95 bytes class on a
phone's link, so by the round's bar it is not worth building there; on the two volumes coded a fifth smaller it
gains 13–22 % on every phone link at both CPU speeds, which a per-series choice already takes, and a per-link one
adds only the fast-link, slow-CPU cell it would hand back to HTJ2K. **The rule's input** would be the client's
throughput and decode rate before the first frame — neither is known then without a probe (the metadata's fetch, or
the previous series of the session) — and its **cost** a second encoding stored per series, about 0.95× HTJ2K's
bytes again. The crossover measurement (queue row CROSSMEASURE) tests this on the cells either side of each crossover:
[`crossover-protocol.md`](crossover-protocol.md).

### Where AV1 fills first, measured

*[`lab/av1/delivery/crossover`](../../lab/av1/delivery/crossover/README.md), queue row CROSSMEASURE.*

[`crossover-protocol.md`](crossover-protocol.md) run as written, 2026-10-09, by a session given the protocol and its
rule: the five-link total-time measurement's `run.mjs` (queue row TOTAL) unchanged, HTJ2K against k = 2 (`allintra` 7, ingest's payload, every one decoded back and
matched before it was written), every 8th DBT slice (9, 9, 11 frames) and every FFDM and synthesized image, Chromium
141 and Firefox 157.0.1, 1× and 4×, 12 rounds (0–11) interleaved. **8 762 / 8 762 delivered frames exact over 1 422
visits**; `--mutate sample` and `--mutate truth` each took every variant of the cell they ran on to 0 exact, in both
engines.

**The protocol's bar is not met, so nothing here is conclusive by its own rule.** 625 of 1 422 visits are `VOID`
(the relay's p99 over 1 ms: 35 % on the fixed links, 56 % on `lte-good`; steal under 2 % before every round), and 169
Firefox visits failed to start, the dial not settling in 5 s: 143 of 192 at 10 Mbit/s and 26 of 72 at 20 (the server's
bug, since fixed: [`../transport/transport-conclusions.md`](../transport/transport-conclusions.md) §3 Firefox's dial on a slow link). A pair
needs both arms kept, so only 5 of 60 cells reach n = 10 kept pairs; 9 have none, every Firefox 10 Mbit/s cell among
them. Counting `VOID` visits round-paired (both arms in the same round, as [`queue.md`](queue.md) §Protocol asks of a
host that cannot meet its bar), 48 cells have n = 12, and each ratio is the kept one's within 0.07 (within 0.01 on
36 of the 50 cells that have both).

The ratio is AV1's time to every frame on the page over HTJ2K's, the median of round-paired ratios; *side held*
reads the kept pairs, then every visit paired. **Kept**, 45 of the 50 paired cells fall on the predicted side;
**every visit paired**, 50 of 54.

| series | engine, CPU | link | predicted | kept: ratio [spread] | AV1 faster / n | VOID | failed | every visit paired: ratio, n | HTJ2K, s | side held |
| --- | --- | --- | --: | --- | --: | --: | --: | --- | --: | --- |
| `dbts_a5` | Chromium 1× | r5000 | 0.96 | 0.959 [0.958–0.960] | 6/6 | 6/24 | 0 | 0.958, 12 | 15.30 | yes · yes |
|  | Chromium 1× | r100000 | 1.04 | 1.134 [1.054–1.218] | 0/10 | 2/24 | 0 | 1.134, 12 | 1.04 | yes · yes |
|  | Chromium 1× | lte-good | 0.97 | 0.980 [0.979–0.981] | 2/2 | 12/24 | 0 | 0.987, 12 | 3.44 | yes · yes |
|  | Chromium 4× | r5000 | 0.97 | 0.971 [0.970–0.974] | 4/4 | 11/24 | 0 | 0.971, 12 | 15.39 | yes · yes |
|  | Chromium 4× | r30000 | 1.07 | 1.070 [1.052–1.102] | 0/5 | 10/24 | 0 | 1.061, 12 | 2.83 | yes · yes |
|  | Chromium 4× | lte-good | 1.02 | 1.040 [1.036–1.051] | 0/4 | 12/24 | 0 | 1.040, 12 | 3.53 | yes · yes |
|  | Firefox 1× | r10000 | 0.98 | — | 0/0 | 14/24 | 19 | —, 0 | nan | — · — |
|  | Firefox 1× | r50000 | 1.05 | 1.068 [1.040–1.164] | 0/10 | 2/24 | 0 | 1.065, 12 | 1.75 | yes · yes |
|  | Firefox 1× | lte-good | 0.99 | 1.007 [0.965–1.033] | 1/3 | 12/24 | 0 | 1.013, 12 | 3.22 | **no** · **no** |
|  | Firefox 4× | r10000 | 1.04 | — | 0/0 | 15/24 | 17 | —, 0 | nan | — · — |
|  | Firefox 4× | lte-good | 1.10 | 1.358 [1.192–1.395] | 0/4 | 9/24 | 0 | 1.391, 12 | 3.09 | yes · yes |
| `dbts_b2` | Chromium 1× | r5000 | 0.96 | 0.960 [0.958–0.960] | 5/5 | 9/24 | 0 | 0.960, 12 | 29.83 | yes · yes |
|  | Chromium 1× | r100000 | 1.02 | 1.116 [1.041–1.141] | 0/9 | 3/24 | 0 | 1.104, 12 | 1.82 | yes · yes |
|  | Chromium 1× | lte-good | 0.97 | 0.979 [0.978–0.980] | 2/2 | 15/24 | 0 | 0.981, 12 | 5.93 | yes · yes |
|  | Chromium 4× | r5000 | 0.97 | 0.970 [0.969–0.971] | 4/4 | 11/24 | 0 | 0.971, 12 | 30.05 | yes · yes |
|  | Chromium 4× | r30000 | 1.04 | 1.054 [1.052–1.056] | 0/2 | 13/24 | 0 | 1.052, 12 | 5.43 | yes · yes |
|  | Chromium 4× | lte-good | 1.01 | 1.043 [1.029–1.061] | 0/3 | 15/24 | 0 | 1.039, 12 | 6.16 | yes · yes |
|  | Firefox 1× | r10000 | 0.98 | — | 0/0 | 11/24 | 22 | —, 0 | nan | — · — |
|  | Firefox 1× | r50000 | 1.04 | 1.113 [1.060–1.153] | 0/10 | 2/24 | 0 | 1.113, 12 | 3.26 | yes · yes |
|  | Firefox 1× | lte-good | 0.99 | 1.020 [1.018–1.052] | 0/3 | 11/24 | 0 | 1.026, 12 | 5.58 | **no** · **no** |
|  | Firefox 4× | r10000 | 1.03 | — | 0/0 | 8/24 | 20 | —, 0 | nan | — · — |
|  | Firefox 4× | lte-good | 1.08 | 1.566 [1.566–1.566] | 0/2 | 17/24 | 0 | 1.547, 12 | 5.65 | yes · yes |
| `dbts_b4` | Chromium 1× | r20000 | 0.79 | 0.777 [0.774–0.781] | 6/6 | 8/24 | 0 | 0.777, 12 | 6.90 | yes · yes |
|  | Chromium 1× | lte-good | 0.79 | 0.833 [0.824–0.841] | 2/2 | 12/24 | 0 | 0.829, 12 | 5.44 | yes · yes |
|  | Chromium 4× | r20000 | 0.82 | 0.811 [0.795–0.821] | 5/5 | 10/24 | 0 | 0.813, 12 | 7.11 | yes · yes |
|  | Chromium 4× | r100000 | 1.95 | 1.881 [1.603–2.018] | 0/11 | 1/24 | 0 | 1.882, 12 | 1.98 | yes · yes |
|  | Chromium 4× | lte-good | 0.81 | 0.900 [0.900–0.900] | 1/1 | 20/24 | 0 | 0.872, 12 | 5.65 | yes · yes |
|  | Firefox 1× | r20000 | 0.81 | 0.800 [0.796–0.803] | 2/2 | 9/24 | 10 | 0.797, 5 | 6.91 | yes · yes |
|  | Firefox 1× | lte-good | 0.80 | 0.837 [0.829–0.846] | 2/2 | 15/24 | 0 | 0.840, 12 | 5.09 | yes · yes |
|  | Firefox 4× | r10000 | 0.83 | — | 0/0 | 12/24 | 20 | —, 0 | nan | — · — |
|  | Firefox 4× | r50000 | 1.55 | 1.982 [1.910–2.274] | 0/10 | 2/24 | 0 | 1.970, 12 | 3.13 | yes · yes |
|  | Firefox 4× | lte-good | 0.87 | 1.242 [1.229–1.293] | 0/3 | 12/24 | 0 | 1.287, 12 | 5.07 | **no** · **no** |
| `ffdms_c1` | Chromium 1× | r20000 | 1.03 | 1.031 [1.030–1.044] | 0/3 | 16/24 | 0 | 1.031, 12 | 4.67 | yes · yes |
|  | Chromium 1× | lte-good | 1.02 | 1.046 [1.042–1.051] | 0/2 | 15/24 | 0 | 1.040, 12 | 3.99 | yes · yes |
|  | Chromium 4× | r10000 | 1.07 | 1.075 [1.070–1.083] | 0/6 | 9/24 | 0 | 1.077, 12 | 9.33 | yes · yes |
|  | Chromium 4× | lte-good | 1.11 | 1.143 [1.143–1.143] | 0/1 | 15/24 | 0 | 1.182, 12 | 4.23 | yes · yes |
|  | Firefox 1× | r20000 | 1.07 | 1.099 [1.088–1.102] | 0/4 | 10/24 | 6 | 1.102, 7 | 4.68 | yes · yes |
|  | Firefox 1× | lte-good | 1.06 | 1.136 [1.136–1.137] | 0/2 | 17/24 | 0 | 1.139, 12 | 3.66 | yes · yes |
|  | Firefox 4× | r10000 | 1.16 | 1.234 [1.234–1.234] | 0/1 | 13/24 | 15 | 1.234, 1 | 9.35 | yes · yes |
|  | Firefox 4× | lte-good | 1.27 | 1.634 [1.632–1.664] | 0/3 | 14/24 | 0 | 1.676, 12 | 3.65 | yes · yes |
| `syn2ds_a3` | Chromium 1× | r5000 | 0.98 | 0.977 [0.973–0.979] | 7/7 | 7/24 | 0 | 0.977, 12 | 20.64 | yes · yes |
|  | Chromium 1× | r30000 | 1.03 | 1.030 [1.008–1.033] | 0/6 | 7/24 | 0 | 1.028, 12 | 3.69 | yes · yes |
|  | Chromium 1× | lte-good | 1.00 | 1.010 [0.998–1.022] | 1/2 | 12/24 | 0 | 1.028, 12 | 4.50 | **no** · yes |
|  | Chromium 4× | r10000 | 1.05 | 1.069 [1.050–1.144] | 0/5 | 8/24 | 0 | 1.063, 12 | 10.77 | yes · yes |
|  | Chromium 4× | lte-good | 1.09 | — | 0/0 | 16/24 | 0 | 1.177, 12 | 4.83 | — · yes |
|  | Firefox 1× | r20000 | 1.06 | 1.076 [1.076–1.076] | 0/1 | 10/24 | 10 | 1.079, 4 | 5.38 | yes · yes |
|  | Firefox 1× | lte-good | 1.05 | 1.133 [1.121–1.154] | 0/3 | 14/24 | 0 | 1.146, 12 | 4.03 | yes · yes |
|  | Firefox 4× | r10000 | 1.15 | — | 0/0 | 9/24 | 18 | 1.199, 1 | 10.73 | — · yes |
|  | Firefox 4× | lte-good | 1.26 | 1.738 [1.687–1.789] | 0/2 | 14/24 | 0 | 1.788, 12 | 4.17 | yes · yes |
| `syn2ds_b3` | Chromium 1× | r5000 | 0.95 | 0.953 [0.950–0.957] | 8/8 | 4/24 | 0 | 0.953, 12 | 12.08 | yes · yes |
|  | Chromium 1× | r100000 | 1.06 | 1.297 [1.204–1.501] | 0/6 | 9/24 | 0 | 1.300, 12 | 0.99 | yes · yes |
|  | Chromium 1× | lte-good | 0.97 | 1.014 [1.000–1.022] | 0/6 | 7/24 | 0 | 1.016, 12 | 2.97 | **no** · **no** |
|  | Chromium 4× | r5000 | 0.97 | 0.980 [0.975–0.990] | 6/6 | 8/24 | 0 | 0.983, 12 | 12.56 | yes · yes |
|  | Chromium 4× | r30000 | 1.09 | 1.156 [1.128–1.175] | 0/3 | 12/24 | 0 | 1.125, 12 | 2.80 | yes · yes |
|  | Chromium 4× | lte-good | 1.03 | — | 0/0 | 17/24 | 0 | 1.105, 12 | 3.44 | — · yes |
|  | Firefox 1× | r30000 | 1.07 | 1.184 [1.101–1.231] | 0/7 | 5/24 | 0 | 1.186, 12 | 2.25 | yes · yes |
|  | Firefox 1× | lte-good | 1.02 | 1.132 [1.122–1.223] | 0/3 | 9/24 | 0 | 1.161, 12 | 2.71 | yes · yes |
|  | Firefox 4× | r10000 | 1.12 | — | 0/0 | 11/24 | 12 | 1.263, 1 | 6.58 | — · yes |
|  | Firefox 4× | lte-good | 1.21 | 2.049 [1.980–2.118] | 0/2 | 14/24 | 0 | 1.979, 12 | 2.87 | yes · yes |

**Where the model misses**, both readings agree on four cells and all four are `lte-good`: Firefox 1× on the two
12- and 10-bit DBT volumes (predicted 0.99, measured 1.007–1.026: a tie read as a loss by the ±0.01 band),
Chromium 1× on `syn2ds_b3` (0.97 predicted, 1.014–1.016), and Firefox 4× on `dbts_b4` (0.87 predicted,
**1.24–1.29**). Firefox at 4× is where the model is furthest off throughout: every one of its `lte-good` cells is
0.29–0.77 above its predicted ratio, on the predicted side but for `dbts_b4`. Chromium's fixed links land within
0.03 of prediction on 15 of 20 cells (every visit paired); the misses are on the side predicted: 100 Mbit/s at 1×,
1.10–1.30 against 1.02–1.06, `dbts_b4` there at 4×, 1.88 against 1.95, and `syn2ds_b3` at 4× on 30, 1.13 against 1.09.

**The two readings agree on both of the rule's decisions and on 17 of the 18 groups both decide**, so by
§Protocol that is the verdict; they disagree on `syn2ds_a3` Chromium 1× (`lte-good` 1.010 strict, inside the ±0.01
band, 1.028 round-paired), which is not conclusive on this host. Firefox's 10 Mbit/s cells are unmeasured on any host
whose dial does not settle in 5 s, `VOID` or not.

**The rule.** (1) The model holds, by kept pairs, for 13 of the 24 series × engine × CPU groups, fails on 5 (the four
cells above, and `syn2ds_a3` Chromium 1× on `lte-good`, 1.010 kept, 1.028 every visit) and is undecided on 6 for an
unpaired cell; every visit paired, 18 hold, 4 fail, 2 undecided (`dbts_a5`, `dbts_b2` Firefox 4×: 10 Mbit/s never
dialled). (2) **No series gains ≥ 5 % on a phone link in both engines at both CPU speeds**: `dbts_b4` gains 13–22 %
on every one but Firefox 4× (1.29 on `lte-good`, 10 Mbit/s unpaired); no other series gains 5 % anywhere ≤ 20 Mbit/s
(best `syn2ds_b3` Chromium 1× on 5 Mbit/s, 0.953, 8 of 8). So no per-link rule is worth building on this data, and
(3) `dbts_b4`'s gain is not a per-series choice in both engines either: Firefox at 4× hands it back. The 4×
cells on 30–100 Mbit/s and on `lte-good` are where the decode on the browser's three cores sets the fill, as the DBT- and mammography-at-scale measurements (queue rows DBTSCALE,
FFDMSCALE) found at 4× on 50 Mbit/s: they place this host's saturation, not a phone's, and nothing past it is claimed.

### Where AV1 fills first, reviewed

*Queue row EVENREVIEW, 2026-10-09.*

The crossover model's predictions against the crossover measurement's numbers (the two sections above), both readings:

| prediction | held? | why |
| --- | --- | --- |
| each cell on its predicted side, Chromium | held on 28 of 30 kept, 31 of 32 round-paired; refuted on `syn2ds_b3` 1× `lte-good` (1.014–1.016 against 0.97), `syn2ds_a3` there not conclusive (1.010 kept, 1.028 paired, against 1.00) | fixed links land within 0.03 on 15 of 20; the misses are `lte-good` |
| the same, Firefox | held on 17 of 20 kept, 19 of 22 round-paired, refuted on the same 3 `lte-good` cells (DBT 1×, a tie read as a loss; `dbts_b4` 4×, 1.29 against 0.87); its 10 Mbit/s cells untested | below |
| AV1's gain where the wire is the clock is its bytes, ≤ 4.9 % (1×, 5 Mbit/s) | held: 2.3–4.7 % at 5 Mbit/s and 1× (0.953–0.977), 1.7–2.9 % at 4× | |
| `dbts_b4` gains 13–22 % on every phone link at both CPU speeds | held in Chromium (0.78–0.87) and Firefox 1× (0.80–0.84); **refuted** at Firefox 4× (`lte-good` 1.29) | Firefox's AV1 decode, below |
| Firefox's AV1 decode is dav1d at 1.6–2.2 × WebCodecs' time (an assumption) | **refuted**: fitted to the paired fixed-link cells it is 2.1–3.3 × (`dbts_a5`, `dbts_b2` 1× on 50 Mbit/s; `dbts_b4` 4× on 50; `syn2ds_b3` 1× on 30) | an assumption from other series, never measured on these |
| the LTE trace behaves as its 16.7 Mbit/s mean | **refuted**, in both engines: every `lte-good` cell at 4× sits above prediction (Chromium +0.02 to +0.09, Firefox +0.29 to +0.77; Firefox 4× would need dav1d at ~4 ×) | *likely, not measured:* the trace delivers in bursts above its mean, so the decoders are the clock for more of the fill than the mean says |

**Conclusive for the rule's two decisions, both readings agreeing:** no series gains ≥ 5 % on a phone link in both
engines at both CPU speeds, so **no per-link codec rule is built**; and `dbts_b4`'s 13–22 % does not hold in Firefox
at 4×, so it is **not a per-series choice for every client either**. *Corrected by CROSSRERUN on whole volumes (below): it is — 0.755–0.778 on every phone link in both engines at both CPU speeds.* The rule's second condition, its input known
before the first frame, is moot: no series passes the first. **Not conclusive** on two things: the model's sides on
`syn2ds_a3` Chromium 1× (strict and round-paired disagree, inside the ±0.01 band) and every Firefox 10 Mbit/s cell,
which no visit here could dial in 5 s. **What it now decides:** ingest keeps HTJ2K for every series measured here,
as the whole-round total-time measurement (queue row TOTAL4) left it; the model ranks the series correctly by fixed link in Chromium but is not a predictor for
Firefox or for a bursty link until its Firefox decode and its link model are fitted on measurement. **What the owner
still chooses:** whether a series like `dbts_b4`, a fifth smaller as AV1 and 13–22 % faster in Chromium and in
Firefox at 1×, is served as AV1 although a slow Firefox client then fills it 1.29 × slower on LTE. *Corrected by CROSSRERUN: on the whole volume that client fills it 0.778 × on LTE; the cost is a slow client on
a 50–100 Mbit/s link, 1.7–2.0 × (§Where AV1 fills first, whole volumes).*

### Where AV1 fills first, whole volumes

*[`lab/av1/delivery/crossover`](../../lab/av1/delivery/crossover/README.md) §Whole volumes, queue row CROSSRERUN.*

[`crossover-protocol.md`](crossover-protocol.md) re-run as the data audit (queue row DATAAUDIT) proposed, 2026-10-11,
by a session given the protocol and its rule: the same harness, payloads (k = 2, `allintra` 7, 0.953, 0.956, 0.760 of
HTJ2K's bytes) and engines, but **whole DBT volumes** (71, 71 and 84 slices; the exams' four images as before), and
Firefox after its slow-link dial fix; 12 rounds (0–11) interleaved, all six sets `sound`. **60 140 / 60 140 delivered
frames exact over 1 416 visits**; 5 Firefox visits gave no result in 600 s (rounds 4–5, none at 10 Mbit/s), and **all
192 Firefox 10 Mbit/s visits dialled** (143 of 192 did not before the fix). `--mutate sample` and `--mutate truth` each
took both variants to 0 exact (Chromium on `dbts_a5`, Firefox on `ffdms_c1`).

**This host is over the protocol's bar, so the verdict is the two readings' (§Protocol, [`queue.md`](queue.md)).** 319
of 1 416 visits are `VOID` (15 % on the fixed links, 34 % on `lte-good`; 5 % in rounds 0–2, 30–37 % in rounds 5–11,
steal under 2 % before every round), so 3–12 kept pairs a cell, n ≥ 10 on 12 of 59. Every visit paired, 57 cells have
n = 12 and 2 have 11. **The two readings agree on every series × engine × CPU group and on both of the rule's
decisions**; they differ on one cell's side, `dbts_b2` Firefox 1× `lte-good`, 0.991 kept against 0.990 paired, the
edge of the ±0.01 band, in a group that fails on another cell either way. Kept, 46 of 59 cells fall on the predicted
side; every visit paired, 47.

| series | engine, CPU | link | predicted | kept: ratio [spread] | AV1 faster / n | VOID | failed | every visit paired: ratio, n | HTJ2K, s | side held |
| --- | --- | --- | --: | --- | --: | --: | --: | --- | --: | --- |
| `dbts_a5` | Chromium 1× | r5000 | 0.96 | 0.954 [0.954–0.954] | 9/9 | 5/24 | 0 | 0.954, 12 | 119.19 | yes · yes |
|  | Chromium 1× | r100000 | 1.04 | 0.974 [0.967–0.984] | 12/12 | 0/24 | 0 | 0.974, 12 | 6.24 | **no** · **no** |
|  | Chromium 1× | lte-good | 0.97 | 0.947 [0.944–0.948] | 7/7 | 8/24 | 0 | 0.947, 12 | 37.14 | yes · yes |
|  | Chromium 4× | r5000 | 0.97 | 0.956 [0.952–0.960] | 9/9 | 3/24 | 0 | 0.956, 12 | 119.30 | yes · yes |
|  | Chromium 4× | r30000 | 1.07 | 0.966 [0.964–0.969] | 8/8 | 6/24 | 0 | 0.966, 12 | 20.13 | **no** · **no** |
|  | Chromium 4× | lte-good | 1.02 | 0.947 [0.941–0.950] | 7/7 | 6/24 | 0 | 0.948, 12 | 37.42 | **no** · **no** |
|  | Firefox 1× | r10000 | 0.98 | 0.956 [0.940–0.956] | 8/8 | 4/24 | 0 | 0.956, 12 | 59.81 | yes · yes |
|  | Firefox 1× | r50000 | 1.05 | 0.965 [0.664–0.970] | 12/12 | 0/24 | 0 | 0.965, 12 | 12.16 | **no** · **no** |
|  | Firefox 1× | lte-good | 0.99 | 0.954 [0.944–0.960] | 7/7 | 7/24 | 0 | 0.959, 12 | 38.40 | yes · yes |
|  | Firefox 4× | r10000 | 1.04 | 0.965 [0.963–0.975] | 11/11 | 1/24 | 0 | 0.965, 12 | 59.88 | **no** · **no** |
|  | Firefox 4× | lte-good | 1.10 | 0.970 [0.964–0.975] | 7/7 | 7/24 | 0 | 0.970, 12 | 38.54 | **no** · **no** |
| `dbts_b2` | Chromium 1× | r5000 | 0.96 | 0.957 [0.956–0.957] | 9/9 | 4/24 | 0 | 0.956, 12 | 234.25 | yes · yes |
|  | Chromium 1× | r100000 | 1.02 | 0.970 [0.965–1.017] | 10/11 | 1/24 | 0 | 0.972, 12 | 12.03 | **no** · **no** |
|  | Chromium 1× | lte-good | 0.97 | 0.980 [0.980–0.981] | 6/6 | 11/24 | 0 | 0.980, 12 | 81.80 | yes · yes |
|  | Chromium 4× | r5000 | 0.97 | 0.958 [0.957–0.958] | 8/8 | 5/24 | 0 | 0.958, 12 | 234.46 | yes · yes |
|  | Chromium 4× | r30000 | 1.04 | 0.967 [0.965–0.970] | 8/8 | 6/24 | 0 | 0.967, 12 | 39.45 | **no** · **no** |
|  | Chromium 4× | lte-good | 1.01 | 0.985 [0.984–0.990] | 6/6 | 7/24 | 0 | 0.984, 12 | 81.98 | **no** · **no** |
|  | Firefox 1× | r10000 | 0.98 | 0.959 [0.959–0.967] | 11/11 | 1/24 | 0 | 0.959, 12 | 117.48 | yes · yes |
|  | Firefox 1× | r50000 | 1.04 | 0.972 [0.786–1.206] | 11/12 | 0/24 | 0 | 0.972, 12 | 23.74 | **no** · **no** |
|  | Firefox 1× | lte-good | 0.99 | 0.991 [0.948–1.037] | 6/8 | 4/24 | 0 | 0.990, 12 | 81.06 | **no** · yes |
|  | Firefox 4× | r10000 | 1.03 | 0.969 [0.963–0.971] | 7/7 | 7/24 | 0 | 0.969, 12 | 117.73 | **no** · **no** |
|  | Firefox 4× | lte-good | 1.08 | 1.012 [1.010–1.014] | 0/4 | 11/24 | 0 | 1.012, 12 | 81.15 | yes · yes |
| `dbts_b4` | Chromium 1× | r20000 | 0.79 | 0.762 [0.751–0.763] | 11/11 | 2/24 | 0 | 0.762, 12 | 51.38 | yes · yes |
|  | Chromium 1× | lte-good | 0.79 | 0.755 [0.754–0.756] | 5/5 | 11/24 | 0 | 0.755, 12 | 75.10 | yes · yes |
|  | Chromium 4× | r20000 | 0.82 | 0.766 [0.765–0.768] | 8/8 | 6/24 | 0 | 0.767, 12 | 51.59 | yes · yes |
|  | Chromium 4× | r100000 | 1.95 | 1.974 [1.907–2.242] | 0/12 | 0/24 | 0 | 1.974, 12 | 10.84 | yes · yes |
|  | Chromium 4× | lte-good | 0.81 | 0.759 [0.757–0.760] | 7/7 | 7/24 | 0 | 0.759, 12 | 75.32 | yes · yes |
|  | Firefox 1× | r20000 | 0.81 | 0.765 [0.732–0.771] | 9/9 | 3/24 | 0 | 0.765, 12 | 51.51 | yes · yes |
|  | Firefox 1× | lte-good | 0.80 | 0.767 [0.717–0.869] | 6/6 | 9/24 | 0 | 0.768, 12 | 76.79 | yes · yes |
|  | Firefox 4× | r10000 | 0.83 | 0.770 [0.770–0.772] | 7/7 | 5/24 | 0 | 0.770, 12 | 102.92 | yes · yes |
|  | Firefox 4× | r50000 | 1.55 | 1.707 [1.580–1.958] | 0/11 | 0/24 | 1 | 1.707, 11 | 20.96 | yes · yes |
|  | Firefox 4× | lte-good | 0.87 | 0.778 [0.728–0.782] | 6/6 | 8/24 | 0 | 0.778, 12 | 75.70 | yes · yes |
| `ffdms_c1` | Chromium 1× | r20000 | 1.03 | 1.031 [1.026–1.038] | 0/9 | 3/24 | 0 | 1.032, 12 | 4.66 | yes · yes |
|  | Chromium 1× | lte-good | 1.02 | 1.036 [1.024–1.042] | 0/7 | 8/24 | 0 | 1.038, 12 | 3.99 | yes · yes |
|  | Chromium 4× | r10000 | 1.07 | 1.072 [1.056–1.082] | 0/8 | 4/24 | 0 | 1.078, 12 | 9.33 | yes · yes |
|  | Chromium 4× | lte-good | 1.11 | 1.155 [1.082–1.163] | 0/6 | 10/24 | 0 | 1.162, 12 | 4.22 | yes · yes |
|  | Firefox 1× | r20000 | 1.07 | 1.097 [1.095–1.112] | 0/4 | 9/24 | 0 | 1.096, 12 | 4.66 | yes · yes |
|  | Firefox 1× | lte-good | 1.06 | 1.108 [0.381–2.642] | 1/6 | 6/24 | 0 | 1.124, 12 | 3.71 | yes · yes |
|  | Firefox 4× | r10000 | 1.16 | 1.218 [1.200–1.240] | 0/8 | 5/24 | 0 | 1.218, 12 | 9.29 | yes · yes |
|  | Firefox 4× | lte-good | 1.27 | 1.629 [1.489–1.658] | 0/4 | 11/24 | 0 | 1.668, 12 | 3.78 | yes · yes |
| `syn2ds_a3` | Chromium 1× | r5000 | 0.98 | 0.978 [0.975–0.989] | 11/11 | 1/24 | 0 | 0.977, 12 | 20.64 | yes · yes |
|  | Chromium 1× | r30000 | 1.03 | 1.030 [1.020–1.052] | 0/8 | 4/24 | 0 | 1.030, 12 | 3.68 | yes · yes |
|  | Chromium 1× | lte-good | 1.00 | 1.027 [1.017–1.077] | 0/6 | 7/24 | 0 | 1.024, 12 | 4.50 | yes · yes |
|  | Chromium 4× | r10000 | 1.05 | 1.062 [1.050–1.073] | 0/10 | 2/24 | 0 | 1.063, 12 | 10.81 | yes · yes |
|  | Chromium 4× | lte-good | 1.09 | 1.193 [1.168–1.217] | 0/6 | 8/24 | 0 | 1.188, 12 | 4.78 | yes · yes |
|  | Firefox 1× | r20000 | 1.06 | 1.073 [0.753–1.089] | 1/9 | 5/24 | 0 | 1.069, 12 | 5.36 | yes · yes |
|  | Firefox 1× | lte-good | 1.05 | 1.108 [1.092–2.659] | 0/6 | 6/24 | 0 | 1.110, 12 | 4.08 | yes · yes |
|  | Firefox 4× | r10000 | 1.15 | 1.191 [1.177–1.210] | 0/7 | 7/24 | 0 | 1.195, 12 | 10.74 | yes · yes |
|  | Firefox 4× | lte-good | 1.26 | 1.602 [1.580–1.831] | 0/3 | 12/24 | 0 | 1.624, 12 | 4.33 | yes · yes |
| `syn2ds_b3` | Chromium 1× | r5000 | 0.95 | 0.954 [0.948–0.960] | 7/7 | 6/24 | 0 | 0.954, 12 | 12.07 | yes · yes |
|  | Chromium 1× | r100000 | 1.06 | 1.197 [1.167–1.315] | 0/9 | 3/24 | 0 | 1.202, 12 | 0.99 | yes · yes |
|  | Chromium 1× | lte-good | 0.97 | 0.999 [0.993–1.009] | 3/5 | 10/24 | 0 | 1.001, 12 | 2.98 | **no** · **no** |
|  | Chromium 4× | r5000 | 0.97 | 0.980 [0.967–1.010] | 7/8 | 5/24 | 0 | 0.984, 12 | 12.56 | yes · yes |
|  | Chromium 4× | r30000 | 1.09 | 1.107 [1.089–1.179] | 0/7 | 6/24 | 0 | 1.115, 12 | 2.80 | yes · yes |
|  | Chromium 4× | lte-good | 1.03 | 1.107 [1.025–1.144] | 0/8 | 5/24 | 0 | 1.096, 12 | 3.38 | yes · yes |
|  | Firefox 1× | r30000 | 1.07 | 1.149 [1.128–2.487] | 0/8 | 3/24 | 2 | 1.148, 11 | 2.27 | yes · yes |
|  | Firefox 1× | lte-good | 1.02 | 1.111 [1.094–1.144] | 0/5 | 8/24 | 2 | 1.126, 11 | 2.73 | yes · yes |
|  | Firefox 4× | r10000 | 1.12 | 1.234 [1.219–1.300] | 0/10 | 2/24 | 0 | 1.234, 12 | 6.53 | yes · yes |
|  | Firefox 4× | lte-good | 1.21 | 1.847 [1.817–2.117] | 0/5 | 8/24 | 0 | 1.905, 12 | 2.85 | yes · yes |

**Where the model misses: the 12- and 10-bit volumes, whole, are AV1's almost everywhere.** All but one HTJ2K-side
cell of `dbts_a5` and `dbts_b2` come out AV1-faster: 0.965–0.974 at 30–100 Mbit/s in both engines at 1× and 4×, 0.965–0.969
on Firefox 4× at 10 Mbit/s, 0.947–0.985 on `lte-good` at 4× in three of four, where 1.02–1.10 was predicted — AV1 faster in 11 or 12 of 12
round-paired visits of each; the one held is `dbts_b2` Firefox 4× on `lte-good` (1.012). `dbts_b2` Firefox 1× there,
predicted 0.99, reads 0.991 and 0.990: a tie on the band's edge. At
100 Mbit/s and 1× HTJ2K fills `dbts_a5` in 6.24 s, 73.1 MB at 94 Mbit/s, so the wire, not the decode, is the clock
there and AV1's 4.7 % fewer bytes lead. *Likely, not measured:* the model's per-series constants were fitted on
every 8th slice, where the decoders' start and the last frames' decode are a larger share of the fill than on a whole
volume. The other miss is row 106's: `syn2ds_b3` Chromium 1× on `lte-good`, 0.999 kept and 1.001 paired against
0.97, a tie. `syn2ds_a3` Chromium 1× there, not conclusive before, now holds in both readings (1.027, 1.024).

**The rule.** (1) The model holds for 15 of the 24 groups in both readings — every group of `dbts_b4`, `ffdms_c1` and
`syn2ds_a3`, and three of `syn2ds_b3` — and fails on 9: all eight of `dbts_a5` and `dbts_b2`, and `syn2ds_b3` Chromium
1×. (2) **`dbts_b4` gains ≥ 5 % on every phone link in both engines at both CPU speeds**: 0.755–0.778 on 10–20 Mbit/s
and `lte-good`, AV1 faster in every kept pair (5/5 to 11/11) and in all 12 round-paired visits of all eight cells.
No other series does: `dbts_a5` gains 5.3 % only on `lte-good` in Chromium (0.947 at 1× and 4×), 3.0–4.6 % elsewhere;
`dbts_b2` at most 4.3 %, and 1.2 % slower on Firefox 4× `lte-good`; the three exams none. So (3) **`dbts_b4`'s gain is a per-series choice, not a per-link one**,
and no per-link rule is worth building. Its price is on fast links at 4×, where the AV1 decode on the browser's three
cores is the fill's clock: 1.97 × HTJ2K's time in Chromium at 100 Mbit/s (95.5 MB in 21.4 s, 36 Mbit/s) and 1.71 × in
Firefox at 50 (21 Mbit/s). That places this host's saturation, not a phone's, and nothing past it is claimed.

**Row EVENREVIEW's verdict, against this.** *No per-link rule* stands. *`dbts_b4` is not a per-series choice for
every client* does not: on the whole volume Firefox at 4× fills it 0.778 of HTJ2K's time on `lte-good` (row 106's 11
slices, 1.24–1.29) and 0.770 on 10 Mbit/s, which no visit could dial then. *The model ranks the series correctly by
fixed link in Chromium* does not hold for whole DBT volumes: it puts their crossover at 30–100 Mbit/s and none falls
below 100 Mbit/s at 1×.

## Client resources

A decoder worker's memory and first use, against HTJ2K's: §Decode time and memory, *Memory and first use*. The
code a page loads is dav1d-WASM's ([`decode/README.md`](../decode/README.md) §dav1d-WASM, the decoder the client
runs, for its size); WebCodecs is the browser's own and adds none.

## Browser and device support

Which engine returns AV1 samples exactly, through which API, and why the others do not:
[`decode/README.md`](../decode/README.md) §AV1 in WebKit and Firefox and §Why, and what would make it exact. How the
client chooses per payload, behind a per-layout probe: [`payload-format.md`](payload-format.md) §Decoder choice, per
payload.

**Phones — blocked on devices** (§Open questions). From source, not run: Android's
public codec API names AV1 Main profiles only (8 and 10 bits; no High, so no 4:4:4 RGB, no
Professional, so no 12-bit), and a handheld's performance class guarantees a hardware Main 10 decoder
at level 4.1, whose 2 359 296-sample picture limit is under both tomosynthesis projection sets (4.9 and
2.6 M samples need level 5.0). WebKit's in-process WebCodecs AV1 decoder is dav1d behind a wrapper
that refuses anything but 8-bit 4:2:0 — so 4:0:0 and 10 bits fail there — unless the GPU process
substitutes a hardware one, which was not traced. Whether a hardware decoder's read-back is exact is
per platform (§Exactness and the decoders). The client asks for `prefer-software`, so Chromium on a phone should run dav1d, as
here; not checked on one.

## Bit depths, signed, colour

### Samples over 12 bits, and signed samples

**What AV1 cannot code in one stream.** AV1 codes at most 12 bits a sample and only
unsigned. Signed data is offset by 2^(B−1), which is reversible (*corrected 2026-10-05: what was built and
measured is an offset of −min of the series, 0 when it has no negative sample — `lab/av1/size.py` `Set.offset`,
[`payload-format.md`](payload-format.md) §Representation; 2^(B−1) is the shift HTJ2K's and JPEG XL's inputs get, `size.py`
`pnm()`. It needs fewer bits: the CT, stored 16-bit signed at −2048..3746, takes 13 bits offset by 2048, 16 by
2^15*); data over 12 bits (stored 16-bit)
needs a split into planes or streams. The high-depth split measurement (queue row DEPTH) measures the options against HTJ2K on the same frames.
On the public series (queue row DATA), measured: the CT spans −2048..3746 (−1097..3746 without its pad), so it does
**not** fit 12 bits after an offset; the cone-beam volume needs 13 bits; MR, fluoroscopy and
ultrasound fit 12 or fewer.

*Measured (the high-depth split measurement; [`lab/av1`](../../lab/av1/README.md) §DEPTH, 44/44 splits exact):* the split to
use is **top11+low** — v ≫ 2 as a 12-bit stream and v & 3 as an 8-bit one, merged `top << 2 | low`.
Bytes over HTJ2K's at libaom's slowest preset: CT 0.918, cone-beam 0.997, and on the series AV1 can
code whole it beats direct coding too — MR 0.990 against 1.034, fluoroscopy 0.946 against 1.024.
Hi/lo bytes is the worst split (1.20–1.37). Two streams decode in the time of one (native dav1d,
within the spread; the merge is 0.05 ms a 512² frame); the 12-bit stream needs dav1d — WebCodecs
refuses 12-bit — while top10+low keeps every stream ≤ 10 bits at 0.994–1.071. Measured on 11- to
13-bit data, and by the tomosynthesis measurement (queue row CONTENT): top11+low 0.943 (12-bit) and 0.946 (10-bit, against
0.977 direct); a full 16-bit series is not. *Corrected by the projections measurement (queue row TAXO):* the rule is **the two low bits
apart**, not top11 — on 14-bit tomosynthesis projections top12+low (v ≫ 2, v & 3) is 0.952 and 0.923
of HTJ2K, and top11+low (three low bits) 0.998 and 1.002. A split frame is two temporal units in one store entry:
the store and the wire stay opaque, but this project's AV1 frame format and `av1-dav1d.js` change,
which is a proposal for [`adr-unit.md`](adr-unit.md) — *built since by the WebCodecs decoder build (queue row WCDEC): the framing and
its fields are [`adr-unit.md`](adr-unit.md) §2, the transforms.*

*Measured (the top10+low WebCodecs measurement, queue row SPLIT10; [`lab/av1/decode/split-webcodecs`](../../lab/av1/decode/split-webcodecs/README.md)):* **top10+low decodes
exactly through WebCodecs** on all four series. Two `VideoDecoder`s, 10- and 8-bit 4:0:0, take the
units together and the samples are merged in the worker. 9 216/9 216 frames were exact across every
variant. Chromium 141 headless decoded the first 18 frames a series in 16 interleaved rounds at 1× and
4×. Each figure is ms a frame, bytes in to merged samples and range out, as the median of round
medians:

| series | OpenJPH | WebCodecs top10+low | dav1d-WASM top11+low | WebCodecs ÷ dav1d-WASM | WebCodecs ÷ OpenJPH |
| --- | --- | --- | --- | --- | --- |
| CT 512² | 5.2 · 19.1 | 13.5 · 38.7 | 29.2 · 121 | 0.46 · 0.32 | 2.6 · 2.1 |
| cone-beam 512² | 4.9 · 17.3 | 19.1 · 64.8 | 38.6 · 162 | 0.50 · 0.40 | 3.9 · 3.7 |
| MR 512² | 5.3 · 19.8 | 15.0 · 45.5 | 33.5 · 138 | 0.45 · 0.33 | 2.8 · 2.4 |
| fluoroscopy 768² | 10.2 · 39.9 | 36.3 · 126 | 83.4 · 351 | 0.44 · 0.36 | 3.6 · 3.2 |

Each cell gives 1× · 4×, and each ratio is the median of paired rounds. WebCodecs was faster than
dav1d-WASM in 128/128 paired rounds and slower than OpenJPH in all of them. Of the gain, the decoder
accounts for nearly all and the split for little: dav1d-WASM on top10+low is 0.89–0.97 of its
top11+low time. On these 18 frames top10+low costs 0.973–1.064 of HTJ2K's bytes and top11+low
0.904–0.998. So top10+low trades AV1's one byte win for a decoder two to three times faster, and it
still ends 2–4× slower than HTJ2K. WebCodecs ran with however many threads Chromium gives it, and
that count was not measured. The dav1d-WASM build is single-threaded. These are container figures on
4 cores with one decoder at a time, not a phone's.

*Measured (the 13–14-bit layout measurement, queue row REP14; [`lab/av1/decode/high-depth`](../../lab/av1/decode/high-depth/README.md)): at 13 and 14 bits.* Two layouts
were compared on every frame of the two 14-bit tomosynthesis projection series and the CT (13 bits
after its offset). **d12** keeps the two low bits apart: v ≫ 2 as a 12-bit stream, which only dav1d
takes. **w10** codes v ≫ (b − 10) as a 10-bit stream and the 4 (or 3) low bits at 8, so WebCodecs
takes both. Both use libaom 3.15.1 with `--tune-content=screen --sb-size=64`, and every frame was
exact natively, through dav1d-WASM and through WebCodecs. Bytes over HTJ2K's at cpu0, then at the
fastest preset within 2 % of it (`--allintra` 7 for d12 and 9 for w10 on the projections, cpu6 on the CT):

| series | d12 | w10 | d12, fast | w10, fast |
| --- | --- | --- | --- | --- |
| projections, system 1, 9 × 1914×2572 | **0.953** | 0.999 | 0.953 | 1.007 |
| projections, system 2, 15 × 1280×2048 | **0.923** | 1.046 | 0.925 | 1.059 |
| CT 100 × 512² | **0.917** | 0.931 | 0.926 | 0.940 |

**The four low bits cost what d12 saved.** At 14 bits, on the sweep's first two frames, the w10 low
stream is 60–71 % of w10's bytes and 2.2× d12's two-bit one. On one projection series w10 is larger than HTJ2K. At 13 bits three low
bits cost only 1.6 % over d12. Decode in headless Chromium through the product's `decoder.js`, ms a
frame, median of 10 interleaved rounds at 1× · 4×, 9 920/9 920 frames exact:

| series | OpenJPH | d12, dav1d-WASM | w10, WebCodecs | w10, dav1d-WASM | w10 ÷ d12 |
| --- | --- | --- | --- | --- | --- |
| projections, system 1 | 93 · 396 | 622 · 2 665 | 246 · 1 023 | 586 · 2 520 | 0.39 · 0.38 |
| projections, system 2 | 53 · 216 | 294 · 1 277 | 141 · 579 | 302 · 1 315 | 0.48 · 0.45 |
| CT | 4.9 · 15.2 | 27.4 · 111 | 13.8 · 41.0 | 28.3 · 112 | 0.51 · 0.37 |

WebCodecs was faster than d12 in 60/60 paired rounds. It is still 2.6–2.8× OpenJPH, against 5.5–7.1×
for d12. The decoder accounts for the gain: dav1d-WASM on w10 takes 0.94–1.04 of its d12 time.

Total time used the five-link total-time measurement's harness (queue row TOTAL): links, CPU, rig and Williams order unchanged, 12 rounds, n = 10–12
a cell, 28 of 1 080 visits `VOID` and dropped. **44 640/44 640 frames were exact.** Each HTJ2K cell gives
the median seconds to every frame on the page. Each layout cell gives the median of round-paired
ratios to HTJ2K, at 1× · 4×:

| series | variant | 5 Mbit | 20 Mbit | 50 Mbit | LTE | Wi-Fi |
| --- | --- | --- | --- | --- | --- | --- |
| CT, 13 bits | HTJ2K, s | 26.7 · 26.7 | 6.81 · 6.82 | 2.87 · 2.88 | 5.41 · 5.37 | 11.3 · 11.1 |
| | d12, dav1d | 0.92 · 0.92 | 0.92 · 0.93 | 0.93 · 1.52 | 0.94 · 1.02 | 0.90 · 0.93 |
| | w10, WebCodecs | 0.93 · 0.93 | 0.93 · **0.94** | 0.94 · **0.94** | 0.95 · **0.96** | 0.87 · 0.95 |
| projections, system 1, 14 bits | HTJ2K, s | 60.0 · 60.3 | 15.2 · 15.5 | 6.27 · 6.54 | 14.0 · 14.4 | 28.5 · 28.7 |
| | d12, dav1d | **0.96 · 0.99** | **0.99** · 1.10 | 1.04 · 1.63 | **0.95** · 1.07 | **0.98** · 1.02 |
| | w10, WebCodecs | 1.00 · 1.01 | 1.01 · 1.04 | 1.03 · 1.11 | 1.01 · 1.04 | 1.01 · 0.98 |
| projections, system 2, 14 bits | HTJ2K, s | 47.9 · 48.0 | 12.1 · 12.3 | 5.03 · 5.18 | 9.21 · 9.36 | 21.8 · 22.2 |
| | d12, dav1d | **0.93 · 0.94** | **0.95** · 1.01 | **0.97** · 1.46 | **0.94** · 1.03 | **0.95 · 0.95** |
| | w10, WebCodecs | 1.05 · 1.05 | 1.05 · 1.07 | 1.06 · 1.11 | 1.10 · 1.13 | 0.99 · 1.09 |

* **At 13 bits w10 is the layout.** It is within 1 % of d12 wherever the wire is the clock and wins
  every cell, 0.87–0.96. At 4× it holds 0.94–0.96 on 50 Mbit and LTE, where d12 takes 1.52 and 1.02.
  Its first frame comes 4–30 ms before HTJ2K's on every cell.
* **At 14 bits d12 is the layout, and only where the wire is the clock.** At 1× it wins on every link
  but system 1 at 50 Mbit (0.93–0.99). At 4× it wins at 5 Mbit (0.94–0.99) and on system 2's Wi-Fi,
  and loses 1–63 % elsewhere: HTJ2K wins those cells, but for system 1's Wi-Fi at 4×, where w10 is
  0.98. w10 carries four low bits. It is 0.98–1.11 on system 1 and 0.99–1.13 on system 2, which is
  its bytes (0.999 and 1.046). WebCodecs' faster decode does not pay back four low bits at 14 bits.
* **The first frame is HTJ2K's at 14 bits** on every cell but one: d12 is 89–572 ms behind it at 1×
  and 0.89–2.4 s at 4×, and w10 25–239 ms and 211–471 ms (16 ms ahead on system 1's LTE at 1×).
* **Saturation.** As the five-link total-time measurement found: at 4× on 50 Mbit (and on 20 Mbit for the 5-megapixel
  projections), dav1d-WASM's decode on the browser's three cores is the fill's clock. Nothing is
  claimed about a phone.

**Verdict, 13 and 14 bits:** at 13 bits store top10+low (w10, WebCodecs), which is 0.931 of HTJ2K's bytes and
wins or ties every cell. At 14 bits store the two low bits apart (d12, dav1d-WASM), which is 0.92–0.95
of HTJ2K's bytes and 0.93–0.99 of its fill time where the wire is the clock, and HTJ2K wherever a slow
CPU meets a link of 20 Mbit or more. w10 is the 14-bit choice on one cell only.

*Checked (the split exactness check, queue row SPLITOK; [`lab/av1/exact/split`](../../lab/av1/exact/split/README.md)): the split is exact at every depth and
layout a rule could pick.* Every b = 8…16 bits after the offset, unsigned and signed, at every k = max(0, b − 12) …
max(b − 8, 4), payload format widened to match ([`payload-format.md`](payload-format.md) §Built): every value split and merged
back in the writer and the reader; 8 280 synthetic frames (seven geometries from 1 pixel wide to 256², ramps holding
every value, extremes, noise, a pad at the series minimum), 540 frames of 1914×2572 and 4096×5120 at the
fastest preset, and all 3 310 frames of the nine real series at each of
their k, cpu0 and the shipped preset, exact natively, in Node and in Chromium, Firefox and WebKitGTK, each decoder the
one its engine should choose — WebCodecs in Chromium wherever every stream is ≤ 10 bits, dav1d-WASM elsewhere; and 20
mutations caught. Nothing in the split stops a per-depth rule: the per-depth split measurement (queue row SPLITTIME) may pick any k of this range on bytes and time.

*The breast family's depths (the breast-family measurement, queue row BREAST, [`FIXTURES.md`](../FIXTURES.md) §AV1 data): nothing presented or
reconstructed there exceeds 12 bits* — four FFDM and four synthesized-2D series of 10–12 bits, four DBT slice series of
10–12; only the raw projections (14 bits, three systems) and a digitized film (16, a ~12-bit scan stretched) exceed
it. *Also at scale (the mammography-at-scale measurement, queue row FFDMSCALE):* 30 FFDM exams of three systems, 12 bits for presentation and 14 raw. On a third system's projections plain, k = 2 and w10 are within 1 % (0.962–0.971 of HTJ2K,
[`lab/av1/bytes/breast`](../../lab/av1/bytes/breast/README.md)).

*Real 9-, 15- and 16-bit series and two more signed CTs (the missing-depths measurement, queue row DATA3, [`lab/av1/bytes/breast`](../../lab/av1/bytes/breast/README.md)
§Row DATA3's series): exact at every k of the split exactness check's matrix, natively, in Node and in Chromium, Firefox and WebKitGTK.*
The best variant per series at cpu0 is k = 0 at 9 bits (0.910 of HTJ2K), k = 1, 2 or 3 at 10–13 bits (0.899–0.989), and w10
at 15 and 16 bits, where AV1 only ties (0.996, 1.001); the adopted k = 2 is best on two of nine. Plain and optimized
payloads refuse 15–16 bits by name, and k = 3 a 16-bit series. The per-depth split measurement ranks the variants by time.

*Rare levels mapped out (the exception-map measurement, queue row REMAP, [`lab/av1/bytes/remap`](../../lab/av1/bytes/remap/README.md)): the map buys the decoder, not
bytes.* Two of three projection systems are 12-bit data plus one saturated level (16383: 11 % and 0.6 % of samples),
the CTs and the cone-beam 12-bit data plus 0.0003–0.02 % of rarer bright samples. Clamped into a 12-bit window with
the outliers in a deflated per-frame map (1–10 KB a series), coded as one 12-bit stream the series is 2.6–13 % larger
than the k = 2 split on all six; split at k = 2 after the map it is the split's size (−0.1…+0.05 %) with every
stream ≤ 10 bits, so WebCodecs decodes it in 0.46–0.71 of the split's dav1d-WASM time (60/60 paired rounds, Chromium
141 in the container, 1× and 4×, 1 920/1 920 frames a throttle exact against the source); against w10 it is 1.05–1.34×
the time for 5 % and 12 % fewer bytes on the projections and 1.5 % on two CTs, 4.4–4.8 % more on the third CT and
the cone-beam. A palette of high parts gives the same at k = 2; at L = 0 (histogram packing) it halves the 16-bit film,
for HTJ2K as much as for AV1 (0.576 and 0.571 of HTJ2K on the source). Proposed in [`payload-format.md`](payload-format.md)
§Proposed: a remapped plane; not built into the product.

*A split payload's two streams through two decoders (the mixed decode, queue row MIXDEC, [`lab/av1/decode/mixed`](../../lab/av1/decode/mixed/README.md)).*
Where the top is over 10 bits, dav1d-WASM decodes both streams today, and **the 8-bit low stream is 17–38 % of a
13-bit frame's decode and 34–54 % of a 14-bit one's**. Built behind decoder config `mixed` (off by default; removed from the client 2026-12-01, last at `014822c5e`): the
low to WebCodecs, started before the top's dav1d-WASM decode, dav1d-WASM taking it wherever the `g8` probe fails
(Firefox and WebKitGTK). Exact on every frame of the six 13- and 14-bit series at every k and on the split exactness check's synthetic
set, in all three engines, each stream from the decoder expected; 11 mutations caught. In Chromium a frame decodes
in **0.46–0.87 of today's time** (faster in 120/120 paired rounds) but **1.04–2.16× w10's**, whose streams are
both WebCodecs'; a fill at 4× on 50 Mbit takes **0.77–0.90 of today's** (131/131), 0.91–1.14 of w10's — tying or
ahead where w10's four low bits cost bytes (the 14-bit projections, 0.91–1.02) — and 0.93–1.18 of HTJ2K's, winning on
two CTs where today loses 18–23 %. Containers, not phones; whether the flag becomes the client's choice is the
owner's.

*The split per depth, by bytes, decode and total time (the per-depth split measurement, [`lab/av1/delivery/split-rule`](../../lab/av1/delivery/split-rule/README.md)).*
Eleven real series of 9–16 bits, every variant k a rule could pick (d12 = max(0, b − 12), 2, 3, w10 = max(0, b − 10)),
every frame exact: 59 280/59 280 decoded through `decoder.js` and 246 760/246 760 filled on the five-link total-time measurement's harness.
**WebCodecs' variant decodes fastest on every series** (1.59–4.12× HTJ2K's time a frame, dav1d-WASM's 12-bit top
5.6–11.6×), and by total time the layout per depth is: **9 bits k = 0** (the samples whole, 0.93–1.01 of HTJ2K's
fill; k = 2 and 3 1.01–1.07); **10 bits k = 2** (0.95–0.99); **11 bits a tie** of k = 1–3 (0.99–1.02); **12 bits
k = 3 or 2** within 0.02 of each other (0.94–1.02); **13 bits k = 3 = w10** on every cell (0.91–0.98, first frame
within 20 ms of HTJ2K's), where k = 2 takes 1.66–1.68 at 4× on 50 Mbit; **14 bits k = 2 or 3** where the wire is
the clock (0.92–0.99) and HTJ2K where a slow CPU meets 20 Mbit or more (k = 2 1.02–1.69, w10 1.01–1.13); **15 and 16
bits HTJ2K on every cell** (w10 1.02–1.16, d12 1.08–3.11). The adopted k = 2 is the rule at 10–12 and 14 bits, and
loses only at 9 bits (to the whole samples) and at 13 (to k = 3) — adopted as ingest's rule (queue row SPLITRULE),
[`payload-format.md`](payload-format.md) §The split per depth. Containers, not phones.

### The bit split, explained

AV1 codes at most 12 bits a sample, unsigned, and WebCodecs takes at most 10 (§Exactness and the decoders). A
deeper or signed sample is therefore stored as two streams of one payload, and the decoder puts it back.

1. **The offset.** A signed series is shifted by −min of the series, so every sample is ≥ 0, and *b* is the bits
   that then holds ([`payload-format.md`](payload-format.md) §Representation at ingest).
2. **The split.** For a chosen k, the **top** is v ≫ k and the **low** is v & (2^k − 1). The top is coded in the
   smallest AV1 depth (8, 10 or 12) that holds b − k bits; the low as an 8-bit 4:0:0 stream.
3. **Who decodes what.** A top of ≤ 10 bits goes to WebCodecs where the engine's probe of that layout passed, and
   to dav1d-WASM otherwise; a 12-bit top always to dav1d-WASM. The low goes to the same decoder (to WebCodecs
   under decoder config `mixed` until its removal on 2026-12-01: §Samples over 12 bits, *A split payload's two streams through two decoders*). `av1-frame.js` merges
   `(top << k) | low` and subtracts the offset.
4. **One DICOM frame, one payload.** The header carries `bits`, the top's `depth`, `split` = k, `signed` and
   `offset`; the frame is the top's length, the top's temporal unit, then the low's — one store entry, one ask
   ([`payload-format.md`](payload-format.md) §Payload).

*A worked example.* A 12-bit fluoroscopy sample v = 2731 at k = 2: the top is 2731 ≫ 2 = 682, in a 10-bit stream
WebCodecs takes, and the low is 2731 & 3 = 3; the decoder returns (682 ≪ 2) | 3 = 2731. A CT stored as signed
−2048…3746 takes offset 2048 and needs 13 bits (0…5794), so k = 3: the sample −997 is stored as 1051, the top
1051 ≫ 3 = 131 at 10 bits and the low 1051 & 7 = 3; the decoder returns ((131 ≪ 3) | 3) − 2048 = −997.

**Why split at all.** Over 12 bits there is no other way into one AV1 stream, and at 12 bits a 10-bit top is what
opens WebCodecs. Below that the low bits are close to noise: coded apart they cost about what any coder spends on
them, and the top's prediction no longer has to carry them, so the represented frame is smaller than the whole one
(§Bytes, the high-depth split and AV1-alone bytes measurements, queue rows DEPTH and LLSIZE; §Bytes, the low-stream
measurement's deflated low bits, queue row ENCX). **Which k at which depth** is
the adopted per-depth rule (queue row SPLITRULE), [`payload-format.md`](payload-format.md) §The split per depth, measured by total time in the
per-depth split measurement (§Total time, *The split per depth*). The split against the literature and its patents:
[`split-prior-art.md`](split-prior-art.md).

## Random access and on-demand

Every payload today is one key frame (G = 1), so an ask decodes one frame and the fill runs on every decoder, as
HTJ2K's does. What a group G > 1 would cost and whether it pays:

### Frame groups

**One frame, or a group of frames, as the unit.** Inter prediction (a frame coded from its
neighbours) is where AV1 is expected to beat HTJ2K on size; intra-only AV1 against lossless HTJ2K is
not expected to win by much. *Expected, not measured* — the lossless-bytes measurement (queue row SIZE) measures it.
*Measured since: inter does not pay on any target series measured, and the decision, G = 1 on every type, is
[`frame-groups.md`](frame-groups.md).*

What inter costs is **random access**, and a viewer has it even with no timeline: a stack is
scrolled both ways and jumped across (a reference line clicked, a linked series, a key image, the
middle slice first). Here that is the ask during a fill ([`WIRE.md`](../WIRE.md) §An ask during a
fill). With a group of G frames that only decode in order:

* an ask for frame N costs the bytes and the decode of every frame from N's keyframe up to N — up to
  G frames instead of one;
* the fill is decoder-bound ([`decode/README.md`](../decode/README.md)), and frames in one group
  decode one after another on one decoder: decoders run in parallel only across groups, so G bounds
  the fill's parallelism from above;
* once a frame is decoded and cached nothing changes — frames are decoded once
  ([`ARCHITECTURE.md`](../ARCHITECTURE.md)).

So G trades bytes on the wire against the ask's latency and the fill's parallelism. A G of 1 keeps
today's model; any G > 1 makes the group a unit of delivery (an ask names a frame and receives its
group from the keyframe, or the client keeps the group's decoder state). The lossless-bytes and decode-time measurements (queue rows SIZE, SPEED) give
the curve. The shape is proposed in [`adr-unit.md`](adr-unit.md): a `codec` field in the bundle's
metadata, one decoder module per codec behind `decoder.js`, and for G > 1 the group as the
*client's* unit — an ask for N is `request_frames [k … N]`, a group goes to one decoder — with the
wire, the store and the server unchanged. *Built since (the group-as-item build, queue row GOP), the simplest form:* a group is the
payload, an ask for N asks k … k+G−1, a group decodes in order on one decoder, every frame exact on a
G = 8 and a one-group set; no wire, store or server change was needed (`adr-unit.md` §3, *Built*).

*Scope (the frame-group re-scoping, queue row GOPSCOPE, 2026-10-08), for every result on groups in this file.* **Outside the target series**
([`series.md`](series.md)): the fluoroscopy, MR and RGB ultrasound of the lossless-bytes measurement, the tomosynthesis projections of the projections measurement
(FOR PROCESSING views), and any CT or MR; their group results stand as measured and decide nothing for AV1.
**Inside**: the DBT slice series — four volumes from three reconstruction systems (the tomosynthesis and breast-family measurements, queue rows CONTENT and BREAST, two of
them in both) — and the breast ultrasound cine, whose one open source is a lossy recording (the provenance audit, queue row DATAGUARD); no ABUS
or angiography is open. What was measured on DBT, and no more: libaom 3.15.1 alone, alt-ref off (exactness requires
it), a keyframe at exactly every G, two presets; G = 1, 2, 4, 8, 16 and whole on two volumes coded whole (the tomosynthesis measurement),
G = 8 and 16 only on the k = 2 split (the breast-family measurement). "Inter does not pay" in this file means *on those volumes, at those
settings*; whether it pays on DBT is asked again, theory first (the frame-group theory, measurement and review, queue rows GOPTHEORY, GOPMEASURE, GOPREVIEW). *Answered
(the frame-group review): on DBT it does not — 15 sound volumes from three systems, the best gain +1.51 % on one and
every other larger at every G > 1 (*corrected 2026-10-30*: this read "under the 20 % line", a bar that is not a
finding, [`frame-groups.md`](frame-groups.md) §3), because adjacent slices share little noise (median ρ
0.11–0.22, against the ½ inter needs); the encoder variants that gain at all (alt-ref on, SVT-AV1, up to +3.2 %) are
lossless only on one system's 8-bit tops. Cine, ABUS and angiography stay open for want of sound data (the frame-group measurement
below; the review is [`frame-groups.md`](frame-groups.md) §T4a).*

**Frame groups, to a rule fixed before the data (the frame-group measurement, 2026-10-08,
[`lab/av1/bytes/frame-groups`](../../lab/av1/bytes/frame-groups/README.md)).** On the middle 16 slices of 15 sound DBT volumes, five
from each of systems A, B and C, libaom `good` 6 with alt-ref off makes every G ≤ 16 larger than intra on 14 series;
the one gain is +1.51 % (cpu0 on three series: at most +0.13 %). **DBT stays at G = 1**, on those numbers against
what a group costs ([`frame-groups.md`](frame-groups.md) §3; *corrected 2026-10-30*: this read "conclusively by the
rule", whose 20 % is not a finding). Alt-ref on and SVT-AV1 inter are not lossless on a 10-bit top; on system B's 8-bit
streams they gain at most +3.19 % and +2.43 %. At 4× ([`../decode/README.md`](../decode/README.md) §A slow CPU, emulated) an ask at every G > 1 also takes longer than one
HTJ2K decode plus the wire time its saved bytes buy, and the client's dav1d-WASM path cannot
decode a split series in groups at all (its low unit flushes the top's references). Breast
ultrasound cine, ABUS and angiography runs have no sound data here and get no decision.

## Progressive / preview

### Preview

**A lossy picture first.** The rule is that every frame ends bit-exact; a lossy picture shown first and
replaced by the exact frame keeps it. Whether a lossy first picture is acceptable in the product is
the owner's ruling, not a measurement's; who regulates or advises on lossy viewing, by modality and for the breast
family, and the measures they validated, are in [`visually-lossless.md`](visually-lossless.md) (in the US, no lossy mammogram or DBT
frame for primary interpretation). *Measured (the lossy-preview measurement, queue row PREVIEW; [`lab/av1/delivery/preview`](../../lab/av1/delivery/preview/README.md)),
fluoroscopy and the ultrasound cine; no angiography run was available:*

* **Bytes and quality, against the source.** Lossy AV1 (libaom 3.15.1, cpu6) at G = 8:
  fluoroscopy at CRF 20 is **0.78 % of the exact HTJ2K bytes at 43.9 dB** (12-bit peak; max \|Δ\|
  433 of 4095), coded as 10-bit 4:0:0 so WebCodecs takes it; the ultrasound at CRF 32 is **7.0 % at
  34.2 dB** (max \|Δ\| 109), 4:2:0 capping any colour preview at 43.8 dB before coding. HTJ2K's own
  preview, its half-size resolution prefix, is 26 % and 32 % of the bytes at 27.6 and 26.6 dB.
* **Decode.** dav1d-WASM decodes a lossy frame 1.1–3.3× slower than OpenJPH decodes the exact one,
  and 3–11× slower than OpenJPH's half-size prefix; WebCodecs 2.4–13× faster than dav1d-WASM and
  faster than OpenJPH's exact decode on every cell (headless Chromium, this container, 1× and 4×,
  15 interleaved rounds, 68 640 frames matching their references).
* **What it buys, arithmetic over those numbers** (three decoders, frames in order; nothing serves
  a preview, so no transfer ran): on 5 Mbit/s the cine is playable **74–124× sooner on fluoroscopy
  (0.12–0.20 s against 14.8 s) and 14× sooner on the ultrasound (2.0 s against 28.8 s)**, 4–32×
  sooner than HTJ2K's prefix-first order. Every frame is exact later by the preview's share of the
  bytes: +0.8 % and +7 %. At 50 Mbit/s and 4× through dav1d-WASM the ultrasound's preview (1.21 s)
  is later than HTJ2K's prefix (0.93 s); through WebCodecs it is 0.24 s. One group for the whole
  series puts the preview on one decoder and gives most of it back (3.52 s at 4×, 50 Mbit/s);
  G = 8 is within 1–16 % of its bytes.

*Measured (the embedded-codec measurement, queue row EMBED; [`lab/av1/bytes/embedded`](../../lab/av1/bytes/embedded/README.md)), all seven sets: one intra
codestream that is a preview first and exact at its end.*

* **JPEG 2000 Part 1 with quality layers** and **progressive lossless JPEG XL**: their numbers are
  [`../codecs/jpeg2000.md`](../codecs/jpeg2000.md) and [`../codecs/jpeg-xl.md`](../codecs/jpeg-xl.md), each §Progressive /
  preview. An embedded preview is free in bytes and dear in decode: JPEG 2000's is the only small one, and it makes
  every exact frame several times slower to decode.

*Measured (the preview-plus-residual measurement, queue row RESID; [`lab/av1/delivery/residual`](../../lab/av1/delivery/residual/README.md)), every public
series and both tomosynthesis volumes (queue rows DATA and CONTENT):* the exact frame as **the preview plus a lossless residual** (source − preview, one
offset per series), not the preview and then the whole exact frame.

* **Bit-identical lossy output**, so the residual is exact on every decoder: dav1d-WASM and
  WebCodecs matched native dav1d on 13 440/13 440 preview frames (8-bit 4:2:0, 10-bit 4:0:0), and
  preview + residual matched the source on 16 800/16 800. The colour preview's conversion back to
  RGB must then be integer arithmetic, the same in every client.
* **Bytes: the preview is free.** Preview (G = 8, cpu6) + residual in HTJ2K is **0.947–1.002 of
  HTJ2K alone** at each series' best CRF (8 or 20; 0.947–1.021 over every CRF): −5.3 % on the
  ultrasound, −5.0 % on CT, +0.2 % on 12-bit tomosynthesis — where preview-then-HTJ2K costs +0.1 %
  to +22 %. The residual in AV1 is better only on 10-bit tomosynthesis (0.930) and worst on colour
  (1.13–1.61). So AV1's preview, too, need not come on top of the exact frame.
* **Decode: it is not.** Preview + HTJ2K residual + the add takes **1.31–1.89× HTJ2K alone's time**
  through WebCodecs at 1× (1.23–1.74× at 4×) and 2.1–3.1× through dav1d-WASM; with the residual in
  AV1, 4.9–11×. Headless Chromium, this container, first 16 frames, 15 interleaved rounds.

Serving a preview — or a residual in place of the exact frame — is a second representation of a
frame in the store and on the wire: structural, and not proposed here.

*One scalable payload instead (the two-layer scalable measurement, queue row SVCQ; [`lab/av1/delivery/scalable/two-layer`](../../lab/av1/delivery/scalable/two-layer/README.md)).* A lossy
base layer and a lossless top predicted from it, in one AV1 payload (libaom 3.15.1's real-time
encoder, two spatial layers, base half or full size at quantizer 20–55): **every top frame exact,
and the total 0.95–1.04 of single-layer lossless AV1** on fluoroscopy, MR and the ultrasound —
scalability is nearly free; a half-size base is 0.03–2.4 % of HTJ2K's bytes at q 40–55 and
decodes in 2–13 % of a lossless frame's time. But the payload carries lossless AV1's size, **1.04–1.64
of HTJ2K's**, against a separate preview plus exact HTJ2K at 1.008 and 1.07 above; and the exact
frame decodes 3–30 % slower than single-layer AV1 (dav1d-WASM, Chromium 141 and Node, 1× and 4×,
n = 15 interleaved). `av1-dav1d.js` opened dav1d with `all_layers` 1, which returned the base and then
failed on such a payload (*corrected by the scalable-payload decoder build, queue row SVCDEC:* the wrapper dropped the rest of the unit after
the first picture; it now returns the base as a preview and then the exact frame, [`adr-unit.md`](adr-unit.md) §6); WebCodecs returns the top exactly but cannot be asked for the base, only
fed its units. The preview-plus-residual measurement's preview plus HTJ2K residual (0.947–1.002 of HTJ2K's bytes, 1.31–1.89× its
decode) beats it on both. *Bases before tops, proposed (the bases-first proposal, queue row SVCORDER):* each frame as two
entries, layer-major — the base alone, then the whole unit — so a fill is every base and then every
exact frame with the wire, the store's format and the server unchanged, for the base's bytes twice
([`adr-unit.md`](adr-unit.md) §5).
*Which shape (the scalable-shape sweep, queue row SVCSHAPE; [`lab/av1/delivery/scalable/shape`](../../lab/av1/delivery/scalable/shape/README.md)).* Over 20 shapes
on all nine series (spatial ½ and ¼, a full-size lossy base, three layers, temporal layers, base q
20–60, keyframe interval; over 12 bits the two low bits apart), every exact frame exact: **a
quarter-size base at q 40 has the least overhead everywhere** — 0.968–1.003 of single-layer lossless
AV1's bytes, the exact frame 0.97–1.10× its decode, the base 0.01–0.36 % of HTJ2K's bytes at 30 dB
(ultrasound) and 34–47 dB (grey), so a series' bases are playable in 0.01–0.11 s at 1× and 0.06–0.5 s
at 4× on 5–50 Mbit/s, decode-bound (arithmetic over measured bytes and dav1d-WASM decode, Chromium 141,
n = 10 interleaved). A full-size q 20 base is 1–5 % smaller on CT, MR, fluoroscopy and the
ultrasound, but a full-size base decodes 5–32 % slower (q 40); a third layer, temporal layers and shorter keyframe intervals
buy nothing. No shape moves the payload off lossless AV1's size: 0.94–1.59 of HTJ2K's.
*The base through WebCodecs (the WebCodecs-base measurement, queue row WCBASE; [`lab/av1/delivery/scalable/webcodecs-base`](../../lab/av1/delivery/scalable/webcodecs-base/README.md)).*
WebCodecs has no operating point, but dropping the OBUs with `spatial_id` > 0 from a unit — the
unit's prefix, byte for byte the encoder's own base-only stream — makes it return **the base,
identical sample for sample to native dav1d's at operating point 1**, while a decoder fed the whole
unit returns the exact frame: 534/534 each on the ultrasound, the fluoroscopy and MR as their top
10 bits, and synthetic grey 10 and RGB 8, half- and full-size bases at q 40; 12 bits refused (the WebCodecs capability probe, queue row
WCAP). Flushing a unit for its picture needs G = 1, since WebCodecs wants a key chunk after every
flush (−1 to +1 % bytes on the grey series, +7–13 % on the ultrasound); past G = 1,
`optimizeForLatency` returns each base from its own unit with no flush. Against the scalable-payload decoder build's
dav1d-WASM preview, unit sent to picture in the contract: **0.65× on the ultrasound at 1× and
0.36–0.76× on every series at 4×** (faster in 87/90 paired rounds; ultrasound half-size base 12.6
against 36.5 ms), but 1.1–1.3× — slower — on the 2–4 ms grey bases at 1×. The base is 7–36 % of
WebCodecs' own exact frame (headless Chromium 141, this container, 15 interleaved rounds,
19 440/19 440 pictures matched). Not built into `av1-webcodecs.js`.
*Bases first, measured (the bases-first measurement, queue row 40; [`lab/av1/delivery/bases-first`](../../lab/av1/delivery/bases-first/README.md)).* The bases-first proposal's
layer-major layout built in the lab — entry i the base, entry F + i the whole unit, a lab decoder
worker through the downloader's `decoderWorker` seam, the downloader, server and store unchanged —
with the scalable-shape sweep's shape (a quarter-size base at q 40, one keyframe) on the fluoroscopy and the
ultrasound, the five-link total-time measurement's rig (queue row TOTAL) at 5/20/50 Mbit/s, 1× and 4×, 13 interleaved rounds, n = 4–13 a cell,
27 456/27 456 frames exact, 6 864/6 864 bases equal to native dav1d's at operating point 1, none
late. **Every frame is on screen 0.13–0.15 s (fluoroscopy) and 0.33 s (ultrasound) after the fill's
issue at 1×, 0.33–0.36 s and 1.0–1.1 s at 4×, at every rate** — against 1.7–15.2 s and 3.2–29.4 s
for HTJ2K's exact series, a 5–101× lead on the fluoroscopy and 2.9–90× on the ultrasound, least at
4× on 50 Mbit/s; the first picture is 68–170 ms against HTJ2K's 280–1 117. **The bases cost 0.06 %
(fluoroscopy) and 0.35 % (ultrasound) of HTJ2K's bytes again, and the exact fill 0–8 % over the
same encoder's single-layer stream** (most at 50 Mbit/s and at 4×, where decode is the clock). What
the shape costs is not the layers but its one keyframe and lossless SVC's size: the series is one
group, decoded in order on one decoder, and the payload is 1.07 and 1.59 of HTJ2K's bytes, so the
exact series lands at 1.07–1.09× (fluoroscopy) and 1.59–1.60× (ultrasound) HTJ2K's time at 5 Mbit/s and 4.5× (fluoroscopy) and 7.4×
(ultrasound) at 4× on 50 Mbit/s — where intra AV1 is 1.8× and 2.3×. Container numbers, not a phone's;
not adopted (owner, 2026-10-04). A shape with a keyframe every 8 frames would decode across
decoders; not run.

*LCEVC as the preview's enhancement (the LCEVC study, queue row LCEVC; [`lab/av1/bytes/lcevc`](../../lab/av1/bytes/lcevc/README.md),
answered from the decoder's source, no trial).* MPEG-5 Part 2 has no lossless mode, but at step
width 1 its dequantisation is the identity and its residuals are added at 2^−f of a sample (f = 7,
5, 3, 1 at 8–14 bits), so an exact frame is reachable in principle at 8 and 10 bits with either
transform and at 12 bits with the 2×2 (256/256 offset classes; the 4×4 not proven, 36/36 patterns
tried reachable). **At 14 bits it is not**: 128 of 256 offset classes of a 2×2 block are
unreachable, and the decoder stops at 14, so the 13-bit CT and cone-beam cannot end exact. No trial
was possible then: **no open LCEVC encoder exists** — *wrong, corrected 2026-10-31:* MPEG's reference
software (LTM 5.5, ISO/IEC 23094-3 Amd 1) carries an encoder under BSD, free from ISO, though it takes
no AV1 base and does not choose exact residuals without a patch; its decoder uses the same fixed
point, so the reach above holds for AV1 + LCEVC at 8–12 bits (*derived*). An offline trial is now
possible, a product path is not: the web decoder draws 8-bit RGBA through WebGL with no samples back,
and both codes' BSD licences grant no patents, which the licensor licenses alone for royalties
([`licensing.md`](licensing.md); the re-check and a pre-registered protocol in
[`lab/av1/bytes/lcevc`](../../lab/av1/bytes/lcevc/README.md) §Re-checked 2026-10-31). *Re-checked
2026-11-02 for FFmpeg:* it encodes no LCEVC; it decodes through LCEVCdec (`--enable-liblcevc-dec`),
and from 9.0 hands back samples at 8–14 bits, YUV and grey, with an AV1 base wired through dav1d's
T.35 metadata (not run). That is the first native decode returning samples — a convenience for the
offline trial, not an independent decoder for it, not an encoder, not lossless, and not a browser
path: no FFmpeg WASM build with LCEVC was found (*unverified* that none exists)
([`lab/av1/bytes/lcevc`](../../lab/av1/bytes/lcevc/README.md) §Re-checked 2026-11-02).
*For lossy viewing (the owner, 2026-11-02; theory, no trial):* **not worth building on present evidence**. LCEVC's gain is the base codec's work moved to a quarter of the area, with sparse detail added cheaply (MPEG's verification test: −46 % to −14 % MOS BD-rate over AVC to VVC, and a PSNR loss against VVC); a visually lossless DBT stream must carry dense full-size sensor noise, so base AV1 + LCEVC is expected at about AV1 alone's bytes or above (*derived*), and the only web decoder draws 8-bit RGB, so 10–12-bit window/level is lost. No medical or noisy-content result was found. One offline bytes measurement decides it (LCEVCRATE, proposed) ([`lab/av1/bytes/lcevc`](../../lab/av1/bytes/lcevc/README.md) §Lossy viewing).

*HTJ2K's own progression, a candidate beside this line (the owner, 2026-11-02):* theory, a prediction and a
protocol, not run, in [`../decode/README.md`](../decode/README.md) §HTJ2K progressive, resolution and quality. Today's
codestream is resolution-progressive already; its quality progression spans one bit-plane or pays for every earlier HT
set, and OpenJPH writes and reads neither. Predicted: a first picture as soon as the scalable preview's, every large
slice exact at display scale in under a third of the exact series' time, but every slice pictured at the base's size
7–46× later on 5 Mbit/s.

*Parked by the owner on 2026-10-03, kept for the decision later* (the owner's focus, §Where AV1 stands): the
preview plus an HTJ2K residual, the separate preview then exact HTJ2K, the embedded intra codecs and LCEVC — each
measured above.

### Quality profiles

*The owner, 2026-11-02: most roles would scroll a cine-like series as a lossy AV1 stream meant to be visually
lossless, and some could ask for the exact frame, never by default ([`../glossary.md`](../glossary.md), *quality
profile*).* Measured, 2026-11-02 to 2026-11-08, in three places:

* **Bytes** — [`lab/av1/profiles`](../../lab/av1/profiles/README.md) §Profiles bytes, measured; **decode** — the same
  file, §Profiles decode, measured (2026-11-04).
* **Quality** — [`lab/av1/metrics`](../../lab/av1/metrics/README.md) §Quality metrics, measured (2026-11-08), all
  four shards: 27 series, 1 650 cells, every rung Q 1 … 56 at G 1, 8, 16. On the 19 DBT volumes, stored form: the
  coding error reaches the frame's own noise after Q 8 on system C, Q 8–12 on B, Q 4–8 on A, at 0.09–0.28 of
  HTJ2K's bytes, where the pixel metrics also bend (B: Q 12); **no rung, not even Q 1, keeps every displayed grey
  level within 1**; the VL view's error stays below the step between neighbouring slices to Q 16 (12–24 by series),
  at 0.006–0.073 of HTJ2K's. Nothing is called visually lossless: that needs readers (§6 there, not run). Claimed
  for the named fixtures only; breast ultrasound cine and ABUS are missing. Corrected in place: the 2026-11-05
  reading had three shards (20 series), "A: Q 4" on two of A's five volumes, and called this error the preview's.
* **Against window width** — [`window-q.md`](window-q.md) (2026-11-09, from the same rows). Q 8 keeps the coding error
  within the frame's own noise at every window width, and no higher Q does. It does not keep the error under one display
  level at any width narrower than the stored range. Holding it under one level at every header preset takes Q 1–2 on
  12-bit DBT and Q 4 on 10-bit DBT. Which of the two VL is to mean is for readers to decide.
* **Decode, measured 2026-11-04** (§7's amended protocol: six 4-core hosts, 108 rounds, pooled; §*Profiles decode,
  measured (amended)* there). D1, D2 and D3 are each **refuted**. At 1×, a lossy frame through WebCodecs costs
  1.05–2.24× an HTJ2K exact frame. A jump at G 16 through dav1d-WASM costs 3.8–13× one at G 1, against a 5–9 band.
  Residual decode + add costs 1.42–1.69× an HTJ2K frame, against 0.9–1.1. Claimed for `dbts_a1`, `dbts_b1` and
  `dbts_c1` (one DBT volume per system), Chromium 141, ≤ 4× only; no cine.

### The scalable preview as a tool — a candidate

**An independent candidate (branch `claude/av1-svc-preview`, 2026-10-31): theory and a pre-registered protocol, nothing
measured, built or run for it** (*measured since, on the DBT volumes: 6*)**. It merges only if the protocol below finds it
interesting.** The owner's question:
which layers, which qualities, how many, for which frames, in which order. Sources are [P1]–[P8] at the end;
measured inputs are the rows above, by file, row and commit. Arithmetic of ours is *derived*; what no source holds is
*unverified*.

**1 · The tool's dimensions, and what the standard and the encoder allow.**

| dimension | AV1 [P1] | libaom 3.15.1 [P2] | measured here |
| --- | --- | --- | --- |
| number of layers | up to 4 spatial and 8 temporal: "Bit j+8 is equal to 1 if spatial layer j should be decoded (for j between 0 and 3)" (§6.4.1); up to 32 operating points (`operating_points_cnt_minus_1`, f(5), §5.5.1) | `AOM_MAX_SS_LAYERS 4`, but without a reference config "[1, 3]" spatial and "[1, 3]" temporal (`aomcx.h`, `aom_svc_params_t`) | 2 and 3 spatial, L1T2/L1T3, L2T3 (`lab/av1/delivery/scalable/shape/README.md` §Bytes, `258e42b`) |
| each layer's scale | a frame may predict from a reference down to 1/16 and up to 2× its size: "FrameWidth <= 16 * RefUpscaledWidth" and "2 * FrameWidth >= RefUpscaledWidth" (§6.8.6); the predefined modes are 2:1 or 1.5:1 (§6.7.5) | any `scaling_factor_num/den` per spatial layer, "den … greater than or equal to the num" (`aomcx.h`); the example's defaults are ½, and ¼ + ½ for three (`examples/svc_encoder_rtc.cc`) | ¼, ½ and full size |
| each layer's quality | a layer may be the same size, better: "an increase in spatial resolution, or an increase in spatial fidelity (increased SNR)" (§6.2.3); each layer is its own frame with its own `base_q_idx` (§6.8.11), and lossless is `CodedLossless` per frame (§6.8.2) | `max_quantizers[]`, `min_quantizers[]` per layer (`aomcx.h`); one quantizer per layer needed the lab's `--layer-q` patch to the example (queue row 18) | base q 20/40/60, top q 0 |
| which frames get a preview | a subset of frames is a temporal operating point: data of `temporal_id` T "only allowed to reference … T' <= T" (§6.2.3), so every 2nd or 4th base is the base's temporal layer 0 of an L2T2/L2T3 stream (*derived*); a window starting anywhere needs a random access point there (§7.6.2–7.6.3) | layering modes 7 and 8 (2 or 3 spatial × 3 temporal) | all frames (row 40); L2T3 +3–6 % bytes (row 25) |
| delivery order | the base is a prefix of its unit: OBUs "within a temporal unit in non-decreasing order of spatial_id values" (§7.5) | — | layer-major, bases first (row 40, `40f91bd`); frame-major is one entry a frame (row SVCDEC); viewport-first not built |
| top predicted from the base, or coded alone | both: "a spatial layer that uses no inter-layer prediction … and a spatial layer that uses inter-layer prediction only at key frames" (§6.7.5; the `S2T1` modes) | mode 5's top references "LAST and GOLDEN" — its own previous top and its base (`svc_encoder_rtc.cc`, `case 5`); an alone top is the reference config's choice (*derived*, not tried) | predicted (rows 18, 25, 40); alone is the lossy-preview measurement's separate preview (row 12) |

The decoders: libaom's decoder takes an operating point, "at most 31", and can output "one frame per spatial
layer" (`aomdx.h`, `AV1D_SET_OPERATING_POINT`, `AV1D_SET_OUTPUT_ALL_LAYERS`); WebCodecs' `VideoDecoderConfig`
has no member that names one (§VideoDecoderConfig [P3]), and a chunk is "a single temporal unit" ([P3], AV1
registration §EncodedVideoChunk data), so a base reaches it only as a unit cut at the first OBU with `spatial_id`
> 0 — which returns the base exactly as native dav1d (row 31, `b3c4f83`). It refuses 12 bits (row 3), so on the 12-bit
DBT volumes the base and the exact frame go through dav1d-WASM, or the series is split (`payload-format.md`) and
**a split series takes no preview today** ([`adr-unit.md`](adr-unit.md) §6).

**What the standard does not settle, and the rows have:** a third layer bought nothing on any series (row 25), and
the quarter base at q 40 had the least overhead everywhere. What they did not try is the cost that dominated row 40:
**one keyframe makes the whole series one group on one decoder**, so the exact series is decode-bound (4.5× and 7.4×
HTJ2K's time at 4× on 50 Mbit). A keyframe every 8 costs about 1 % on the DBT crops (row 25: half q 40 at 1.010 and 1.012 of single with
`k 8`, against 1.002 with one keyframe, `dbt12_ea1141` and `dbt10_ea1141`) and lets three decoders share the exact series (*derived*). And on 12-bit
DBT a predicted top inherits the unsplit 12-bit stream's size — single-layer `svc_encoder_rtc` at 1.057 of HTJ2K on
`dbt12_ea1141` (row 25) against the shipped split at 0.948 on `dbts_a1` (row 95, `lab/av1/bytes/dbt-at-scale/README.md`
§Bytes, `k = 2`) — while the base it predicts from is 0.03 % of HTJ2K's bytes. **Predicting the top saves at most
the base's share; keeping the shipped exact payload and sending the base beside it may cost less** (*derived* across
two sets and two encoders; the protocol decides). *Corrected by 6: true of a top predicted at 12 bits whole, 1.097–1.137
of the shipped payload; split like the shipped payload, the predicted top is 0.983–0.999 of it, under the alone
base's 1.000–1.007.*

**2 · Costs and benefits, as functions of the link and the CPU** (*derived*; every input a row). F frames; H the
series' HTJ2K bytes; s the exact payload ÷ H; β the bases ÷ H; R the link's rate; c the CPU cap; d_b(c), d_x(c),
d_h(c) a frame's base, exact AV1 and HTJ2K decode on one decoder; m the decoders sharing the exact frames (1 for one
keyframe; up to the client's three at a keyframe every k ≤ F/3); t₀ the ask's round trip and the first decode.

* **Extra bytes:** βH, the base sent twice in layer-major entries (0.06 and 0.35 %, row 40), or once if the top is
  coded alone. **Extra decode:** F·d_b(c) — the base decoded alone, and again inside its unit when the top is predicted.
* **The first useful picture of frame i, bases first:** t_p(i) ≈ t₀ + (i + 1)·max(βH/(F·R), d_b(c)), the bases in
  order on one decoder. Every base: t_P ≈ t₀ + max(βH/R, F·d_b(c)) — decode-bound at every measured rate (rows 25, 40).
* **The exact series:** t_X ≈ t₀ + max((β + s)·H/R, F·d_x(c)/m), against HTJ2K's t₀ + max(H/R, F·d_h(c)/3).
  Link-bound below R* = (β + s)·H·m / (F·d_x(c)); above it, the layers' price is the decode.
* **What a preview is worth on frame i:** t_x(i) − t_p(i), and only if the reader reaches frame i before t_x(i).
  At a scroll of v frames a second from frame 0, frame i is reached at i/v: the preview pays on the frames with
  t_p(i) ≤ i/v < t_x(i). v is the reader's, *unverified*, measured by the protocol as a parameter.

On the three DBT volumes, with row 95's HTJ2K bit rates and row 25's per-pixel decode times scaled by pixel count,
s = row 25's single over HTJ2K × the quarter's over single (1.06 at 12 bits, 0.94 at 10) (*derived*; linear
scaling *unverified*; container numbers, not a phone's):

| volume | H, MB | H/R at 5 · 20 · 50 Mbit/s | every quarter base, 1× · 4× | exact, one decoder, 1× · 4× | R*, one decoder, 1× · 4× |
| --- | --- | --- | --- | --- | --- |
| `dbts_a1` 12-bit, 56 × 1142×1785 | 67.8 | 108 · 27 · 11 s | 0.15 · 0.6 s | 10 · 45 s | 55 · 13 Mbit/s |
| `dbts_b1` 10-bit, 50 × 2560×3328 | 108 | 172 · 43 · 17 s | 0.7 · 2.9 s | 28 · 125 s | 29 · 7 Mbit/s |
| `dbts_c1` 12-bit, 69 × 976×2513 | 70.7 | 113 · 28 · 11 s | 0.2 · 0.9 s | 15 · 67 s | 39 · 9 Mbit/s |

So on DBT every slice could have a picture in 0.15–2.9 s where the exact volume takes 11–172 s on the link alone;
and with one decoder the exact volume is decode-bound at 4× above 7–13 Mbit/s, which a keyframe every 8 moves up to
three times higher.

**3 · Best use cases, predicted.**

* **Series:** many large frames whose exact series is long on the link — **DBT first**: whole volumes are 68–108 MB
  in HTJ2K, the bases ~20–55 kB (*derived*: the crops' 0.03–0.05 %, row 25). The ultrasound cine and ABUS: untested;
  the only measured ultrasound is lossy-sourced (row DATAGUARD), where lossless SVC was 1.59 of HTJ2K (row 40), so an
  alone top is the likelier shape there (*unverified*).
* **Actions:** opening a volume and **fast scrolling** through it — the whole point is t_P ≪ t_X; a **jump** to a slice
  far from the fill, where a window of bases around it lands in t₀ plus a few base decodes; a **fill**, only as the
  background that the previews let start later. A single **ask** gains little: its base is ahead of its exact frame by
  about s·H/(F·R) — 0.5 s for a `dbts_a1` slice at 20 Mbit/s (*derived*).
* **Links and devices:** slow and lossy links, and slow CPUs where the bases still decode in about a second. Phones
  are emulated by the 4× cap; on a phone, WebKit's in-process WebCodecs takes 8-bit 4:2:0 only (§Browser and device support).
* **When it does not pay:** where t_X is already short beside the reader's pace (a small series on a fast link);
  where the reader asks one frame and waits; where the preview is too small to be useful — a quarter of a
  1142-wide slice is 286 wide, against a phone's 1 000-odd device pixels (§A frame at the level the screen needs,
  [`decode/README.md`](../decode/README.md)); whether a 36–40 dB quarter or half preview is clinically useful for
  scrolling DBT is the owner's ruling, *unverified* by any source here; and wherever d_x(c)/m makes t_X worse than the
  shipped representation's by more than the preview saves.

**4 · How a viewer would use it** (*derived* from the consumer's contract, [`adr-unit.md`](adr-unit.md) §5–§6):

* **Opening:** ask the bases of a window around the opening slice, then the rest of the bases, then the exact
  frames from the opening slice outwards; draw each frame's base, marked a preview, until its exact pixels land.
* **Fast scrolling:** draw the exact frame if held, else its base, else the nearest held picture; ask nothing new.
* **Settling** (no scroll for a pause τ, the protocol's parameter): `requestExactFrame(N)`; the ask ends the fill
  and is served next, and the rest resumes.
* **A jump:** the bases of the window around N, then exact N.
* **What the client must know to choose:** per frame, none / preview / exact; the series' `layers` and the base's
  size; its decoder (≤ 10 bits through WebCodecs, else dav1d-WASM); its own R from the fill's arrivals and its own
  d_b, d_x from the warm-up and the first frames (§Warming the decoders, [`decode/README.md`](../decode/README.md));
  and the reader's v. With those it asks bases only where t_x(i) is predicted later than the reader's arrival at i.

**5 · The protocol, pre-registered for a separate session.** Not run (*run on the DBT volumes, 2026-10-31: 6*).

* **Stage 1, offline** (`shape.py`'s method, row 25): every shape coded, every exact frame and every base checked;
  bytes, base PSNR and max |Δ| against the source (its box mean when scaled), d_b and d_x at 1× and 4×.
  * layers ∈ {2, 3}; base scale ∈ {¼, ½} (three layers: ¼, ½, full); base q ∈ {20, 40, 60} (three layers: the
    middle at q/2); keyframe every 8, and one keyframe on the ¼ q 40 shape as row 40's link;
  * the top **predicted** from the base, or **alone**: the base as its own stream, the exact entry the shipped
    payload (split k = 2 on 12 bits, `payload-format.md`);
  * on the 12-bit volumes, the predicted shapes also as a split, the scalable stream coding the top bits.
  * A shape is dropped if another has no more bytes, no slower d_b and d_x, and no lower base PSNR on every volume;
    at most four go on.
* **Stage 2, end to end** (row 40's rig and decoder worker; the downloader, server and store unchanged): the
  surviving shapes × delivery order ∈ {layer-major, frame-major, viewport-first: a ±8-slice window of bases around
  the asked slice, its exact frame, then layer-major}; controls HTJ2K exact, HTJ2K's half-size prefix first
  (row 12) and the shipped AV1 representation; an A/A arm (HTJ2K twice) for the resolution (`lab/scripts/aa_rule.py`).
* **Actions, scripted:** open and fill; a jump to slice F/4 at 1 s; a scroll from slice 0 at v ∈ {5, 15, 30}
  slices/s, settling for τ = 0.5 s on the last.
* **Content:** `dbts_a1`, `dbts_b1`, `dbts_c1` (`lab/av1/fetch_data.py`); the breast ultrasound cine and ABUS set
  when it arrives, after its provenance is sound (row DATAGUARD's check), the same grid.
* **Links and CPU:** 5, 20, 50 Mbit/s fixed, and 20 Mbit/s with 2 % loss and with ±20 ms jitter (row LOSSLINK's
  impairments); 1× and 4× through `lab/scripts/cpu_throttle.mjs`; the host's saturation stated, nothing claimed past it.
* **Order:** cells in a Williams order (`lab/order.mjs`), every variant inside every round, a fresh browser per cell,
  ≥ 10 rounds.
* **Metrics, each as a function of R and c:** t_p(i) and t_x(i) per frame; first picture; t_P; t_X; wire bytes;
  decode time, base and exact; on the scroll, the share of slices reached that showed exact, a preview or nothing;
  after settling, the time to the exact frame; and the model above against the measured t_P, t_X.
* **Exactness:** every exact frame against its frame digest, every base against native dav1d at its operating
  point, no preview drawn after its exact frame; each check mutated first (CLAUDE.md §Measurement).
* **Interesting, if and only if**, on at least two of the three volumes and beyond the A/A resolution: one shape
  and order with every frame exact; **t_P ≤ 0.2 × HTJ2K's exact series** at 5 and 20 Mbit/s, 1× and 4×; on the
  scroll at v = 15, more slices reached show a picture than with HTJ2K's prefix first; and **t_X within 1.10× and
  bytes within 1.02× of the shipped representation's** in every cell. If only alone tops pass, the finding is a base
  stored beside the shipped payload — a second representation, structural, proposed then. If none passes the cost
  clause, the branch is not merged and this section records why.

**6 · Measured, 2026-10-31: the DBT volumes** ([`lab/av1/delivery/scalable/tool`](../../lab/av1/delivery/scalable/tool/README.md)).
`dbts_a1`, `dbts_b1` and `dbts_c1` whole, fetched and SHA-256-checked. **Not run:** the breast ultrasound cine and
ABUS cells (their dataset had not arrived); the frame-major and viewport-first orders; the jump and the settle;
50 Mbit/s, 2 % loss and ±20 ms jitter; ≥ 10 rounds (3 ran, n = 1–3 a cell after the relay's `VOID`s). The scroll is
read off each fill's per-frame times, the viewer asking nothing new while scrolling (4), not scripted.

* **Stage 1, every shape** (50 codings, 3 000/3 000 tops exact; decode dav1d-WASM, headless Chromium 153, 1× and 4×,
  10 interleaved rounds, 3 680/3 680 frames exact). **Predicting the top costs nothing once it is split:** with
  v ≫ 2 coded at 10 bits under the shipped low bits, every predicted shape is **0.983–0.999 of the shipped payload's
  bytes** on the 12-bit volumes, and 0.996–1.024 whole on the 10-bit `dbts_b1` — against 1.097–1.137 unsplit at
  12 bits (1's derivation held for that coding only; corrected there). An alone base adds 0.01–0.69 %. Quarter
  bases are 0.009–0.17 % of HTJ2K's bytes at 34.9–46.4 dB and decode in 1.7–4.8 ms at 1×, 7.7–22 ms at 4×; the
  predicted exact frame decodes 0.73–1.03× the shipped payload's through the same decoder. Fourteen shapes are
  undominated and within 1.02 of the shipped bytes; the protocol names no ranking for its four, so the four run are
  the quarter base, two layers, a keyframe every 8, at q 20 (the best base passing everywhere) and q 40 (the named
  shape), alone and predicted.
* **Stage 2, open and fill, layer-major** (the total-time rig, 5 and 20 Mbit/s, 1× and 4×, 288 visits, 29 `VOID`).
  **Every slice has a picture 0.28–1.10 s after the fill's issue, 0.003–0.025 of HTJ2K's exact series
  (27.8–175 s); the exact volume lands at 0.999–1.007 of the shipped payload's time alone and 0.989–1.022
  predicted**, for 1.000–1.002 and 0.989–1.007 of its bytes. The first picture comes at 69–256 ms (HTJ2K 744–4 340,
  its half-size prefix 306–1 250). Scrolling at 15 slices/s from the issue, 84–97 % of slices reached show a
  picture; with HTJ2K's prefix first, none (its prefixes need 7.6–47.6 s). The A/A arm: 0.998–1.003.
  16 794/16 800 frames exact and 10 500/10 500 bases as native dav1d over every visit; the six are one `VOID` visit
  where a predicted group's exact frames failed to decode (the product's group-order check; failed, not wrong;
  *diagnosed since: 7*, WebCodecs' stall guard flushing a slow frame mid-group). Container numbers, not a phone's;
  the links run never reached the host's ceiling and nothing is claimed above 20 Mbit/s.
* **The model in 2:** it gave every quarter base 0.15–0.7 s at 1× and 0.6–2.9 s at 4× on one decoder; measured,
  0.28–0.61 s and 0.45–1.10 s — the groups of 8 spread the bases over three decoders, and t₀ is 0.07–0.26 s.
  Its one-decoder exact volume (10–125 s) never bound: three decoders kept every exact series link-bound.
* **The rule:** **interesting** — all four shapes, alone and predicted, pass every clause on all three volumes in
  every cell run (t_P ≤ 0.2 × HTJ2K's, more slices pictured than prefix-first at 15 slices/s, t_X ≤ 1.10× and bytes
  ≤ 1.02× the shipped payload's, frames exact on every kept visit). Predicted tops pass, so the finding is not only a
  base stored beside the shipped payload; either way the stored representation changes — structural, proposed
  separately. The verdict stands on the cells run: the rule's "every cell" includes the 50 Mbit/s, loss and jitter
  cells and the other orders, not run, and n is below the protocol's 10. A predicted top on an odd-sized volume
  needs the encoder's padding cropped in the product payload; the lab checked the padded frame.

**7 · The failed visit, diagnosed (2026-11-02).** Reproduced and fixed on the lab path; the detail and the commands
are in [`lab/av1/delivery/scalable/tool`](../../lab/av1/delivery/scalable/tool/README.md) §The failed visit.

* **What failed.** Round 2, `dbts_b1`, 5 Mbit/s, 4×, predicted q 40: exact frames 10–15, the rest of the group of 8
  that frames 8 and 9 began. Frame 9 came 4.69 s after frame 8. In the cell's nine visits every other step between
  frames 0 and 20 took 2.4–3.8 s, so frame 9's decode ran past 2 s (*derived*, `rows.jsonl`).
* **The cause, ours.** `client/decode/av1-webcodecs.js` flushes a unit that has given neither a frame nor an error
  after 2 s. The guard is there for a unit that never will (§WebCodecs without a flush,
  [`decode/README.md`](../decode/README.md)), but a slow frame trips it too. The flush gives the frame, so frame 9
  was exact. It also ends the group. WebCodecs [P3] §4.5 `flush()`: "Set [[key chunk required]] to true", and
  `decode()`: "If [[key chunk required]] is true: If chunk.type is not key, throw a DataError". Chromium 153 throws
  `A key frame is required after configure() or flush()` on frame 10. `av1.js` then tries dav1d-WASM, which never held
  the group. It refuses by name, and its message is the one in the row, so the WebCodecs error is hidden.
* **Reproduced** (headless Chromium 153, `cpu_throttle.mjs`): a 16-frame 10-bit grey lossless series at `dbts_b1`'s
  2560×3328, a keyframe every 8. At 4× its frames take up to 2.8–3.2 s and only 2–3 of 16 decode, the rest failing
  by name, in 3 rounds. At 1×, 16/16.
* **Fixed, lab path only.** `av1-webcodecs.js` reads `stallMs` from the decoder config. The default stays 2 000 ms,
  so the product is unchanged. The tool's worker sets 10 000 ms, the downloader's `decodeMs`. At 4×: 16/16 in each
  of 3 rounds, interleaved with the 2 s runs. A unit with no frame still fails by name, with the rest of its group,
  and the next group is exact (*since 2026-12-22*, `claude/replaced-decoder-group`: after its group is decoded again from the keyframe, once a group a visit).
* **Proposed, not built (the product's, structural).** (a) At G > 1 a fixed bound loses whole groups on any CPU
  slow enough for one frame to take 2 s. That is a phone on `dbts_b1`-sized frames (*derived*). The bound would need
  to tell a slow frame from one that never comes. Whether WebCodecs can tell them apart is *unverified*:
  `decodeQueueSize` is "The number of pending decode requests. This number will decrease as the underlying codec is
  ready to accept new input" [P3], which is not a completion signal. Re-asking the group from its keyframe after a
  mid-group flush also works. *Built 2026-12-22* (`claude/replaced-decoder-group`): once a group a visit, on a new decoder. A CPU that
  stalls on the same frame again still loses the group's rest (*derived*; not run under `cpu_throttle.mjs`). (b) Where dav1d-WASM refuses a delta unit it never held, `av1.js` should report the
  WebCodecs error instead.
* **Safety: none on exactness.** No wrong frame was shown, and the per-frame check was not involved. It bears on
  availability: six slices stayed on their previews for the rest of the visit, since the downloader does not re-ask
  a group whose decode failed. A viewer must keep marking such slices as previews ([`adr-unit.md`](adr-unit.md) §6).
  At the product's G = 1 the path cannot happen: every unit is a keyframe and is flushed anyway (*derived*). Part 6's
  verdict stands, because the visit was a `VOID` and dropped. How close the kept visits' exact frames came to 2 s is
  *unverified*, because the rows hold no per-frame decode time.

**8 · The bit split under a scalable top, audited (2026-11-02; theory and code reading, nothing run but 7).**
`payload-format.md` §Is the split safe? audits the split at G = 1 with the top intra. That audit is on branch
`claude/av1-split-safety` (`ed2ee4f`), not yet on this branch or `main`. This part asks what changes when the exact layer is the split top predicted from a lossy
base: the payload of part 6's predicted variants. That payload has a 10-bit top (v ≫ 2) of two spatial layers and
the shipped low unit beside it. On the 10-bit `dbts_b1` it is one whole stream.

*What does not change.* The split happens before coding, so its arithmetic and preconditions P1–P6 are untouched
(*derived*). A lossless top frame comes back exact whatever it predicts from. Lossless reconstruction is a
prediction plus a residual coded without loss, and the clip is the identity on the samples' range (§Is the split
safe? 2) (*derived*). The lossy base only moves the prediction.

*What does change:*

| | what can go wrong | what holds it today | shown |
| --- | --- | --- | --- |
| S1 | a top frame not `CodedLossless` | the encoder's top at quantizer 0 (`--layer-q`) | stage 1, 3 000/3 000 tops, native dav1d. The product's ingest gate decodes each frame alone, which no predicted top can be: **a gate for groups is not built** |
| S2 | a decoder reconstructs the lossy base, scaled ×4, differently from the encoder, so every top predicted from it is wrong | AV1 [P1] §General decoding process: "When film_grain_params_present is equal to 0, decoders shall produce output frames that are identical in all respects". The top's inter-layer prediction is the scaled-reference path, which an intra G = 1 frame never takes | native dav1d 1.5.4, dav1d-WASM 1.5.4 and Chromium 153's WebCodecs, every frame run (6). Any other decoder: not shown |
| S3 | the decoder returns a lower layer as the frame | AV1 [P1] §General sequence header OBU semantics: the operating point's choice "depends on the capabilities of the chosen implementation"; §Output process: applications "are expected to only display one frame from each temporal unit … the highest spatial layer that is both within the operating point and present within the temporal unit. Other applications may set their own policy". Chromium sets `s.all_layers = 0` ("Only output the highest spatial layer", [P4]). `av1-dav1d.js` walks to `_av1_top_layer` and refuses a unit whose last layer is lower. **Firefox** leaves dav1d's default, "output all spatial layers of a scalable AV1 biststream (default 1)" ([P5], [P6]; *derived* from the setting's absence). `av1-webcodecs.js` keeps a chunk's *first* frame, so in Firefox it would keep the base (*derived*, not run) | Chromium: 6. Firefox: not run; its WebCodecs is exact only for 8-bit grey as 4:2:0 and 8-bit GBR ([`../decode/hardware.md`](../decode/hardware.md) §4.2), so plain-RGB ultrasound is where it would arise. A quarter base under a split is refused by the merge's size check (`av1-frame.js` `end`). **A whole stream, or a full-size lossy middle (10's three-layer shape), passes every check but the frame digest** |
| S4 | the lossy base merged with the low bits | `av1.js` hands the base on with `split: 0`, and the tool's worker does the same | 10 500/10 500 bases as native (6) |
| S5 | a unit decoded out of its group | `continues` (`av1-payload.js`), by name | 7 |
| S6 | an odd size: the encoder pads the top one row taller than the shipped low | the merge refuses the mismatch by name | the lab re-coded the low padded (6); a product payload needs the top cropped before the merge, not built |
| S7 | film grain on the base | the grain is applied at output, after "The reference frame update process … saves the current frame state into the reference frames" ([P1] §Decode frame wrapup process), so a grained base cannot reach the top's prediction (*derived*). The encoder asks for none (*unverified* for `svc_encoder_rtc`) | not run |
| S8 | a 12-bit top through WebCodecs | WebCodecs is refused above 10 bits (§Exactness and the decoders); the split top is 10 bits | 6 |
| S9 | **dav1d-WASM, one instance for top and low** | `av1.js` decodes the low unit on the top's instance as a keyframe. That flushes dav1d and clears `last`, so the next top unit fails by name: queue row 100's "fails every split group", now with a predicted top (*derived* from `av1-dav1d.js`, not run). Stage 1 decoded the low on its own instance and never met it | not run. **Every browser that sends a 10-bit grey top to dav1d-WASM (Firefox, WebKit) loses 7 of every 8 exact frames of a predicted split series**: failed, not wrong |
| S10 | the stall guard ends a group | 7 | 7 |

**Shown:** on Chromium 153, both the split and the whole predicted top come back exact, frame for frame, on the
three DBT volumes. The bases equal native dav1d's at the base operating point. **Not shown:** any other engine or
decoder (S2, S3); dav1d-WASM as the product drives it (S9); a gate that decodes groups at ingest (S1); the crop (S6);
grain (S7); 12-bit predicted tops in a browser. Each of S1–S10 ends as a failed frame or a digest mismatch, never a
frame shown as exact, **as long as the series carries frame digests**. Without them, S2 and S3 show a wrong frame
marked only "unchecked" (`decoder.js`; *derived*). **Proposed, not built:** a scalable series is served only with
digests, and a chunk that gives more than one frame is refused. The base itself is lossy by design. It is shown
marked as a preview and replaced (`adr-unit.md` §6); 10 measures its error.

**9 · Does WebCodecs decode scalable AV1? (2026-11-02, sources; measured where a row says so).**

**In plain words:** the specification neither promises nor forbids it. Chromium decodes such a stream in software
and returns the top layer, exact at 10 bits. No engine has a hardware path for it. Firefox and Safari have no exact
path above 8 bits for any AV1 stream.

* **The specification** [P3]: a chunk is "a single temporal unit (Section 7.5 of [AV1])". `VideoDecoderConfig` names
  no operating point (1), and `scalabilityMode` and `svc` metadata belong to the encoder ("If encoderConfig.scalabilityMode
  describes multiple temporal layers…"). The decoder's answer to a scalable unit is left to the engine.
* **Chromium, software** (dav1d inside the engine): "Only output the highest spatial layer. `s.all_layers = 0;`" [P4],
  at dav1d's default operating point 0. *Measured:* exact 10-bit grey predicted tops in Chromium 153 (6); exact 8-bit
  RGB 4:4:4 and 10-bit grey tops, and bases cut by dropping `spatial_id` > 0, in Chromium 141 (row 31). 12 bits: refused
  above 10 bits (§Exactness and the decoders). 4:0:0 is taken in software.
* **Chromium, hardware** (VA-API, D3D11 and VideoToolbox share `AV1Decoder`): a stream whose operating point 0 has
  more than one spatial layer is a decode error: "Spatial layer decoding is not supported" [P7]. Temporal layers
  alone are allowed ("In case of an only temporal layer encoding e.g. L1T3 … We allow this case"). Android's
  MediaCodec path does not run through that front end: *unverified*. The client asks for `prefer-software`
  ([`../decode/hardware.md`](../decode/hardware.md) §4.1), so no hardware path is reached today.
* **Firefox**: dav1d at its defaults, so every spatial layer is output ([P5], [P6]; *derived*, not run). Its
  WebCodecs refuses 4:0:0 and hands back 8-bit `BGRX` (hardware.md §4.2), so no scalable stream above 8 bits comes
  back exact. At 8 bits the reader would keep the base (8, S3).
* **Safari/WebKit**: WebCodecs AV1 is off by default and takes 8-bit 4:2:0 only, through libwebrtc's dav1d
  (hardware.md §4.3). libwebrtc's `main` sets `s.all_layers = 0` and `s.operating_point = 31` [P8]. dav1d falls back
  to operating point 0 when 31 is past the stream's count ("c->operating_point < seq_hdr->num_operating_points ?
  c->operating_point : 0", [P6]), so the top layer comes out (*derived*). Which libwebrtc WebKit ships is
  *unverified*.

| engine | scalable AV1 through WebCodecs | depths exact | hardware |
| --- | --- | --- | --- |
| Chromium 141–153 | yes, software, top layer | 8 (RGB 4:4:4), 10 (grey); 12 refused | refused for spatial layers |
| Firefox | decodes, every layer output (*derived*) | none above 8; 8-bit only as 4:2:0 grey or GBR, base first (*derived*) | *unverified* |
| Safari | off by default; top layer (*derived*) | 8-bit 4:2:0 only | AV1 in `<video>` only |

*Sources, read 2026-10-31:*
* [P1] AV1 Bitstream & Decoding Process Specification, <https://aomediacodec.github.io/av1-spec/>, source
  `github.com/AOMediaCodec/av1-spec` @ `5e04f3f` (the commit [`frame-groups.md`](frame-groups.md) cites), sections
  counted from its headings.
* [P2] libaom v3.15.1 (`44d0a57`), the pinned encoder: `aom/aomcx.h` (`aom_svc_params_t`), `aom/aomdx.h`,
  `examples/svc_encoder_rtc.cc` — <https://aomedia.googlesource.com/aom/+/refs/tags/v3.15.1/>. The example is
  source code, the last resort, read for its layering modes.
* [P3] WebCodecs, W3C Editor's Draft <https://w3c.github.io/webcodecs/> §VideoDecoderConfig, and its AV1 codec
  registration <https://w3c.github.io/webcodecs/av1_codec_registration.html>, source `w3c/webcodecs` @ `2b849bb`.
* No peer-reviewed paper is cited: none read here measures SVC previews of medical series.

*Read 2026-11-02, for 7–9:*
* [P1] and [P3] as above, read again: the rendered AV1 specification (page "Last modified: 2023-05-25", SHA-256
  `acf58a3fdb82…`; sections named by their headings), and the WebCodecs Editor's Draft of 26 October 2026
  (`e2b1ff0a3256…`) with its AV1 registration (`b77ff65ac41a…`).
* [P4] Chromium 153.0.8010.12, `media/filters/dav1d_video_decoder.cc`, `Dav1dVideoDecoder` settings —
  <https://chromium.googlesource.com/chromium/src/+/refs/tags/153.0.8010.12/media/filters/dav1d_video_decoder.cc>
  (`15616209a729…`).
* [P5] Firefox `main` as of 2026-11-02, `dom/media/platforms/agnostic/DAV1DDecoder.cpp`, `DAV1DDecoder::Init` —
  <https://github.com/mozilla-firefox/firefox/blob/main/dom/media/platforms/agnostic/DAV1DDecoder.cpp>
  (`7b434846b301…`). The shipped Firefox releases were not read.
* [P6] dav1d 1.5.4, `include/dav1d/dav1d.h` (`Dav1dSettings`) and `src/obu.c` (operating point choice) —
  <https://code.videolan.org/videolan/dav1d/-/tree/1.5.4>, read through its GitHub mirror (`dbc211a0f548…`,
  `965692214aa6…`).
* [P7] Chromium 153.0.8010.12, `media/gpu/av1_decoder.cc`, `IsSpatialLayerDecoding` and its use —
  <https://chromium.googlesource.com/chromium/src/+/refs/tags/153.0.8010.12/media/gpu/av1_decoder.cc> (`33ce05cba5c9…`).
* [P8] libwebrtc `main` @ `74fce7ac`, `modules/video_coding/codecs/av1/dav1d_decoder.cc`, `Dav1dDecoder::Configure` —
  <https://webrtc.googlesource.com/src/+/74fce7ac1a5199857c9543ddb113d9fa015d95c8/modules/video_coding/codecs/av1/dav1d_decoder.cc>
  (`6f2b7283217e…`).

#### 10 · SVC metrics protocol, pre-registered

*2026-11-02, for a separate session. Nothing in it has been run.*
This protocol fixes beforehand which numbers the preview's evaluation takes, how each is taken, and the table each goes into. It
decides nothing by itself: part 5's rule and verdict stand. A difference is reported only where it is beyond the
A/A arm's resolution (`lab/scripts/aa_rule.py`).

**Content, per modality and frame size.** Each row is one series, at its own frame size:

| modality | series | frames × size, depth |
| --- | --- | --- |
| DBT | `dbts_a1` | 56 × 1142×1785, 12-bit |
| DBT | `dbts_b1` | 50 × 2560×3328, 10-bit |
| DBT | `dbts_c1` | 69 × 976×2513, 12-bit |
| breast ultrasound cine | **pending** (the dataset not yet received) | — |
| ABUS | **pending** | — |

The ultrasound rows are run on the same grid once their provenance passes row DATAGUARD's check. Until then every
cell of theirs reads **pending**.

**Variants.** Every coded variant is checked at stage 1's method before it is timed (6):

| name | what | its exact layer |
| --- | --- | --- |
| `htj2k` | HTJ2K, exact, and `htj2k-aa`, the same files again (the A/A arm) | itself |
| `res` | HTJ2K's half-size prefix first (6) | itself |
| `k2` | the shipped AV1 payload, G = 1 | itself |
| `p2-q20`, `p2-q40` | two layers: a quarter base at q 20 or q 40, the exact top predicted, split as shipped on 12 bits, a keyframe every 8 | the predicted top |
| `a2-q20`, `a2-q40` | the same bases alone, beside `k2` | `k2`'s payload |
| `p3-m10`, `p3-m20`, `p3-m30` | **three layers**: a quarter base at q 40, a **full-size lossy middle** at q 10, 20 or 30, and the exact top predicted from the middle. Split as shipped on 12 bits, a keyframe every 8 | the predicted top |
| `lossy-q20`, `lossy-m20` | **the lossy AV1 stream alone**: `p2-q20`'s base, and `p3-m20`'s base and middle as one two-layer lossy stream. Nothing exact follows | none: compared only where fair, below |

If the patched `svc_encoder_rtc` will not code two full-size layers (`-r 1/4,1/1,1/1`, *unverified*), the session
says so and runs a half-size middle under the names `p3h-*`. It does not quietly substitute one for the other.

**Delivery.** Layer-major (6): every base, then every middle, then every exact frame. The frame-major and
viewport-first orders, the jump and the settle stay outside this protocol, and the tables say so.

**Links and CPU.** Six links, each at 1× and 4× (`lab/scripts/cpu_throttle.mjs`):

* **none**: no rate limit, so decode is the clock. The rig has no such link today. Adding one is a lab-only change:
  the relay forwards without shaping, 20 ms each way. The session states the ceiling the host reaches on it
  ([`docs/rig-limits.md`](../rig-limits.md) §1) and claims nothing above that ceiling.
* `r5000`, `r20000`, `r50000`: 5, 20 and 50 Mbit/s, 20 ms each way.
* `r20000` with `l2` (2 % loss each way) and with `j20` (±20 ms jitter each way), row LOSSLINK's impairments.

**Order and rounds.** Cells in a Williams order (`lab/order.mjs`), every variant inside every cell each round, a
fresh browser per visit, **≥ 10 rounds**, headless Chromium (the pinned build). A `VOID` visit is dropped and
counted, and a cell reports its n. At part 6's pace (about 1.4 min a visit) the full grid is 3 series × 6 links ×
2 CPUs × 14 variants × 10 rounds ≈ 5 000 visits, about 120 h (*derived*). It runs in sittings, each a whole number
of rounds over every cell, and `none` and `r20000` go first. Firefox runs one exactness round of `p2-*`, `p3-*` and
`a2-*` on `dbts_b1`. That round reports frames exact, failed and wrong, not times, and tests part 8's S3 and S9.

**Decoder settings.** The tool's worker with `stallMs` 10 000 (7). Any stall-flush is counted and reported per cell.

**Exactness, every visit.** Every exact frame against its checksum. Every base and middle against native dav1d at
its operating point. No preview drawn after its frame's exact picture, and no lossy layer posted as exact. Each
check is mutated first and must catch its mutation (CLAUDE.md §Measurement): a sample flipped; a truth flipped; a
middle posted as exact; the base taken as a chunk's frame (8, S3); `stallMs` back to 2 000 on `dbts_b1` at 4×,
which must fail frames by name.

**The metrics.** Each is a time from the fill's issue on the page, the median over rounds with the p25–p75 range
beside it. Where a metric is a time, no throughput is quoted beside it.

1. **First picture**: the first frame drawn of any kind. Every variant, `lossy-*` included.
2. **Useful pictures, layer by layer.** For each layer ℓ (base, middle, exact; for HTJ2K, prefix and exact):
   *t_ℓ,first*, the first frame at ℓ or better; *t_ℓ,all*, every frame at ℓ or better; and how long into the fill
   that layer arrives, as t_ℓ,all ÷ the variant's own time to exact. Also the share of slices pictured at ℓ or
   better at 25, 50 and 75 % of HTJ2K's time to exact, and on a scroll from slice 0 at 5, 15 and 30 slices/s read off
   the per-frame times (6). `lossy-*` takes part.
3. **Error of each lossy layer**, offline, every frame of every series, with no threshold of ours. Each layer is
   compared with the source, both at the layer's own size (against the source's box mean, as stage 1) and upscaled
   to full size by the viewer's resampling. Four measures: **PSNR** (peak 2^b − 1); **max |Δ|** in stored values;
   **SSIM** on the stored samples (Gaussian window 11, σ 1.5, K1 0.01, K2 0.03, L = 2^b − 1, as Wang et al.'s
   original parameters, *unverified* against a library before the session); and the **windowed error**: source and
   layer both mapped through the series' own default VOI window (the DICOM header's first Window Center/Width, else
   the stored range) to 8-bit display levels, reporting max |Δ| in display levels and the share of pixels with |Δ| ≥ 1 and ≥ 2. Each
   measure gets its median, p95 and worst frame per layer. **Time to a visually lossless picture** is then reported
   as t_ℓ,all for every lossy layer beside that layer's error. Whether any layer is visually lossless is the reader's
   call against the error table, not ours.
4. **Time to exact**: every slice exact (t_X), and each frame's t_x as median and p95. `lossy-*`: n/a, since it has
   no exact layer.
5. **Per-frame decode time per layer**: decodeEnd − decodeStart from the frames' stamps, per layer and path
   (bases and middles on dav1d-WASM, exact frames through WebCodecs). Offline as well (`time.mjs`, 1× and 4×, one
   decoder in order): the base alone, base and middle, the whole unit, `k2`'s top and low, and HTJ2K through the
   product's OpenJPH. Each is reported as ms a frame, and as a ratio to `k2` (single-layer AV1) and to HTJ2K.
6. **Total decode time**: the sum of a fill's per-frame decode times, and the decoders' CPU ms (the rig's
   `cpuMs`).
7. **Total fill time**: issue to the last exact frame drawn, and to the last byte; the fill's wire bytes ÷ `k2`'s.

Part 2's model is set against the measured t_P and t_X in each cell, as in 6.

**Tables, one per metric, ready to read.** Rows are the series (the ultrasound rows **pending**) × link × CPU,
and columns are the variants. `lossy-*` appears only in tables 1, 2, 3 and 5, where it is fair; elsewhere its
column reads n/a. Each table
has a one-line headline: the 20 Mbit/s and `none` rows at 1× and 4×. Under each table: n per cell, the A/A
resolution, `VOID`s dropped, frames exact / checked, and the host's saturation where a cell reached it. Each table
goes into `lab/av1/delivery/scalable/tool/README.md` and its reading into a part 11 here. A one-page summary of the
seven headlines leads the results; nothing in it may be absent from a table.

**11 · The SVC metrics, first sitting (2026-11-02 to 11-03), read** ([`svc-results.md`](../../lab/av1/delivery/scalable/tool/svc-results.md),
how: [`lab/av1/delivery/scalable/tool`](../../lab/av1/delivery/scalable/tool/README.md) §SVC metrics). 10 run as written on the
three DBT volumes, `none` and `r20000`, 1× and 4×, the 13 variants it names, 10 whole rounds (1 560 visits, 636 `VOID`),
one Firefox round. **Pending:** the ultrasound rows, 5 and 50 Mbit/s, loss and jitter (later sittings), and the orders,
jump and settle outside 10.

* **The host saturates on `none`, at the relay**: exact fills arrive at 40–58 MB/s and the relay's self-timing breaks
  the rig's bound on most of them, so 3–13 of 60 full fills a variant were kept. The `none` rows measure that relay,
  and nothing past it is claimed. At 20 Mbit/s every exact fill stayed link-bound at 1× and 4×.
* **What the preview buys, at 20 Mbit/s (1× · 4×):** a first picture at 0.07–0.10 · 0.11–0.16 s against HTJ2K's
  0.73–1.39 s; every slice with a base at 0.24–0.78 s, 0.009–0.018 of HTJ2K's t_X (27.8–44.1 s); 86–97 % of slices
  pictured on a 15 slices/s scroll against 0 % with HTJ2K's prefix. A full-size middle reaches every slice at 1.9–5.0 ·
  4.4–11.0 s, too late for a scroll at 15 slices/s at 4× (0–29 %).
* **What it costs:** the alone base and the predicted two-layer top keep t_X at 0.988–1.012× and the fill's bytes at
  0.989–1.007× the shipped payload's. Three layers sent layer-major carry each middle twice: 1.040–1.170× the bytes and
  t_X with `p3-m10`, up to 1.044× with `p3-m20`, the most on the 10-bit `dbts_b1`. The lossy layers' error is tabled
  per frame (bases 38–41 dB upscaled, middles 44–50 dB; 30–66 % of pixels move a display level through each series'
  window), and whether any is visually lossless is the reader's call.
* **Exactness:** 77 000/77 000 exact frames; 63 000 bases and 28 000 middles as native dav1d; nothing late, no stray,
  no stall-flush. Every check failed under its mutation except `stallMs` back to 2 000 ms, which never fired on these
  volumes (no unit went 2 s without its frame), so this run does not show what the 10 000 ms bound protects. Firefox
  157.0.1: predicted tops 250/250 exact through dav1d-WASM (8's S3 holds there for these streams); the alone
  variants' split payloads 14/100, the rest failed by name, none wrong — 8's S9, now measured.
* **The rule (5), on its cells that ran:** not decided, since t_P at 5 Mbit/s and its other cells are pending. Every
  clause it can decide passes for `a2-q20`, `a2-q40`, `p2-q20` and `p2-q40` on all three volumes. `p3-m10` fails the
  bytes clause on all three and so cannot pass. `p3-m20` and `p3-m30` fail it on `dbts_b1` only. Part 6's verdict
  stands. *Superseded below.*
* **The rule (5), on every cell measured (2026-11-05)** ([`svc-rule.md`](../../lab/av1/delivery/scalable/tool/svc-rule.md)):
  the cells are 5, 20 and 50 Mbit/s and 20 Mbit/s with ±20 ms jitter, at 1× and 4×, on the three DBT volumes.
  * **Interesting, by `p2-q20` and `p2-q40`**, the predicted two-layer tops. Each passes every clause on `dbts_a1`
    and `dbts_c1`: frames exact, t_P 0.002–0.018 of HTJ2K's, more slices pictured at 15 slices/s than prefix-first,
    t_X 0.988–1.070× and bytes 0.989–0.994× the shipped payload's. Both fail t_X on `dbts_b1` at 50 Mbit/s 4×
    (1.20–1.23×).
  * **The alone `a2-*` fail** on `dbts_a1` and `dbts_b1`, on t_X at 50 Mbit/s 4× (1.115–1.218×), where decode, not
    the link, sets the last exact frame. So part 6's "all four shapes … pass" no longer holds for them.
  * **`p3-*` fail on all three volumes.**
  * **Not final.** The 2 % loss cells have not run, and 5 Mbit/s has 3 of its 10 rounds. A fail by both `p2-*`
    shapes on `dbts_a1` or `dbts_c1` in any of those cells would reverse the verdict.
  * Predicted tops pass, so the change is to the stored representation, and is structural.

## Exactness risks and how they're checked

### Exactness and the decoders

**Encoders (the encoders' exactness check, queue row TOOL, synthetic frames; [`lab/av1/README.md`](../../lab/av1/README.md)).** The
libaom fault of §Prior evidence reproduces, and **3.15.1 has it too**: with default settings, inter-coded grey
at 10 and 12 bits came back wrong on 1–8 of 16 frames (|Δ| ≤ 2 at 10 bits, ≤ 11 at 12), never on a
keyframe, identically from dav1d and aomdec. It goes with the alt-ref frames: with
`--auto-alt-ref=0` every cell — grey 8/10/12 as 4:0:0 and RGB 8 as 4:4:4, intra and inter, both
versions, two presets — is exact. libaom 3.15.1 is pinned.

**It is known upstream, and open:** AOM issue [387472912](https://aomedia.issues.chromium.org/issues/387472912),
"Output differs from 10-bit input when --lossless=1" (Assigned, P3; "Still happens with aom v3.13.2", comment #9,
2026-03-24). It is bisected there to "Skip_mode improvement" (`21d45ae5`, 2023-06-13), and partly reverting that
commit's high-bit-depth SSE makes the test pass (comment #6). Why that fits every one of our cells (*derived*):
* a skip-mode block codes no residual (`if ( skip_mode ) skip = 1`, AV1 spec §5.11.18), yet the frame stays
  `CodedLossless`, which tests only the quantiser (§5.9.2): the block is exact only if its prediction is;
* libaom shifts a skip-mode block's SSE right by (bit depth − 8)·2 bits, rounding (`rdopt.c:1850`), so an SSE ≤ 7
  at 10 bits and ≤ 127 at 12 costs as exact: |Δ| ≤ 2 and ≤ 11, the maxima measured; no shift at 8 bits;
* libaom turns skip mode off when every reference is in the past and it looks ahead (`encodeframe.c:1688`): every
  inter frame with alt-ref off.

The last two rest on libaom 3.15.1's source alone. The issue has neither 12 bits nor the alt-ref switch; a comment
adding them is drafted in the pull request that added this paragraph, not posted. libaom's own lossless tests code
8-bit sources only (`test/lossless_test.cc:104-157`, source).

SVT-AV1 v4.2.0 codes 4:2:0 at 8 and 10
bits only, and its 10-bit inter stays inexact under every setting tried; rav1e 0.7.1 has no lossless
mode. 12-bit 4:4:4 behaves alike on 3.8.2; 3.15.1's `aomenc` cannot encode it at all. Every lossless-bytes
encode of the public series (queue rows SIZE, DATA) re-checks exactness on real content.

**The pin against 3.15.2 and 3.15.3 (read 2026-10-31; nothing built or run).** 3.15.1 is tag commit `44d0a577`.
Two releases followed, both fixes only, per the [CHANGELOG at v3.15.3](https://aomedia.googlesource.com/aom/+/refs/tags/v3.15.3/CHANGELOG):

| release | CHANGELOG item, verbatim | its commits ([v3.15.1..v3.15.2](https://aomedia.googlesource.com/aom/+log/v3.15.1..v3.15.2), [v3.15.2..v3.15.3](https://aomedia.googlesource.com/aom/+log/v3.15.2..v3.15.3)) | on the product's path |
| --- | --- | --- | --- |
| 3.15.2, 2026-10-06 | "Bug 42302352: A larger frame is forced to be a key frame." | `b2717946` (real-time, "g_lag_in_frames == 0 and g_pass == AOM_RC_ONE_PASS", a forced maximum frame size), `d080fa23` (`GOOD_QUALITY` upscaling) | no: only when a frame grows past the last coded size; a series' frames share one size *(derived)* |
| | "Bug 555350218: libaom encoder allows frame width/height to be different from max frame width/height when reduced_still_picture_header is 1." | `1dfb7a15`: `bitstream.c` now reports an error where it wrote a non-conforming size | no: an error where there was an invalid stream; equal sizes write as before *(derived)* |
| | "Bug oss-fuzz:559019046: … Bad-cast to PixelLevelGradientInfo…" | `6258cbce` ("In very rare cases, the work thread data needs to be re-allocated"), `23236152` (test) | memory safety in threaded encodes; the ingest runs `--threads=1` *(derived)* |
| | "Bug oss-fuzz:566951534: Integer-overflow in linsolve_wiener." | `ab7db409`, Wiener loop restoration in `pickrst.c` | no: the [AV1 spec](https://aomediacodec.github.io/av1-spec/) §Loop restoration params syntax: "if ( AllLossless \|\| allow_intrabc \|\| !enable_restoration ) { FrameRestorationType[0] = RESTORE_NONE" |
| | "Bug 568044446: Fix stale search_site_config in IntraBC motion search. Fix y_stride_src in init_motion_estimation()." | `51c3d8cf`, `af52815f` ("lookahead->buf[0], which can hold a stale stride from an earlier slot") | **the one on it**: IntraBC is a screen-content intra tool and the product codes `--tune-content=screen`; but the ingest runs one `aomenc` per frame (queue row INGEST1), so no earlier slot exists *(derived)*; the bug itself is not public (*unverified*) |
| | (none) | `fa6b080f` "Simplify ref_yv12[2] in av1_joint_motion_search()" | no: compound inter search |
| 3.15.3, 2026-10-20 | "Bug oss-fuzz:572842743: Integer-overflow in av1_choose_var_based_partitioning." | `e803b78e` (`int64_t` sums; "I only fixed the symptom"), `da53e539`, `b141d9c4` (its test "requires 12-bit support") | not at `good` 6 or cpu0: variance partitioning is set only for `--allintra` ≥ 7 and real time (source, last resort: `av1/encoder/speed_features.c:567–571, 2014, 2134` at v3.15.2) — **it is on the `allintra` 7 projections' and row 15's 12-bit paths**, where bytes could move *(derived)* |

Every changed file is under `av1/encoder/`, `av1/av1_cx_iface.c`, `test/`, `CHANGELOG` or `CMakeLists.txt`: **`aomdec` and the
decoder are untouched**, and no commit names lossless, monochrome, alt-ref or the temporal filter (high bit depth only 3.15.3's test).
Every 3.15.2 fix is a cherry-pick whose original is an ancestor of `4cea455c`, the head row VERSIONS found writing
3.15.1's bytes on all 22 breast and control cells (§Encoding) — so 3.15.2 is expected to write the same bytes *(derived)*.

The alt-ref fault above is [AOM issue 387472912](https://issues.chromium.org/issues/387472912), "Output differs from
10-bit input when --lossless=1", filed 2025-01-03 against `v3.11.0-161`, last modified 2026-03-25, **assigned, not
fixed** (status read from the tracker's public data, *derived*). Its one change is
[Gerrit 209441](https://aomedia-review.googlesource.com/c/aom/+/209441), "Fix lossless, use full precision in
tx_search" (2026-03-25, `tx_search.c` only), **open and unmerged**; its reviewer: "I don't think AV1_XFORM_QUANT_FP is do
any better than AV1_XFORM_QUANT_B." Neither release touches `tx_search.c`, and main (`d55e6b33`, 2026-10-30) still calls
`AV1_XFORM_QUANT_B` unconditionally there (source, last resort: `av1/encoder/tx_search.c:1198`). `--auto-alt-ref=0` stays required.

**Not re-pinned.** Neither release changes the decoder, the lossless path or the alt-ref fault; the one fix on the
product's path cannot arise one frame per run. A re-pin for the encoder's fuzz fixes would go straight to 3.15.3 and
must first re-run: the client's golden payloads (`lab/av1/tools/make_golden.py`, moved 2026-12-22, compared by the gate), row
VERSIONS' 22 cells (`lab/av1/tools/newer/aom_bytes.py`) against the new pin, row TOOL's synthetic matrix
([`lab/av1`](../../lab/av1/README.md) §The cells, the only inter cells), and, for 3.15.3, the `allintra` 7 bytes
(the projections of rows 14 and 33, DBTSCALE) and row 15's 12-bit layers. Byte-identical there, every other byte and exactness result carries
over unchanged; decode, transport and HTJ2K results need nothing in either case, and row ENC's times stay 3.15.1's.

**Which decoder for which frame.** WebCodecs' `VideoDecoder` is native (on Chromium without an
AV1 hardware decoder it is dav1d in the browser process) and dav1d compiled to WASM runs everywhere.
Neither is assumed faster or exact:

* the profiles, per the AV1 spec: Main is 8/10-bit 4:0:0 or 4:2:0; High is 8/10-bit 4:4:4 (no
  4:0:0); Professional adds 12-bit, 4:0:0 included. **Measured (the WebCodecs capability probe, queue row WCAP), headless Chromium 141, no
  GPU:** every 8- and 10-bit layout comes back exact through `copyTo`, intra and inter, Professional
  4:2:2 included; **12-bit is refused** — `decode()` will not take its keyframe — although
  `isConfigSupported` says `true` for it (and for strings the spec forbids), so the answer to that
  call decides nothing. A 4:0:0 frame comes back as three planes. Safari offers AV1 only on hardware
  with an AV1 decoder (M3 and later, iPhone 15 Pro and later), at profiles unconfirmed.
  [`decode/README.md`](../decode/README.md) §AV1.
* lossless coding is part of the normative decode process, not an optional tool, so every
  conforming decoder must take it.
* a hardware decoder may hand back a GPU frame whose read-back is converted; exactness is per
  platform, not per spec.
* one decoder for everything is the simplest shape; a second path earns its place by a measured
  win, interleaved, on the frames it would serve.

```
payload ── parsePayload (av1-payload.js): header, units, every malformed case refused by name
   │
   ├─ every stream ≤ 10 bits and its layout's probe passed ── WebCodecs (av1-webcodecs.js) ──┐
   └─ otherwise, or WebCodecs failed on it ─────────────────── dav1d-WASM (av1-dav1d.js) ───┤
                                                                                          │
   av1-frame.js: the top and the low merged, the colour transform and the offset undone ◄─┘
   │
   └─ decoder.js's contract: {pixels, width, bits, signed, range}, exact or a failure by name
```

**dav1d in WASM is exact** (the dav1d-WASM exactness check, queue row WASM, [`client/decode/wasm/dav1d`](../../client/decode/wasm/dav1d/README.md)):
dav1d 1.5.4 under emscripten 3.1.74, scalar, `-msimd128` and `-msimd128 -pthread` (four threads),
matches the native dav1d CLI and a second native build with assembly on every frame of 12 lossless
streams — 8/10/12-bit 4:0:0 and 4:4:4 identity, intra and G = 8 — one picture per temporal unit at a
frame delay of 1. 546 KB `.wasm` scalar, 623 KB with SIMD (219 and 238 KB gzipped). Decode time is
5–10× OpenJPH's on the same frames (below). **It is the client's AV1 decoder at G = 1** (the dav1d-WASM decoder build, queue row
DEC): `decoder.codec: "av1"` loads it behind `decoder.js`'s contract, and every shape decodes
through the downloader to its source's checksum ([`client/README.md`](../../client/README.md)).
*The WebCodecs decoder build since (queue row WCDEC):* WebCodecs is the client's decoder for a series that says `depth` ≤ 10 in a browser
with `VideoDecoder`, dav1d-WASM for every other, the top10+low split and a signed series' offset
undone by both; exact through the downloader in headless Chromium 141, not timed there
([`decode/README.md`](../decode/README.md) §WebCodecs, the decoder the client runs).

### Prior evidence, not reproduced here

An earlier private proof of concept measured parts of this. Its numbers are **not measured in this
repository** and are recorded only so the queue tests them rather than rediscovers them:

* **Size is content-dependent, not a given win.** Exact bytes over raw on public series: one 8-bit RGB
  ultrasound clip, HTJ2K 768 KB against AV1 inter (G = 5) 1 082 KB and intra 1 693 KB; a 12-bit CT
  stack of 24, HTJ2K 4.78 MB against AV1 intra 4.79 and inter 4.95; the median over 73 series,
  HTJ2K 0.138, AV1 intra 0.124, AV1 inter 0.106 (lossless JPEG XL 0.090, for reference).
  *Not reproduced here (the lossless-bytes measurement, queue row SIZE)*: on the three real series AV1 lossless coded whole, intra or inter,
  is 2–53 % larger than HTJ2K at libaom's slowest preset (§Bytes) — split (§Samples over 12 bits), 1–8 % smaller on the
  series over 10 bits; the settings and series behind those medians are not known here.
* **libaom's lossless mode was not always lossless.** With libaom 3.8.2, inter-coded 10- and 12-bit
  grey came back wrong on P-frames (up to 38 of 6.3 M samples, |Δ| ≤ 11), the same from two
  independent decoders — so the encoder, not a decoder. Intra-only was exact up to 12 bits; 3.14.1
  passed its own lossless cases, but the failing grey clips were never re-run on it.
  *Reproduced here* with the same 3.8.2 through ffmpeg: inter (G = 8) 10- and 12-bit grey and 12-bit
  4:4:4 inexact (up to 15 904 of 1 M samples, |Δ| ≤ 11), three decoders agreeing — [`client/decode/wasm/dav1d`](../../client/decode/wasm/dav1d/README.md). 3.15.1
  has it too, and `--auto-alt-ref=0` cures both (§Exactness and the decoders).
* **WebCodecs on Chromium returned no frames from lossless streams** (Main 4:2:0 and High 4:4:4,
  8-bit), with `isConfigSupported` answering true; whether that was the probe's packaging was not
  settled. *Not reproduced here (the WebCodecs capability probe, queue row WCAP):* both cells decode exactly in Chromium 141. Lossless is not
  the cause; the decoder holds two frames until `flush()`, so one chunk unflushed returns nothing.
  *Corrected 2026-10-03:* this file first called that "consistent with that probe"; the probe did
  call `flush()` after every chunk of a 15-frame clip, so a missing flush does not explain it, and
  why it returned nothing is **unexplained**.
* **dav1d in WASM decoded an 8-bit 4:4:4 clip exactly** in a browser over WebTransport (dav1d 1.5.0,
  no SIMD, one thread). Nothing above 8 bits or 4:0:0 was decoded in WASM, and no WASM decode time
  was taken.
  *Superseded here*: 8/10/12-bit, 4:0:0 and 4:4:4, SIMD and threads, exact (§Exactness and the decoders).
* **Decode cost is the risk to watch**: on a desktop, through a subprocess (pessimistic), AV1 took
  12–14 ms a frame against HTJ2K's 1.2. The fill here is decoder-bound, so a slower decoder costs
  the fill directly, whatever it saves on the wire.
  *Reproduced here in size (the decode-time measurement, queue row SPEED)*: dav1d-WASM 5.4–9.7× OpenJPH a frame in the product's
  worker, WebCodecs 4.1–4.2× (§Decode time and memory).
* **Lossless AV1 about 31 % below HTJ2K on 10-bit data.** *Corrected 2026-10-07 (the prior-gap check, queue row POCGAP):* a median over
  unpaired fixtures — the owner's local reproduction found four 10-bit fixtures coded only in HTJ2K, and paired
  fixture by fixture AV1 ÷ HTJ2K was 0.961 there (not measured here). *Measured here*, the first 4 frames of the
  two CC BY 10-bit DBT series paired, every frame exact: plain AV1 **0.976 and 0.973**, optimized
  (`low2.screen-sb64`) **0.940 and 0.943** — a 2–6 % gain, not 31 %. Each setting the gap could hide in, moved
  alone: an 8-bit copy (v ≫ 2) favours AV1 by 3.1–3.5 points, keeping the background (uncropped) by 0.5–0.8,
  libaom 3.8.2 against 3.15.1 at cpu6 by 0.5–0.7, `--threads=4` against 1 by 0.02–0.06 % a frame (so
  `--threads=1` is pinned). A ratio is compared only fixture for fixture, a median only over paired fixtures.
  The two further series the check named are not CC BY or CC0 (§Open questions) —
  [`lab/av1/bytes/prior-gap`](../../lab/av1/bytes/prior-gap/README.md).
* Signed CT there spanned −1024..2461, which fits 12 bits after a +1024 offset; it was not tried.

## Licensing / patents

Every component, its licence and what shipping it obliges (the notices the client serves, the AOM Patent
License), and the patent pools' claims, unconfirmed where no primary source was read: [`licensing.md`](licensing.md).
Patents on splitting high-depth samples: [`split-prior-art.md`](split-prior-art.md) §4.

## DICOM standing

**None.** PS3.6 2026d registers no AV1 transfer syntax (re-read 2026-10-09), so an AV1 payload is this project's
format inside the series bundle, and an archive exchanging it as DICOM would need a private transfer syntax
([`licensing.md`](licensing.md) §DICOM). The split is not standardised either; AVIF 1.2's Sample Transform is the
nearest standard container for one ([`split-prior-art.md`](split-prior-art.md) §4,
[`lossless-literature.md`](lossless-literature.md) §1).

## Maturity / tooling

### Encoding

**Encode cost (the encode-time measurement, queue row ENC; [`lab/av1/bytes`](../../lab/av1/bytes/README.md) §ENC).** libaom 3.15.1
lossless on one uncontended container core: the slowest preset takes 3.0–11.1 s a frame; the fastest
intra preset within 2 % of its bytes 0.35–1.6 s (0.6–2.9 frames/s) on six sets and the slowest itself
on the RGB ultrasound (7.2 s). 30 frames/s of 512² lossless is reached only at `--allintra` 9, on MR
and CT, costing 5–19 % in bytes and landing above HTJ2K's; `ojph_compress` encodes 58–136 frames/s
into fewer bytes. Real-time inter (`--rt`, no alt-ref) is exact at 10–13 bits, and on the 10-bit
tomosynthesis it is the smallest AV1 coding, 0.94 of HTJ2K at 5.5–9.6 frames/s.

**The real-time scalable encoder (the scalable-encoder exactness check, queue row 15; [`lab/av1/delivery/scalable/encoder`](../../lab/av1/delivery/scalable/encoder/README.md)).**
libaom 3.15.1's `svc_encoder_rtc` at quantizer 0 (`--min-q=0 --max-q=0`, no hook needed) is
**exact in every cell it can encode**: grey 4:0:0 and RGB 4:4:4 at 8, 10 and 12 bits, L1T1 to L3T3
(scaled and full-size spatial layers), speeds 7 and 10, on synthetic frames and on the fluoroscopy,
MR and ultrasound series — 418 layers, 10 436 frames, each operating point decoded alone by dav1d.
The stock example encodes 8- and 10-bit 4:2:0 only; 12-bit, 4:4:4 and 4:0:0 need a patch to its
command line (the library unchanged), kept in the lab. A downscaled layer has no truth outside the
encoder and is not compared. Lossless here costs 1.07–1.58 of HTJ2K's bytes at L1T1.

**Newer tools (the newer-tools check, queue row VERSIONS; [`lab/av1/tools/newer`](../../lab/av1/tools/newer/README.md)), read 2026-10-07.** No
libaom, SVT-AV1 or dav1d release followed our pins (3.15.1, v4.2.0, 1.5.4). **libaom's head (`4cea455c`) writes
the same bytes as 3.15.1** on all 22 breast and control cells, cpu0 and the shipped preset (80/80 payloads
identical, every one exact). dav1d's head and emscripten 6.0.11 tie on dav1d-WASM decode (pooled 0.98–1.01,
Chromium 141 and 154, 1× and 4×). OpenJPH under emscripten 6.0.11 is 0.94–0.96 of 3.1.74's time pooled, inside
this harness's spread at 6 rounds; not adopted. OpenJPH 0.32.0 fixes a WASM decoder mask that breaks 24-bit
reversible code-blocks; ≤ 16-bit data cannot reach it (deep-bit-plane frames exact on both, 12/12). Chromium 154
still refuses 12-bit AV1 in WebCodecs, now read from its source: its key-frame check parses with a libgav1 built
for 10 bits. 8 640/8 640 frames exact. Nothing adopted, no pin changed.

### Options read from the sources

*Queue row SWEEP, 2026-10-03.*

Read from primary sources, nothing run: the AV1 spec (`AOMediaCodec/av1-spec` `5e04f3f`), dav1d
1.5.4's source, libaom 3.15.1's, Chromium (`d84e3b8`), WebKit (`10740b3`), Android's framework
(`1cdfff5`), AV2's reference software AVM (`v1.0.0`). Options the scalable-payload and decode-settings measurements already hold (queue rows 24–28) — palette,
intra block copy, tiles, dav1d-WASM threads, the base operating point in dav1d-WASM, the order of
layers on the wire — are not repeated.

**Worth measuring** (queue rows 30–32):

* **WebCodecs' `optimizeForLatency`.** Chromium maps it to dav1d's `max_frame_delay = 1`; without
  it dav1d buffers up to ⌈√threads⌉ frames, Chromium's own comment says two before the first is out
  (`media/filters/dav1d_video_decoder.cc`). That is the WebCodecs capability probe's (queue row WCAP) "holds 2 frames until `flush()`", and
  `av1-webcodecs.js` sets neither it nor anything but `prefer-software`, so it flushes every
  unit — which is why WebCodecs has no G > 1 path (the WebCodecs decoder build, queue row WCDEC). Chromium also gives dav1d 2–4 tile
  threads by coded height (≥ 300, ≥ 700 rows), used only if a frame has tiles. Decides: frames out
  per unit without a flush, exact, and the time against today's flush per unit. Container: yes.
  *Measured (the `optimizeForLatency` measurement, queue row WCLAT): yes, every unit, exact, 784/784 frames; 7–28 % faster a frame without the
  flush; a group now goes through WebCodecs ([`decode/README.md`](../decode/README.md) §WebCodecs
  without a flush).*
* **The base operating point through WebCodecs.** WebCodecs has no operating-point field (its AV1
  registration defines none) and Chromium opens dav1d with `all_layers = 0` at operating point 0, the
  whole stream. But each OBU's extension header carries its `spatial_id`, and dav1d at
  `all_layers = 0` outputs the highest layer it holds when the temporal unit ends or on a drain
  (`src/lib.c`, `output_picture_ready`). So a client that drops the top's OBUs should get the base
  out of a native decoder 2–3× faster than dav1d-WASM (the top10+low WebCodecs measurement, queue row SPLIT10). Decides: the base out, identical to
  native dav1d's at the base operating point, then the whole unit exact. Container: yes.
  *Measured (the WebCodecs-base measurement, queue row WCBASE, §Preview): exact, and 0.36–0.76× dav1d-WASM's base at 4×; slower on small grey
  bases at 1×.*
* **AV2.** AVM v1.0.0 was tagged 2026-05-27 (BSD-3-Clause-Clear) and the specification announced
  2026-06-09. Its encoder has `--lossless`, `--monochrome`, 10/12-bit coding, 1–16 operating-point
  sets and S-frames; better lossless coding is claimed in reports of the release, *not confirmed
  here* (the specification's and AOMedia's hosts are refused by this container). No browser decoder
  exists. Decides: lossless bytes against libaom 3.15.1 and HTJ2K on the same series, exact, and the
  reference decoder's time. Container: yes, natively.
  *Measured since (the AV2 measurement, queue row AV2): [`../codecs/av2.md`](../codecs/av2.md).*

**Not worth measuring, and why:**

* **S-frames** overwrite every reference and are meant to be decoded on *another* stream's
  references (spec, *Switch Frame*). A lossless residual is against the encoder's own prediction, so
  a frame decoded on other references is not exact. No exact switch from a lossy stream.
* **Super-resolution.** The spec's `AllLossless` needs `FrameWidth == UpscaledWidth`; with upscaling
  a frame is lossless only at its coded width, and loop restoration runs. libaom 3.15.1 turns
  super-resolution off under `--lossless`.
* **Large-scale tile** (spec Annex D) serves camera arrays rendered from uncompressed anchor frames;
  libaom writes it to IVF only and dav1d 1.5.4 does not decode it. A lossless frame's tiles already
  decode independently — every in-loop filter is off — which is the decode-settings measurement's lever (queue row DECSPEED).
* **Reference scaling** (a reference between ½ and 16× the frame's size) is what the scalable
  encoder's spatial layers already use (the scalable-encoder, two-layer and shape measurements, queue rows 15, 18, 25).
* **dav1d's `decode_frame_type`** (keyframes or intra frames only) and intra-only frames help a
  scrub only at G > 1, which no series' bytes justify (§Frame groups); an intra-only frame is not a random
  access point (only a key frame resets the references).
* **WebCodecs' AV1 encoder** takes a per-frame quantizer 0–255 in the browser: not this path.
* **The order of layers on the wire** needs no AV1 parsing beyond the OBU header's `spatial_id`;
  that is the bases-first proposal's input (queue row SVCORDER), not a measurement of its own.

## The optimal-quality view: state, harvest and the owner's questions

Moved verbatim from the codecs line's file ([`../lines/codecs.md`](../lines/codecs.md)) on 2026-11-20; each item is
as of the date it gives. The line's file keeps what is in flight and owed. Read *§AV1 harvest* as §The harvest of
2026-11-10 here, and *decision 0.n* as question n of §The owner's questions of the harvest.

### State

**Fixtures.** Every AV1 timing rests on three EA1141 breast tomosynthesis volumes, `dbts_a1`, `dbts_b1`, `dbts_c1`
(systems A and C 12-bit, B 10-bit), on one 4-core cloud host, headless, software decode, no GPU or phone. The quality
results cover 19 DBT volumes, all from the one EA1141 dataset (no second vendor or dataset), and two TRUS sweeps. σ is
quoted with its estimator: Immerkær's (the noise rule's) reads A and C 10–18 and B 3.4–5.7 by frame; the profiles
run's Haar MAD read 13–18 and 4.4–6.7, and the two differ by 1.08–1.44×, not a constant. No breast ultrasound cine or
ABUS exists among the fixtures ([`../FIXTURES.md`](../FIXTURES.md)); nothing below speaks for them.

* **Design chosen (2026-11-09):** every viewer sees the series' **optimal quality**, an AV1 view meant to be visually
  lossless; a reader's explicit request fetches the **exact** HTJ2K frame whole. Its build is
  [`codecs.md`](../lines/codecs.md#optimal-quality) §Optimal quality. "Visually lossless" is still a metric's candidate, not a reader's
  finding (§AV1 harvest (1)).
* **Measured, Q 8, G 1, on the three volumes:** the view is 0.07–0.22 of HTJ2K's bytes. That is Q 8's figure, not
  the noise rule's: at the rule's Q the view is 0.10–0.28 and view plus exact frame 1.10–1.28× (*derived*, audit F7).
  Decode: §AV1 harvest (1) has what the audit left of "1.05–2.04 HTJ2K frames"; AV1 saves bytes, not decode time, at
  Q 8 at 1× on this host.
* **Decode in the product's own unit, measured 2026-11-12** ([`../av1/audit-protocols.md`](../av1/audit-protocols.md)
  §C measured): in Hp, the product's HTJ2K decode plus the XXH3 check (what a Lossless request runs), the view through
  WebCodecs decodes in 1.24 (`dbts_a1`), 1.74 (`dbts_b1`), 1.36 (`dbts_c1`) Hp at Q 8, G 1, 1×, and in 1.72, 1.29,
  1.53 Hp at the rule's Q (6, 11, 7); dav1d-WASM in 1.9–2.9 Hp. On a host capped to one slowed core it stays above
  1 Hp (1.16–1.58); WebCodecs under one HTJ2K frame on a slow device is not shown. One 4-core host, software
  WebCodecs, three DBT volumes, the middle 16 frames.
* **The noise anchor, measured 2026-11-12** (`../av1/audit-protocols.md` §B, §A measured): the estimator resolves the
  worst frame to δ 0.1–5.5 % by volume, so the anchor is a band [Q_lo, Q_hi], one Q wide on 4 of 19 volumes and up to
  ≥ 8 on 10-bit ones; at the rule's Q the view keeps 29–50 % of the fine-band noise's amplitude (ν), less at the anchor.
* **Depth and decode route:** WebCodecs decodes the OQ view; dav1d-WASM is a fallback only. D ≤ 10 is coded at its
  own depth; D > 10 by the depth cut to 10 bits, because no engine is shown to give 12-bit AV1 video through
  WebCodecs' `VideoDecoder` ([`../av1/webcodecs-profiles.md`](../av1/webcodecs-profiles.md)). The cut's cost at Q 8
  is not measured in-window (§AV1 harvest (1)).
* **Out of the top, not discarded:** a two-layer SVC preview; lossless AV1 as the exact form.
* **Discarded:** a layered three-layer carrier; preview and view as quality layers of one stream; top-first; HTJ2K
  resolution ladder and quality layers; lossless G > 1; a lossy top plus low stream; key parsing in place of
  WebCodecs' flush (tag `archive/av1-keyparse`); LCEVC.
* **Encoder settings** (ENCODER-SETTINGS, 2026-11-10, theory only, [`../av1/encoder-settings.md`](../av1/encoder-settings.md)):
  every flag of every AV1 and HTJ2K invocation, quoted from libaom 3.15.1, the AV1 spec and OpenJPH 0.31.0. *G saves
  almost nothing at Q 8 on DBT* holds for low-delay libaom only: lag 0 also switches off the temporal filter, TPL and
  keyframe filtering; q is pinned; speed 6 prunes inter. Most other OQ flags restate libaom's defaults. The SVC and
  residual studies ran other configurations (real time; libaom's defaults with lookahead), so their bytes do not
  compare with the OQ view's.

### The study branches

**Inputs, one line each** (state 2026-11-10; *measured* = encoded or timed, *derived* = arithmetic on committed rows,
*theory* = sources and reasoning only):

| input | PR | state | kind | pointer |
| --- | --- | --- | --- | --- |
| noise point | #317 → `av1-quality-metrics` | done: P1 and P3 hold on 10 of 10 held-out cells (5 DBT series), worst frame 0.888–0.969; σ on every frame; DBT only. Its top Verdict still reads "held-out test owed" | measured | `claude/av1-noise-point:docs/av1/noise-point.md` §Noise-point protocol, measured |
| window and Q | #323 → `av1-quality-metrics` | done: e_N ÷ σ is the same at every window width; one display level needs Q 1–2 (12-bit) or Q 4 (10-bit) | derived (presets measured in the rows) | `claude/av1-window-q:docs/av1/window-q.md` §Verdict |
| VL metrics | #325 → `av1-quality-metrics` | done: no metric is validated against readers on DBT, 10–12-bit video or AV1; only a flicker test establishes VL | theory (sources) | `claude/av1-vl-metrics:docs/av1/vl-metrics.md` §4 |
| noise ratio | #332 → `av1-noise-point` | done as theory; its model-observer protocol (§5) not run | theory, derived | `claude/av1-noise-ratio:docs/av1/noise-ratio.md` §Verdict, §5 |
| encoder settings | #331 → `main` | done: every flag sourced; lag 0 switches off the temporal filter, TPL and keyframe filtering | theory | `claude/av1-encoder-settings:docs/av1/encoder-settings.md` §2b, §9 |
| quality audit | #329 → `main` | done: 13 findings, 5 change a verdict (F1, F2, F4, F6, F7) | derived | `claude/av1-audit-quality:docs/av1/audit-quality.md` §Findings |
| decode audit | #334 → `main` | done: 20 findings, 6 change a verdict (1–4, 6; 2 at coarse rungs) | derived, code read | `claude/av1-audit-decode:docs/av1/audit-decode.md` §Findings |
| groups | #326 → `av1-quality-metrics` | shard 1 measured (`dbts_b1` slices 9–40 and three lossy-sourced clips, 151 cells); shard 2 (`dbts_a1`, `dbts_c1`, TRUS) owed, so §7's verdict is not reached | measured | `claude/av1-groups:docs/av1/groups.md` §Groups, measured |

### The harvest of 2026-11-10

Docs only: the eight inputs above, read to their verdicts. Fixtures for every line below unless it names fewer: the
three timed DBT volumes, one host; quality readings on 19 EA1141 DBT volumes; no breast ultrasound cine.

**(1) What changes a claim the demo makes.**

* **Q 8 as the VL candidate on DBT.** Qualified, not overturned.
  * The noise rule's Q on the timed volumes is not Q 8 everywhere: `dbts_a1` Q 4; `dbts_b1` Q 12 (G 1) · Q 8 (G 16);
    `dbts_c1` Q 8 (G 1) · Q 4 (G 16) (*measured*, noise point §P4).
  * On `dbts_a1`, Q 8's worst frame is 1.0107 of σ: it fails the strict anchor (bar 1.00) and passes the noise
    rule's own bar of 1.03 (*derived*, audit F1). The line uses both bars; at 1.03 every 12-bit volume sits at Q 8 and
    the 10-bit ones move to Q 12–16.
  * e_N ≤ σ also passes a coding that deletes the fine-band noise: deleting it outright reads e_N = σ (*derived*,
    audit F4). The noise-ratio theory adds that at the rule's Q the encoder removes noise rather than adding error, and
    that removal may cost faint calcifications (*derived* from a model, untested; its §5 P3).
  * No metric has been validated against readers on DBT (*theory*, VL metrics). "Also for diagnosis" rests on a
    proxy until a flicker test runs.
* **The bytes in `optimal-quality.md`.** The Q 8 measurements stand as Q 8's. The design's headline "0.07–0.22 of
  HTJ2K" is not the rule's Q on any timed volume at G 1 but `dbts_c1`; at the rule's Q it is 0.10–0.28 (*derived*,
  audit F7). G 8 and G 16 at Q 8 save −1.2 to +0.2 %; that is an equal-Q reading below a 2.4–4.2× byte cliff, and at
  Q 12 G 16 ÷ G 1 is 0.77–0.94 (*derived*, audit F2).
* **WebCodecs as the route.** The route stands; two speed claims fall.
  * The only evidence that WebCodecs decodes under one HTJ2K frame (0.81–0.97 at 4×) comes from a throttle that caps
    each thread, not the cores; a slow device's speed is unmeasured, not favourable (*code read*, decode audit 1).
  * "1.05–2.04 HTJ2K frames" carries a discarded JS pass on the lossy clock and spans three rungs. At Q 8 only
    `dbts_a1` and `dbts_c1` have cells, both the top-10-bit stream: about 1.55–1.81 with the pass removed
    (*derived*, decode audit 2, 13). `dbts_b1` has no Q 8 cell there.
  * The exact ask's "1.01–1.03 HTJ2K frames" and the view's ratio divide by different HTJ2K units, on two Chromium
    versions; the unit the product ships is timed nowhere (decode audit, §The HTJ2K frame is not one unit).
  * Withdrawn: the former state line's "1.9–4.7 HTJ2K frames through dav1d-WASM". It times the 12-bit stored stream,
    not the top-10-bit view WebCodecs decodes, on a dav1d-WASM build without assembly or threads (decode audit 10,
    13); it is no figure for the fallback's cost on the view.
  * Groups shard 1 timed `dbts_b1` O G 1 at Q 8 through WebCodecs at a mean 97 ms a frame on one host at 1×
    (*measured*); no ratio to an HTJ2K frame is taken there.
* **The depth cut's cost.** "About 0.3 dB and 6–7 % fewer bytes at equal Q" is the top-10 study's one Q 8 row, on
  all-sample PSNR, which counts the air (`dbts_b1` Q 8: 52.05 dB all-sample against 47.43 in-window); its arms ran
  at Q 12–40 (audit F12). Banding (CAMBI) was not run (F10), and λ scales differently at 10 and 12 bits (F9). The cut's
  in-window cost at Q 8 is unmeasured; it stays justified by the decode route alone.

**(2) Corrections in other documents**, applied in place 2026-11-20 on `claude/unified` (row CORRECTIONS-APPLY,
`claude/av1-corrections-apply`), every row below, the κ row as two names in `docs/glossary.md`. *Corrected
2026-11-20:* this read "owed in other documents (not edited here; each is its owner branch's to make, in place)".
The x\* row took B0's values (§The audits' protocols, measured), not 4.8 ± 0.15:

| result | doc (branch) | correction | from |
| --- | --- | --- | --- |
| noise rule's top Verdict | `claude/av1-noise-point:docs/av1/noise-point.md` §Verdict (#317) | the held-out test is done; the bar is 1.03, not 1.005 / 1.000; quote x\* as 4.8 ± 0.15 | audit F5 |
| x\* at G > 1 | same | recompute x\* once over G 1 and G 16 frames, per stream depth; the separate G > 1 x\* makes G 16 cost 2.2–3.0× G 1 on `dbts_b1`, `dbts_c1` | audit F6, F9 |
| noise anchor per series | `claude/av1-quality-metrics:lab/av1/metrics/README.md` §5 | state one bar and re-read the anchors under it; "G 16 gains" as equal-Q readings | audit F1, F2 |
| "never higher than Q 8" | `claude/av1-window-q:docs/av1/window-q.md` §Verdict (#323) | the anchor is Q 12 on 3 of 5 B volumes, and integer-Q arms hold at Q 9 and Q 12–13; the sweep's grey-level-independent error is an assumption the tiles contradict (r 0.58–0.90) | audit F11 |
| reduced-depth banding | `claude/av1-preview-depth:lab/av1/metrics/preview-depth.md` | the σ 1.9–2.4 attribution of the two failing B volumes marked *unverified* | audit F10, F13 |
| top-10 cost | `claude/av1-top10-why:lab/av1/profiles/top10.md` | its "equal quality" is all-sample PSNR at Q 12–40 | audit F12 |
| G saving at Q 8 | `claude/oq-ingest:docs/av1/payload-format.md` §Optimal quality | "at Q 8, 1.2 % fewer bytes" is an equal-Q reading; refuse or label Q 0 (lossless by the AV1 specification) | audit F2; encoder settings §2b |
| profiles decode | `claude/av1-quality-profiles:lab/av1/profiles/README.md` §Profiles decode | the 4× throttle without `cores`; `back()` on the lossy clock; a fresh `VideoDecoder` per jump; Chromium version per row | decode audit 1, 2, 7, 12, 13 |
| residual apart | `claude/av1-residual-apart:lab/av1/delivery/residual/README.md` | 0.97–1.00 divides by an HTJ2K arm with a JS pass; aligned, 1.3–1.6 | decode audit 4 |
| carriers, SNR, SVC | `claude/av1-profile-carriers:docs/av1/profile-carriers.md`, `claude/av1-snr-preview:docs/av1/snr-preview.md`, SVC results (`claude/av1-svc-preview`) | the package's HTJ2K is not the product's; SNR's `two` slower than `sep` is the JS add (a tie); C3 on `dbts_b1` from asks 4–8 | decode audit 6, 15–17, 19 |
| decode notes | `claude/av1-unified-mainbase:docs/decode/README.md` | which HTJ2K unit each ratio uses; stale −7 to −20 % and "fixtures are synthetic" lines; merge-free S against R | decode audit 18, 20 |
| κ | `docs/glossary.md` (whichever branch merges second of `claude/av1-groups`, `claude/av1-noise-ratio`) | κ names two things: groups' share of a band's noise removed, noise ratio's error–noise correlation; one gets a new name | this harvest |

**(3) Do the low-delay settings confound the G results?** Partly, and less than the settings alone suggest.

* *Theory* (encoder settings §2b): `--lag-in-frames=0` switches off libaom's temporal filter, its alt-ref frames,
  TPL and keyframe filtering. `--min-q = --max-q` removes the finer q libaom gives an alt-ref, and `--cpu-used=6`
  prunes inter search. So "G saves almost nothing at Q 8" is a finding about low-delay libaom at speed 6 with a
  pinned q.
* *Measured* (groups shard 1, `dbts_b1` slices 9–40 only):
  * At equal in-window PSNR over the VL interval, the filtered alt-ref arms save 4.9–6.3 % of O G 1's bytes and O G 16
    saves 2.5 %, against a method resolution ε of 0.76 %.
  * At the noise anchor they save nothing. They cross e_N ÷ σ = 1 between Q 8 and Q 10, so their point is Q 8 at
    9.4–10.5 MB against O G 1's Q 12 at 7.05 MB: the filter spends the noise the anchor keeps.
  * They decode unevenly: the slowest frame is 3.4–5.2× the median (0.52–0.63 s on dav1d-WASM).
  * No arm is recommended over O G 1, so G 1 stays on this volume.
  * The noise swap places the cause in the slices' own noise: a shared noise pattern lets G 16 save 69–77 % at
    Q 4–12; a shuffled one changes nothing.
* *Not yet known:* systems A and C (shard 2 owed), and alt-ref with q free and objective delta-q (encoder settings
  T1). Also open: the alt-ref filter's strength (T2), a speed ladder past Q 8 (T3), and the in-loop filters' decode
  cost (T4).
* The confound is real in mechanism and small in bytes on the one volume measured. It decides nothing about G until
  the owner says whether a temporally denoised view still counts as the OQ view (§Open, decision 4).

### The owner's questions of the harvest

0. **The owner's decisions this harvest needs** (yes or no; each says what it changes):
   1. *One bar of 1.03 for the noise anchor?* Yes: every 12-bit timed volume reads Q 8 and 10-bit DBT moves to Q 12–16
      (0.04–0.10 of HTJ2K), on the plateau where audit F4 says the noise may be gone. No (bar 1.00): `dbts_a1`, `a2`
      move to Q 4 (0.27–0.28).
   2. *Keep Q 8 hard-coded for the demo, labelled a candidate not confirmed by readers?* Yes: the demo stands.
      No: code the rule's Q per (series, G), with bytes 0.10–0.28.
   3. *Quote the design's bytes at the rule's Q (0.10–0.28) instead of Q 8 (0.07–0.22)?* Yes changes the headline in
      this file and in `optimal-quality.md`.
   4. *May the OQ view be temporally denoised (alt-ref, keyframe filtering)?* Yes: G and alt-ref become levers
      (−5 to −6 % at equal PSNR on `dbts_b1`), and the noise rule needs a new definition. No: lag 0 stays, and
      G 1 stays for DBT.
   5. *Run groups shard 2 (`dbts_a1`, `dbts_c1`, TRUS; about 4.3 h on one 4-core host)?* Yes: §7's verdict for DBT
      becomes reachable.
   6. *Run the zero-encode re-reads first?* That is anchors under one bar, x\* over G 1 + G 16 per depth, and
      σ_out ÷ σ on existing cells (audit F1, F4, F6, F9), and the six alt-ref cells read by `cell.measure` (F3). Yes
      settles the Q and G numbers without encoding.
   7. *Hold WebCodecs speed claims until the throttle is re-run with `cores` 1 and 2 and the lossy clock is fixed?*
      Yes: no "WebCodecs under one HTJ2K frame" claim until then (decode audit 1, 2).
   8. *Run the noise-ratio protocol (κ measured, model observer on calcifications) before any reader study?*
      Yes: it tests the removal worry cheaply first.
   9. *Stop describing the view as "also for diagnosis" until readers confirm VL?* Yes changes the design statement
      above and the demo's wording.
   10. *Ask the owner branches in (2) to make their corrections?* Yes: a session per branch, docs only.

### Groups at equal quality, the settings shard

*Settings amendment, shard S1 (2026-11-10, `claude/av1-groups-settings`, `docs/av1/groups.md` §Settings shard 1):
on `dbts_b1` every lookahead arm, the unfiltered alt-ref too, costs 11–25 % at the noise anchor, O G 8–32 saves
4.2–4.4 % but decodes ~20 % slower on WebCodecs, so nothing is recommended and G 1, lag 0 stay; S2 (A, C cut) owed.*

### The audits' protocols, measured

**The audits' corrections and protocols** (row AV1-CORRECT, 2026-11-11; measured since decisions 0.6 and 0.7
were written): every entry of [`../av1/corrections.md`](../av1/corrections.md) applied in place 2026-11-20
(CORRECTIONS-APPLY);
[`../av1/audit-protocols.md`](../av1/audit-protocols.md) pre-registers A (noise kept, ν, QA F4), B (one bar at the
estimator's resolution, integer Q, QA F1, F2) and C (decode on the product's HTJ2K unit, core-capped, decode audit
1, 2, 13) for a session that did not write them.
B0 measured (row MEASURE-1, `claude/audit-measure`, 2026-11-11): QA F1's table reproduced; over all 19 volumes x\*
is 4.7584 at G 1 (not 4.9293), 4.6359 pooled and at G > 1, 4.8024 for 12-bit streams; no reading overshoots an
anchor. B and A measured (2026-11-12, 352 cells, amendments 1 and 2): s_split ≤ 0.25 % (B-1 holds); the injected
bias b runs −3.8 to +5.5 % by volume (B-2 refuted), so δ is 0.1–5.5 %; the anchor is unresolved on 15 of 19 volumes
(B-3 refuted on the wide side), Q_hi − Q_lo up to ≥ 8 on 10-bit (B-4 refuted); G 16 ÷ G 1 at equal worst frame is
0.954–0.986 on 12-bit and 0.855–0.907 on 10-bit (B-5 holds). Both x\* stay, with δ beside them. ν falls with Q
(A1), sits at 0.286–0.495 at the rule's Q (A2 refuted at the top, `dbt10_ea1141`), is not one curve of x (A3
refuted), and Q_ν costs 1.16–1.92× the rule's bytes (A4 refuted on 3). Owed to the owner: quote the anchor as
[Q_lo, Q_hi] with ν beside (decision 0.1), and "keep at least half" (Q_ν) as an option. C measured (2026-11-12,
15 rounds, demo tip `18d2d1ff`, Chromium 153, amendment 1): on the product's HTJ2K path Hp (decode plus XXH3,
19.8–57.1 ms a frame at 1×) as the unit, the view through WebCodecs at 1× decodes in 1.24–1.74 Hp at Q 8 and
1.29–1.72 at the rule's Q; under 4× it falls to 0.68–1.12 with four or two slowed cores and rises back to
1.16–1.58 with one (C4, C5 hold; C1–C3 not refuted, bands missed). The decision rule does not claim "under one
HTJ2K frame on a slow device": a phone is owed.

### The owner's decisions (the codecs line)

* 2026-10-12: XXH3 replaces SHA-256; DBT in scope. 2026-10-13: GPU decoding not pursued for now.
* 2026-10-10: frames of 12 bits or fewer are filled, deeper ones fit plus tiles; never a reduced-resolution preview.
* 2026-10-24: tiles delayed, not closed; AV1 types without open data parked until a dataset exists.
* 2026-10-26: no end-to-end G > 1 build. 2026-10-30: AV1 scope = cine-like series (one consecutive dimension), breast
  first, ≤ 12 bits; late frames appended only.
* 2026-11-02: hardware decode only through WebCodecs; VVC parked.
* 2026-11-04: no per-browser-version defaults; every decision states its fixtures' limits.
* 2026-11-05: full depth on the client; one noise point per candidate; lossless AV1 and SVC kept outside the top.
* 2026-11-06: a preview, if any, is the small full-size stream only; reduced-resolution previews not considered now.
  *Corrected 2026-12-23:* moved for HTJ2K on 2026-12-01, when a resolution level no smaller than the screen became one
  of three deliveries ([`../client/design.md`](../client/design.md) §Decided); an AV1 reduced-resolution base has not
  been judged again, on phones or elsewhere.
* 2026-11-09: optimal quality plus the exact HTJ2K frame on request; the residual dropped. G fixed per modality by
  measurement (no adaptive detector); Q per series by the noise rule; the PCS chooses both, and our side handles any
  Q, G and depth. Splitting the optimal-quality picture's decoded samples into top and low streams: discarded (it needs a second
  encode, a lossy top cannot be completed by low bits, and what the screen shows could no longer be controlled).
* 2026-11-10: the browser decodes the OQ view through WebCodecs; dav1d only as a fallback when there is no choice.
  D ≤ 10 at its own depth, the depth cut only for D > 10; no reduced-depth (8-bit) preview. Every encoder setting
  used must be known, sourced and backed by theory before its results count; results are audited for confounds of
  that kind (the low-delay settings without lookahead or alt-ref frames, used in every G result so far).

## Where it wins

* **Bytes, once the samples are represented for it** — the two low bits apart, RCT on colour: under HTJ2K on every
  series measured (§Bytes).
* **Total time wherever the wire is slower than its decoder**, in Chromium and Firefox, and under loss, where the
  transport is the clock (§Total time).
* **A first picture**: a scalable payload's base puts every frame on screen long before HTJ2K's exact series
  (§Preview, *Bases first, measured*); measured, not adopted.

## Where it loses

* **Decode, on every frame**, through either decoder (§Decode time and memory).
* **Wherever a slow CPU meets a fast link**, Firefox's far more than Chromium's, and on the largest frames — the
  mammograms and the 14-bit projections — even at full CPU (§Total time, *Every change of the round, in Chromium and Firefox*).
* **Out of the box**: coded whole, as a plain encoder writes it, it is larger than HTJ2K on most series (§Bytes).
* **15 and 16 bits**, refused and served as HTJ2K; **encode time**, tenths of a second to seconds a frame against
  HTJ2K's dozens of frames a second (§Encoding); **no DICOM transfer syntax**.

## Open questions

Open for the owner, one a line; the owner tracks them in [`queue.md`](queue.md) §Blocked.

* Serving AV1 by link or by client (§Total time, *Every change of the round, in Chromium and Firefox*; queue row TOTAL4).
* Whether a series AV1 codes a fifth smaller, like `dbts_b4`, is served as AV1 although a slow Firefox client fills it
  slower (§Total time, *Where AV1 fills first, reviewed*).
* 8-bit grey as 4:2:0 (the grey-as-4:2:0 measurement, queue row GREY420), and Firefox's dial through the relay failing
  at 5 and 20 Mbit (§Total time, *Every change of the round*).
* dav1d's warm-up on links under 20 ms (the cold-start round-trip measurement, queue row COLDRTT).
* Safari, and phones, on a device (the cross-engine exactness study, queue row XENGINE; §Browser and device support).
* The mixed decode as the client's choice (queue row MIXDEC; §Samples over 12 bits).
* Sound sources for breast ultrasound stills and cine, ABUS and angiography (the provenance audit, queue row
  DATAGUARD), without which their frame groups get no decision (§Frame groups).
* Role-based quality profiles: the operating point, against what binds it and what no source settles
  ([`visually-lossless.md`](visually-lossless.md) §3).
* The two further 10-bit series the prior-gap check named, not CC BY or CC0 (§Prior evidence, not reproduced here).

## Paths kept in history only

The pre-`mainbase` AV1 lineage (`claude/av1-unified`, `claude/av1`, `claude/wip-dockerread`,
`claude/wip-213-INTERSLICE`, `claude/av1-mainbase`) is joined to this history by `-s ours` merges (call M1 of
`docs/queue-merge-2026-11-15.md` on `claude/work-ledger`): its content lives here in its later form, and the paths it
held that this tree does not stay in history, not restored. The largest, `client/conformance/av1` (160 files), is
named nowhere here; most `lab/av1` paths moved in the lab's reorganisation (`lab/av1/svcshape` is
`lab/av1/delivery/scalable/shape`). `claude/av1-mainbase` at `1348bc06b3` holds every one of them (`claude/av1`'s are
a subset): 556 paths with no path on this tree at the merge.

```bash
git ls-tree -r --name-only 1348bc06b3 | sort > /tmp/old; git ls-tree -r --name-only HEAD | sort | comm -23 /tmp/old -
git restore --source=1348bc06b3 -- client/conformance/av1   # recovery, one path at a time
```
