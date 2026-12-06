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
plus 4:2:0, `c709-full` plus the coding loss, which is what the product would play.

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
