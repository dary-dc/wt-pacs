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
over `adb reverse` and pulls the rows; the phone's GPU does the conversion there, so its numbers may differ from these.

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
kept, with a full-range `colr` box added at the mux and no re-encode, Chromium only, Firefox refusing 4:0:0.
