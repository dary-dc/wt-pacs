# When a paused element-played frame is replaced by the exact frame, how far apart are they on screen?

Element playback (`../../design/us-element.md`) shows a paused ultrasound clip through the browser's `<video>`; a press of
*lossless* replaces that frame by the exact HTJ2K frame painted by our path. This page measures the jump between the two, in
headless Chromium and Firefox on one cloud container, **software decode and software compositing only**: nothing here speaks for a
phone's hardware decoder, its GPU's conversion or its display. Every line is labelled **source**, **measured**, **derived** or
**theory**.

## 1. Protocol (pre-registered 2026-12-06, before any run, by the queue row that runs it)

**Fixtures** (`lab/av1/data.json`, fetched and checked by `lab/av1/fetch_data.sh`):

| set | what | provenance | role |
| --- | --- | --- | --- |
| `uscine_crc1` | B-mode liver cine, grey, 552 × 421, 21 frames; its header's window 127 / 256 | sound | grey |
| `usrgb_crc` | colour ultrasound stills, 1024 × 768, 8 images | sound | colour |
| `usrgb_apollo` | colour ultrasound stills, 960 × 720, 8 images | sound | colour |
| `usb_cine_rgb` | tinted breast cine with colour marks, 64 frames | lossy-sourced | the path checked only, if its archive can be fetched |

The stills are coded as an 8-frame clip each (one still a frame): their inter prediction is not a cine's. Limits: no colour
Doppler cine stored without loss exists among the fixtures; one grey cine; nothing breast but the lossy-sourced clip.

**Forms**, each a fragmented MP4 (one `moof` + `mdat` a frame) made by `lab/element/colour.py` with ffmpeg's libaom-av1 at the
ingest's lossy settings where the wrapper has them (as `element-step.md` §1), G 8. Our own RGB → YCbCr conversion in float64,
rounded half up; 4:2:0 chroma is the mean of each 2 × 2 block (centre siting, odd edges repeated).

| form | samples | range | matrix in the sequence header | coded |
| --- | --- | --- | --- | --- |
| `g-full` | grey: Y = stored, Cb = Cr = 128 | full | BT.709 signalled | Q 8 |
| `g-full-unsig` | the same | full | not signalled (`color_description_present_flag` 0) | Q 8 |
| `g-limited` | Y = 16 + stored × 219 / 255 | limited | BT.709 signalled | Q 8 |
| `g-400` | grey 4:0:0, the product's view form | full | not signalled | Q 8 |
| `g-full-lossless` | as `g-full` | full | BT.709 signalled | lossless |
| `c709-full` | colour, BT.709 | full | BT.709 signalled | Q 8 |
| `c709-full-unsig` | colour, BT.709 | full | not signalled | Q 8 |
| `c601-full` | colour, BT.601 | full | BT.601 signalled | Q 8 |
| `c601-full-unsig` | colour, BT.601 | full | not signalled | Q 8 |
| `c709-limited` | colour, BT.709 | limited | BT.709 signalled | Q 8 |
| `c709-full-lossless` | as `c709-full` | full | BT.709 signalled | lossless 4:2:0 |
| `c709-full-444` | as `c709-full`, no subsampling | full | BT.709 signalled | lossless 4:4:4 (High profile) |

AV1 always carries the range bit outside the sRGB-identity case (**source**, AV1 `color_config()`: "`if ( mono_chrome ) {`
`color_range` f(1) `return`", and the last branch "`} else {` `color_range` f(1)"), so *not signalled* removes the matrix and
primaries, never the range. The three `c709-full` codings split the jump (**derived**): `-444` the engine's conversion alone, `-lossless`
plus 4:2:0, `c709-full` plus the coding loss, which is what the product would play. (*Corrected 2026-12-06 by the review:*
`-444` is the engine's conversion **plus the forms' own 8-bit YCbCr rounding**, which is nearly all of it, §2.)

**The exact frame painted by our path.** Each set's frames through the product's painter (`client/paint/painter.js`, WebGL2,
headless Chromium), canvas at the frame's size, device pixel ratio 1, fit off, zoom 1, the series' own window (grey) or none
(RGB, "shown as stored", `client/paint/README.md`), read back with `read`. This is the reference each element frame is compared to.
Expected (**derived** from the README's LINEAR formula): grey at window 127 / 256 paints stored + 1, clamped at 255; RGB paints as stored.

**The element frame.** A fresh page per form: the whole MP4 appended to a `MediaSource` `SourceBuffer`, `endOfStream()`; for each
frame k, paused, `currentTime = (k + 0.5) / 32` (the rule `element-step.md` found exact), `seeked`, then one
`requestVideoFrameCallback` (1 s timeout, then one animation frame). Two captures: **canvas**, `drawImage(video)` on a 2D canvas of the
frame's size and `getImageData` (what a page composites); **frame**, `new VideoFrame(video)` and `copyTo` as RGBA where the engine
offers it, else the row says *not offered*. The `VideoFrame`'s own planes (`copyTo` with no format) are also kept for frame 0 and
compared with ffmpeg's libdav1d decode of the same bytes, to tell a decode difference from a conversion one. Each frame's number is
checked from `presentedFrames` and `mediaTime`; a frame whose `mediaTime` is not k / 32 is a *wrong frame*, reported, not scored.

**Order and runs.** Per browser, 2 rounds; each round opens every form of a set in the rows of a Williams square (`lab/order.mjs`),
set after set. The two rounds are an A/A check: a capture that differs between rounds is reported (decode and conversion are
expected deterministic, **theory**).

**Measures**, per set, form, browser and capture, over every frame: the largest |Δ| on R, G and B against the painted exact
frame; the mean |Δ|; the mean signed Δ per channel (a range or matrix error shows as a bias); the share of samples with |Δ| > 0 and > 2;
PSNR on RGB; and CIEDE2000 between the two pictures as sRGB (D65), its mean, 99th percentile and largest. The same again **inside the
colour**: the pixels whose stored max(R, G, B) − min(R, G, B) > 8. Grey is also scored against the stored samples (no window), so
the window's own +1 shows apart.

**Would a reader see the switch?** (**theory**, not a reader study). Grey: one 8-bit code is about 2.8 JNDs on a calibrated
720-JND display (`docs/display.md` §What can be seen, **derived** there); a uniform shift of one code over the whole picture is the
case judged. Colour: CIEDE2000 ≈ 1 is taken as the 50 % perceptibility threshold for simple stimuli; this is the reading of a
search, not a quoted primary source, and gradients may be lower: the rule is *visible* when the 99th percentile ΔE00 > 1,
*borderline* when the largest is > 1 but the 99th percentile is not, *not visible* below. A phone's panel, its viewing distance
and its own colour management are outside.

**Where the host saturates.** Nothing here is timed; one browser runs at a time on a 4-core container.

**The phone's command** (written, not run here): `lab/element/colour.sh phone` serves the same page and forms to Chrome on the phone
over `adb reverse` and pulls the rows; the phone's GPU does the conversion there, so its numbers may differ from these. Each
load's decoder is named in `RUN/decoders.txt` (added 2026-12-07, before any phone row; see §5.5).

**Deviations, written after the runs.** (1) Firefox 155's frame callback gives the seek position ((k + 0.5) / 32) as `mediaTime`,
so it cannot name the frame there; every capture, in both browsers, is also identified by its pixels (the nearest stored frame,
a tie with the frame asked counted right, since the grey cine repeats frames 0–2 and 18–20 exactly). Under a range error (§2)
this check failed frames 0–2 in five browser-form pairs (Chromium `g-full-unsig` and `g-400`; Firefox `g-full`, `g-full-unsig`
and `g-full-lossless`), although Chromium's `mediaTime` named them right; they are left out of those forms' scores. Including them
in Chromium moves p99 ΔE00 4.36 to 4.32 and the mean 1.05 to 1.04, the largest unchanged (**measured** by the review): harmless.
(*Corrected 2026-12-06; was:* "in four grey forms".) (2) `usb_cine_rgb` was not run: its archive returned HTTP 504 on each try. (3) ffmpeg 6.1
has no `-lossless`; the lossless forms are libaom's `crf 0`, checked bit-exact against the stored grey by libdav1d.

## 2. Results (measured, 2026-12-06)

Headless Chromium 158.0.8127.88 (painter on SwiftShader WebGL2) and Firefox 155.0, Playwright, one 4-core container. Two rounds
an A/A: **every capture of round 1 is byte-identical to round 0** (434 files in Chromium, 360 in Firefox), and the `VideoFrame`
capture equals the canvas capture in every scored form, so one number stands for both. Chromium's `VideoFrame` planes equal
libdav1d's decode of the same bytes in every 4:2:0 and 4:4:4 form (largest |Δ| 0): what differs below is the **conversion to RGB**,
not the decode. Firefox hands back `BGRA` only, so its planes were not compared. Raw rows and scores:
[`lab/element/rows/element-colour-2026-12-06/`](../../../lab/element/rows/element-colour-2026-12-06/).

**Our painted exact frame** equals the stored RGB for both colour sets (largest |Δ| 0). For the grey cine it is **stored + 1**
(0 or 1, clamped at 255), as the README's LINEAR formula predicts for the header's window 127 / 256.

**What each engine does with the range** (the grey lossless form, median output per stored value, frame 5):

| | 96 | 160 | 192 | 224 | 235 | 255 |
| --- | --- | --- | --- | --- | --- | --- |
| Chromium, full range with a colour description | 96 | 160 | 192 | 224 | 235 | 255 |
| Chromium, no colour description and no `colr` box (`g-full-unsig`, `g-400`); Firefox, any full-range form | 93 | 168 | 205–206 | 242 | 255 | 255 |

The second row is (Y − 16) × 255 / 219 clipped: the samples read as **limited range**. AV1's sequence header said full range in
every one of these forms (`color_range` 1). Both engines played the **limited-range forms right**.

*Corrected 2026-12-06 by the page's review*, which separated the two causes this run moved together: the grey forms re-muxed with
only the MP4's `colr` box removed, added (19 bytes, `nclx`, BT.709, full-range bit) or set to limited, the AV1 bytes untouched;
Chromium 158 and Firefox 155, the same page, median output per stored value at frame 5 (**measured**,
[`colr/`](../../../lab/element/rows/element-colour-2026-12-06/colr/); the re-mux scripts are on the work ledger at `cd64f7845`):

| form | sequence header | `colr` | Chromium | Firefox |
| --- | --- | --- | --- | --- |
| `g-full` | description, full | full | 96 160 193 224 235 255, right | 93 168 206 242 255 255, limited |
| `g-full`, `colr` removed | description, full | none | **right** | limited |
| `g-full-unsig`, `colr` added | no description, full | full | **right** | limited |
| `g-400`, `colr` added | 4:0:0, no description | full | **right** | refused, "sequence header was corrupted" |
| `g-full`, `colr` limited | description, full | limited | right: the sequence header wins | limited |
| `g-full-unsig`, `g-400` | no description | none | limited | limited / refused |

So in Chromium **either** the sequence header's colour description **or** a full-range `colr` box is enough; with neither, it
ignores the sequence header's own `color_range` bit; with a description, a `colr` saying limited is ignored. The product's 4:0:0 view
form plays right in Chromium with a `colr` box added at the mux and no re-encode. Firefox 155 reads every full-range form as limited
whatever is written, and still refuses 4:0:0.
*Was:* "Chromium honoured it only when the MP4 also carried a `colr` box (ffmpeg writes one with the colour description, full-range
bit set), and Firefox never did. The two causes, the box and the sequence header's description, moved together here and are not
separated."

**The jump, element frame against the painted exact frame** (round 0, canvas; largest |Δ| over R, G, B; mean |Δ|; G's mean signed
Δ; ΔE00 mean / p99 / largest; inside the colour, p99 / largest; frames scored):

| browser | set | form | max | mean | bias | ΔE00 | in colour | frames |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Chromium | grey cine | `g-full-lossless` | 1 | 1.00 | −1.00 | 0.24 / 0.40 / 0.40 | — | 21 |
| Chromium | grey cine | `g-full` | 8 | 0.99 | −0.97 | 0.24 / 0.79 / 2.60 | — | 21 |
| Chromium | grey cine | `g-limited` | 11 | 1.04 | −0.99 | 0.26 / 1.10 / 4.33 | — | 21 |
| Chromium | grey cine | `g-full-unsig`, `g-400` | 21, 22 | 3.53 | −3.05 | 1.05 / 4.36 / 6.01 | — | 18 |
| Firefox | grey cine | `g-full`, `g-full-unsig` | 21 | 3.53 | −3.05 | 1.05 / 4.36 / 6.01 | — | 18 |
| Firefox | grey cine | `g-full-lossless` | 19 | 3.53 | −3.07 | 1.05 / 4.26 / 4.45 | — | 18 |
| Firefox | grey cine | `g-limited` | 11 | 1.04 | −0.99 | 0.26 / 1.10 / 4.33 | — | 21 |
| Chromium | crc stills | `c709-full-444` | 2 | 0.15 | −0.07 | 0.24 / 1.55 / 1.58 | 0.86 / 1.04 | 8 |
| Chromium | crc stills | `c709-full-lossless` | 184 | 0.57 | −0.05 | 0.51 / 10.9 / 47.5 | 19.9 / 47.5 | 8 |
| Chromium | crc stills | `c709-full` | 185 | 0.73 | −0.03 | 0.57 / 11.0 / 47.4 | 19.7 / 47.4 | 8 |
| Chromium | crc stills | `c601-full` | 189 | 0.74 | −0.01 | 0.61 / 11.1 / 48.9 | 19.9 / 48.9 | 8 |
| Chromium | crc stills | `c709-limited` | 178 | 0.85 | −0.03 | 0.62 / 11.0 / 47.1 | 19.9 / 47.1 | 8 |
| Chromium | crc stills | `c709-full-unsig` | 188 | 5.43 | −4.72 | 1.65 / 11.5 / 48.1 | 21.0 / 48.1 | 8 |
| Chromium | crc stills | `c601-full-unsig` | 198 | 5.39 | −4.68 | 1.64 / 11.1 / 50.0 | 20.6 / 50.0 | 8 |
| Firefox | crc stills | every full-range form | 187–198 | 5.39–5.44 | −4.7 | 1.64–1.65 / 11.1–11.5 / 48–50 | 20.5–21.2 / 48–50 | 8 |
| Firefox | crc stills | `c709-limited` | 178 | 0.85 | −0.03 | 0.62 / 11.0 / 47.1 | 19.9 / 47.1 | 8 |
| Chromium | apollo stills | `c709-full-444` | 2 | 0.01 | −0.00 | 0.01 / 0.26 / 0.63 | 0.52 / 0.63 | 8 |
| Chromium | apollo stills | `c709-full-lossless` | 255 | 0.19 | −0.00 | 0.12 / 3.52 / 55.3 | 13.5 / 55.3 | 8 |
| Chromium | apollo stills | `c709-full`, `c601-full`, `c709-limited` | 255 | 0.36–0.43 | 0.02 | 0.18–0.20 / 3.6–3.8 / 54–55 | 13.2–13.5 / 54–55 | 8 |
| Chromium | apollo stills | `c709-full-unsig` | 255 | 3.44 | −2.56 | 1.00 / 4.58 / 56.1 | 14.5 / 56.1 | 8 |
| Chromium | apollo stills | `c601-full-unsig` | 255 | 3.44 | −2.13 | 1.07 / 6.29 / 55.2 | 13.3 / 55.2 | 8 |
| Firefox | apollo stills | every full-range form | 255 | 3.43–3.44 | −2.1 to −2.6 | 0.99–1.07 / 4.3–6.3 / 55–56 | 13.3–14.5 / 55–56 | 8 |
| Firefox | apollo stills | `c709-limited` | 255 | 0.43 | 0.02 | 0.20 / 3.77 / 53.9 | 13.5 / 53.9 | 8 |

Three rows were added 2026-12-06 by the review (they had been left out of ranges that did not cover them; `scores.jsonl`). The
`c601-full-unsig` forms are read with the wrong matrix as well as the wrong range: the engines report BT.709 for them
(`chromium.jsonl`'s `colorSpace`), which is why apollo's p99 is the largest of any Chromium apollo form.

Not played: Firefox refused the 4:4:4 form ("Can't play type") and the 4:0:0 form ("AV1 sequence header was corrupted"), the latter
as `../hardware-decode.md` §4 says of its dav1d wrapper. Against the stored samples instead of the painted frame, the grey forms lose
their −1 bias and `g-full-lossless` in Chromium is **exact** (0 of 4.9 M pixels off); the colour numbers are the same (RGB is painted
as stored).

**Where the colour jump sits** (derived from the table): with 4:4:4 the jump is at most 2 codes on any channel, and nearly all of it
is the forms' own 8-bit YCbCr rounding, not the engine: the stored RGB to 8-bit YCbCr (`colour.py`'s conversion) and back exactly
in float gives largest 1, mean |Δ| 0.149 on crc and 0.011 on apollo (**derived** by the review), against the element's 0.15 and 0.01
(*corrected 2026-12-06; was:* "with 4:4:4 the engine's own conversion is at most 2 codes on any channel");
4:2:0 alone (`-lossless`) brings the largest error to 184–255 and the p99 ΔE00 inside the colour to 13–20, and the coding loss at
Q 8 adds almost nothing on top. The coloured pixels are the stills' burned-in coloured marks, text and Doppler patches: thin
coloured detail is what chroma at half resolution cannot carry. The matrix, BT.709 or BT.601, made no difference when signalled.

## 3. Would a reader see the switch? (theory, from §2's numbers)

The rule of §1 is **a chosen rule**, not a sourced one: ΔE00 ≈ 1 is quoted from no primary source here. It decides nothing that
matters below: the range error (p99 4.4) and 4:2:0 colour (p99 inside the colour 13–20, largest 47–56) are visible under any
threshold from 0.5 to 4; only the grey + 1 (p99 0.40–0.79) and the crc 4:4:4 (1.55) sit near it, and both are called unresolved.
Two limits (the review's reading, **theory**): a per-pixel percentile ignores spatial pooling over speckle, and the switch is a change
in time at one place, not two patches side by side, which is the condition ΔE00's thresholds come from.

* **Grey, played right** (full range with its colour description in Chromium, or limited range in either): the element shows the
  stored samples within the coding's error, and our path paints them + 1. The switch is a **uniform one-code brightening** plus
  the coding error's few codes in places. ΔE00 says *not visible* (p99 0.40–0.79); a calibrated display at ~2.8 JNDs a code says a
  whole-picture step may be seen. Unresolved without a reader; the +1 is ours, not the element's, and it is on every switch.
* **Grey, played as limited range** (no colour description in Chromium, which is the product's 4:0:0 view form as written today,
  and every full-range form in Firefox): highlights over 235 clip to white, darks under 16 to black, mid-tones stretch by up to
  22 codes (21 or 22 by form): **visible** (p99 ΔE00 4.4), and the element hides detail at both ends that the exact frame then shows.
* **Colour in 4:2:0**, however signalled: the grey of the picture matches within a code or two, but **coloured marks and Doppler
  change visibly on the switch** (p99 ΔE00 inside the colour 13–20, the largest 47–56): *visible* by the rule, on every colour set.
* **Colour in 4:4:4** (Chromium only): p99 ΔE00 1.55 on the crc stills, 0.26 on apollo, largest 1.6: *visible* by the pre-registered
  rule on crc (its dark pixels, where one code is the most ΔE00) and *not visible* on apollo; near the threshold either way. The
  crc number is the cost of any 8-bit YCbCr coding of RGB, not the engine's (§2).

## 4. Verdict, and its scope

**Measured, two desktop engines in software, three sound fixtures:** an element-played frame matches our exact frame only when the
stream says its range in a way the engine honours, and only for grey or 4:4:4 colour. Concretely: (1) **write the range so both
engines read it**: limited range is the only form both played right; in Chromium full range needs either the colour description in the
sequence header or a full-range `colr` box in the MP4, and Firefox 155 does not honour it at all; the product's 4:0:0 form as written,
with neither, is stretched by Chromium (Firefox refuses it), and a `colr` box added at the mux makes it play right in Chromium
(*corrected 2026-12-06; was:* "full range needs the colour description (and the `colr` box) in Chromium and is not honoured by
Firefox 155 at all; the product's 4:0:0 form, with no description, is stretched by both (Firefox refuses it)"). (2) **4:2:0 colour cannot match on coloured detail**: the switch changes marks and Doppler visibly. (3) Our grey
paint adds one code from the series' window, on every switch. Not covered: a phone's hardware decoder and GPU conversion, which may
round and range differently (`lab/element/colour.sh phone` is the command, not run); Safari; the lossy-sourced breast clip; colour
cine with motion (the colour sets are stills); a reader. The protocol is in §1; the rows are byte-reproducible on this host.

**For the owner, in plain words.** When a paused clip played by the browser's video element is swapped for the exact frame, we
wanted to know whether the picture visibly jumps. The decode itself is identical to ours; the jump comes from the browser's last
step, turning the coded YUV samples into screen colours. Two things decide it. First, the *range*: our samples use all 256 levels,
but a browser that is not told so, or does not listen, assumes TV levels 16–235, crushes the darkest and brightest detail and stretches
the rest by up to 22 levels. Chrome listens if the file says so in either of two places: the video's own colour description, or a
small tag in the file's wrapper that can be added without re-encoding the video, which would make the product's grey form play right
in Chrome. Firefox never listened here, and both read TV-level files correctly, so coding the view at TV levels is the only form both
browsers show right, at the cost of about 36 fewer grey levels (*corrected 2026-12-06; was:* "Chromium listens only when the file
carries a full colour description, Firefox never did here, and both read TV-level files correctly, so coding the view at TV levels
is the safe choice").
Second, *colour subsampling*: a 4:2:0 stream keeps colour at half resolution, so thin coloured marks and Doppler blur on the video
and snap sharp on the exact frame (an error of up to 255 levels on a mark, far past what is visible); 4:4:4 removes it but Firefox
would not play it and phones rarely decode it in hardware; the small error left with 4:4:4 is our own 8-bit conversion's, not the
browser's. Separately, our own painter brightens the grey cine by one level because
of the series' window, so even a perfect video would step by one level. Nothing here was run on a phone.

**The owner's decision** (none forced; for the phone run's forms): (a) limited range, right in both engines, 36 fewer grey levels;
(b) full range with the colour description in the sequence header, Chromium only, Firefox stretching it; (c) the product's 4:0:0 form
kept, with a full-range `colr` box added at the mux and no re-encode, Chromium only, Firefox refusing 4:0:0. §5 adds (d): 10-bit
limited range, no level merged, right in both engines with no signalling, 3.3 % more bytes than 8-bit full, not played by Safari
without hardware AV1 (*added 2026-12-06*).

## 5. Which engines read the range, and what limited range costs (2026-12-06)

The question, before the owner discusses §4's choice: which engines play an AV1 grey view at full range and which read only
limited, per engine and platform, through the element and through WebCodecs; how much worse a limited-range view is; and
whether a **10-bit limited-range** form of an 8-bit source (877 codes for 256 levels, so none merge) is a way out. Protocol
written 2026-12-06 by the queue row that runs it, before the runs: the sources first, at pins; the headless cells where the
engine runs in this container; a phone command for the rest. Labels as §1.

### 5.1 What the engines' code says (source, at pins fetched 2026-12-06)

Chromium `main` `81fe13f1638a`, Firefox `main` `bc2fd9432740`, WebKit `main` `8db7d085d1e0`; line numbers are those trees'.

* **Chromium, software (dav1d), desktop and Android.** The frame's colour comes from the sequence header, range included
  (`media/filters/dav1d_video_decoder.cc:216-221`: "`color_space = VideoColorSpace(p->seq_hdr->pri, p->seq_hdr->trc,
  p->seq_hdr->mtrx, p->seq_hdr->color_range ? gfx::ColorSpace::RangeID::FULL : gfx::ColorSpace::RangeID::LIMITED);`"), but an
  unspecified primary, transfer or matrix (2, what a stream without a colour description carries) maps to `INVALID` and makes
  the whole space invalid, range and all; then "`// If the frame doesn't specify a color space, use the container's.`"
  (`media/filters/davxd_video_decoder_base.cc:456-462`). The MP4 parser keeps a `colr` box only "`if
  (entry.video_color_space.IsSpecified())`" (`media/formats/mp4/mp4_stream_parser.cc:849`), all three codes given; the `av1C`'s
  configuration OBUs are not read ("`// The remaining fields are ignored since we don't care about them yet.`",
  `box_definitions.cc:1109`). With neither, the draw falls back to "`SkYUVColorSpace color_space = kRec601_SkYUVColorSpace;`"
  (`media/gfx/video_resource_updater.cc:1144-1155`), a limited-range matrix. In **WebCodecs** the container's part is the
  config's `colorSpace`, else the codec string's: "`VideoColorSpace color_space = VideoColorSpace::REC709();`"
  (`media/base/video_codec_string_parsers.cc:58`, limited) for the short `av01.0.04M.08`; the long form's
  `videoFullRangeFlag` sets full. On Android, dav1d serves every clear stream; the OS's own decoders are used in hardware.
  4:0:0 ("`DAV1D_PIXEL_LAYOUT_I400`" → `k400`, chroma synthesised) and 10-bit are decoded.
* **Chrome on Android, hardware (MediaCodec).** Chrome does not parse the sequence header for colour: it passes the
  container's colour to the codec (`kMediaCodecColorSpaceCleanup`, "`base::FEATURE_ENABLED_BY_DEFAULT`") and reads back the
  codec's output format ("`color_space->range = Java_MediaFormatWrapper_colorRange(env, result);`",
  `media/base/android/media_codec_bridge_impl.cc:603-605`), falling back to the config and then "`// No color space was valid.
  Just treat it as Rec709.`" (`media/gpu/android/media_codec_video_decoder.cc:1300-1336`). So the range is what the phone's AV1
  component reports (**theory**: a component that reads the bitstream's colour reports its `color_range`; vendor-dependent).
* **Firefox, desktop.** Both decoders read the sequence header's range with or without a description: the bundled FFmpeg's
  "`c->color_range = seq->color_range ? AVCOL_RANGE_JPEG : AVCOL_RANGE_MPEG;`" (`media/ffvpx/libavcodec/libdav1d.c:151`, tried
  first) and "`b.mColorRange = aPicture.seq_hdr->color_range ? gfx::ColorRange::FULL : gfx::ColorRange::LIMITED;`"
  (`dom/media/platforms/agnostic/DAV1DDecoder.cpp:295`); the `colr` box reaches `VideoInfo` but neither decoder reads it. The
  range was then lost in the decoding process's image: bug 2057759, "Frames decoded in the RDD process lose their color space
  metadata when sent over the video bridge", fixed for Firefox 157 by adding "`mData.mColorRange = aData.mColorRange;`" to
  `SharedPlanarYCbCrImage::CreateEmptyBuffer`; `PlanarYCbCrData::mColorRange` defaults to limited. WebCodecs frames forward the
  range only under "`media.decoder.frame-color-metadata.enabled`", "`value: false`"; bug 2055639 (open) reports full-range H.264
  read as limited by WebCodecs. **4:0:0** fails in Firefox's own sequence-header parser, which reads "`br.ReadBit();  //
  separate_uv_delta_q`" for monochrome too (`dom/media/platforms/agnostic/AOMDecoder.cpp:691-727`), where the AV1 specification
  stops after `color_range` (§1), so it reads one bit too many and returns "`AV1 sequence header was corrupted`"; past that,
  `DAV1DDecoder.cpp:241-247` skips "`I400 picture: No chroma data to construct an image`". No Bugzilla entry found for the
  parser. 10-bit is decoded.
* **Firefox on Android.** "`// For AV1, only allow HW decoder.`" (`AndroidDecoderModule.cpp:195-196`); the codec's range is read
  but fed only to telemetry, and Android's `SurfaceTexture` converts: the phone's codec decides (**theory**).
* **WebKit, Safari.** Its own parser reads the range, monochrome included (`Source/WebCore/platform/graphics/AV1Utilities.cpp:1084-1142`,
  "`record.videoFullRangeFlag = colorRange ? AV1ConfigurationRange::FullRange : AV1ConfigurationRange::VideoRange;`").
  Without a hardware AV1 decoder (Macs before M3, iPhones before the A17 Pro), WebCodecs uses dav1d with the sequence header's
  range, overridden field by field by `config.colorSpace`, into a full-range (`420f`) or video-range (`420v`) buffer, but
  "`// Only accept I420 pixel format and 8 bit depth.`" (`LibWebRTCDav1dDecoder.cpp:207-208`; WebKit bug 333393, open): no
  10-bit, no 4:0:0. The element without hardware decodes only Main 8-bit non-monochrome, the container's colour overriding
  (WebKit bug 333431, open). With hardware, VideoToolbox gets "`kCMFormatDescriptionExtension_FullRangeVideo`" from the
  sequence header's range (`CMUtilities.mm:603-604`); what it outputs, and AVFoundation's element path, are closed source.

### 5.2 The cells that run here (measured, 2026-12-06 and 12-07)

Headless Chromium 158.0.8127.88 and Firefox 155.0 (Playwright's builds), software decode, one 4-core container; WebKit does not
start on this host (its libraries are missing), so it has no headless cell. The grey cine `uscine_crc1` (552 × 421, 21 frames,
185 of 256 levels used), coded by `lab/element/range.py` at Q 8 G 8, 4:2:0 with neutral chroma, in four codings: **8-bit full**,
**8-bit limited** (Y = 16 + s × 219 / 255), **10-bit limited** (Y = 64 + s × 876 / 255), **10-bit full** (Y = s × 1023 / 255),
each with the sequence header's colour description (BT.709) or without, and the MP4 `colr` box (`nclx`, BT.709, the range bit
of the coding) or none, the AV1 bytes the same across the `colr` variants. Three paths a form: the **element** (MSE, a seek a frame,
`drawImage` of the video) and **WebCodecs** (`VideoDecoder` with the `av1C` as `description`, every frame drawn with `drawImage`
and also copied with `copyTo` as RGBA), and the **screen**: frame 5 shown by the element at its size and taken by
Playwright's screenshot of the element, which is the compositor's output, not a read-back through a canvas; the WebCodecs cell of a form with a `colr` box passes the same range as the config's
`colorSpace`, since a page decoding by itself has no box. Scored in the page: G against the stored level over every pixel of
21 frames (4.9 M samples), one frame for the screen. Two rounds in a Williams order (`lab/order.mjs`): **every row of round 1 equals round 0's**, in both
engines. Rows: [`rows/element-range-2026-12-06/`](../../../lab/element/rows/element-range-2026-12-06/).

| coding | description | `colr` / config | Chromium: element, WebCodecs, screen | Firefox 155: element, WebCodecs, screen |
| --- | --- | --- | --- | --- |
| 8-bit full | yes | full | right | **limited** |
| 8-bit full | yes | none | right | **limited** |
| 8-bit full | no | full | right | **limited** |
| 8-bit full | no | none | **limited** | **limited** |
| 10-bit full | yes | full / none | right | **limited** |
| 8-bit limited | any | limited / none | right | right |
| 10-bit limited | any | limited / none | right | right |

*Right* is the stored level within the coding's own error (the medians at stored 96, 160, 192, 224, 235, 255 within one level);
*limited* is the second row of §2's first table (93, 168, 205, 242, 255, 255): the full-range samples read as 16–235.
In every cell the element, WebCodecs (`drawImage` and `copyTo` alike) and the screen read the range the same way (**measured**).
Two predictions of §5.1 fail here, both Firefox's, and the measurement stands: its **screen** is limited too, so the lost range
is not only a read-back's (the compositor is headless and software; a GPU compositor may differ, *unmeasured*), and a complete
`config.colorSpace` with `fullRange: true` did not make WebCodecs full. Two things the frames report:

* Chromium's `VideoFrame.colorSpace` says the range it then uses (`fullRange` false exactly in the stretched cell), format `I420`
  or `I420P10`: the planes are handed over and converted at the draw.
* Firefox's WebCodecs frames are **`BGRX`**, already RGB, and the conversion is limited **even when the config says
  `fullRange: true` and the frame reports `fullRange: true`**: the range is lost before the page can act on it. Its element
  frames report no colour space at all.

**Each coding's own error, and bytes** (measured; G against stored; the coding alone is libdav1d's planes converted right in
float and rounded, `forms.json`'s `coding_error`):

| coding | bytes (21 frames, MP4) | coding alone: mean abs / max / PSNR | Chromium, played right: mean abs / max | Firefox: mean abs / max |
| --- | --- | --- | --- | --- |
| 8-bit full | 515 436 | 0.210 / 9 / 54.3 dB | 0.210 / 9 | 2.661 / 22 (read as limited) |
| 8-bit limited | 475 296 (−7.8 %) | 0.289 / 10 / 52.1 dB | 0.292 / 10 | 0.292 / 10 |
| 10-bit limited | 532 422 (+3.3 %) | 0.192 / 9 / 54.8 dB | 0.234 / 8 | 0.288 / 8 |
| 10-bit full | 583 491 (+13.2 %) | 0.155 / 9 / 56.0 dB | 0.155 / 9 | 2.728 / 22 (read as limited) |

The same encoder setting (libaom `crf 8`) is not the same quality across codings, so the bytes are not at equal error: 8-bit
limited is smaller partly because it has fewer levels to code, 10-bit is larger partly because it codes finer. Chromium draws the
10-bit limited form one level dark at the top (224 → 223, 235 → 234, 255 → 254), Firefox at the middle (96 → 95, 160 → 159):
each engine's 10-to-8-bit step, about 0.04–0.10 of mean error on top of the coding's.

### 5.3 How much worse a limited-range view is

* **Levels merged** (**derived**, `16 + s × 219 / 255` rounded): 220 codes for 256 levels, so **36 levels merge** with a
  neighbour, one in about seven (4, 11, 18, …, 251); shown back, those levels are one off, every other level exact. On this
  cine 7.4 % of the pixels sit on a merged level; the rounding alone, with no coding, gives mean |Δ| 0.074, largest 1, PSNR 59.5 dB.
* **Against the view's own coding error** (**measured**, §5.2): at Q 8 the coding alone leaves mean |Δ| 0.210 at full range and
  0.289 at limited (largest 9 and 10; 54.3 and 52.1 dB). Limited adds about 0.08 of mean error, a third more, and 1 to the largest,
  for 7.8 % fewer bytes. The read-wrong case it avoids is ten times larger: mean 2.66, largest 22 (§2).
* **What a reader could see** (**theory**): a merged level makes one step of two codes where there were two of one, about 5.6
  JNDs on a calibrated display at §1's 2.8 JNDs a code, in a smooth ramp and only where a merged level meets its neighbour;
  speckle hides it, a smooth gradient may show a faint band. Under a narrow window the step grows by 255 / width (8 codes at
  width 64). The coding's own error at Q 8 is of the same size and spread everywhere, so limited range is near the view's own
  noise floor, not far above it. Not a reader study.

### 5.4 The 10-bit limited form

**Theory**: `64 + s × 876 / 255` gives 256 distinct codes, so no level merges (**derived**: shown back exactly, largest 0). *Corrected 2026-12-07 (§6.2):* exactly only where our code reads the planes and converts them itself; every browser
conversion measured merges levels again (Chromium 232 distinct, Firefox 155 220, the same as 8-bit limited).
**Measured** (§5.2): both engines play it right in every cell, description or not, `colr` or not, element and WebCodecs and
screen, since limited is every engine's default; its error is the coding's (mean 0.192, largest 9, 54.8 dB) plus each engine's
10-to-8-bit step (Chromium 0.234, a level dark at the top; Firefox 0.288, a level dark in the middle); **532 422 bytes, 3.3 % more
than 8-bit full and 12 % more than 8-bit limited**, at the same encoder setting (not the same error). The browser-drawn paths keep
256 of 1 024 levels of a 10-bit frame (`../../design/us-element.md` §2), which is all an 8-bit source needs.
Where it would not play (**source**, §5.1): Safari without a hardware AV1 decoder (dav1d wrapper 8-bit only, element 8-bit only).
With hardware: AV1's Main profile includes 10-bit 4:2:0 (**theory**, the AV1 specification's profiles), so a phone's AV1 decoder
is expected to take it; whether a given phone does, and what range its component reports, is the phone cell's question.

### 5.5 The phone cells (written, not run)

Chrome on the phone adb sees, element, WebCodecs under each hint, and the screen:
`adb reverse tcp:8723 tcp:8723`, then `PORT=8723 ACCEL=prefer-hardware,prefer-software NODE_PATH=$(npm root -g) node
lab/element/range.mjs OUT/uscine_crc1 ROWS 2 android` after `python range.py` (`lab/element/README.md`), then `python3
lab/element/load_decoders.py ROWS`: the cell streams the device log to `ROWS/logcat.txt`, each row carries its page's wall-clock
`wallStart` and `wallEnd` (the phone's clock, the log's), and a load owns the decoder names logged inside its span by protocol A's
rule (`../../design/us-element.md` §5): *hardware* only if it names a hardware decoder and no software one, *software* if
`c2.android.*` or `OMX.google.*`, *none named* if nothing (dav1d inside the renderer logs nothing). *Corrected 2026-12-07, before
any phone row. Was:* "the device log names the decoder per open as `phone.sh step` does", which the tools as built did not do:
they kept no log and no span. The attribution's dry run, on the cells' real headless spans and a made log with a software line
planted between each two loads (counted by none; a span left open at its end reads every planted gap as *software*):
`lab/element/rows/colour-decoders-dry-2026-12-07/`. Firefox on Android and Safari have no driver here: the same `range.html` opened by
hand, its `run` and `show` called from the console. Each answers §5.1's open cells: does the phone's AV1 component report the
sequence header's range with no description and no `colr`; does it take 10-bit; does Safari with hardware read full range.

### 5.6 Verdict, and its scope

**Measured, headless Chromium 158 and Firefox 155, software decode and compositing, one grey cine:** limited range, 8- or 10-bit,
is right in both engines whatever is written; full range is right in Chromium with a colour description or a full-range `colr`
box (or a complete `config.colorSpace` in WebCodecs), and wrong in Firefox 155 everywhere, on the screen too. **Source:** Firefox
157 carries the range past its decoding process (bug 2057759), so desktop Firefox may read full range from 157, not measured;
Chrome's and Firefox's hardware paths on Android take the range from the phone's codec; Safari reads the sequence header's range
in its code but refuses 10-bit and 4:0:0 without hardware AV1. **Derived and measured:** 8-bit limited merges 36 levels into
neighbours (one level off, mean +0.08 over the coding's 0.21 at Q 8, 7.8 % fewer bytes); 10-bit limited merges none in its codes and costs 3.3 %
more bytes than 8-bit full (*corrected 2026-12-07, §6:* on screen the browsers' own conversions merge levels again, Chromium to 232
and Firefox 155 to 220 distinct; only our own read of the planes keeps 256). Not covered: any phone, Safari, a GPU compositor, Firefox 157 or later, colour, a reader.

**For the owner, in plain words.** The question was which browsers show our grey view with all 256 levels. A video can say its
levels run 0–255 (full) or 16–235 (TV levels, limited); the browser turns the coded numbers into screen levels by that rule, and
reading a full-range file as TV levels crushes the darkest and brightest greys and stretches the rest by up to 22 levels. Reading
the browsers' own code and running the two that start here: Chrome honours full range if the file says so in either of two
places; Firefox 155 always uses TV levels, even on screen, because the range was dropped inside it, a bug fixed for Firefox 157,
which we have not run; on phones the phone's own decoder decides; Safari's code reads the range, but its software decoder takes
only 8-bit. TV levels are read right by every browser here, which is why they are safe, and their cost is small: 36 of the 256
grey levels land on a neighbour, so they show one level off, an error the same size as the compression's own at our quality. The
new option you asked about, 10-bit TV levels, has room for every level, so nothing merges; both browsers play it right with no
extra signalling, it costs about 3 % more bytes than today's 8-bit full range, and it needs a phone check, because Safari without
an AV1 chip will not play 10-bit and each phone's decoder may behave differently. So the choice in §4 gains a fourth option, (d)
10-bit limited range, no merged levels, right in both desktop engines, +3.3 % bytes, Safari's software path excluded. (*Corrected
2026-12-07, §6:* "no merged levels" holds for the stored codes only; the browsers' own drawing merges some again.)

## 6. What the 10-bit limited form costs beside its bytes (2026-12-07)

The question: besides ~3 % more bytes (§5.4), what does the 10-bit limited form of an 8-bit source cost a frame against
8-bit limited and 8-bit full: decode time, memory a decoded frame, the read-back copy, the texture upload and the paint; and does a
10-bit frame brought to 8 bits return the 256 source levels exact. Labels as §1.

### 6.1 Protocol (written 2026-12-07 02:45 UTC by the row that ran it, after a one-round smoke run)

*Corrected 2026-12-07 (review m3). Was: "pre-registered 2026-12-07 02:45 UTC, before the runs, by the queue row that runs them".*
The protocol was committed at 02:45:08 by the session that ran it, after a one-round Chromium smoke run and 2 minutes before the
rows (02:47:09); its predictions below are qualitative, none per cell. It is not a pre-registration by a session that does not run
it, and §6.2 is read with that in mind.

**Fixtures.** The cost cells: `uscine_crc1` (§5.2's forms by `lab/element/range.py`, byte-identical to §5's, rebuilt here:
515 417, 475 277 and 532 403 bytes of MP4) in three codings, all with the colour description and no `colr`: **8-bit full**,
**8-bit limited**, **10-bit limited**; Q 8, G 8, 21 frames, 552 × 421. The level cells: `lab/element/ramp.py`'s **ramp**, every
8-bit level once in a 16 × 16 grid of 34 × 26 cells at 552 × 421, two frames, coded **without loss** (libaom `crf 0`, each
checked bit-exact against the codes by libdav1d before use) in the same three codings, so what a path shows is its conversion
alone, the coding taken out. Limits: one grey cine; one synthetic ramp; nothing breast; nothing colour.

**Paths a frame takes** (`lab/element/range_cost.html`), each timed around itself with `performance.now()` in a
cross-origin-isolated page (fine timers in both engines):

* **decode**: WebCodecs, the browser's default hint (software here), the 21 frames sent at once and flushed; the wall time over 21.
* **copy**: the product's read-back (`client/decode/av1-webcodecs.js` `readFrame`): `copyTo` of the frame's own planes into a
  buffer of `allocationSize()`, and, for a frame handed back as RGB (Firefox), the G byte gathered as the product does.
  *Corrected 2026-12-07 (review m1):* the cell omits the product's grey check, so it **understates** the read-back at every
  depth: `readFrame` also runs `neutral` over both chroma planes of a 4:2:0 frame without the mono flag (half as many samples as
  the luma, two bytes each at 10 bits), and the RGB path also compares R, G and B of every pixel (**source**,
  `client/decode/av1-webcodecs.js`). The scan doubles in bytes at 10 bits like the copy, so the 10-bit difference is likely larger
  with it, not smaller (**theory**, not measured).
* **upload**: the luma plane to an integer texture as the painter does (`R8UI`, or `R16UI` above 8 bits), then `finish`.
* **paint**: one quad through a code-indexed table (256 entries, or 65 536 above 8 bits, as `voi.js`), read back one pixel.
* **draw**: the browser's own conversion, `drawImage` of the `VideoFrame` on a 2D canvas, one pixel read back (the browser-drawn paths).
* **memory**: the frame's `allocationSize()` and its format.

**Order and runs.** Per browser, 6 rounds; each round opens four units in a Williams order (`lab/order.mjs`): 8-bit full,
**8-bit full again** (the A/A: the same file under a second name), 8-bit limited, 10-bit limited; each unit a fresh page, one
decode of the clip discarded as warm-up, then 4 decodes of the clip, each frame through every path. Per unit the mean per frame of
each path; the verdict on per-round medians, a difference smaller than the A/A's spread is called a tie. The level cells, after:
each ramp form through four paths (element seek with `drawImage` of the video; WebCodecs planes through the exact table
`round((code − lo) × 255 / span)`; WebCodecs `drawImage`; WebCodecs `copyTo` RGBA), two rounds in a Williams order, an A/A.
Measured per path: which levels show off and how many distinct levels are left.

*Stated 2026-12-07 (review B1), the one tie rule every cell of §6.2 is read by:* the A/A's **spread** is the range of its paired
differences, 8-bit full again minus 8-bit full, round by round; a form's cost on a path is **shown** when its paired difference
lies outside that range, on the same side, in every round; otherwise it is **not shown**, and its paired range is given.
*Corrected 2026-12-07 (review m4):* four orders serve six rounds, so rounds 4 and 5 repeat the orders of rounds 0 and 1 and
carryover is not balanced; and the ramp's "A/A" is the same three forms run twice, not a second copy of a form.

**Expected (theory).** Decode: AV1 decoders keep 10-bit samples in 16-bit words, so 10-bit work roughly doubles the memory
traffic; dav1d has separate 8- and 16-bit-per-pixel code paths, so somewhat slower at 10 bits, not twice. Memory, copy, upload:
twice the bytes at 10 bits (two bytes a sample). Paint: the same quad, a larger table read once per window. Levels:
`64 + s × 876 / 255` maps 256 levels to 256 codes whose rounding error is at most half a code, 255 / 1 752 ≈ 0.146 of a level,
so a conversion that rounds `(code − 64) × 255 / 876` returns every level exact (**derived**, `lab/element/ramp.py`'s own check);
a conversion with a rounded matrix coefficient, a truncation or an 8-bit intermediate does not (§5.2 saw single levels one dark).

**Where the host saturates.** One browser at a time on a 4-core container; the decoder's threads share the cores with the page and
the test driver, so decode times are this host's, not a phone's; WebGL is software (SwiftShader in Chromium), so upload and paint
times say nothing of a GPU. A one-round smoke run in Chromium checked the page before this protocol was written; its rows are not
used.

**The phone's command** (written, not run): `adb reverse tcp:8723 tcp:8723`, then `PORT=8723 ACCEL=prefer-hardware,prefer-software
NODE_PATH=$(npm root -g) node lab/element/range_cost.mjs FORMS ROWS 4 android` after `python range.py DATA FORMS` and
`python ramp.py FORMS` (`lab/element/README.md`), then `python3 lab/element/load_decoders.py ROWS` (§5.5). It answers what headless cannot: the hardware decoder's time and format at 10 bits,
and whether its frames come back as planes or as an opaque texture.

### 6.2 Results (measured, 2026-12-07)

Headless Chromium 158.0.8127.88 and Firefox 155.0 (Playwright's builds), software decode, one 4-core container, one browser at a
time, cross-origin isolated (both pages reported `crossOriginIsolated`). 6 rounds a browser in a Williams order; per cell one warm-up
decode, then 4 decodes of the 21 frames. Raw rows and the tables below:
[`rows/element-range-cost-2026-12-07/`](../../../lab/element/rows/element-range-cost-2026-12-07/) (`summary.md` from
`range_cost_summary.py`). Times in ms a frame, the median over the rounds of each round's mean, with the rounds' range; "k/6" is
in how many rounds the form took longer than 8-bit full, paired by round.

**Chromium 158** (frames `I420` / `I420P10`, WebGL2 on SwiftShader):

| form | bytes a decoded frame | decode | copy | upload | paint | browser draw |
| --- | --- | --- | --- | --- | --- | --- |
| 8-bit full | 348 864 | 2.525 (2.46–2.70) | 0.231 | 0.073 | 3.123 (2.95–3.57) | 0.781 |
| 8-bit full again (A/A) | 348 864 | 2.570, +0.045, 4/6 | 0.244, +0.013, 5/6 | 0.072, −0.001, 5/6 | 3.086, −0.037, 3/6 | 0.819, +0.038, 4/6 |
| 8-bit limited | 348 864 | 2.738, +0.213, 3/6 | 0.269, +0.038, 4/6 | 0.085, +0.012, 4/6 | 3.799, +0.676, 5/6 | 0.938, +0.157, 4/6 |
| 10-bit limited | **697 728** | **2.845, +0.320, 6/6** | **0.434, +0.203, 6/6** | **0.109, +0.035, 6/6** | 3.218, +0.094, 2/6 | 0.825, +0.044, 4/6 |

**Firefox 155** (every frame `BGRX`, already RGB, 929 568 bytes; no WebGL2 on an `OffscreenCanvas` here, so no upload or paint):

| form | decode | copy (BGRX, then G gathered) | browser draw |
| --- | --- | --- | --- |
| 8-bit full | 2.375 (2.33–2.80) | 1.961 | 0.954 |
| 8-bit full again (A/A) | 2.400, +0.025, 3/6 | 1.881, −0.080, 2/6 | 0.930, −0.024, 2/6 |
| 8-bit limited | 2.225, −0.150, 0/6 | 1.967, +0.006, 3/6 | 0.990, +0.037, 2/6 |
| 10-bit limited | 2.674, +0.299, 4/6 | 2.111, +0.150, 4/6 | 1.053, +0.099, 4/6 |

**Read against the A/A by §6.1's tie rule** (*corrected 2026-12-07, review B1*; the paired differences in ms a frame, rounds 0 to 5,
**measured**, `summary.md`'s "paired by round"):

| Chromium 158 | A/A's paired range | 8-bit limited | 10-bit limited |
| --- | --- | --- | --- |
| decode | −0.103 to +0.343 | +0.394 −0.016 +0.432 −0.014 −0.275 +0.106: not shown | +0.472 +0.313 +0.506 +0.003 +0.028 +0.065: not shown (2 of 6 outside) |
| copy | −0.022 to +0.061 | not shown (2 of 6 outside) | **+0.227 +0.209 +0.258 +0.166 +0.195 +0.179: shown** |
| upload | −0.003 to +0.016 | not shown (2 above, 2 below) | **+0.045 +0.021 +0.064 +0.028 +0.028 +0.025: shown** |
| paint | −0.200 to +0.146 | +0.810 +1.054 +0.826 +0.032 −0.142 +0.443: not shown (4 of 6 outside) | not shown (2 above, 1 below) |
| browser draw | −0.012 to +0.222 | not shown (2 above, 1 below) | not shown (none above) |

In Firefox 155 no cost is shown: 10-bit limited's decode (−0.106 to +0.944) is outside the A/A's −0.263 to +0.073 in 4 rounds, its
copy in 3, its draw in 4; 8-bit limited's decode is lower in all 6 rounds but below the A/A's range in 2 only.

So in Chromium the 10-bit limited form's **copy (+87 %, median paired +0.202 ms) and upload (+38 %, +0.028 ms) are shown**, with
the memory (×2, exact); its **decode is not shown**: positive in every round but in three of them by +0.003 to +0.065 ms (0–3 %),
inside the A/A's spread, so its cost lies between about 0 and +20 % here (*likely*, positive). Rounds 0 and 2 slow 8-bit limited on
every path (decode +0.39 / +0.43, paint +0.81 / +0.83, draw +0.45 / +0.30) and give 10-bit limited its three large decode
differences: host load on those units is likely, not shown. 8-bit limited's paint, the same work as 8-bit full's, is outside the
A/A in 4 rounds and unexplained; it is not a cost of the form. Summed over the product's path in Chromium, what is shown, copy and
upload, adds about **+0.23 ms to 8-bit full's 5.95 ms a frame, +4 %** (**derived**); the decode may add up to about +0.5 ms more, not
shown; the paint, half the path, is SwiftShader's, not a GPU's.

*Was:* "Read against the A/A: in Chromium, 10-bit limited is slower in **every** round on decode (+13 %), copy (+88 %) and upload
(+48 %), each well past the A/A's difference; paint and the browser's draw are ties (2/6 and 4/6, inside the A/A's spread; the
paint's +0.68 for 8-bit limited, whose paint is the same work as 8-bit full's, is that spread). In Firefox the decode is +13 % but
slower in 4 of 6 rounds only, the copy +8 % in 4 of 6: likely, not shown. 8-bit limited decodes faster in Firefox in every round
(−6 %), fewer bytes to read; in Chromium it is a tie. Summed over the product's path in Chromium (decode, copy, upload, paint),
8-bit full 5.95 ms a frame, 10-bit limited 6.61 (**derived**, +0.66, +11 %), of which the paint, SwiftShader's, is half and a GPU's
is not." The tables above are unchanged (differences of the rounds' medians; the paired medians are copy +0.202, upload +0.028,
decode +0.189).

**Memory a decoded frame** (measured, `allocationSize()`): Chromium's 10-bit frame is exactly twice the 8-bit one (two bytes a
sample, chroma included); the product keeps that buffer whole for a picture (`readFrame`), so a clip's decoded store doubles:
`uscine_crc1`'s 21 frames 7.3 MB at 8 bits, 14.7 MB at 10 (**derived**). Firefox hands every form back as 4-byte `BGRX`, the same
for all three.

**What each path shows of every level** (the lossless ramp; both rounds identical in every cell):

| path | 8-bit full | 8-bit limited | 10-bit limited |
| --- | --- | --- | --- |
| Chromium: our read of the planes, exact table | 256 distinct, none off | 220, 36 off | **256, none off** |
| Chromium: element, WebCodecs `drawImage`, `copyTo` RGBA | 256, none off | 220, 36 off | **232, 120 off** (each one dark: 93, 102, 109, … up to 254) |
| Firefox 155: every path (frames are `BGRX`) | 220, 248 off (read as limited, §5) | 220, 36 off | **220, 124 off** (1→0, 2→1, …) |

So the 10-bit limited form returns the 256 levels **only where our own code reads the planes** and converts the codes with a
rounding table; Chromium's own conversion (the element, `drawImage`, `copyTo` RGBA, one code path) leaves 232 levels and puts 120
one dark, as a slightly small gain would (the misses grow denser toward white); Firefox's leaves 220, exactly as many as 8-bit
limited, so in Firefox 10-bit limited buys nothing on screen. The probe was mutated: with the exact table's rounding removed
(`floor` without `+ 0.5`), the planes path put 126 levels off at 10 bits where it had none (`mutant-chromium.jsonl`).

### 6.3 A phone's hardware decoder at 10 bits (theory, then the phone cell)

* **The decode is exact.** AV1 fixes the output of a stream without film grain, as this form is: "When film_grain_params_present
  is equal to 0, decoders shall produce output frames that are identical in all respects and have the same output order as those
  produced by the decoding process specified herein." (AV1 Bitstream & Decoding Process Specification, §7.2 General decoding
  process, fetched 2026-12-07.) So a hardware decoder's 10-bit codes are the software decoder's (**source**). *Corrected
  2026-12-07 (review m2). Was:* the film-grain case's first option, "A conformant decoder shall produce output frames that are
  identical in all respects and have the same output order as those produced by the decoding process specified herein", cut
  mid-sentence; the conclusion is unchanged.
* **What the page receives is not the codes.** WebCodecs lets a frame have no exposed format: "If [[format]] is null and
  options.format does not exist, throw a NotSupportedError DOMException" (`allocationSize`, W3C WebCodecs, Working Draft 19 November
  2026). This repository's routes table already holds, per engine, that a 10-bit hardware frame is `null` in Chromium on desktop
  (P010), **RGB on Android hardware**, and `null` in Safari (`../../client/evidence/browser-decode-routes.md`, row "exact 10-bit
  samples"; **source** there). A `null` or RGB frame reaches us only through the browser's conversion to 8 bits, the path §6.2
  measured: Chromium's software conversion merged 24 levels.
* **So on a phone** (**theory**): the 10-bit limited form returns the 256 levels only if the phone's own conversion (Android's
  texture path, which Chrome does not control) rounds `(code − 64) × 255 / 876` exactly; a vendor's fixed-point matrix, a truncation
  or an 8-bit step (§6.1) each merge some. Where planes do come back (software decode), 8-bit full is already exact, smaller, and
  cheaper (§6.2). **What decides it**: the phone cell (§6.1's command), which reads the frame's format under each hint and the
  ramp's levels through every path; `load_decoders.py ROWS` names each load's decoder from the log the cell keeps, as §5.5 says
  (*corrected 2026-12-07*, before any phone row: it read "as `phone.sh step` does", which the tool did not).

### 6.4 Verdict, and its scope

**Measured, headless Chromium 158 and Firefox 155, software decode, SwiftShader GL, one 4-core container, `uscine_crc1` and a
synthetic ramp:** beside its +3.3 % bytes, the 10-bit limited form costs twice the memory a decoded frame and, in Chromium, a
slower copy (+87 %) and upload (+38 %), each outside the A/A's spread in every round: about +0.23 ms, +4 %, on the product's path a
frame here (**derived**; the copy cell understates the product's read-back, §6.1). Its decode time is **not shown**: positive in
every Chromium round, but inside the A/A's spread in three, between about 0 and +20 %; in Firefox nothing is shown; the paint and
the browser's draw show nothing. (*Corrected 2026-12-07, review B1. Was:* "twice the copy's bytes in Chromium (+88 % copy time,
+48 % upload, every round), about +13 % decode time in both engines (every round in Chromium, 4 of 6 in Firefox), and nothing
measurable at the paint or the browser's draw; about +11 % on the product's path a frame here (**derived**)".)
Its one gain, every level kept, is real **only through our own read of the planes**, where 8-bit full is already exact; through
every browser conversion measured it is lost again: 232 levels in Chromium, 220 in Firefox (no better than 8-bit limited). A
phone's hardware decoder hands 10-bit frames over as RGB or opaque (**source**, the routes table), so there too the result is the
phone's conversion's, unmeasured. Not covered: any phone or GPU, Safari, Firefox 157 or later, colour, a reader; times are this
host's.

**For the owner, in plain words.** The 10-bit TV-levels form was proposed as the way to show every one of the 256 grey levels on
browsers that read only TV levels. Measured here, it costs more than its 3 % of bytes: each decoded frame takes twice the memory, and
copying the frame out is nearly twice as slow; together that adds about 4 % to a frame's work here. Whether decoding is slower is
not settled: half the runs said about an eighth, the other half under 3 %, within what the same file measured against itself shows.
The painting itself does not change. (*Corrected 2026-12-07:* it read "decoding is about an eighth slower".) And its
benefit mostly vanishes on screen: when the browser draws the frame itself (the video element, or a frame drawn to a canvas),
Chrome keeps 232 of the 256 levels and Firefox 220, no better than the cheaper 8-bit TV levels. Only when our own code reads the
decoded numbers and converts them do all 256 survive, and in that case today's 8-bit full range is already exact and cheaper. On a
phone the video chip's frames reach the page already converted by the phone, so whether the 10-bit form helps there is a phone
test, written and ready. So far the evidence does not favour option (d); it is no decision of yours yet, and the phone cell is what
could change it.
